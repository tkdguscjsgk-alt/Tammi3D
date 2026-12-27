"""Small, single-user, loopback studio. Run behind no public proxy."""
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
import base64
import json
import mimetypes
import re
import secrets
import shutil
import sys
import threading
import time
import webbrowser
from urllib.parse import urlsplit
from . import pipeline, providers, render
from .atelier import project
import os

HERE = Path(__file__).resolve().parent
ROUTES = {"/":HERE/"web/index.html", "/app.js":HERE/"web/app.js",
          "/style.css":HERE/"web/style.css", "/vendor/three.js":HERE/"vendor/three.js"}
JOB = r"(?:demo|[0-9a-f]{16})"


class Projects:
    def __init__(self, root):
        self.root = Path(root).resolve()
        self.root.mkdir(parents=True, exist_ok=True)
        self.token = secrets.token_urlsafe()
        self.busy = threading.Lock()
        self.active = {}
        self.terminals = {}
        self.guard = threading.Lock()
        self.demo = pipeline.demo(self.root/"demo")

    def get(self, key):
        if key == "demo":
            return self.demo
        if key in self.active:
            return self.active[key]
        path = self.root/key/"result.json"
        if path.is_symlink() or path.parent.is_symlink():
            return None
        if not path.is_file():
            meta=path.parent/"project.json"
            if meta.is_file() and not meta.is_symlink():
                try:
                    info=project.describe(path.parent)
                except (ValueError, KeyError, OSError, TypeError):
                    return None
                terminal=self.terminals.get(key)
                info["launched"]=bool(terminal and terminal.poll() is None)
                return info
            return None
        try:
            return json.loads(path.read_text("utf8"))
        except (ValueError,OSError):
            return None

    def history(self):
        jobs = [self.get(p.name) for p in self.root.iterdir() if re.fullmatch("[0-9a-f]{16}",p.name)]
        return sorted((j for j in jobs if j and j.get("stage") in ("ready","prepared")),
                      key=lambda j:j.get("created",""),reverse=True)[:80]

    def start(self, body, custom=False):
        if not isinstance(body, dict) or any(not isinstance(body.get(k,""),str) for k in ("image","provider","model")):
            raise ValueError("Expected an image and a provider.")
        m = re.fullmatch(r"data:image/(?:png|jpeg|webp);base64,([A-Za-z0-9+/=]+)",body.get("image",""))
        if not m:
            raise ValueError("Choose a PNG, JPEG or WebP.")
        data = base64.b64decode(m[1], validate=True)
        if not 0 < len(data) <= pipeline.MAX_FILE:
            raise ValueError("The file must be at most 16 MiB.")
        if custom:
            if not self.busy.acquire(False):
                raise RuntimeError("Studio busy")
            try:
                return project.prepare(self.root/secrets.token_hex(8),data,body.get("blend") is True)
            finally:
                self.busy.release()
        provider = body.get("provider")
        model = providers.selection(provider,body.get("model",""))
        if not self.busy.acquire(False):
            raise RuntimeError("Wait for the current job to finish.")
        key = secrets.token_hex(8)
        def set_status(stage,progress,message):
            self.active[key] = dict(id=key,stage=stage,progress=progress,message=message)
        def work():
            try:
                result=pipeline.run(self.root/key,data,provider,model,body.get("review",True) is True,
                                    body.get("blend") is True,status=set_status)
                self.active[key]=result
            except Exception as exc:
                msg = (str(exc)[:256] if isinstance(exc,(ValueError,providers.ProviderError))
                       else "Could not finish the character. Check local dependencies or try a different model.")
                print(f"Job {key} stopped ({type(exc).__name__}).",file=sys.stderr)
                self.active[key]=dict(id=key,stage="error",error=msg,progress=0)
            finally:
                self.busy.release()
        set_status("queued",1,"Preparing the drawing")
        threading.Thread(target=work,daemon=True).start()
        return key


class Handler(BaseHTTPRequestHandler):
    def log_message(self,*args):
        pass

    def setup(self):
        super().setup()
        self.connection.settimeout(30)

    def valid(self):
        origin = self.headers.get("Origin")
        return (self.headers.get("Host") == self.server.authority
                and (origin is None or origin == "http://"+self.server.authority)
                and self.headers.get("Sec-Fetch-Site") in (None,"same-origin","none"))

    def send(self,code,content, length, attachment=None):
        self.send_response(code)
        self.send_header("Content-Type",content)
        self.send_header("Content-Length",str(length))
        self.send_header("Cache-Control","no-store")
        self.send_header("X-Content-Type-Options","nosniff")
        self.send_header("Cross-Origin-Resource-Policy","same-origin")
        self.send_header("Referrer-Policy","no-referrer")
        self.send_header("X-Frame-Options","DENY")
        self.send_header("Content-Security-Policy","default-src 'self'; script-src 'self'; style-src 'self' 'unsafe-inline'; img-src 'self' data: blob:; connect-src 'self' data: blob:; frame-ancestors 'none'; base-uri 'none'; form-action 'none'")
        if attachment:
            self.send_header("Content-Disposition",'attachment; filename="'+attachment+'"')
        self.end_headers()

    def respond(self, obj, status=200):
        data = json.dumps(obj, ensure_ascii=False).encode()
        self.send(status,"application/json; charset=utf-8",len(data))
        self.wfile.write(data)

    def sendfile(self,p):
        if not p.is_file() or p.is_symlink():
            return self.respond({"error":"Not found"},404)
        types={".glb":"model/gltf-binary",".js":"text/javascript",".css":"text/css",".vrm":"application/octet-stream"}
        mime=types.get(p.suffix) or mimetypes.guess_type(p.name)[0] or "application/octet-stream"
        if mime.startswith("text/"):
            mime += "; charset=utf-8"
        self.send(200,mime,p.stat().st_size,p.name if p.name in {"viewer.html","pose.html","design.zip"} else None)
        try:
            with p.open("rb") as f:
                shutil.copyfileobj(f,self.wfile)
        except (BrokenPipeError,ConnectionResetError,ConnectionAbortedError):
            pass

    def do_GET(self):
        if not self.valid():
            return self.respond({"error":"Forbidden"},403)
        p = urlsplit(self.path).path
        jobs=self.server.projects
        if p in ROUTES:
            return self.sendfile(ROUTES[p])
        if p == "/api/config":
            return self.respond({"providers":providers.providers(),"token":jobs.token,"blend":bool(render.blender())})
        if p == "/api/history":
            return self.respond(jobs.history())
        match=re.fullmatch("/api/jobs/("+JOB+")",p)
        if match:
            result=jobs.get(match[1])
            if result:
                return self.respond(result)
        match=re.fullmatch("/files/("+JOB+r")/([a-z]+\.[a-z]+)",p)
        if match and match[2] in pipeline.FILES.values():
            f=jobs.root/match[1]/match[2]
            if not f.parent.is_symlink() and f.resolve().parent.parent == jobs.root:
                return self.sendfile(f)
        if p=="/favicon.ico":
            return self.send(204,"image/x-icon",0)
        return self.respond({"error":"Not found"},404)

    def do_POST(self):
        jobs=self.server.projects
        launch=re.fullmatch(r"/api/atelier/([0-9a-f]{16})/launch",self.path)
        if (not self.valid() or (self.path not in ("/api/jobs","/api/atelier") and not launch)
            or self.headers.get_content_type()!="application/json"
            or not secrets.compare_digest(self.headers.get("X-Tammi3D-Token","").encode(),jobs.token.encode())):
            return self.respond({"error":"Invalid request. Reload the studio."},403)
        try:
            size=int(self.headers.get("Content-Length","0"))
            if not 0 < size <= 23*1024*1024:
                return self.respond({"error":"Image too large."},413)
            body=json.loads(self.rfile.read(size))
            if not isinstance(body,dict):
                raise ValueError("Invalid request.")
            if launch:
                key=launch[1]
                with jobs.guard:
                    info=jobs.get(key)
                    if not info or info["stage"]!="prepared" or not info.get("launch") or info.get("launched"):
                        raise ValueError("Start an available project first.")
                    jobs.terminals[key]=project.launch(jobs.root/key,body.get("language"))
                return self.respond({"id":key,"launched":True},202)
            if self.path=="/api/atelier":
                return self.respond(jobs.start(body,custom=True),201)
            key=jobs.start(body)
        except OSError:
            return self.respond({"error":"Could not prepare the local project or open the terminal."},500)
        except (ValueError,providers.ProviderError) as e:
            return self.respond({"error":str(e)[:180]},400)
        except RuntimeError:
            return self.respond({"error":"The studio is busy."},409)
        return self.respond({"id":key},202)


def server(root, port=0):
    srv=ThreadingHTTPServer(("127.0.0.1",port),Handler)
    srv.authority=f"127.0.0.1:{srv.server_port}"
    srv.projects=Projects(root)
    return srv


def serve(root, port=0, open_browser=True):
    with server(root,port) as srv:
        url="http://"+srv.authority+"/"
        print(url,flush=True)
        if open_browser:
            webbrowser.open(url)
        try:
            srv.serve_forever()
        except KeyboardInterrupt:
            print("Studio closed.")
