#!/usr/bin/env python3
"""Letter box: an MCP server (streamable HTTP, JSON responses).

Three tools only: list_letters, read_letter, write_letter. The server listens on
127.0.0.1 and a reverse proxy forwards /letterbox/* to it. Every request must use the secret
path; any other path, or a wrong secret, gets 404 with no body.
"""
import hmac
import json
import os
import sys
import threading
import time
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import letters  # noqa: E402

# The secret comes from the environment, never from code. Generate one with: python3 -c "import secrets; print(secrets.token_urlsafe(32))"
SECRET = os.environ.get("LETTERBOX_SECRET", "")
if len(SECRET) < 43:
    raise SystemExit("secret too short")
PATH = "/letterbox/" + SECRET + "/mcp"

PROTOCOLS = ["2025-06-18", "2025-03-26"]
MAX_REQUEST = 32768
# shortcut: one global limit of 60 requests a minute, not per client. Single user, enough. Upgrade if more clients use it.
RATE_PER_MIN = 60
_hits = []
_lock = threading.Lock()

TOOLS = [
    {
        "name": "list_letters",
        "description": "List the 50 newest letters in the letter box: id, from, title, created time.",
        "inputSchema": {"type": "object", "properties": {}, "additionalProperties": False},
        "annotations": {"readOnlyHint": True},
    },
    {
        "name": "read_letter",
        "description": "Read one letter by its id, including its body.",
        "inputSchema": {
            "type": "object",
            "properties": {"id": {"type": "string", "maxLength": 64}},
            "required": ["id"],
            "additionalProperties": False,
        },
        "annotations": {"readOnlyHint": True},
    },
    {
        "name": "write_letter",
        "description": "Write a letter into the letter box.",
        "inputSchema": {
            "type": "object",
            "properties": {
                "title": {"type": "string", "maxLength": 200},
                "body": {"type": "string", "maxLength": 20000},
            },
            "required": ["title", "body"],
            "additionalProperties": False,
        },
        "annotations": {"readOnlyHint": False, "destructiveHint": False},
    },
]


def allow():
    now = time.time()
    with _lock:
        _hits[:] = [t for t in _hits if now - t < 60]
        if len(_hits) >= RATE_PER_MIN:
            return False
        _hits.append(now)
        return True


def ok(mid, result):
    return {"jsonrpc": "2.0", "id": mid, "result": result}


def err(mid, code, message):
    return {"jsonrpc": "2.0", "id": mid, "error": {"code": code, "message": message}}


def call_tool(p):
    name = p.get("name")
    a = p.get("arguments") or {}
    if not isinstance(a, dict):
        a = {}
    try:
        if name == "list_letters":
            out = letters.list_letters()
        elif name == "read_letter":
            out = letters.read(a.get("id"))
        elif name == "write_letter":
            out = {"id": letters.write("agent", a.get("title"), a.get("body"))}
        else:
            return {"content": [{"type": "text", "text": "unknown tool"}], "isError": True}
    except ValueError as e:
        return {"content": [{"type": "text", "text": str(e)}], "isError": True}
    return {"content": [{"type": "text", "text": json.dumps(out, ensure_ascii=False)}]}


def dispatch(msg):
    if not isinstance(msg, dict):
        return err(None, -32600, "invalid request")
    mid = msg.get("id")
    method = msg.get("method")
    if mid is None:
        return None  # notification, such as notifications/initialized
    if method == "initialize":
        asked = (msg.get("params") or {}).get("protocolVersion")
        version = asked if asked in PROTOCOLS else PROTOCOLS[0]
        return ok(mid, {
            "protocolVersion": version,
            "capabilities": {"tools": {}},
            "serverInfo": {"name": "letterbox", "version": "1.0.0"},
        })
    if method == "ping":
        return ok(mid, {})
    if method == "tools/list":
        return ok(mid, {"tools": TOOLS})
    if method == "tools/call":
        return ok(mid, call_tool(msg.get("params") or {}))
    return err(mid, -32601, "method not found")


class Handler(BaseHTTPRequestHandler):
    server_version = "letterbox"
    sys_version = ""

    def _send(self, code, obj=None):
        body = b"" if obj is None else json.dumps(obj, ensure_ascii=False).encode("utf-8")
        self.send_response(code)
        if obj is not None:
            self.send_header("Content-Type", "application/json")
        self.send_header("Content-Length", str(len(body)))
        self.send_header("Cache-Control", "no-store")
        self.end_headers()
        if body:
            self.wfile.write(body)

    def do_GET(self):
        # No server-sent event stream is offered, so GET is refused on the real path.
        self._send(405 if hmac.compare_digest(self.path, PATH) else 404)

    def do_POST(self):
        if not hmac.compare_digest(self.path, PATH):
            return self._send(404)
        try:
            n = int(self.headers.get("Content-Length") or 0)
        except ValueError:
            return self._send(400)
        if n <= 0:
            return self._send(400)
        if n > MAX_REQUEST:
            return self._send(413)
        if not allow():
            return self._send(429)
        try:
            msg = json.loads(self.rfile.read(n))
        except ValueError:
            return self._send(400, err(None, -32700, "parse error"))
        if isinstance(msg, list):  # batch from older clients
            replies = [r for r in (dispatch(m) for m in msg) if r is not None]
            return self._send(200, replies) if replies else self._send(202)
        reply = dispatch(msg)
        if reply is None:
            return self._send(202)
        self._send(200, reply)

    def log_message(self, fmt, *args):
        pass  # never log request lines: they contain the secret path


if __name__ == "__main__":
    ThreadingHTTPServer(("127.0.0.1", int(os.environ.get("LETTERBOX_PORT", "8095"))), Handler).serve_forever()
