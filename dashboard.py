"""Read-only local dashboard. Run: python dashboard.py /path/to/progress.json"""
import argparse
import json
from pathlib import Path
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from agents import AGENTS

PAGE = """<!doctype html><html lang="pt-BR"><meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>Editor Pro | Agentes</title><style>
body{background:#101116;color:#f4f4f6;font:16px system-ui;margin:0;padding:24px}
main{max-width:760px;margin:auto}h1{font-size:26px}small{color:#a1a1aa}
article{background:#1b1c24;border:1px solid #30313b;border-radius:14px;padding:18px;margin:12px 0}
progress{width:100%;accent-color:#a78bfa;height:12px}
.row{display:flex;justify-content:space-between;gap:12px;padding:12px 0;border-bottom:1px solid #30313b}
</style><main><small>EDITOR PRO / STUDIO</small><h1>Equipe de edição</h1>
<article><h2 id="percent">—</h2><progress id="bar" max="100" value="0"></progress><p id="status">Conectando...</p></article>
<article id="agents"></article><small>Progresso por etapas concluídas, não estimativa de tempo.</small></main>
<script>
const names={references:'Referências',director:'Diretor',cuts:'Decupagem',color:'Color grading',motion:'Motion design',sound:'Sound design',captions:'Legendas',assembly:'Montagem',quality:'Qualidade'};
const labels={pending:'Aguardando',running:'Executando',completed:'Concluído',failed:'Falhou'};
async function refresh(){try{
const r=await fetch('/status',{cache:'no-store'});if(!r.ok)throw Error();
const d=await r.json();document.querySelector('#percent').textContent=d.percent+'%';
document.querySelector('#bar').value=d.percent;
document.querySelector('#status').textContent=d.status==='failed'?'Falha na execução':d.status==='idle'?'Nenhum trabalho ativo':d.completed+' de '+d.total+' etapas concluídas';
const list=document.querySelector('#agents');list.replaceChildren();
for(const [key,value] of Object.entries(d.agents)){const row=document.createElement('div');row.className='row';const a=document.createElement('span'),b=document.createElement('small');a.textContent=names[key]||key;b.textContent=labels[value]||value;row.append(a,b);list.append(row);}
}catch{document.querySelector('#status').textContent='Monitor desconectado';}}
refresh();setInterval(refresh,1500);
</script></html>"""

def serve(path, port):
    class Handler(BaseHTTPRequestHandler):
        def do_GET(self):
            if self.path == "/":
                body=PAGE.encode(); kind="text/html; charset=utf-8"
            elif self.path == "/status":
                data=json.loads(path.read_text()) if path.exists() else {
                    "agents":dict.fromkeys(AGENTS,"pending"),"percent":0,
                    "completed":0,"total":len(AGENTS),"status":"idle"}
                body=json.dumps(data).encode();kind="application/json"
            else:
                self.send_error(404);return
            self.send_response(200)
            self.send_header("Content-Type",kind)
            self.send_header("Cache-Control","no-store")
            self.send_header("Content-Length",str(len(body)))
            self.end_headers();self.wfile.write(body)
    ThreadingHTTPServer(("127.0.0.1",port),Handler).serve_forever()

if __name__=="__main__":
    p=argparse.ArgumentParser()
    p.add_argument("progress",type=Path)
    p.add_argument("--port",type=int,default=8765)
    a=p.parse_args();serve(a.progress,a.port)
