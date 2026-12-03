import http.server, json, urllib.request

TARGET = "http://127.0.0.1:7545"

def short(o):
    if isinstance(o, dict):
        return {k: (f"<{len(v)} chars>" if k in ("data", "input") and isinstance(v, str) and len(v) > 80 else short(v)) for k, v in o.items()}
    if isinstance(o, list):
        return [short(x) for x in o]
    return o

class H(http.server.BaseHTTPRequestHandler):
    def do_POST(self):
        n = int(self.headers.get("Content-Length", 0))
        body = self.rfile.read(n)
        try:
            req = json.loads(body)
            for r in (req if isinstance(req, list) else [req]):
                print(r.get("method"), json.dumps(short(r.get("params"))), flush=True)
        except Exception:
            print("unparsed request", flush=True)
        try:
            rq = urllib.request.Request(TARGET, data=body, headers={"Content-Type": "application/json"})
            try:
                resp = urllib.request.urlopen(rq, timeout=20).read()
            except urllib.error.HTTPError as e:
                resp = e.read()
        except Exception as e:
            print("   FORWARD FAILED:", repr(e), flush=True)
            resp = json.dumps({"jsonrpc": "2.0", "id": 1, "error": {"code": -32000, "message": "proxy forward failed: " + repr(e)}}).encode()
        print("   ->", resp[:300].decode(errors="replace"), flush=True)
        self.send_response(200)
        self.send_header("Content-Type", "application/json")
        self.send_header("Content-Length", str(len(resp)))
        self.end_headers()
        self.wfile.write(resp)

    def log_message(self, *a):
        pass

http.server.HTTPServer(("127.0.0.1", 8599), H).serve_forever()
