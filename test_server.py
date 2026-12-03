#!/usr/bin/env python3
"""
Unit and end-to-end stdio protocol tests for pixellab-mcp (stdlib only).
Run with: python3 -m unittest -v test_server.py
"""

from __future__ import annotations

import json
import os
import stat
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path
from unittest import mock

# Ensure local server module is importable regardless of cwd
SCRIPT_DIR = Path(__file__).resolve().parent
sys.path.insert(0, str(SCRIPT_DIR))

import server  # noqa: E402


class TestProtocolAndTools(unittest.TestCase):
    """Test JSON-RPC 2.0 protocol handling and all 6 MCP tools with mocked `su`."""

    def test_initialize_negotiates_version(self) -> None:
        resp = server.handle_message(
            {
                "jsonrpc": "2.0",
                "id": 1,
                "method": "initialize",
                "params": {"protocolVersion": "2024-11-05"},
            }
        )
        self.assertIsNotNone(resp)
        assert resp is not None
        self.assertEqual(resp["id"], 1)
        self.assertEqual(resp["result"]["protocolVersion"], "2024-11-05")
        self.assertIn("tools", resp["result"]["capabilities"])
        self.assertEqual(resp["result"]["serverInfo"]["name"], "pixellab-mcp")

    def test_notifications_return_none(self) -> None:
        resp = server.handle_message(
            {"jsonrpc": "2.0", "method": "notifications/initialized"}
        )
        self.assertIsNone(resp)

    def test_ping(self) -> None:
        resp = server.handle_message({"jsonrpc": "2.0", "id": "p1", "method": "ping"})
        self.assertEqual(resp, {"jsonrpc": "2.0", "id": "p1", "result": {}})

    def test_tools_list_exposes_all_six_tools(self) -> None:
        resp = server.handle_message({"jsonrpc": "2.0", "id": 2, "method": "tools/list"})
        assert resp is not None
        names = [t["name"] for t in resp["result"]["tools"]]
        self.assertEqual(
            names,
            [
                "open_app",
                "tap",
                "type_text",
                "keyevent",
                "screenshot",
                "get_screen_size",
            ],
        )

    def test_unknown_method_and_unknown_tool(self) -> None:
        resp = server.handle_message({"jsonrpc": "2.0", "id": 3, "method": "foo/bar"})
        assert resp is not None
        self.assertEqual(resp["error"]["code"], server.ERR_METHOD_NOT_FOUND)

        resp2 = server.handle_message(
            {
                "jsonrpc": "2.0",
                "id": 4,
                "method": "tools/call",
                "params": {"name": "nonexistent", "arguments": {}},
            }
        )
        assert resp2 is not None
        self.assertEqual(resp2["error"]["code"], server.ERR_INVALID_PARAMS)

    @mock.patch("server.run_su")
    def test_open_app_uses_am_start_when_activity_resolved(self, mock_su: mock.Mock) -> None:
        mock_su.side_effect = [
            (
                0,
                "priority=0 preferredOrder=0\n"
                "com.imaginstudio.imagetools.pixellab.st/.MainActivity\n",
                "",
            ),
            (0, "Starting: Intent { cmp=com.imaginstudio.imagetools.pixellab.st/.MainActivity }", ""),
        ]
        res = server.tool_open_app({})
        self.assertEqual(res["package"], "com.imaginstudio.imagetools.pixellab.st")
        self.assertEqual(res["method"], "am start")
        self.assertEqual(mock_su.call_count, 2)
        self.assertIn("am start -n", mock_su.call_args_list[1].args[0])

    @mock.patch("server.run_su")
    def test_open_app_falls_back_to_monkey(self, mock_su: mock.Mock) -> None:
        mock_su.side_effect = [
            (1, "", "cmd not found"),
            (0, "Events injected: 1\n", ""),
        ]
        res = server.tool_open_app({"package": "com.imaginstudio.imagetools.pixellab.st"})
        self.assertEqual(res["method"], "monkey")
        self.assertIn(
            "monkey -p com.imaginstudio.imagetools.pixellab.st -c android.intent.category.LAUNCHER 1",
            mock_su.call_args_list[1].args[0],
        )

    def test_open_app_rejects_shell_injection_package(self) -> None:
        with self.assertRaises(ValueError):
            server.tool_open_app({"package": "com.foo; rm -rf /"})

    @mock.patch("server.run_su")
    def test_tap(self, mock_su: mock.Mock) -> None:
        mock_su.return_value = (0, "", "")
        res = server.tool_tap({"x": 540, "y": 1200})
        self.assertEqual(res, {"status": "ok", "action": "tap", "x": 540, "y": 1200})
        self.assertEqual(mock_su.call_args.args[0], "input tap 540 1200")

    def test_tap_validation(self) -> None:
        with self.assertRaises(ValueError):
            server.tool_tap({"x": -1, "y": 100})
        with self.assertRaises(ValueError):
            server.tool_tap({"x": True, "y": 100})
        with self.assertRaises(ValueError):
            server.tool_tap({"x": 10})

    @mock.patch("server.run_su")
    def test_type_text_escaping(self, mock_su: mock.Mock) -> None:
        mock_su.return_value = (0, "", "")
        sample = "Hello World! $100 & 'single' \"double\" (50%)\nLine 2\tTab"
        res = server.tool_type_text({"text": sample})
        self.assertEqual(res["status"], "ok")
        cmd = mock_su.call_args.args[0]
        # Spaces become %s, shell metacharacters are single-quoted, \n -> 66, \t -> 61
        self.assertIn("Hello%sWorld!", cmd)
        self.assertIn("input keyevent 66", cmd)
        self.assertIn("input keyevent 61", cmd)
        self.assertNotIn("~", cmd)

    def test_type_text_rejects_empty_and_non_ascii(self) -> None:
        with self.assertRaises(ValueError):
            server.tool_type_text({"text": ""})
        with self.assertRaises(ValueError):
            server.tool_type_text({"text": "Hello 🎨"})

    @mock.patch("server.run_su")
    def test_keyevent_int_and_names(self, mock_su: mock.Mock) -> None:
        mock_su.return_value = (0, "", "")
        res1 = server.tool_keyevent({"key": 4})
        self.assertEqual(res1["key"], "4")
        self.assertEqual(mock_su.call_args.args[0], "input keyevent 4")

        res2 = server.tool_keyevent({"key": "back"})
        self.assertEqual(res2["key"], "KEYCODE_BACK")
        self.assertEqual(mock_su.call_args.args[0], "input keyevent KEYCODE_BACK")

        res3 = server.tool_keyevent({"key": "KEYCODE_HOME", "longpress": True})
        self.assertEqual(res3["key"], "KEYCODE_HOME")
        self.assertEqual(
            mock_su.call_args.args[0], "input keyevent --longpress KEYCODE_HOME"
        )

    def test_keyevent_rejects_injection(self) -> None:
        with self.assertRaises(ValueError):
            server.tool_keyevent({"key": "4; id"})

    @mock.patch("server.run_su")
    def test_screenshot_uses_full_termux_path_no_tilde(self, mock_su: mock.Mock) -> None:
        mock_su.return_value = (0, "", "")
        res = server.tool_screenshot({"filename": "pixellab_test"})
        self.assertEqual(
            res["path"],
            "/data/data/com.termux/files/home/pixellab-mcp/screenshots/pixellab_test.png",
        )
        cmd = mock_su.call_args.args[0]
        self.assertNotIn("~", cmd)
        self.assertIn("/data/data/com.termux/files/home/pixellab-mcp/screenshots", cmd)
        self.assertIn("screencap -p", cmd)
        self.assertIn("chmod 644", cmd)

    def test_screenshot_rejects_path_traversal(self) -> None:
        with self.assertRaises(ValueError):
            server.tool_screenshot({"filename": "../evil.png"})
        with self.assertRaises(ValueError):
            server.tool_screenshot({"filename": "/etc/passwd"})

    @mock.patch("server.run_su")
    def test_get_screen_size(self, mock_su: mock.Mock) -> None:
        mock_su.return_value = (0, "Physical size: 1080x2400\n", "")
        res = server.tool_get_screen_size({})
        self.assertEqual(res["width"], 1080)
        self.assertEqual(res["height"], 2400)
        self.assertEqual(res["physical_size"], {"width": 1080, "height": 2400})
        self.assertIsNone(res["override_size"])

    @mock.patch("server.run_su")
    def test_get_screen_size_with_override(self, mock_su: mock.Mock) -> None:
        mock_su.return_value = (
            0,
            "Physical size: 1080x2400\nOverride size: 720x1600\n",
            "",
        )
        res = server.tool_get_screen_size({})
        self.assertEqual(res["width"], 720)
        self.assertEqual(res["height"], 1600)

    @mock.patch("server.run_su")
    def test_tool_error_returns_is_error_true(self, mock_su: mock.Mock) -> None:
        mock_su.return_value = (1, "", "Permission denied")
        resp = server.handle_message(
            {
                "jsonrpc": "2.0",
                "id": 99,
                "method": "tools/call",
                "params": {"name": "get_screen_size", "arguments": {}},
            }
        )
        assert resp is not None
        self.assertTrue(resp["result"]["isError"])
        self.assertIn("Permission denied", resp["result"]["content"][0]["text"])


class TestStdioEndToEnd(unittest.TestCase):
    """Spawn `./run.sh` as a real subprocess with a mock `su` binary and talk JSON-RPC."""

    def test_end_to_end_via_run_sh(self) -> None:
        with tempfile.TemporaryDirectory() as tmpdir:
            tmp = Path(tmpdir)
            mock_su = tmp / "mock_su"
            log_file = tmp / "su_calls.log"
            fake_home = tmp / "termux_home"

            # Mock `su` script that records every `-c <cmd>` invocation and simulates Android tools
            mock_su.write_text(
                f"""#!/usr/bin/env bash
if [ "$1" != "-c" ]; then
    echo "Expected -c" >&2
    exit 2
fi
cmd="$2"
printf '%s\\n' "$cmd" >> {json.dumps(str(log_file))}
case "$cmd" in
    *"wm size"*)
        echo "Physical size: 1080x2400"
        exit 0
        ;;
    *"screencap -p"*)
        mkdir -p {json.dumps(str(fake_home / "pixellab-mcp" / "screenshots"))}
        printf '\\x89PNG\\r\\n\\x1a\\nFAKE' > {json.dumps(str(fake_home / "pixellab-mcp" / "screenshots" / "e2e.png"))}
        exit 0
        ;;
    *)
        exit 0
        ;;
esac
""",
                encoding="utf-8",
            )
            mock_su.chmod(mock_su.stat().st_mode | stat.S_IEXEC)

            env = os.environ.copy()
            env["PIXELLAB_SU_BIN"] = str(mock_su)
            env["PIXELLAB_TERMUX_HOME"] = str(fake_home)

            requests = [
                json.dumps(
                    {
                        "jsonrpc": "2.0",
                        "id": 1,
                        "method": "initialize",
                        "params": {"protocolVersion": "2024-11-05"},
                    }
                ),
                json.dumps({"jsonrpc": "2.0", "method": "notifications/initialized"}),
                json.dumps({"jsonrpc": "2.0", "id": 2, "method": "tools/list"}),
                json.dumps(
                    {
                        "jsonrpc": "2.0",
                        "id": 3,
                        "method": "tools/call",
                        "params": {"name": "get_screen_size", "arguments": {}},
                    }
                ),
                json.dumps(
                    {
                        "jsonrpc": "2.0",
                        "id": 4,
                        "method": "tools/call",
                        "params": {"name": "tap", "arguments": {"x": 540, "y": 1200}},
                    }
                ),
                json.dumps(
                    {
                        "jsonrpc": "2.0",
                        "id": 5,
                        "method": "tools/call",
                        "params": {
                            "name": "screenshot",
                            "arguments": {"filename": "e2e.png"},
                        },
                    }
                ),
                "{bad json",
            ]

            proc = subprocess.run(
                [str(SCRIPT_DIR / "run.sh")],
                input="\n".join(requests) + "\n",
                stdout=subprocess.PIPE,
                stderr=subprocess.PIPE,
                text=True,
                env=env,
                timeout=15,
                check=False,
            )

            self.assertEqual(proc.returncode, 0, msg=f"stderr={proc.stderr}")
            lines = [line for line in proc.stdout.splitlines() if line.strip()]
            # 6 responses expected (notification produces no response)
            self.assertEqual(len(lines), 6, msg=f"stdout={proc.stdout}")

            responses = [json.loads(line) for line in lines]
            self.assertEqual(responses[0]["id"], 1)
            self.assertEqual(responses[1]["id"], 2)
            self.assertEqual(len(responses[1]["result"]["tools"]), 6)

            size_payload = json.loads(responses[2]["result"]["content"][0]["text"])
            self.assertEqual(size_payload["width"], 1080)
            self.assertEqual(size_payload["height"], 2400)

            tap_payload = json.loads(responses[3]["result"]["content"][0]["text"])
            self.assertEqual(tap_payload["x"], 540)

            shot_payload = json.loads(responses[4]["result"]["content"][0]["text"])
            self.assertTrue(shot_payload["path"].endswith("/pixellab-mcp/screenshots/e2e.png"))
            self.assertGreater(shot_payload["size_bytes"], 0)

            # Parse error for `{bad json`
            self.assertEqual(responses[5]["error"]["code"], server.ERR_PARSE)

            # Verify every recorded su call avoided `~`
            recorded = log_file.read_text(encoding="utf-8")
            self.assertNotIn("~", recorded)
            self.assertIn("input tap 540 1200", recorded)
            self.assertIn("wm size", recorded)


if __name__ == "__main__":
    unittest.main()
