from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
import json, base64, argparse, mimetypes
from extractor import extract_document, workbook_bytes, DEFAULT_FIELDS, MAX_FILE
ROOT=Path(__file__).resolve().parent
MAX_BODY=70*1024*1024
class Handler(BaseHTTPRequestHandler):
    def send_data(self,data,kind,status=200,filename=None):
        self.send_response(status);self.send_header('Content-Type',kind);self.send_header('Content-Length',str(len(data)))
        self.send_header('Cache-Control','no-store');self.send_header('X-Content-Type-Options','nosniff')
        if filename:self.send_header('Content-Disposition',f'attachment; filename="{filename}"')
        self.end_headers();self.wfile.write(data)
    def json(self,obj,status=200): self.send_data(json.dumps(obj,ensure_ascii=False).encode(),'application/json; charset=utf-8',status)
    def do_GET(self):
        if self.path=='/api/demo':
            rows=[extract_document(p.name,p.read_bytes()) for p in sorted((ROOT/'samples').iterdir()) if p.suffix.lower() in ('.pdf','.png','.jpg')]
            return self.json({'rows':rows,'defaults':DEFAULT_FIELDS})
        files={'/':'index.html','/app.js':'app.js','/style.css':'style.css'}
        if self.path in files:
            p=ROOT/'static'/files[self.path];return self.send_data(p.read_bytes(),mimetypes.guess_type(p)[0]+'; charset=utf-8')
        self.json({'error':'Not found'},404)
    def do_POST(self):
        try:
            n=int(self.headers.get('Content-Length','0'))
            if not 0<n<=MAX_BODY: return self.json({'error':'Request too large or empty'},400)
            req=json.loads(self.rfile.read(n))
            if self.path=='/api/extract':
                files=req['files']
                if not isinstance(files,list) or not 1<=len(files)<=10: raise ValueError('Upload 1–10 files.')
                rows=[]
                for file in files:
                    name=str(file['name'])[:180];data=base64.b64decode(file['data'],validate=True)
                    rows.append(extract_document(name,data))
                return self.json({'rows':rows,'defaults':DEFAULT_FIELDS})
            if self.path=='/api/export':
                rows=req['rows'];fields=req['fields']
                if not isinstance(rows,list) or len(rows)>10 or not isinstance(fields,list) or not 1<=len(fields)<=30: raise ValueError('Invalid export.')
                data=workbook_bytes(rows,[str(f)[:100] for f in fields]);return self.send_data(data,'application/vnd.openxmlformats-officedocument.spreadsheetml.sheet',filename='extracted_documents.xlsx')
            self.json({'error':'Not found'},404)
        except Exception as e: self.json({'error':str(e)[:300]},400)

if __name__=='__main__':
    parser=argparse.ArgumentParser();parser.add_argument('--port',type=int,default=8765);args=parser.parse_args()
    print(f'Document Extractor: http://127.0.0.1:{args.port}',flush=True)
    ThreadingHTTPServer(('127.0.0.1',args.port),Handler).serve_forever()
