"""Exercise HTTP and match each of the 26 fixed cases to the archived results."""
import unittest, threading, urllib.request, json
from app import Handler,ThreadingHTTPServer,ROOT

class Tests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        class Silent(Handler):
            def log_message(self,*args):
                pass
        cls.server=ThreadingHTTPServer(('127.0.0.1',0),Silent)
        cls.url='http://127.0.0.1:%d'%cls.server.server_port
        cls.worker=threading.Thread(target=cls.server.serve_forever,daemon=True)
        cls.worker.start()
        cls.client=urllib.request.build_opener(urllib.request.ProxyHandler({}))
    @classmethod
    def tearDownClass(cls):
        cls.server.shutdown()
        cls.server.server_close()
    def read(self,path,data=None):
        body=None if data is None else json.dumps(data).encode()
        with self.client.open(self.url+path,data=body,timeout=5) as r:
            return r.read().decode()
    def test_interface(self):
        self.assertIn('课程问答',self.read('/'))
        samples=json.loads(self.read('/samples'))
        self.assertEqual(len(samples),26)
        table=json.loads((ROOT/'study.json').read_text(encoding='utf8'))
        for mode,key in [('baseline','lex_flat'),('dense','dense_flat'),('astar','proto_astar'),('unique','unique_astar')]:
            for masked in [False,True]:
                rows=table[key]['masked_traces' if masked else 'traces']
                for q,r in zip(samples,rows):
                    reply=json.loads(self.read('/ask',dict(mode=mode,threshold=.4,text=q['text'],masked=masked)))
                    for field in ['score','path','answer','citation','trace']:
                        self.assertEqual(reply[field],r[field])
    def test_review(self):
        out=json.loads(self.read('/ask',dict(mode='bfs',threshold=.4,text='Maarifa huandikwaje katika grafu?',draft='A knowledge graph represents entities and relationships as triples. A convolutional neural network extracts local image features using convolution filters.')))
        self.assertEqual(len(out['trace']),41)
        self.assertEqual(out['citation'],'kg')
        self.assertIn('第2句',out['review']['issues'][0])
if __name__=='__main__':
    unittest.main()
