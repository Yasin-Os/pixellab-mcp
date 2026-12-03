# pixellab-mcp

Minimal, zero-dependency MCP (Model Context Protocol) server written using **only the Python 3 standard library** to control **PixelLab ST** (`com.imaginstudio.imagetools.pixellab.st`) from Termux on a rooted Android device.

- **No `mcp` SDK / no Rust / no pip packages** — runs directly with Termux `python3`.
- Implements **JSON-RPC 2.0 over stdio**: `initialize`, `notifications/initialized`, `ping`, `tools/list`, and `tools/call`.
- Executes all Android system commands (`am`, `monkey`, `input`, `screencap`, `wm`) via `su -c "..."` with `/system/bin` on `PATH`.
- Always uses the full Termux path `/data/data/com.termux/files/home/` under `su` (never `~`).
- Does **not** modify any APK.

## Files

- `server.py` — Self-contained MCP server (Python 3 stdlib only).
- `run.sh` — Launcher script (`exec python3 -u server.py`).
- `test_server.py` — Unit and end-to-end stdio tests (stdlib `unittest`).

## Installation on Phone (Termux)

1. Copy the `pixellab-mcp/` folder to your phone at `/data/data/com.termux/files/home/pixellab-mcp/` (i.e. `~/pixellab-mcp/` in Termux), for example via `adb push` or `scp`:

   ```bash
   # Example via adb:
   adb push pixellab-mcp /sdcard/Download/pixellab-mcp
   # Then inside Termux:
   cp -r /sdcard/Download/pixellab-mcp /data/data/com.termux/files/home/pixellab-mcp
   chmod +x /data/data/com.termux/files/home/pixellab-mcp/run.sh \
            /data/data/com.termux/files/home/pixellab-mcp/server.py
   ```

2. Ensure Python 3 is installed in Termux and root access (`su`) is granted to Termux:

   ```bash
   pkg install python
   su -c "wm size"
   ```

## Running the Server

Start via `run.sh` (communicates over stdin/stdout):

```bash
/data/data/com.termux/files/home/pixellab-mcp/run.sh
```

Enable debug logs on `stderr` (never pollutes `stdout`):

```bash
PIXELLAB_MCP_DEBUG=1 /data/data/com.termux/files/home/pixellab-mcp/run.sh
```

### Example MCP Client Configuration

```json
{
  "mcpServers": {
    "pixellab": {
      "command": "/data/data/com.termux/files/home/pixellab-mcp/run.sh",
      "args": []
    }
  }
}
```

### Quick Smoke Test in Termux

```bash
printf '%s\n%s\n%s\n' \
  '{"jsonrpc":"2.0","id":1,"method":"initialize","params":{"protocolVersion":"2024-11-05"}}' \
  '{"jsonrpc":"2.0","id":2,"method":"tools/list"}' \
  '{"jsonrpc":"2.0","id":3,"method":"tools/call","params":{"name":"get_screen_size","arguments":{}}}' \
  | /data/data/com.termux/files/home/pixellab-mcp/run.sh
```

## Exposed Tools

Target app: `com.imaginstudio.imagetools.pixellab.st` (PixelLab ST)  
Target screen: `1080x2400`

| Tool | Parameters | Underlying Command (`su -c`) |
| --- | --- | --- |
| `open_app` | `package` *(optional, default: `com.imaginstudio.imagetools.pixellab.st`)* | `cmd package resolve-activity` + `am start -n`, fallback `monkey -p <pkg> -c android.intent.category.LAUNCHER 1` |
| `tap` | `x`, `y` *(required numbers, >= 0)* | `input tap <x> <y>` |
| `type_text` | `text` *(required ASCII string)* | `input text <escaped>` (spaces -> `%s`, shell-quoted, `\n` -> Enter, `\t` -> Tab) |
| `keyevent` | `key` *(int or name like `BACK`, `HOME`, `ENTER`)*, `longpress` *(optional bool)* | `input keyevent [--longpress] <key>` |
| `screenshot` | `filename` *(optional PNG filename)* | `screencap -p /data/data/com.termux/files/home/pixellab-mcp/screenshots/<file>.png` |
| `get_screen_size` | *(none)* | `wm size` |
