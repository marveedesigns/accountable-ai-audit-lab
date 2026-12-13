"""Local-only demo API and results UI; intentionally no network deployment support."""
import json
import sqlite3
from contextlib import closing
from http.server import BaseHTTPRequestHandler, HTTPServer
from .data import ROOT,sha
from .review import connect,submit,export

def evidence():
    run=(ROOT/'artifacts/latest.txt').read_text().strip()
    folder=ROOT/'artifacts'/run
    manifest=json.loads((folder/'manifest.json').read_text())
    for name,digest in manifest.items():
        if sha((folder/name).read_bytes())!=digest: raise ValueError('Evidence checksum mismatch')
    return run,folder,[json.loads(line) for line in (folder/'decisions.jsonl').read_text().splitlines()]

class Handler(BaseHTTPRequestHandler):
    def respond(self,value,status=200):
        body=json.dumps(value,allow_nan=False).encode()
        self.send_response(status); self.send_header('Content-Type','application/json'); self.send_header('Content-Length',str(len(body))); self.end_headers(); self.wfile.write(body)

    def do_GET(self):
        if self.path=='/':
            body=(ROOT/'web/index.html').read_bytes()
            self.send_response(200); self.send_header('Content-Type','text/html; charset=utf-8'); self.end_headers(); self.wfile.write(body); return
        run,folder,decisions=evidence()
        with closing(connect()) as db: reviews=export(db,run)
        if self.path=='/api/results': return self.respond(json.loads((folder/'report.json').read_text()))
        if self.path=='/api/queue':
            reviewed={r['decision_id'] for r in reviews}
            return self.respond([d for d in decisions if d['queue_reason'] and d['decision_id'] not in reviewed])
        if self.path=='/api/export': return self.respond({'run_id':run,'decisions':decisions,'human_reviews':reviews,'evidence_manifest':json.loads((folder/'manifest.json').read_text())})
        self.respond({'error':'Not found'},404)

    def do_POST(self):
        # Browser submissions must originate from this exact loopback service.
        if self.headers.get('Host')!='127.0.0.1:8765' or self.headers.get('Origin')!='http://127.0.0.1:8765':
            return self.respond({'error':'Local same-origin requests only'},403)
        if self.path!='/api/reviews': return self.respond({'error':'Not found'},404)
        try:
            length=int(self.headers.get('Content-Length','0'))
            if not 0<length<=8192: raise ValueError('Invalid body size')
            payload=json.loads(self.rfile.read(length))
            if not isinstance(payload,dict): raise ValueError('Object required')
            _,_,decisions=evidence()
            with closing(connect()) as db: submit(db,decisions,**payload)
            self.respond({'recorded':True},201)
        except sqlite3.IntegrityError: self.respond({'error':'Review already recorded'},409)
        except (ValueError,TypeError): self.respond({'error':'Invalid review; supply queued ID, outcome, reviewer and rationale'},400)

if __name__=='__main__':
    evidence()
    print('Local research demo: http://127.0.0.1:8765',flush=True)
    HTTPServer(('127.0.0.1',8765),Handler).serve_forever()
