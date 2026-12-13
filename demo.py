#!/usr/bin/env python3
"""Browser demo, stdlib only. Run: python3 demo.py  -> http://127.0.0.1:8765"""
import json
from http.server import BaseHTTPRequestHandler, HTTPServer
from pathlib import Path
from frontier import build_deck

ROOT = Path(__file__).parent
class H(BaseHTTPRequestHandler):
    def log_message(self, *a): pass
    def do_GET(self):
        if self.path in ("/", "/index.html"):
            body = (ROOT / "static" / "index.html").read_bytes()
            self.send_response(200); self.send_header("Content-Type", "text/html; charset=utf-8")
            self.send_header("Content-Length", str(len(body))); self.end_headers(); self.wfile.write(body)
        else:
            self.send_response(404); self.end_headers()
    def do_POST(self):
        if self.path != "/api/deck":
            self.send_response(404); self.end_headers(); return
        n = int(self.headers.get("Content-Length", 0))
        try: payload = json.loads(self.rfile.read(n) or b"{}")
        except Exception: payload = {}
        out = json.dumps(build_deck(str(payload.get("input", ""))), ensure_ascii=False).encode()
        self.send_response(200); self.send_header("Content-Type", "application/json; charset=utf-8")
        self.send_header("Content-Length", str(len(out))); self.end_headers(); self.wfile.write(out)

if __name__ == "__main__":
    print("Frontier Cards demo: http://127.0.0.1:8765  (Ctrl+C to stop)")
    HTTPServer(("127.0.0.1", 8765), H).serve_forever()
