"""Lab 1 - IPC. PROCESS 2: Calculator CLIENT with a browser UI.
This process (a) holds a TCP socket connected to calc_server.py and
(b) serves a web page. The browser is only the screen: every calculation
is sent over the TCP socket to the server, which does the maths."""
import json, socket, sys, threading
from http.server import BaseHTTPRequestHandler, HTTPServer

SERVER_HOST = sys.argv[1] if len(sys.argv) > 1 else "localhost"
SERVER_PORT = 5000
WEB_PORT = 8080

# 1. Connect to the calculator server over TCP (the real IPC link)
sock = socket.create_connection((SERVER_HOST, SERVER_PORT))
reader, writer = sock.makefile("r"), sock.makefile("w")
lock = threading.Lock()
print(f"[CLIENT] Connected to server {SERVER_HOST}:{SERVER_PORT}")

def ask_server(expr):
    with lock:
        print(f"[CLIENT] Sending  : {expr}")
        writer.write(expr + "\n"); writer.flush()
        reply = reader.readline().strip()
        print(f"[CLIENT] Received : {reply}")
        return reply

PAGE = r"""<!DOCTYPE html><html lang="en"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>Distributed Calculator</title>
<style>
*{box-sizing:border-box}body{margin:0;min-height:100vh;font-family:Segoe UI,Calibri,Arial,sans-serif;
background:#0b1f3a;color:#e5e7eb;display:flex;align-items:center;justify-content:center;padding:24px}
.wrap{display:grid;grid-template-columns:380px 400px;gap:24px;max-width:840px;width:100%}
@media(max-width:860px){.wrap{grid-template-columns:1fr}}
.card{background:#12294a;border-radius:20px;padding:24px;box-shadow:0 12px 40px #0006}
h1{margin:0 0 4px;font-size:22px;color:#fff}.sub{color:#93a4c0;font-size:13px;margin-bottom:18px}
.status{display:inline-flex;align-items:center;gap:8px;font-size:12px;color:#93a4c0;margin-bottom:16px}
.dot{width:9px;height:9px;border-radius:50%;background:#14b8a6;box-shadow:0 0 8px #14b8a6}
.display{background:#0b1f3a;border-radius:14px;padding:16px 18px;margin-bottom:16px;min-height:92px;text-align:right}
.expr{color:#93a4c0;font-size:15px;min-height:20px}.result{font-size:36px;font-weight:600;color:#fff;word-break:break-all}
.result.err{color:#fb7185;font-size:22px}
label{font-size:12px;color:#93a4c0;display:block;margin-bottom:6px}
input{width:100%;padding:12px 14px;border-radius:12px;border:2px solid #1f3b66;background:#0b1f3a;color:#fff;font-size:18px;outline:none}
input:focus{border-color:#14b8a6}
.row{display:grid;grid-template-columns:1fr 1fr;gap:12px;margin-bottom:14px}
.ops{display:grid;grid-template-columns:repeat(4,1fr);gap:10px;margin-bottom:14px}
.op{padding:12px 0;font-size:22px;border:2px solid #1f3b66;background:#0b1f3a;color:#e5e7eb;border-radius:12px;cursor:pointer;transition:.15s}
.op:hover{border-color:#14b8a6}.op.on{background:#14b8a6;border-color:#14b8a6;color:#05293a;font-weight:700}
.go{width:100%;padding:14px;font-size:17px;font-weight:700;border:0;border-radius:12px;background:#f59e0b;color:#2b1a00;cursor:pointer;transition:.15s}
.go:hover{filter:brightness(1.1)}.go:active{transform:scale(.98)}.go:disabled{opacity:.6}
.btns{display:grid;grid-template-columns:2fr 1fr;gap:12px}
.clr{background:transparent;border:2px solid #fb7185;color:#fb7185}.clr:hover{background:#fb718522}
h2{margin:0 0 12px;font-size:16px;color:#fff}
.log{height:420px;overflow:auto;display:flex;flex-direction:column;gap:10px;padding-right:4px}
.msg{padding:10px 12px;border-radius:12px;font-family:Consolas,Courier New,monospace;font-size:13px;max-width:92%;animation:in .25s}
.msg small{display:block;font-family:Segoe UI,Calibri,sans-serif;font-size:11px;opacity:.7;margin-bottom:2px}
.out{background:#1f3b66;align-self:flex-start}.inn{background:#0f766e;align-self:flex-end}.inn.bad{background:#9f1239}
.empty{color:#6b7f9e;font-size:14px;margin:auto;text-align:center}
@keyframes in{from{opacity:0;transform:translateY(6px)}to{opacity:1;transform:none}}
</style></head><body><div class="wrap">
<div class="card"><h1>Distributed Calculator</h1><div class="sub">Client (this page) asks. Server computes.</div>
<div class="status"><span class="dot"></span><span id="st">Connected to server over TCP</span></div>
<div class="display"><div class="expr" id="expr">&nbsp;</div><div class="result" id="res">0</div></div>
<div class="row"><div><label>First number</label><input id="a" type="number" step="any" value="12"></div>
<div><label>Second number</label><input id="b" type="number" step="any" value="5"></div></div>
<label>Operator</label><div class="ops" id="ops"></div>
<div class="btns"><button class="go" id="go">Send to server</button>
<button class="go clr" id="clr">Clear</button></div></div>
<div class="card"><h2>Messages exchanged (client ⇄ server)</h2><div class="log" id="log">
<div class="empty" id="empty">No messages yet.<br>Press “Send to server”.</div></div></div>
</div><script>
let op="*";const ops=document.getElementById("ops");
["+","-","*","/"].forEach(o=>{const b=document.createElement("button");b.className="op"+(o===op?" on":"");
b.textContent=o==="*"?"×":o==="/"?"÷":o;b.onclick=()=>{op=o;[...ops.children].forEach(c=>c.classList.remove("on"));b.classList.add("on")};ops.appendChild(b)});
function add(cls,who,text){document.getElementById("empty")?.remove();const d=document.createElement("div");d.className="msg "+cls;
d.innerHTML="<small>"+who+"</small>";d.appendChild(document.createTextNode(text));const l=document.getElementById("log");l.appendChild(d);l.scrollTop=l.scrollHeight}
async function send(){const a=document.getElementById("a").value,b=document.getElementById("b").value;
if(a===""||b==="")return;const e=a+" "+op+" "+b;const g=document.getElementById("go");g.disabled=true;
add("out","CLIENT → SERVER",e);
try{const r=await fetch("/calc",{method:"POST",body:JSON.stringify({expr:e})});const j=await r.json();
const bad=j.reply.startsWith("ERROR");add("inn"+(bad?" bad":""),"SERVER → CLIENT",j.reply);
document.getElementById("expr").textContent=e+" =";const R=document.getElementById("res");
R.className="result"+(bad?" err":"");R.textContent=bad?j.reply.replace("ERROR: ",""):j.reply.replace("RESULT: ","")}
catch(x){document.getElementById("st").textContent="Lost connection to server"}
g.disabled=false}
function clearAll(){["a","b"].forEach(id=>document.getElementById(id).value="");
document.getElementById("expr").innerHTML="&nbsp;";const R=document.getElementById("res");R.className="result";R.textContent="0";
document.getElementById("log").innerHTML='<div class="empty" id="empty">No messages yet.<br>Press “Send to server”.</div>';
document.getElementById("a").focus()}
document.getElementById("go").onclick=send;
document.getElementById("clr").onclick=clearAll;
document.addEventListener("keydown",e=>{if(e.key==="Enter")send()});
</script></body></html>"""

class Handler(BaseHTTPRequestHandler):
    def log_message(self, *a): pass
    def do_GET(self):
        body = PAGE.encode()
        self.send_response(200); self.send_header("Content-Type", "text/html; charset=utf-8")
        self.send_header("Content-Length", str(len(body))); self.end_headers(); self.wfile.write(body)
    def do_POST(self):
        n = int(self.headers.get("Content-Length", 0))
        expr = json.loads(self.rfile.read(n))["expr"]
        body = json.dumps({"reply": ask_server(expr)}).encode()
        self.send_response(200); self.send_header("Content-Type", "application/json")
        self.send_header("Content-Length", str(len(body))); self.end_headers(); self.wfile.write(body)

if __name__ == "__main__":
    print(f"[CLIENT] Open your browser at  http://localhost:{WEB_PORT}")
    try:
        HTTPServer(("0.0.0.0", WEB_PORT), Handler).serve_forever()
    except KeyboardInterrupt:
        pass
    finally:
        ask_server("QUIT"); sock.close(); print("[CLIENT] Closed.")
