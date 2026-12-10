"""Local-only web dashboard for AUTONOMOUS AI CORP.

Run with: python dashboard.py
The server binds only to 127.0.0.1 and does not expose itself to the network.
"""
import json
from http.server import BaseHTTPRequestHandler, HTTPServer
from urllib.parse import urlparse

from agents.planner import build_action_plan
from agents.operations import build_operations_dashboard, complete_task

HOST = "127.0.0.1"
PORT = 8000

PAGE = r"""<!doctype html>
<html lang="tr">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>AUTONOMOUS AI CORP | Dashboard</title>
<style>
:root{color-scheme:dark;--bg:#0b1020;--panel:#141c31;--line:#26334f;--text:#edf2ff;--muted:#aab6d0;--accent:#8daeff;--ok:#8ee0b0}
*{box-sizing:border-box}body{margin:0;background:radial-gradient(circle at top,#182544,var(--bg) 55%);color:var(--text);font:15px system-ui, sans-serif}
main{max-width:920px;margin:0 auto;padding:32px 18px 60px}.top{display:flex;gap:14px;align-items:center;justify-content:space-between;flex-wrap:wrap}
h1{font-size:clamp(24px,5vw,38px);margin:0}.sub{color:var(--muted);margin-top:7px}
.pill{border:1px solid var(--line);border-radius:999px;padding:7px 12px;color:var(--ok);font-size:13px}
.grid{display:grid;grid-template-columns:repeat(auto-fit,minmax(210px,1fr));gap:14px;margin:26px 0}
.card{background:linear-gradient(145deg,#17213a,var(--panel));border:1px solid var(--line);border-radius:16px;padding:18px}
.card h2{font-size:16px;margin:0 0 8px}.muted{color:var(--muted);line-height:1.55}
.section{margin-top:28px}.section h2{font-size:20px}.task{display:flex;gap:14px;align-items:flex-start;justify-content:space-between;margin:10px 0;padding:15px;border:1px solid var(--line);background:#111a2d;border-radius:13px}
.task p{margin:5px 0 0;color:var(--muted);line-height:1.45}.tag{white-space:nowrap;font-size:12px;color:var(--accent)}
button{border:1px solid #46618e;background:#23385e;color:white;border-radius:9px;padding:9px 12px;font:inherit;cursor:pointer}
button:disabled{opacity:.55;cursor:default}.notice{border:1px solid #705c32;background:#302819;color:#f5dca4;padding:14px;border-radius:12px;line-height:1.5;margin-top:24px}
footer{color:var(--muted);font-size:12px;margin-top:26px}
</style>
</head>
<body><main>
<header class="top"><div><h1>AUTONOMOUS AI CORP</h1><div class="sub">Şirket kontrol paneli · Yerel prototip</div></div><span class="pill">● LOCAL MODE</span></header>
<section class="grid">
<div class="card"><h2>AI CEO</h2><div class="muted">Şirket raporunu ve hedefleri koordine eder.</div></div>
<div class="card"><h2>Planning Engine</h2><div class="muted">Öncelikli görevleri belirler.</div></div>
<div class="card"><h2>Operations</h2><div class="muted" id="progress">Görev durumu yükleniyor…</div></div>
</section>
<section class="section"><h2>Öncelikli görevler</h2><div id="tasks" class="muted">Pano yükleniyor…</div></section>
<div class="notice"><strong>Güvenlik sınırı:</strong> Bu panel yalnızca bu cihazda çalışır. Para harcamaz, hesap açmaz, mesaj göndermez veya içerik yayınlamaz. Dış işlemler insan onayı gerektirir.</div>
<footer>Bu prototip gerçek zamanlı bir bulut servisi değildir. Sayfayı kapatırsan yerel sunucu durmaz; terminalde Ctrl+C ile durdurabilirsin.</footer>
</main>
<script>
async function refresh(){
 const root=document.getElementById('tasks');
 try{
  const response=await fetch('/api/status');
  if(!response.ok) throw new Error('HTTP '+response.status);
  const data=await response.json();
  const done=data.tasks.filter(t=>t.status==='completed').length;
  document.getElementById('progress').textContent=done+' / '+data.tasks.length+' görev tamamlandı';
  root.replaceChildren();
  for(const task of data.tasks){
   const card=document.createElement('article');card.className='task';
   const left=document.createElement('div');
   const title=document.createElement('strong');title.textContent=task.id+' · '+task.title;
   const reason=document.createElement('p');reason.textContent=task.reason;
   left.append(title,reason);
   const right=document.createElement('div');right.className='tag';right.textContent=task.status==='completed'?'TAMAMLANDI':'BEKLİYOR';
   if(task.status!=='completed'){
    const button=document.createElement('button');button.textContent='Tamamlandı işaretle';
    button.addEventListener('click',async()=>{
     button.disabled=true;
     try{
      const result=await fetch('/api/tasks/'+encodeURIComponent(task.id)+'/complete',{method:'POST'});
      if(!result.ok) throw new Error('İşlem başarısız');
      await refresh();
     }catch(e){button.disabled=false;alert('Görev güncellenemedi.');}
    });
    right.append(document.createElement('br'),button);
   }
   card.append(left,right);root.append(card);
  }
 }catch(error){root.textContent='Panel verisi alınamadı. Terminalde sunucunun çalıştığını kontrol et.';}
}
refresh();
</script></body></html>"""


class Handler(BaseHTTPRequestHandler):
    def _send(self, status, body, content_type="application/json; charset=utf-8"):
        encoded = body.encode("utf-8")
        self.send_response(status)
        self.send_header("Content-Type", content_type)
        self.send_header("Content-Length", str(len(encoded)))
        self.send_header("Cache-Control", "no-store")
        self.end_headers()
        self.wfile.write(encoded)

    def do_GET(self):
        path = urlparse(self.path).path
        if path == "/":
            self._send(200, PAGE, "text/html; charset=utf-8")
        elif path == "/api/status":
            tasks = build_operations_dashboard(build_action_plan())
            self._send(200, json.dumps({"tasks": tasks}, ensure_ascii=False))
        else:
            self._send(404, json.dumps({"error": "Not found"}))

    def do_POST(self):
        path = urlparse(self.path).path
        origin = self.headers.get("Origin")
        allowed = {f"http://127.0.0.1:{PORT}", f"http://localhost:{PORT}"}
        if origin and origin not in allowed:
            self._send(403, json.dumps({"error": "Origin not allowed"}))
            return
        prefix, suffix = "/api/tasks/", "/complete"
        if path.startswith(prefix) and path.endswith(suffix):
            task_id = path[len(prefix):-len(suffix)]
            if complete_task(task_id):
                self._send(200, json.dumps({"ok": True}))
            else:
                self._send(404, json.dumps({"error": "Unknown task"}))
        else:
            self._send(404, json.dumps({"error": "Not found"}))

    def log_message(self, fmt, *args):
        print("dashboard:", fmt % args)


if __name__ == "__main__":
    print(f"AUTONOMOUS AI CORP panel: http://{HOST}:{PORT}")
    print("Yalnızca bu cihazdan erişilebilir. Durdurmak için Ctrl+C.")
    HTTPServer((HOST, PORT), Handler).serve_forever()
