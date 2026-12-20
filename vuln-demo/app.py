#!/usr/bin/env python3
"""Educational vulnerable vs. hardened web app for local-only security lab.

Uses only Python standard library modules (http.server, sqlite3, html, pathlib).
All data is synthetic/mock data; never expose this container to the internet.
"""

from __future__ import annotations

import html
import json
import sqlite3
import urllib.parse
from http.server import BaseHTTPRequestHandler, HTTPServer
from pathlib import Path

BASE_DIR = Path("/tmp/sandbox_files")
PUBLIC_DIR = BASE_DIR / "public"
SECRET_FILE = BASE_DIR / "secret_mock.txt"

DB = sqlite3.connect(":memory:", check_same_thread=False)
DB.execute("CREATE TABLE users (id INTEGER PRIMARY KEY, name TEXT, role TEXT)")
DB.executemany(
    "INSERT INTO users (name, role) VALUES (?, ?)",
    [("alice", "member"), ("bob", "member"), ("admin", "administrator")],
)
DB.commit()


def ensure_mock_files() -> None:
    PUBLIC_DIR.mkdir(parents=True, exist_ok=True)
    (PUBLIC_DIR / "welcome.txt").write_text("Public welcome note for SOC Lab.\n", encoding="utf-8")
    SECRET_FILE.write_text("MOCK_SECRET=do_not_expose_in_production\n", encoding="utf-8")


class DemoHandler(BaseHTTPRequestHandler):
    def log_message(self, format: str, *args: object) -> None:
        print(f"[vuln-demo] {self.address_string()} - {format % args}")

    def send_json(self, payload: dict, status: int = 200) -> None:
        body = json.dumps(payload, ensure_ascii=False, indent=2).encode("utf-8")
        self.send_response(status)
        self.send_header("Content-Type", "application/json; charset=utf-8")
        self.send_header("X-Content-Type-Options", "nosniff")
        self.send_header("Content-Length", str(len(body)))
        self.end_headers()
        self.wfile.write(body)

    def send_html(self, content: str, status: int = 200) -> None:
        body = content.encode("utf-8")
        self.send_response(status)
        self.send_header("Content-Type", "text/html; charset=utf-8")
        self.send_header("Content-Length", str(len(body)))
        self.end_headers()
        self.wfile.write(body)

    def do_GET(self) -> None:
        parsed = urllib.parse.urlparse(self.path)
        params = urllib.parse.parse_qs(parsed.query)
        path = parsed.path

        if path == "/":
            self.send_html(
                "<h1>Vuln vs Safe Demo Lab (Local Only)</h1>"
                "<ul>"
                "<li>SQLi: <code>/vuln/user?name=alice' OR '1'='1</code> vs <code>/safe/user?name=alice' OR '1'='1</code></li>"
                "<li>XSS: <code>/vuln/echo?msg=&lt;script&gt;alert(1)&lt;/script&gt;</code> vs <code>/safe/echo?msg=&lt;script&gt;alert(1)&lt;/script&gt;</code></li>"
                "<li>Path Traversal: <code>/vuln/file?name=../secret_mock.txt</code> vs <code>/safe/file?name=../secret_mock.txt</code></li>"
                "<li>Info Exposure: <code>/vuln/debug</code> vs <code>/safe/debug</code></li>"
                "</ul>"
            )
            return

        # 1. SQL Injection demo (synthetic in-memory SQLite)
        if path == "/vuln/user":
            name = params.get("name", ["alice"])[0]
            query = f"SELECT id, name, role FROM users WHERE name = '{name}'"
            try:
                rows = DB.execute(query).fetchall()
                self.send_json({"mode": "VULNERABLE", "query": query, "rows": rows})
            except sqlite3.Error as exc:
                self.send_json({"mode": "VULNERABLE", "error": str(exc)}, status=500)
            return

        if path == "/safe/user":
            name = params.get("name", ["alice"])[0]
            rows = DB.execute("SELECT id, name, role FROM users WHERE name = ?", (name,)).fetchall()
            self.send_json({"mode": "SAFE", "query": "parameterized", "rows": rows})
            return

        # 2. Reflected XSS demo
        if path == "/vuln/echo":
            msg = params.get("msg", ["hello"])[0]
            self.send_html(f"<html><body><h3>VULNERABLE echo</h3><p>{msg}</p></body></html>")
            return

        if path == "/safe/echo":
            msg = html.escape(params.get("msg", ["hello"])[0], quote=True)
            self.send_html(f"<html><body><h3>SAFE echo</h3><p>{msg}</p></body></html>")
            return

        # 3. Path Traversal demo (strictly confined to synthetic BASE_DIR)
        if path == "/vuln/file":
            filename = params.get("name", ["welcome.txt"])[0]
            candidate = (PUBLIC_DIR / filename).resolve()
            if not str(candidate).startswith(str(BASE_DIR.resolve())):
                self.send_json({"mode": "VULNERABLE", "note": "Blocked outside synthetic sandbox"}, status=403)
                return
            if candidate.is_file():
                self.send_json({"mode": "VULNERABLE", "file": str(candidate.name), "content": candidate.read_text(encoding="utf-8")})
            else:
                self.send_json({"mode": "VULNERABLE", "error": "not found"}, status=404)
            return

        if path == "/safe/file":
            filename = params.get("name", ["welcome.txt"])[0]
            candidate = (PUBLIC_DIR / filename).resolve()
            if not str(candidate).startswith(str(PUBLIC_DIR.resolve())):
                self.send_json({"mode": "SAFE", "error": "Forbidden path traversal blocked"}, status=403)
                return
            if candidate.is_file():
                self.send_json({"mode": "SAFE", "file": str(candidate.name), "content": candidate.read_text(encoding="utf-8")})
            else:
                self.send_json({"mode": "SAFE", "error": "not found"}, status=404)
            return

        # 4. Debug / Info Exposure demo
        if path == "/vuln/debug":
            self.send_json({
                "mode": "VULNERABLE",
                "framework": "demo-http-server/0.1",
                "mock_db_dsn": "sqlite:///:memory:",
                "warning": "Never expose debug metadata in production.",
            })
            return

        if path == "/safe/debug":
            self.send_json({"mode": "SAFE", "error": "Forbidden"}, status=403)
            return

        self.send_json({"error": "Not Found"}, status=404)


def main() -> None:
    ensure_mock_files()
    server = HTTPServer(("0.0.0.0", 8081), DemoHandler)
    print("vuln-demo listening on http://0.0.0.0:8081 (local lab only)")
    server.serve_forever()


if __name__ == "__main__":
    main()
