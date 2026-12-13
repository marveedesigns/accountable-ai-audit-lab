"""HTTP contract tests using explicitly synthetic evidence and a temporary review DB."""
import json
from pathlib import Path
import tempfile
import threading
import unittest
from unittest.mock import patch
from urllib.request import Request,urlopen
from urllib.error import HTTPError
from http.server import HTTPServer
from auditlab.server import Handler
from auditlab.review import connect

class APITests(unittest.TestCase):
    def test_read_review_export_and_origin_guard(self):
        with tempfile.TemporaryDirectory() as tmp:
            folder=Path(tmp)
            (folder/'report.json').write_text('{"scope":"synthetic test fixture"}')
            (folder/'manifest.json').write_text('{}')
            rows=[{'decision_id':'synthetic-1','run_id':'synthetic','queue_reason':'above_threshold'}]
            with patch('auditlab.server.evidence',return_value=('synthetic',folder,rows)),patch('auditlab.server.connect',side_effect=lambda:connect(folder/'reviews.sqlite3')):
                server=HTTPServer(('127.0.0.1',0),Handler)
                thread=threading.Thread(target=server.serve_forever,daemon=True);thread.start()
                base=f'http://127.0.0.1:{server.server_port}'
                try:
                    with urlopen(base+'/') as r: self.assertIn(b'Historical benchmark',r.read())
                    with urlopen(base+'/api/results') as r: self.assertEqual(json.load(r)['scope'],'synthetic test fixture')
                    with urlopen(base+'/api/queue') as r: self.assertEqual(len(json.load(r)),1)
                    body=json.dumps({'decision_id':'synthetic-1','outcome':'needs_more_information','reviewer':'test reviewer','rationale':'Explicitly synthetic API fixture review'}).encode()
                    with self.assertRaises(HTTPError) as denied:
                        urlopen(Request(base+'/api/reviews',data=body,headers={'Origin':'https://untrusted.example'}))
                    self.assertEqual(denied.exception.code,403)
                    headers={'Host':'127.0.0.1:8765','Origin':'http://127.0.0.1:8765','Content-Type':'application/json'}
                    with urlopen(Request(base+'/api/reviews',data=body,headers=headers)) as r: self.assertEqual(r.status,201)
                    with urlopen(base+'/api/queue') as r: self.assertEqual(json.load(r),[])
                    with urlopen(base+'/api/export') as r: self.assertEqual(len(json.load(r)['human_reviews']),1)
                    with self.assertRaises(HTTPError) as duplicate: urlopen(Request(base+'/api/reviews',data=body,headers=headers))
                    self.assertEqual(duplicate.exception.code,409)
                finally:
                    server.shutdown();server.server_close();thread.join()
