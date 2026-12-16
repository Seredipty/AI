"""Local browser demo, no third-party dependencies or external requests."""
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
import webbrowser
import sys
from study import ROOT, Study, mask, json

study = Study()
questions = [q for q in study.questions if q["split"] == "test"]

def ask(data):
    text = data["text"].strip()
    if not 0 < len(text) <= 1000:
        raise ValueError("请输入问题")
    if data.get("masked"):
        text = mask(text)
    mode, method = {"baseline": ("lex","flat"), "dense": ("dense","flat"),
                    "astar": ("proto","astar"), "bfs": ("proto","bfs"),
                    "unique": ("unique","astar")}[data["mode"]]
    threshold = float(data["threshold"])
    if not 0 <= threshold <= 1:
        raise ValueError("阈值应在 0 到 1 之间")
    result = study.query(text, mode, threshold, method=method)
    result["input"] = text
    result["candidates"] = [dict(id=k,score=s,text=study.docs[k]["text"]) for k,s in result["top"]]
    draft = data.get("draft","").strip()
    if draft and result["citation"]:
        result["review"] = study.engine.review_sentences(draft,result["answer"])
    return result

class Handler(BaseHTTPRequestHandler):
    def respond(self,body,mime="application/json",status=200):
        if mime=="application/json":
            body=json.dumps(body,ensure_ascii=False).encode("utf8")
        self.send_response(status)
        self.send_header("Content-Type",mime+"; charset=utf-8")
        self.send_header("Content-Length",str(len(body)))
        self.end_headers()
        self.wfile.write(body)
    def do_GET(self):
        if self.path=="/":
            self.respond((ROOT/"index.html").read_bytes(),"text/html")
        elif self.path=="/samples":
            self.respond(questions)
        else:
            self.send_error(404)
    def do_POST(self):
        if self.path!="/ask":
            return self.send_error(404)
        try:
            n=int(self.headers.get("Content-Length",0))
            if not 0<n<32000:
                raise ValueError("请求过长")
            self.respond(ask(json.loads(self.rfile.read(n))))
        except (ValueError,KeyError,TypeError,AttributeError):
            self.respond({"error":"请检查问题、方法和阈值。"},status=400)

if __name__=="__main__":
    with ThreadingHTTPServer(("127.0.0.1",0),Handler) as server:
        url="http://127.0.0.1:%d/"%server.server_port
        print(url,flush=True)
        if "--no-open" not in sys.argv:
            webbrowser.open(url)
        try:
            server.serve_forever()
        except KeyboardInterrupt:
            pass
