"""A box that stores sealed responses and can read none of them (prototype of docs D56A; 127.0.0.1 only)."""
import hmac, json, os, re, sys, threading
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
ROOT, MOST, SECRET = sys.argv[1], 262_144, "test-secret"; os.makedirs(ROOT, exist_ok=True); state = {"open": True}; lock = threading.Lock()
class Box(BaseHTTPRequestHandler):
    def log_message(self, *a): pass                                   # no address, no time, no browser is written anywhere
    def say(self, code, body=b"", kind="application/json"):
        self.send_response(code); self.send_header("Access-Control-Allow-Origin", "*"); self.send_header("Content-Length", str(len(body))); self.send_header("Content-Type", kind); self.send_header("Cache-Control", "no-store"); self.end_headers(); self.wfile.write(body)
    def name(self):
        m = re.fullmatch(r"/s1/([0-9a-f]{32})", self.path); return m and os.path.join(ROOT, m[1])
    def researcher(self): return hmac.compare_digest(self.headers.get("Authorization", ""), f"Bearer {SECRET}")
    def do_OPTIONS(self): self.send_response(204); [self.send_header(*h) for h in (("Access-Control-Allow-Origin", "*"), ("Access-Control-Allow-Methods", "PUT"), ("Content-Length", "0"))]; self.end_headers()
    def do_PUT(self):
        size, file = int(self.headers.get("Content-Length") or 0), self.name()
        if not file: return self.say(404)
        if size > MOST: self.close_connection = True; return self.say(413)
        body = self.rfile.read(size)
        if not state["open"]: return self.say(410)
        if len(body) < 65 + 16: return self.say(400)
        with lock:
            if os.path.exists(file): return self.say(200 if open(file, "rb").read() == body else 409)       # the same again is no second response
            with open(file + ".new", "wb") as h: h.write(body); h.flush(); os.fsync(h.fileno())
            os.replace(file + ".new", file)
        self.say(201)
    def do_GET(self):
        if not self.researcher(): return self.say(401)
        if self.path == "/s1": return self.say(200, json.dumps(sorted(f for f in os.listdir(ROOT) if not f.endswith(".new"))).encode())
        file = self.name(); self.say(200, open(file, "rb").read(), "application/octet-stream") if file and os.path.exists(file) else self.say(404)
    def do_DELETE(self):
        if not self.researcher(): return self.say(401)
        file = self.name(); os.path.exists(file) and os.remove(file); self.say(204)
    def do_POST(self):
        if not self.researcher(): return self.say(401)
        state["open"] = self.path == "/s1/open"; self.say(204)
if __name__ == "__main__": ThreadingHTTPServer(("127.0.0.1", 8765), Box).serve_forever()
