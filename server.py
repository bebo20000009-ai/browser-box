import json
from http.server import BaseHTTPRequestHandler, HTTPServer
from playwright.sync_api import sync_playwright

def probe():
    with sync_playwright() as p:
        b = p.chromium.launch(args=["--no-sandbox"])
        pg = b.new_page()
        pg.goto("https://example.com", wait_until="domcontentloaded", timeout=60000)
        out = {"title": pg.title(), "url": pg.url,
               "body": pg.inner_text("body")[:120].replace("\n", " ")}
        b.close()
        return out

class H(BaseHTTPRequestHandler):
    def do_GET(self):
        try:
            data = probe(); code = 200
        except Exception as e:
            data = {"error": str(e)[:300]}; code = 500
        body = json.dumps(data).encode()
        self.send_response(code)
        self.send_header("Content-Type", "application/json")
        self.send_header("Content-Length", str(len(body)))
        self.end_headers()
        self.wfile.write(body)
    def log_message(self, *a):
        pass

HTTPServer(("0.0.0.0", 8080), H).serve_forever()
