import json, os, sys
from http.server import BaseHTTPRequestHandler, HTTPServer

sys.path.insert(0, os.path.join(os.path.dirname(__file__), "src"))
from handlers.orders import handler

class H(BaseHTTPRequestHandler):
    def do_GET(self):
        if self.path.split("?")[0] != "/orders":
            self.send_response(404); self.end_headers(); return
        r = handler({"httpMethod": "GET", "path": "/orders"}, None)
        self.send_response(r["statusCode"])
        for k, v in r.get("headers", {}).items():
            self.send_header(k, v)
        self.end_headers()
        self.wfile.write(r["body"].encode())

HTTPServer(("127.0.0.1", 3000), H).serve_forever()