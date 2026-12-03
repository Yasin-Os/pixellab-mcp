#!/usr/bin/env python3
"""
Minimal MCP (Model Context Protocol) server for controlling Android apps
(targeting PixelLab ST: com.imaginstudio.imagetools.pixellab.st) from Termux.

Design constraints:
- Uses ONLY the Python 3 standard library (no `mcp` SDK, no Rust/C deps).
- Implements JSON-RPC 2.0 over stdio: `initialize`, `tools/list`, `tools/call`
  (plus `notifications/initialized` and `ping`).
- Executes all Android commands through `su -c "..."` because `wm`, `input`,
  `screencap`, `am`, and `monkey` are not in Termux's default PATH.
- Never uses `~` under `su`; always uses `/data/data/com.termux/files/home/`.
"""

from __future__ import annotations

from datetime import datetime
import json
import math
import os
import re
import shlex
import shutil
import subprocess
import sys
from typing import Any, Callable, Dict, List, Optional, Tuple


# ---------------------------------------------------------------------------
# Constants & Configuration
# ---------------------------------------------------------------------------

SERVER_NAME = "pixellab-mcp"
SERVER_VERSION = "1.0.0"

# MCP protocol versions we are compatible with (newest first; default 2024-11-05)
SUPPORTED_PROTOCOL_VERSIONS = (
    "2025-06-18",
    "2025-03-26",
    "2024-11-05",
)
DEFAULT_PROTOCOL_VERSION = "2024-11-05"

# Target Android app and device defaults
DEFAULT_PACKAGE = "com.imaginstudio.imagetools.pixellab.st"
DEFAULT_SCREEN_WIDTH = 1080
DEFAULT_SCREEN_HEIGHT = 2400

# Full Termux home path for use inside `su -c` (never use `~` under root!)
TERMUX_HOME = os.environ.get(
    "PIXELLAB_TERMUX_HOME",
    "/data/data/com.termux/files/home",
).rstrip("/")
SCREENSHOT_DIR = f"{TERMUX_HOME}/pixellab-mcp/screenshots"

# Android system PATH injected inside `su -c` so wm/input/screencap/am/monkey resolve
ANDROID_SYSTEM_PATH = "/system/bin:/system/xbin:/sbin"

# Default command timeout (seconds)
DEFAULT_TIMEOUT = 15.0

# Validation patterns
PACKAGE_RE = re.compile(r"^[A-Za-z][A-Za-z0-9_]*(\.[A-Za-z0-9_]+)+$")
COMPONENT_RE = re.compile(r"^[A-Za-z0-9_.]+/[A-Za-z0-9_.$]+$")
KEYCODE_NAME_RE = re.compile(r"^[A-Za-z0-9_]+$")
SAFE_FILENAME_RE = re.compile(r"^[A-Za-z0-9._-]+$")
WM_PHYSICAL_RE = re.compile(r"Physical size:\s*(\d+)\s*x\s*(\d+)", re.IGNORECASE)
WM_OVERRIDE_RE = re.compile(r"Override size:\s*(\d+)\s*x\s*(\d+)", re.IGNORECASE)

# Standard JSON-RPC 2.0 error codes
ERR_PARSE = -32700
ERR_INVALID_REQUEST = -32600
ERR_METHOD_NOT_FOUND = -32601
ERR_INVALID_PARAMS = -32602
ERR_INTERNAL = -32603

DEBUG = os.environ.get("PIXELLAB_MCP_DEBUG", "").lower() in ("1", "true", "yes")


# ---------------------------------------------------------------------------
# Logging (stderr ONLY — stdout is strictly reserved for JSON-RPC messages)
# ---------------------------------------------------------------------------

def log_err(message: str) -> None:
    """Write an error or status message to stderr."""
    sys.stderr.write(f"[{SERVER_NAME}] {message}\n")
    sys.stderr.flush()


def log_debug(message: str) -> None:
    """Write a debug message to stderr when PIXELLAB_MCP_DEBUG=1."""
    if DEBUG:
        log_err(f"DEBUG: {message}")


# ---------------------------------------------------------------------------
# Shell / `su -c` Execution Helper
# ---------------------------------------------------------------------------

class CommandError(Exception):
    """Raised when an Android command via `su -c` fails."""


def find_su_binary() -> str:
    """Locate the `su` binary on Termux/Android."""
    override = os.environ.get("PIXELLAB_SU_BIN")
    if override:
        return override

    found = shutil.which("su")
    if found:
        return found

    for candidate in (
        "/system/bin/su",
        "/sbin/su",
        "/system/xbin/su",
        "/su/bin/su",
        "/debug_ramdisk/su",
    ):
        if os.path.isfile(candidate) and os.access(candidate, os.X_OK):
            return candidate

    return "su"


def run_su(command: str, timeout: float = DEFAULT_TIMEOUT) -> Tuple[int, str, str]:
    """
    Execute a shell command on the phone via `su -c "..."`.

    Ensures Android's `/system/bin` is on PATH and closes stdin (`DEVNULL`)
    so the child process can never interfere with MCP's stdio JSON-RPC stream.
    Returns `(returncode, stdout, stderr)`.
    """
    su_bin = find_su_binary()
    full_cmd = f'export PATH="{ANDROID_SYSTEM_PATH}${{PATH:+:$PATH}}"; {command}'
    log_debug(f"Running: {su_bin} -c {full_cmd!r}")

    try:
        proc = subprocess.run(
            [su_bin, "-c", full_cmd],
            stdin=subprocess.DEVNULL,
            stdout=subprocess.PIPE,
            stderr=subprocess.PIPE,
            text=True,
            timeout=timeout,
            check=False,
        )
    except FileNotFoundError as exc:
        raise CommandError(
            f"`su` binary not found ({su_bin}). Is the device rooted and `su` accessible from Termux?"
        ) from exc
    except subprocess.TimeoutExpired as exc:
        raise CommandError(
            f"Command timed out after {timeout:.0f}s: {command}"
        ) from exc
    except OSError as exc:
        raise CommandError(f"Failed to execute `su`: {exc}") from exc

    log_debug(
        f"Exit={proc.returncode} stdout={proc.stdout.strip()!r} stderr={proc.stderr.strip()!r}"
    )
    return proc.returncode, proc.stdout, proc.stderr


def run_su_checked(command: str, timeout: float = DEFAULT_TIMEOUT) -> str:
    """Run a command via `su -c` and raise CommandError if exit code != 0."""
    rc, stdout, stderr = run_su(command, timeout=timeout)
    if rc != 0:
        details = (stderr.strip() or stdout.strip() or f"exit code {rc}")
        raise CommandError(f"Command failed (exit {rc}): {details}")
    return stdout


# ---------------------------------------------------------------------------
# Tool Implementations
# ---------------------------------------------------------------------------

def _validate_package(package: Any) -> str:
    if not isinstance(package, str) or not package.strip():
        raise ValueError("`package` must be a non-empty string.")
    pkg = package.strip()
    if not PACKAGE_RE.match(pkg):
        raise ValueError(
            f"Invalid Android package name: {pkg!r}. "
            "Expected reverse-domain format like 'com.imaginstudio.imagetools.pixellab.st'."
        )
    return pkg


def _validate_coordinate(value: Any, name: str) -> int:
    # Reject booleans explicitly because isinstance(True, int) is True in Python.
    if isinstance(value, bool) or not isinstance(value, (int, float)):
        raise ValueError(f"`{name}` must be a number.")
    if not math.isfinite(value):
        raise ValueError(f"`{name}` must be a finite number.")
    coord = int(round(value))
    if coord < 0:
        raise ValueError(f"`{name}` must be >= 0 (got {coord}).")
    return coord


def _format_input_text_commands(text: str) -> List[str]:
    """
    Convert a string into a sequence of Android `input text` / `input keyevent`
    shell commands with proper escaping for both `sh` and Android's `input text`.

    Notes on Android `input text`:
    - Spaces must be encoded as `%s` (Android's InputShellCommand replaces `%s` with space).
    - Shell metacharacters are safely neutralized with `shlex.quote()`.
    - Newlines (`\\n`) and tabs (`\\t`) are translated into `KEYCODE_ENTER` (66)
      and `KEYCODE_TAB` (61) keyevents.
    - Non-ASCII characters are rejected with a clear error because Android's
      built-in `input text` KeyCharacterMap only supports printable ASCII.
    """
    normalized = text.replace("\r\n", "\n").replace("\r", "\n")

    # Verify all characters are printable ASCII, newline, or tab.
    bad_chars = [
        ch for ch in normalized
        if ch not in ("\n", "\t") and not (32 <= ord(ch) <= 126)
    ]
    if bad_chars:
        sample = "".join(dict.fromkeys(bad_chars))[:10]
        raise ValueError(
            f"Unsupported non-ASCII/control character(s) for `input text`: {sample!r}. "
            "Android `input text` only supports printable ASCII characters, tabs, and newlines."
        )

    commands: List[str] = []
    # Split preserving \n and \t tokens
    tokens = re.split(r"(\n|\t)", normalized)
    for token in tokens:
        if not token:
            continue
        if token == "\n":
            commands.append("input keyevent 66")
        elif token == "\t":
            commands.append("input keyevent 61")
        else:
            # Replace spaces with %s for Android's `input text`, then shell-quote.
            android_escaped = token.replace(" ", "%s")
            commands.append(f"input text {shlex.quote(android_escaped)}")

    return commands


def tool_open_app(args: Dict[str, Any]) -> Dict[str, Any]:
    """Launch an Android app by package name using `am start` with `monkey` fallback."""
    raw_package = args.get("package")
    package = DEFAULT_PACKAGE if raw_package is None else _validate_package(raw_package)
    quoted_pkg = shlex.quote(package)

    # Strategy 1: Resolve the launcher activity and start cleanly via `am start -n`.
    rc, resolve_out, _ = run_su(
        f"cmd package resolve-activity --brief {quoted_pkg}",
        timeout=10.0,
    )
    if rc == 0 and resolve_out:
        lines = [line.strip() for line in resolve_out.splitlines() if line.strip()]
        component = lines[-1] if lines else ""
        if COMPONENT_RE.match(component):
            am_rc, am_out, am_err = run_su(
                f"am start -n {shlex.quote(component)}",
                timeout=15.0,
            )
            if am_rc == 0 and "Error:" not in am_out and "Error:" not in am_err:
                return {
                    "status": "ok",
                    "package": package,
                    "method": "am start",
                    "component": component,
                    "output": (am_out.strip() or am_err.strip()),
                }

    # Strategy 2: Fallback to `monkey` launcher invocation (works across Android versions).
    monkey_rc, monkey_out, monkey_err = run_su(
        f"monkey -p {quoted_pkg} -c android.intent.category.LAUNCHER 1",
        timeout=15.0,
    )
    combined = "\n".join(part for part in (monkey_out.strip(), monkey_err.strip()) if part)
    if monkey_rc != 0 or "No activities found" in combined:
        raise CommandError(
            f"Could not launch package {package!r}. Output: {combined or f'exit {monkey_rc}'}"
        )

    return {
        "status": "ok",
        "package": package,
        "method": "monkey",
        "output": combined,
    }


def tool_tap(args: Dict[str, Any]) -> Dict[str, Any]:
    """Tap at (x, y) pixel coordinates via `input tap`."""
    if "x" not in args or "y" not in args:
        raise ValueError("Both `x` and `y` coordinates are required.")

    x = _validate_coordinate(args["x"], "x")
    y = _validate_coordinate(args["y"], "y")

    run_su_checked(f"input tap {x} {y}", timeout=10.0)
    return {
        "status": "ok",
        "action": "tap",
        "x": x,
        "y": y,
    }


def tool_type_text(args: Dict[str, Any]) -> Dict[str, Any]:
    """Type text via `input text` with proper space and shell escaping."""
    if "text" not in args:
        raise ValueError("`text` parameter is required.")
    text = args["text"]
    if not isinstance(text, str):
        raise ValueError("`text` must be a string.")
    if text == "":
        raise ValueError("`text` must not be empty.")

    commands = _format_input_text_commands(text)
    chained = " && ".join(commands)
    run_su_checked(chained, timeout=20.0)

    return {
        "status": "ok",
        "action": "type_text",
        "length": len(text),
    }


def tool_keyevent(args: Dict[str, Any]) -> Dict[str, Any]:
    """Send an Android keyevent (keycode int or name) via `input keyevent`."""
    if "key" not in args:
        raise ValueError("`key` parameter is required.")

    raw_key = args["key"]
    longpress = args.get("longpress", False)
    if not isinstance(longpress, bool):
        raise ValueError("`longpress` must be a boolean.")

    if isinstance(raw_key, bool):
        raise ValueError("`key` must be an integer keycode or keycode name string.")
    elif isinstance(raw_key, int):
        if raw_key < 0:
            raise ValueError(f"`key` must be >= 0 (got {raw_key}).")
        key_token = str(raw_key)
    elif isinstance(raw_key, str):
        stripped = raw_key.strip()
        if not stripped:
            raise ValueError("`key` must not be empty.")
        if stripped.isdigit():
            key_token = stripped
        elif KEYCODE_NAME_RE.match(stripped):
            upper = stripped.upper()
            key_token = upper if upper.startswith("KEYCODE_") else f"KEYCODE_{upper}"
        else:
            raise ValueError(
                f"Invalid keyevent value: {raw_key!r}. "
                "Use an integer (e.g. 4) or keycode name (e.g. 'KEYCODE_BACK' or 'BACK')."
            )
    else:
        raise ValueError("`key` must be an integer keycode or keycode name string.")

    flag = "--longpress " if longpress else ""
    run_su_checked(f"input keyevent {flag}{shlex.quote(key_token)}", timeout=10.0)
    return {
        "status": "ok",
        "action": "keyevent",
        "key": key_token,
        "longpress": longpress,
    }


def tool_screenshot(args: Dict[str, Any]) -> Dict[str, Any]:
    """Capture the Android screen to a PNG via `screencap -p` and return its full path."""
    filename = args.get("filename")
    if filename is not None:
        if not isinstance(filename, str) or not filename.strip():
            raise ValueError("`filename` must be a non-empty string if provided.")
        clean_name = filename.strip()
        if not SAFE_FILENAME_RE.match(clean_name) or clean_name in (".", "..") or ".." in clean_name:
            raise ValueError(
                f"Invalid filename: {filename!r}. Use only letters, digits, '.', '_', and '-'."
            )
        if not clean_name.lower().endswith(".png"):
            clean_name += ".png"
    else:
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S_%f")[:-3]
        clean_name = f"screenshot_{timestamp}.png"

    # Full Termux path — never use `~` under `su`.
    full_path = f"{SCREENSHOT_DIR}/{clean_name}"
    q_dir = shlex.quote(SCREENSHOT_DIR)
    q_path = shlex.quote(full_path)

    # Create directory, capture PNG, verify non-empty, and make readable by Termux user.
    cmd = (
        f"mkdir -p {q_dir} && "
        f"chmod 755 {q_dir} && "
        f"screencap -p {q_path} && "
        f"test -s {q_path} && "
        f"chmod 644 {q_path}"
    )
    run_su_checked(cmd, timeout=20.0)

    result: Dict[str, Any] = {
        "status": "ok",
        "path": full_path,
    }
    try:
        result["size_bytes"] = os.path.getsize(full_path)
    except OSError:
        pass

    return result


def tool_get_screen_size(args: Dict[str, Any]) -> Dict[str, Any]:
    """Query the device screen resolution via `wm size`."""
    _ = args
    output = run_su_checked("wm size", timeout=10.0).strip()

    phys_match = WM_PHYSICAL_RE.search(output)
    over_match = WM_OVERRIDE_RE.search(output)

    if not phys_match and not over_match:
        raise CommandError(f"Could not parse `wm size` output: {output!r}")

    physical = (
        {"width": int(phys_match.group(1)), "height": int(phys_match.group(2))}
        if phys_match
        else None
    )
    override = (
        {"width": int(over_match.group(1)), "height": int(over_match.group(2))}
        if over_match
        else None
    )
    active = override or physical
    assert active is not None

    return {
        "width": active["width"],
        "height": active["height"],
        "physical_size": physical,
        "override_size": override,
        "raw_output": output,
    }


# ---------------------------------------------------------------------------
# Tool Registry & JSON Schemas
# ---------------------------------------------------------------------------

TOOLS: List[Dict[str, Any]] = [
    {
        "name": "open_app",
        "description": (
            "Launch an Android application by package name via `am start` / `monkey`. "
            f"Defaults to PixelLab ST ({DEFAULT_PACKAGE})."
        ),
        "inputSchema": {
            "type": "object",
            "properties": {
                "package": {
                    "type": "string",
                    "description": (
                        "Android package name to open "
                        f"(default: '{DEFAULT_PACKAGE}')."
                    ),
                    "default": DEFAULT_PACKAGE,
                },
            },
            "additionalProperties": False,
        },
    },
    {
        "name": "tap",
        "description": (
            "Tap the screen at pixel coordinates (x, y) via `input tap`. "
            f"Target device screen is {DEFAULT_SCREEN_WIDTH}x{DEFAULT_SCREEN_HEIGHT} (portrait)."
        ),
        "inputSchema": {
            "type": "object",
            "properties": {
                "x": {
                    "type": "number",
                    "description": f"Horizontal X coordinate in pixels (0 to {DEFAULT_SCREEN_WIDTH}).",
                },
                "y": {
                    "type": "number",
                    "description": f"Vertical Y coordinate in pixels (0 to {DEFAULT_SCREEN_HEIGHT}).",
                },
            },
            "required": ["x", "y"],
            "additionalProperties": False,
        },
    },
    {
        "name": "type_text",
        "description": (
            "Type ASCII text into the currently focused Android input field via `input text`. "
            "Spaces and shell special characters are automatically escaped; newlines and tabs "
            "are sent as Enter/Tab keyevents."
        ),
        "inputSchema": {
            "type": "object",
            "properties": {
                "text": {
                    "type": "string",
                    "description": "The text to type.",
                },
            },
            "required": ["text"],
            "additionalProperties": False,
        },
    },
    {
        "name": "keyevent",
        "description": (
            "Send an Android hardware or navigation keyevent via `input keyevent`. "
            "Examples: 4 or 'BACK' (Back), 3 or 'HOME' (Home), 66 or 'ENTER' (Enter), "
            "67 or 'DEL' (Backspace), 187 or 'APP_SWITCH' (Recents)."
        ),
        "inputSchema": {
            "type": "object",
            "properties": {
                "key": {
                    "oneOf": [
                        {"type": "integer"},
                        {"type": "string"},
                    ],
                    "description": (
                        "Android keycode integer (e.g. 4) or keycode name "
                        "(e.g. 'KEYCODE_BACK', 'BACK', 'HOME', 'ENTER')."
                    ),
                },
                "longpress": {
                    "type": "boolean",
                    "description": "If true, send a long-press keyevent (default: false).",
                    "default": False,
                },
            },
            "required": ["key"],
            "additionalProperties": False,
        },
    },
    {
        "name": "screenshot",
        "description": (
            "Capture the current Android screen as a PNG via `screencap -p` "
            f"under {SCREENSHOT_DIR}/ and return the full file path."
        ),
        "inputSchema": {
            "type": "object",
            "properties": {
                "filename": {
                    "type": "string",
                    "description": (
                        "Optional PNG filename (e.g. 'step1.png'). "
                        "Auto-generated with a timestamp if omitted."
                    ),
                },
            },
            "additionalProperties": False,
        },
    },
    {
        "name": "get_screen_size",
        "description": (
            "Get the Android device screen resolution (width x height) via `wm size`. "
            f"Expected screen on target device: {DEFAULT_SCREEN_WIDTH}x{DEFAULT_SCREEN_HEIGHT}."
        ),
        "inputSchema": {
            "type": "object",
            "properties": {},
            "additionalProperties": False,
        },
    },
]

TOOL_HANDLERS: Dict[str, Callable[[Dict[str, Any]], Dict[str, Any]]] = {
    "open_app": tool_open_app,
    "tap": tool_tap,
    "type_text": tool_type_text,
    "keyevent": tool_keyevent,
    "screenshot": tool_screenshot,
    "get_screen_size": tool_get_screen_size,
}


# ---------------------------------------------------------------------------
# JSON-RPC 2.0 / MCP Protocol Handling
# ---------------------------------------------------------------------------

def make_result(req_id: Any, result: Dict[str, Any]) -> Dict[str, Any]:
    return {
        "jsonrpc": "2.0",
        "id": req_id,
        "result": result,
    }


def make_error(
    req_id: Any,
    code: int,
    message: str,
    data: Optional[Any] = None,
) -> Dict[str, Any]:
    err: Dict[str, Any] = {"code": code, "message": message}
    if data is not None:
        err["data"] = data
    return {
        "jsonrpc": "2.0",
        "id": req_id,
        "error": err,
    }


def handle_initialize(params: Dict[str, Any]) -> Dict[str, Any]:
    client_version = params.get("protocolVersion")
    if isinstance(client_version, str) and client_version in SUPPORTED_PROTOCOL_VERSIONS:
        negotiated_version = client_version
    else:
        negotiated_version = DEFAULT_PROTOCOL_VERSION

    return {
        "protocolVersion": negotiated_version,
        "capabilities": {
            "tools": {},
        },
        "serverInfo": {
            "name": SERVER_NAME,
            "version": SERVER_VERSION,
        },
    }


def handle_tools_list() -> Dict[str, Any]:
    return {"tools": TOOLS}


def handle_tools_call(req_id: Any, params: Dict[str, Any]) -> Dict[str, Any]:
    name = params.get("name")
    if not isinstance(name, str) or not name:
        return make_error(req_id, ERR_INVALID_PARAMS, "Missing or invalid tool `name`.")

    handler = TOOL_HANDLERS.get(name)
    if handler is None:
        return make_error(req_id, ERR_INVALID_PARAMS, f"Unknown tool: {name!r}")

    arguments = params.get("arguments")
    if arguments is None:
        arguments = {}
    if not isinstance(arguments, dict):
        return make_error(req_id, ERR_INVALID_PARAMS, "`arguments` must be a JSON object.")

    try:
        payload = handler(arguments)
        return make_result(
            req_id,
            {
                "content": [
                    {
                        "type": "text",
                        "text": json.dumps(payload, indent=2),
                    }
                ],
                "isError": False,
            },
        )
    except (ValueError, CommandError) as exc:
        log_err(f"Tool `{name}` error: {exc}")
        return make_result(
            req_id,
            {
                "content": [
                    {
                        "type": "text",
                        "text": f"Error: {exc}",
                    }
                ],
                "isError": True,
            },
        )
    except Exception as exc:  # pragma: no cover - safety net
        log_err(f"Unexpected error in tool `{name}`: {exc!r}")
        return make_result(
            req_id,
            {
                "content": [
                    {
                        "type": "text",
                        "text": f"Internal tool error: {exc}",
                    }
                ],
                "isError": True,
            },
        )


def handle_message(message: Any) -> Optional[Dict[str, Any]]:
    """
    Process a single decoded JSON-RPC 2.0 message.
    Returns a response dict, or None for notifications (messages without `id`).
    """
    if not isinstance(message, dict):
        return make_error(None, ERR_INVALID_REQUEST, "Request must be a JSON object.")

    req_id = message.get("id")
    is_notification = "id" not in message

    if message.get("jsonrpc") != "2.0":
        if is_notification:
            return None
        return make_error(req_id, ERR_INVALID_REQUEST, "Invalid or missing `jsonrpc: \"2.0\"`.")

    method = message.get("method")
    if not isinstance(method, str) or not method:
        if is_notification:
            return None
        return make_error(req_id, ERR_INVALID_REQUEST, "Missing or invalid `method`.")

    params = message.get("params", {})
    if params is None:
        params = {}
    if not isinstance(params, dict):
        if is_notification:
            return None
        return make_error(req_id, ERR_INVALID_PARAMS, "`params` must be a JSON object.")

    # Notifications (no response expected per JSON-RPC 2.0)
    if method in ("notifications/initialized", "notifications/cancelled"):
        log_debug(f"Received notification: {method}")
        return None
    if is_notification:
        log_debug(f"Ignoring unknown notification: {method}")
        return None

    # Request methods
    if method == "initialize":
        return make_result(req_id, handle_initialize(params))
    if method == "ping":
        return make_result(req_id, {})
    if method == "tools/list":
        return make_result(req_id, handle_tools_list())
    if method == "tools/call":
        return handle_tools_call(req_id, params)

    return make_error(req_id, ERR_METHOD_NOT_FOUND, f"Method not found: {method}")


def write_response(response: Dict[str, Any]) -> None:
    """Write a single newline-delimited JSON-RPC 2.0 response to stdout."""
    line = json.dumps(response, separators=(",", ":"))
    sys.stdout.write(line + "\n")
    sys.stdout.flush()


def serve_stdio() -> None:
    """Main stdio loop: read one JSON-RPC message per line and write responses."""
    log_debug(f"Starting {SERVER_NAME} v{SERVER_VERSION} on stdio")

    while True:
        try:
            raw_line = sys.stdin.readline()
        except KeyboardInterrupt:
            break

        if not raw_line:
            # EOF on stdin -> client disconnected cleanly.
            break

        stripped = raw_line.strip()
        if not stripped:
            continue

        try:
            message = json.loads(stripped)
        except json.JSONDecodeError as exc:
            write_response(make_error(None, ERR_PARSE, f"Parse error: {exc.msg}"))
            continue

        try:
            response = handle_message(message)
        except Exception as exc:  # pragma: no cover - safety net
            log_err(f"Unhandled protocol error: {exc!r}")
            req_id = message.get("id") if isinstance(message, dict) else None
            response = make_error(req_id, ERR_INTERNAL, f"Internal error: {exc}")

        if response is not None:
            write_response(response)

    log_debug(f"{SERVER_NAME} shutting down")


if __name__ == "__main__":
    serve_stdio()
