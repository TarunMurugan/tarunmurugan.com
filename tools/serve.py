"""Local preview that never lets the browser reuse an old copy: python tools/serve.py  ->  http://127.0.0.1:8000/"""
from functools import partial
from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path

class Fresh(SimpleHTTPRequestHandler):
    def end_headers(self):
        self.send_header("Cache-Control", "no-store")
        super().end_headers()
    def log_message(self, *a): pass

if __name__ == "__main__":
    ThreadingHTTPServer(("127.0.0.1", 8000), partial(Fresh, directory=str(Path(__file__).resolve().parent.parent))).serve_forever()
