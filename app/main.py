"""Antarmuka web. Jalankan:  python app/main.py  lalu buka http://127.0.0.1:8000"""
import argparse
import json
import sys
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))

from engine.inference_engine import InputError, diagnose  # noqa: E402
from engine.knowledge_base import load_knowledge_base  # noqa: E402

WEB_DIR = Path(__file__).resolve().parent / "web"
STATIC_FILES = {
    "/": ("index.html", "text/html"),
    "/style.css": ("style.css", "text/css"),
    "/app.js": ("app.js", "text/javascript"),
}
MAX_BODY = 10_000
KB = load_knowledge_base()


class Handler(BaseHTTPRequestHandler):
    def send(self, status, body, content_type):
        self.send_response(status)
        self.send_header("Content-Type", f"{content_type}; charset=utf-8")
        self.send_header("Content-Length", str(len(body)))
        self.end_headers()
        self.wfile.write(body)

    def send_json(self, status, data):
        self.send(status, json.dumps(data).encode(), "application/json")

    def do_GET(self):
        if self.path == "/api/knowledge":
            self.send_json(200, KB)
        elif self.path in STATIC_FILES:
            name, content_type = STATIC_FILES[self.path]
            self.send(200, (WEB_DIR / name).read_bytes(), content_type)
        else:
            self.send_json(404, {"error": "Halaman tidak ditemukan."})

    def do_POST(self):
        if self.path != "/api/diagnose":
            self.send_json(404, {"error": "Halaman tidak ditemukan."})
            return
        try:
            length = int(self.headers.get("Content-Length", 0))
            if not 0 < length <= MAX_BODY:
                raise InputError("Data kosong atau terlalu besar.")
            answers = json.loads(self.rfile.read(length))
            self.send_json(200, diagnose(KB, answers))
        except InputError as error:
            self.send_json(400, {"error": str(error)})
        except ValueError:
            self.send_json(400, {"error": "Data yang dikirim tidak dapat dibaca."})

    def log_message(self, *args):
        pass  # terminal tetap bersih saat demo


def main():
    parser = argparse.ArgumentParser(description="Sistem pakar motor matic boros bensin")
    parser.add_argument("--port", type=int, default=8000)
    port = parser.parse_args().port
    try:
        server = ThreadingHTTPServer(("127.0.0.1", port), Handler)
    except OSError:
        sys.exit(f"Port {port} sedang dipakai. Coba: python app/main.py --port 8080")
    print(f"Buka http://127.0.0.1:{port} di browser. Tekan Ctrl+C untuk berhenti.")
    try:
        server.serve_forever()
    except KeyboardInterrupt:
        print("\nServer dihentikan.")


if __name__ == "__main__":
    main()
