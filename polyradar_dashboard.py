import json
from http.server import BaseHTTPRequestHandler, HTTPServer
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent
LATEST = BASE_DIR / "runtime" / "polyradar" / "latest_report.json"

HTML = """<!doctype html><html><head><meta charset='utf-8'><meta name='viewport' content='width=device-width,initial-scale=1'>
<title>Polymarket Radar</title><style>
body{font-family:Segoe UI,Arial;background:#0f1224;color:#e9edff;margin:0;padding:16px}
.card{display:inline-block;background:#182042;border:1px solid #2b3870;border-radius:10px;padding:10px 12px;margin-right:8px}
table{width:100%;border-collapse:collapse;margin-top:10px}th,td{padding:8px;border-bottom:1px solid #2b3870;font-size:13px;text-align:left}
a{color:#8ab4ff}.hot{color:#76ff9f;font-weight:700}
</style></head><body>
<h2>Polymarket Radar Dashboard</h2>
<div class='card'>업데이트: <span id='ts'>-</span></div>
<div class='card'>Hot: <span id='hot'>-</span></div>
<div class='card'>시장 수: <span id='count'>-</span></div>
<h3>Top</h3><table id='top'><thead><tr><th>Question</th><th>Score</th><th>Spike</th><th>Vol24h</th><th>Liq</th></tr></thead><tbody></tbody></table>
<h3>Hot</h3><table id='hotTbl'><thead><tr><th>Question</th><th>Score</th><th>Spike</th><th>Link</th></tr></thead><tbody></tbody></table>
<script>
const f=n=>(n===null||n===undefined)?'-':Number(n).toLocaleString(undefined,{maximumFractionDigits:4});
async function load(){const r=await fetch('/api/latest');const x=await r.json();
 document.getElementById('ts').innerText=x.ts?new Date(x.ts*1000).toLocaleString():'-';
 document.getElementById('hot').innerText=(x.hot||[]).length;document.getElementById('count').innerText=x.count??'-';
 const tb=document.querySelector('#top tbody');tb.innerHTML='';(x.top||[]).forEach(m=>{const tr=document.createElement('tr');tr.innerHTML=`<td>${m.question||'-'}</td><td>${f(m.score)}</td><td>${f(m.scoreSpike)}</td><td>${f(m.volume24h)}</td><td>${f(m.liquidity)}</td>`;tb.appendChild(tr);});
 const hb=document.querySelector('#hotTbl tbody');hb.innerHTML='';(x.hot||[]).forEach(m=>{const tr=document.createElement('tr');tr.innerHTML=`<td class='hot'>${m.question||'-'}</td><td>${f(m.score)}</td><td>${f(m.scoreSpike)}</td><td>${m.url?`<a href='${m.url}' target='_blank'>open</a>`:'-'}</td>`;hb.appendChild(tr);});}
load();setInterval(load,10000);
</script></body></html>"""

class H(BaseHTTPRequestHandler):
    def do_GET(self):
        if self.path == '/':
            b=HTML.encode('utf-8'); self.send_response(200); self.send_header('Content-Type','text/html; charset=utf-8'); self.send_header('Content-Length',str(len(b))); self.end_headers(); self.wfile.write(b); return
        if self.path.startswith('/api/latest'):
            if LATEST.exists():
                try:data=json.loads(LATEST.read_text(encoding='utf-8'))
                except:data={'ok':False,'error':'bad_latest'}
            else:data={'ok':False,'error':'no_latest'}
            b=json.dumps(data,ensure_ascii=False).encode('utf-8'); self.send_response(200); self.send_header('Content-Type','application/json; charset=utf-8'); self.send_header('Content-Length',str(len(b))); self.end_headers(); self.wfile.write(b); return
        self.send_response(404); self.end_headers()

if __name__=='__main__':
    s=HTTPServer(('127.0.0.1',8766),H)
    print('dashboard_running http://127.0.0.1:8766')
    s.serve_forever()
