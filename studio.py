"""Local Editor Pro studio: upload footage and run the agent pipeline.

Run with: python studio.py --host 127.0.0.1 --port 8765
Keep this server bound to localhost; it is not an internet-facing service.
"""
import argparse
import base64
import hmac
import io
import zipfile
import json
import mimetypes
import os
import re
import subprocess
import sys
import threading
import uuid
from email.parser import BytesParser
from email.policy import default
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from urllib.parse import urlparse

ROOT = Path(__file__).resolve().parent
DATA = Path(os.environ.get("EDITOR_PRO_DATA", ROOT / "studio-data")).resolve()
LOCK = threading.Lock()
JOBS = {}

PAGE = r"""<!doctype html>
<html lang="pt-BR"><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>Editor Pro Studio</title>
<style>
:root{color-scheme:dark}*{box-sizing:border-box}body{margin:0;background:#090909;color:#f5f5f5;font:16px system-ui}
main{max-width:850px;margin:0 auto;padding:28px 18px 60px}.eyebrow{color:#e32636;letter-spacing:.16em;font-size:12px;font-weight:800}
h1{font-size:clamp(32px,7vw,58px);line-height:.98;margin:14px 0}p{color:#bdbdbd;line-height:1.55}
.panel{background:#171717;border:1px solid #393939;border-radius:14px;padding:20px;margin:18px 0}
label{display:block;font-weight:700;margin:14px 0 8px}input,textarea{width:100%;background:#090909;border:1px solid #555;border-radius:9px;color:#fff;padding:12px;font:inherit}
textarea{min-height:105px;resize:vertical}button{background:#e32636;border:0;border-radius:9px;color:#fff;font-weight:800;padding:14px 20px;font:inherit;cursor:pointer;margin-top:16px}
button:disabled{opacity:.5;cursor:wait}.note{font-size:13px;color:#aaa}.stage{display:flex;justify-content:space-between;border-bottom:1px solid #333;padding:10px 0;gap:12px}
#status{font-weight:700}.red{color:#e32636}a{color:#fff}progress{width:100%;height:12px;accent-color:#e32636}
</style><main>
<div class="eyebrow">EDITOR PRO / STUDIO</div><h1>Transforme seus vídeos em uma edição editorial.</h1>
<p>Envie os vídeos originais. A equipe de agentes planeja e executa a montagem no padrão estático preto, branco e vermelho.</p>
<section class="panel"><form id="job">
<label for="sources">Vídeos originais</label><input id="sources" name="sources" type="file" accept="video/*" multiple required>
<label for="instructions">Orientações de edição</label><textarea id="instructions" name="instructions" placeholder="Preservar a fala, destacar o apresentador e criar ritmo editorial..."></textarea>
<p class="note">Motion e animações permanecem desligados. Os vídeos de referência são opcionais e não são enviados automaticamente.</p>
<button id="submit" type="submit">INICIAR EDIÇÃO</button>
</form></section>
<section class="panel" aria-live="polite"><div id="status">Aguardando um trabalho.</div><progress id="bar" max="100" value="0"></progress><div id="stages"></div><div id="result"></div></section>
<p class="note">Execução local. Configure um provedor de IA no ambiente antes de iniciar. Os arquivos ficam em studio-data/ e não são enviados a terceiros além do provedor explicitamente configurado.</p>
</main>
<script>
const form=document.querySelector('#job'),button=document.querySelector('#submit');
let timer=null;
async function poll(id){try{const r=await fetch('/status?id='+encodeURIComponent(id),{cache:'no-store'});const d=await r.json();
document.querySelector('#status').textContent=d.message||d.status;
document.querySelector('#bar').value=d.percent||0;
document.querySelector('#stages').innerHTML='';
for(const [k,v] of Object.entries(d.agents||{})){const row=document.createElement('div');row.className='stage';const a=document.createElement('span'),b=document.createElement('span');a.textContent=k.replaceAll('_',' ');b.textContent=v;row.append(a,b);document.querySelector('#stages').append(row);}
if(d.status==='completed'||d.status==='failed'){clearInterval(timer);button.disabled=false;document.querySelector('#result').textContent=d.status==='completed'?'Edição concluída. Arquivos: '+d.output:'Falha: '+(d.error||'consulte o log local');}
}catch(e){document.querySelector('#status').textContent='Conexão interrompida.';}}
form.addEventListener('submit',async e=>{e.preventDefault();if(!form.sources.files.length)return;
button.disabled=true;document.querySelector('#status').textContent='Enviando vídeos...';
const data=new FormData(form);try{const r=await fetch('/run',{method:'POST',body:data});const d=await r.json();if(!r.ok)throw Error(d.error||'Falha ao iniciar');timer=setInterval(()=>poll(d.id),1200);poll(d.id);}catch(err){button.disabled=false;document.querySelector('#status').textContent=err.message;}});
</script></html>"""

AGENT_LABELS = {
    "references":"Referências", "director":"Direção", "art_direction":"Direção de arte",
    "cuts":"Decupagem", "color":"Cor", "motion":"Motion (desativado)",
    "sound":"Áudio", "captions":"Legendas", "assembly":"Montagem", "quality":"Qualidade"
}

def write_status(job_id, **updates):
    with LOCK:
        current = JOBS.setdefault(job_id, {"status":"queued","agents":{},"percent":0})
        current.update(updates)
        path = DATA / job_id / "progress.json"
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(json.dumps(current, ensure_ascii=False, indent=2), encoding="utf-8")

def execute_job(job_id, sources, instructions):
    folder = DATA / job_id
    output = folder / "output"
    progress = folder / "progress.json"
    command = [sys.executable, str(ROOT / "run_agents.py"), *map(str,sources),
               "--output", str(output), "--instructions", instructions,
               "--progress", str(progress)]
    write_status(job_id,status="running",message="Agentes em execução",percent=0)
    try:
        log_path = folder / "run.log"
        with log_path.open("w",encoding="utf-8") as log:
            result = subprocess.run(command,cwd=ROOT,stdout=log,stderr=subprocess.STDOUT,
                                    timeout=60*60*8,check=False)
        if result.returncode:
            tail = log_path.read_text(encoding="utf-8",errors="replace")[-3000:]
            write_status(job_id,status="failed",message="A execução falhou",error=tail)
            return
        report = json.loads((output/"agent-report.json").read_text(encoding="utf-8"))
        write_status(job_id,status="completed",message="Edição concluída",percent=100,
                     agents=report.get("agent_status",{}),output=str(output),
                     preview=report.get("preview"),master=report.get("master"))
    except Exception as exc:
        write_status(job_id,status="failed",message="Não foi possível concluir",error=str(exc))

class Handler(BaseHTTPRequestHandler):
    def authorized(self):
        password = os.environ.get("STUDIO_ACCESS_PASSWORD", "")
        if not password:
            if os.environ.get("EDITOR_PRO_ALLOW_PUBLIC") == "1":
                self.send_error(503, "STUDIO_ACCESS_PASSWORD is required")
                return False
            return True
        expected = "Basic " + base64.b64encode(("editor:" + password).encode()).decode()
        if hmac.compare_digest(self.headers.get("Authorization", ""), expected):
            return True
        self.send_response(401)
        self.send_header("WWW-Authenticate", 'Basic realm="Editor Pro Studio"')
        self.send_header("Content-Length", "0")
        self.end_headers()
        return False

    def end_headers(self):
        origin = self.headers.get("Origin", "")
        allowed = os.environ.get("EDITOR_PRO_CORS_ORIGIN", "https://roniereoficial103-create.github.io")
        if origin == allowed:
            self.send_header("Access-Control-Allow-Origin", origin)
            self.send_header("Vary", "Origin")
            self.send_header("Access-Control-Allow-Headers", "Authorization, Content-Type")
            self.send_header("Access-Control-Allow-Methods", "GET, POST, OPTIONS")
        super().end_headers()

    def do_OPTIONS(self):
        self.send_response(204)
        self.end_headers()

    def send_json(self, data, status=200):
        body=json.dumps(data,ensure_ascii=False).encode()
        self.send_response(status);self.send_header("Content-Type","application/json; charset=utf-8")
        self.send_header("Cache-Control","no-store");self.send_header("Content-Length",str(len(body)))
        self.end_headers();self.wfile.write(body)

    def do_GET(self):
        if not self.authorized(): return
        route=urlparse(self.path)
        if route.path=="/":
            body=PAGE.encode();self.send_response(200);self.send_header("Content-Type","text/html; charset=utf-8")
            self.send_header("Content-Length",str(len(body)));self.end_headers();self.wfile.write(body);return
        if route.path=="/download":
            from urllib.parse import parse_qs
            job_id=parse_qs(route.query).get("id",[""])[0]
            with LOCK: data=JOBS.get(job_id)
            progress_path=DATA/job_id/"progress.json"
            if progress_path.exists():
                try: data=json.loads(progress_path.read_text(encoding="utf-8"))
                except (OSError,ValueError): pass
            output=Path(data.get("output","")) if data and data.get("output") else None
            if not output or not output.is_dir() or DATA not in output.parents:
                self.send_json({"error":"Resultado ainda não disponível."},404);return
            archive=io.BytesIO()
            with zipfile.ZipFile(archive,"w",zipfile.ZIP_DEFLATED) as zf:
                for item in output.rglob("*"):
                    if item.is_file(): zf.write(item,item.relative_to(output))
            body=archive.getvalue()
            self.send_response(200)
            self.send_header("Content-Type","application/zip")
            self.send_header("Content-Disposition",f'attachment; filename="editor-pro-{job_id}.zip"')
            self.send_header("Content-Length",str(len(body)))
            self.end_headers();self.wfile.write(body);return
        if route.path=="/status":
            from urllib.parse import parse_qs
            job_id=parse_qs(route.query).get("id",[""])[0]
            with LOCK: data=JOBS.get(job_id)
            progress_path = DATA / job_id / "progress.json"
            if progress_path.exists():
                try: data = json.loads(progress_path.read_text(encoding="utf-8"))
                except (OSError, ValueError): pass
            if data is None:self.send_json({"error":"Trabalho não encontrado"},404)
            else:self.send_json(data)
            return
        self.send_error(404)

    def do_POST(self):
        if not self.authorized(): return
        if urlparse(self.path).path!="/run":self.send_error(404);return
        length=int(self.headers.get("Content-Length","0"))
        if length<=0 or length>2*1024*1024*1024:
            self.send_json({"error":"Tamanho de envio inválido (limite 2 GB)."},413);return
        raw=self.rfile.read(length)
        message=BytesParser(policy=default).parsebytes(
            b"Content-Type: "+self.headers.get("Content-Type","").encode()+b"\r\nMIME-Version: 1.0\r\n\r\n"+raw)
        if not message.is_multipart():self.send_json({"error":"Envio multipart inválido."},400);return
        job_id=uuid.uuid4().hex[:12];folder=DATA/job_id/"sources";folder.mkdir(parents=True,exist_ok=True)
        sources=[]
        for part in message.iter_parts():
            if part.get_param("name",header="content-disposition")!="sources":continue
            filename=Path(part.get_filename() or "").name
            if not filename:continue
            ext=Path(filename).suffix.lower()
            if ext not in {".mp4",".mov",".mkv",".m4v",".avi",".webm",".mpeg",".mpg"}:continue
            target=folder/f"source_{len(sources)+1}{ext}"
            target.write_bytes(part.get_payload(decode=True) or b"")
            if target.stat().st_size:sources.append(target)
        if not sources:self.send_json({"error":"Envie pelo menos um vídeo compatível."},400);return
        instructions=""
        for part in message.iter_parts():
            if part.get_param("name",header="content-disposition")=="instructions":
                instructions=(part.get_content() or "")[:10000]
        write_status(job_id,status="queued",message="Trabalho recebido",percent=0)
        threading.Thread(target=execute_job,args=(job_id,sources,instructions),daemon=True).start()
        self.send_json({"id":job_id},202)

    def log_message(self, *_): pass

def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--host",default="127.0.0.1");parser.add_argument("--port",type=int,default=8765)
    args=parser.parse_args()
    local_hosts = {"127.0.0.1", "localhost", "::1"}
    if args.host not in local_hosts and os.environ.get("CODESPACES") != "true":
        if os.environ.get("EDITOR_PRO_ALLOW_PUBLIC") != "1":
            raise SystemExit("Host público exige EDITOR_PRO_ALLOW_PUBLIC=1.")
        if not os.environ.get("STUDIO_ACCESS_PASSWORD"):
            raise SystemExit("Defina STUDIO_ACCESS_PASSWORD antes de expor o Studio.")
    DATA.mkdir(parents=True,exist_ok=True)
    print(f"Editor Pro Studio: http://127.0.0.1:{args.port}")
    ThreadingHTTPServer((args.host,args.port),Handler).serve_forever()

if __name__=="__main__":main()
