"""Local Studio: standard-library HTTP server; listens only on loopback."""
import argparse
import base64
import binascii
import json
import io
import zipfile
import sys
import threading
import webbrowser
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from importlib.resources import files
from urllib.parse import urlsplit
from . import __version__
from .dataset import DEFAULT_EXPORT_MODE, parse_dataset, process_dataset, export_dataset, report_bytes, DatasetError, MAX_BYTES
from .models import Options, Result
from .split import split_dataset, PARTS
from .transforms import sanitize_payload
from .dictionary import search_dictionary, load_dictionary, dictionary_info

MAX_REQUEST = MAX_BYTES*2 + 1024*1024
STATIC = {"/":("index.html","text/html; charset=utf-8"),"/app.js":("app.js","text/javascript; charset=utf-8"),
          "/styles.css":("styles.css","text/css; charset=utf-8")}

def _input(payload):
    if "base64" in payload:
        if not isinstance(payload["base64"],str): raise DatasetError("Invalid upload")
        try: data=base64.b64decode(payload["base64"],validate=True)
        except binascii.Error as exc: raise DatasetError("Invalid upload encoding") from exc
    elif "text" in payload and isinstance(payload["text"],str):
        data=payload["text"]
    else: raise DatasetError("Select a file or enter text")
    return data

def _parsed(payload):
    fmt=payload.get("format","txt")
    if not isinstance(fmt,str): raise DatasetError("Invalid format")
    settings=Options.from_mapping(payload.get("options",{}))
    return parse_dataset(_input(payload),fmt,delimiter=payload.get("delimiter",","),encoding=payload.get("encoding","utf-8"),skip_invalid=settings.skip_invalid,text_column=payload.get("text_column","text"))

def _run(payload):
    d=_parsed(payload)
    settings=payload.get("options",{})
    if not isinstance(settings,dict): raise DatasetError("Invalid options")
    opt=Options.from_mapping(settings)
    return process_dataset(d,payload.get("text_column","text"),opt)

def _dictionary(payload):
    source=payload.get("dictionary_base64")
    if source is None:return None
    return load_dictionary(_input({"base64":source}))

class Handler(BaseHTTPRequestHandler):
    server_version=f"TilKit/{__version__}"
    timeout=30
    def log_message(self,format,*args):
        # No content or query strings in logs.
        pass
    def _send(self,status,body,content_type,filename=None):
        self.send_response(status)
        self.send_header("Content-Type",content_type)
        self.send_header("Content-Length",str(len(body)))
        self.send_header("Cache-Control","no-store")
        self.send_header("X-Content-Type-Options","nosniff")
        self.send_header("Referrer-Policy","no-referrer")
        self.send_header("Content-Security-Policy","default-src 'self'; object-src 'none'; base-uri 'none'; frame-ancestors 'none'; form-action 'none'")
        if filename:self.send_header("Content-Disposition",f'attachment; filename="{filename}"')
        self.end_headers()
        self.wfile.write(body)
    def _json(self,status,obj):
        self._send(status,json.dumps(obj,ensure_ascii=False,allow_nan=False).encode("utf-8"),"application/json; charset=utf-8")
    def _trusted(self):
        host=self.headers.get("Host","")
        port=self.server.server_address[1]
        hosts={f"127.0.0.1:{port}",f"localhost:{port}"}
        if host not in hosts:return False
        origin=self.headers.get("Origin")
        return origin is None or origin in {"http://"+h for h in hosts}
    def do_GET(self):
        if not self._trusted():return self._json(403,{"error":"Invalid host or origin"})
        path=urlsplit(self.path).path
        if path=="/favicon.ico":return self._send(204,b"","image/x-icon")
        if path in STATIC:
            name,mime=STATIC[path]
            return self._send(200,files("tilkit").joinpath("static",name).read_bytes(),mime)
        if path=="/api/info":return self._json(200,{"version":__version__,"export_mode":DEFAULT_EXPORT_MODE,"dictionary":dictionary_info()})
        self._json(404,{"error":"Not found"})
    def do_POST(self):
        if not self._trusted():return self._json(403,{"error":"Invalid host or origin"})
        if self.headers.get("Content-Type","").split(";")[0]!="application/json":
            return self._json(415,{"error":"Expected application/json"})
        try:
            n=int(self.headers.get("Content-Length","0"))
            if n<=0 or n>MAX_REQUEST:return self._json(413,{"error":"Request too large or empty"})
            p=json.loads(self.rfile.read(n))
            if not isinstance(p,dict):raise DatasetError("Expected JSON object")
            path=urlsplit(self.path).path
            if path=="/api/inspect":
                d=_parsed(p)
                return self._json(200,{"fields":d.fields,"records":len(d.records),"format":d.format})
            if path=="/api/process":
                r=_run(p)
                meta=r.report["metadata_field"]
                col=r.report["text_column"]
                preview=[{"row":row[meta]["row"],"original":row[col],**row[meta]} for row in r.rows[:100]]
                result={"report":r.report,"preview":preview,"groups":r.groups[:100],"near_groups":r.near_groups[:100],"invalid":r.invalid[:100]}
                return self._json(200,sanitize_payload(result) if r.report["settings"]["mask_pii"] else result)
            if path=="/api/export":
                r=_run(p)
                fmt=p.get("export_format")
                if fmt=="report":
                    return self._send(200,report_bytes(r),"application/json; charset=utf-8","tilkit-report.json")
                if fmt not in {"csv","jsonl","txt"}:raise DatasetError("Invalid export format")
                output=export_dataset(r,fmt,spreadsheet_safe=p.get("spreadsheet_safe") is True,
                                      normalized_only=p.get("normalized_only") is True,export_mode=p.get("export_mode"),bom=p.get("bom",True) is True,keep_original_pii=p.get("keep_original_pii") is True)
                mime={"csv":"text/csv","txt":"text/plain","jsonl":"application/x-ndjson"}[fmt]
                return self._send(200,output,mime+"; charset=utf-8","tilkit-clean."+fmt)
            if path=="/api/split":
                r=_run(p)
                split=split_dataset(r,p.get("ratios",(.8,.1,.1)),p.get("seed",42))
                buffer=io.BytesIO()
                with zipfile.ZipFile(buffer,"w",zipfile.ZIP_DEFLATED) as archive:
                    for part in PARTS:
                        archive.writestr(part+".jsonl",export_dataset(Result(split[part],[],r.report),"jsonl",
                            export_mode=p.get("export_mode"),keep_original_pii=p.get("keep_original_pii") is True))
                    archive.writestr("split-report.json",json.dumps(split["report"],ensure_ascii=False,indent=2))
                return self._send(200,buffer.getvalue(),"application/zip","tilkit-split.zip")
            if path=="/api/dictionary":
                entries=_dictionary(p)
                data=search_dictionary(p.get("query",""),p.get("language","auto"),entries=entries,category=p.get("category",""),offset=p.get("offset",0),limit=20)
                return self._json(200,{**data,"info":dictionary_info(entries)})
            return self._json(404,{"error":"Not found"})
        except (ValueError,RecursionError) as exc:
            return self._json(400,{"error":str(exc) if not isinstance(exc,RecursionError) else "Input is too deeply nested"})
        except (TypeError,KeyError,AttributeError):
            return self._json(400,{"error":"Invalid request fields"})
        except TimeoutError:
            return
        except (BrokenPipeError,ConnectionResetError):
            return
        except Exception:
            return self._json(500,{"error":"Unexpected internal error"})
class Server(ThreadingHTTPServer):
    daemon_threads=True

def main(argv=None):
    parser=argparse.ArgumentParser(description="Run TilKit Studio locally")
    parser.add_argument("--port",type=int,default=8765)
    parser.add_argument("--no-browser",action="store_true")
    args=parser.parse_args(argv)
    try: server=Server(("127.0.0.1",args.port),Handler)
    except OSError as exc:
        print(f"Cannot start Studio: {exc}. Try --port 8766",file=sys.stderr)
        return 2
    url=f"http://127.0.0.1:{server.server_address[1]}"
    print(f"TilKit Studio: {url} (local only). Ctrl+C to stop.",flush=True)
    if not args.no_browser:threading.Timer(.4,lambda:webbrowser.open(url)).start()
    try:server.serve_forever()
    except KeyboardInterrupt:pass
    finally:server.server_close()
    return 0
if __name__=="__main__":raise SystemExit(main())
