#!/usr/bin/env python3
"""Letter box storage for two authors: an agent and a helper.

Letters are JSON files in one folder. Callers never pass a path: ids are
checked against a strict pattern before any file is opened.

Run with no argument as an SSH forced command for the helper:
  list | read <id> | write <title>   (body on stdin)
"""
import json
import os
import re
import secrets
import sys
import time
from pathlib import Path

os.umask(0o077)

LETTER_DIR = Path(os.environ.get("LETTER_DIR", "/var/lib/letterbox"))
MAX_TITLE = 200
MAX_BODY = 20000
ID_RE = re.compile(r"^[0-9]{8}-[0-9]{6}-(agent|helper)-[0-9a-f]{6}$")


def write(author, title, body):
    if author not in ("agent", "helper"):
        raise ValueError("unknown author")
    title = (title or "").strip()
    if not title or len(title) > MAX_TITLE:
        raise ValueError("title must be 1 to 200 characters")
    if not isinstance(body, str) or not body.strip():
        raise ValueError("body is empty")
    if len(body) > MAX_BODY:
        raise ValueError("body is over 20000 characters")
    LETTER_DIR.mkdir(parents=True, exist_ok=True)
    stamp = time.strftime("%Y%m%d-%H%M%S", time.gmtime())
    lid = f"{stamp}-{author}-{secrets.token_hex(3)}"
    rec = {
        "id": lid,
        "from": author,
        "title": title,
        "body": body,
        "created": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()),
    }
    tmp = LETTER_DIR / f".{lid}.tmp"
    tmp.write_text(json.dumps(rec, ensure_ascii=False), encoding="utf-8")
    os.replace(tmp, LETTER_DIR / f"{lid}.json")
    return lid


def list_letters(limit=50):
    if not LETTER_DIR.is_dir():
        return []
    out = []
    for p in sorted(LETTER_DIR.glob("*.json"), reverse=True)[:limit]:
        rec = json.loads(p.read_text(encoding="utf-8"))
        out.append({k: rec[k] for k in ("id", "from", "title", "created")})
    return out


def read(lid):
    if not isinstance(lid, str) or not ID_RE.match(lid):
        raise ValueError("bad letter id")
    p = LETTER_DIR / f"{lid}.json"
    if not p.is_file():
        raise ValueError("no such letter")
    return json.loads(p.read_text(encoding="utf-8"))


if __name__ == "__main__":
    cmd = os.environ.get("SSH_ORIGINAL_COMMAND", "").strip()
    try:
        if cmd == "list":
            print(json.dumps(list_letters(), ensure_ascii=False))
        elif cmd.startswith("read "):
            print(json.dumps(read(cmd[5:].strip()), ensure_ascii=False))
        elif cmd.startswith("write "):
            print(write("helper", cmd[6:], sys.stdin.read()))
        else:
            print("usage: list | read <id> | write <title> (body on stdin)", file=sys.stderr)
            sys.exit(2)
    except ValueError as e:
        print(str(e), file=sys.stderr)
        sys.exit(1)
