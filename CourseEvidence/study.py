"""Reproducible retrieval, selective answering and graph traversal. No network calls."""
import json, heapq, re
from collections import deque
from pathlib import Path
from engine import Engine, dot, norm, tokens
ROOT=Path(__file__).parent
GROUPS={'知识表示与检索':['kg','rag','contrastive'],'搜索策略':['bfs','astar','mcts'],
        '小样本表示':['maml','prototype','calibration'],'模型训练与优化':['cnn','ga','overfit']}
MASK=r'\b(?:RAG|BFS|MCTS|CNN|MAML|A star|Monte Carlo)\b'
def mask(text):
    return re.sub(MASK,'',text,flags=re.I).strip()
class Study:
    def __init__(self,model=None):
        self.engine=e=Engine()
        if model:
            e.emb=model['embeddings']
            e.dim=model['dim']
        self.questions=e.data['questions']
        self.docs={d['id']:d for d in e.docs}
        self.v={k:e.encode(d['text']) for k,d in self.docs.items()}
        self.support={}
        for group in GROUPS.values():
            for k in group:
                vecs=[e.encode(q['text']) for q in self.questions if q['split']=='train' and q['relevant']==k]
                assert len(vecs)==2
                self.support[k]=norm([x+y for x,y in zip(*vecs)])
        self.edges={'课程':list(GROUPS),**GROUPS}
        for k in self.support:self.edges[k]=['文档/'+k,'文档/'+k+'_noise']
    def rank(self,text,mode='proto',alpha=.5):
        if mode=='unique':
            text=' '.join(dict.fromkeys(tokens(text)))
            mode='proto'
        v=self.engine.encode(text)
        scores={}
        for k,d in self.docs.items():
            if mode=='lex': scores[k]=self.engine.lexical(text,d)
            else:
                target=self.v[k]
                if mode=='proto' and k in self.support:
                    target=norm([(1-alpha)*x+alpha*y for x,y in zip(target,self.support[k])])
                scores[k]=dot(v,target)
        return sorted(scores.items(),key=lambda r:(-r[1],r[0]))
    def search(self,rank,method='astar',penalty=.2):
        """Find the lowest cost leaf. BFS enumerates, A* uses an optimistic subtree bound."""
        if penalty<0:raise ValueError('Penalty must be nonnegative')
        sc=dict(rank)
        best={k:max(sc[k],sc[k+'_noise']) for k in self.support}
        for k,cs in GROUPS.items():best[k]=max(best[c] for c in cs)
        best['课程']=max(best.values())
        queue=deque([('课程',)]) if method=='bfs' else [(4-best['课程'],('课程',))]
        trace=[]; leaves=[]
        while queue:
            path=queue.popleft() if method=='bfs' else heapq.heappop(queue)[1]
            k=path[-1];trace.append(k)
            if k.startswith('文档/'):
                key=k[3:]
                leaves.append((4-sc[key]+(penalty if key.endswith('_noise') else 0),path))
                if method=='astar':break
                continue
            for nxt in self.edges[k]:
                new=path+(nxt,)
                if method=='bfs':queue.append(new)
                else:
                    cost=4-best[nxt] if nxt in best else 4-sc[nxt[3:]]+(penalty if nxt.endswith('_noise') else 0)
                    heapq.heappush(queue,(cost,new))
        cost,path=min(leaves)
        return path[-1][3:],list(path),trace
    def query(self,text,mode,threshold,alpha=.5,method='astar'):
        rank=self.rank(text,mode,alpha)
        if mode=='graph':raise ValueError('Specify proto and method')
        if method=='flat':key=rank[0][0];path=[];trace=[]
        else:key,path,trace=self.search(rank,method)
        score=dict(rank)[key]
        accept=score>0 if mode=='lex' else score>=threshold
        return dict(citation=key if accept else None,path=path,trace=trace,score=score,
                    answer=self.docs[key]['text'] if accept else '证据不足，建议补充问题中的术语或上下文。',top=rank[:3])
    def run(self,split,mode,th,a,method,masked=False):
        rows=[]
        for q in self.questions:
            if q['split']!=split:continue
            text=mask(q['text']) if masked else q['text']
            r=self.query(text,mode,th,a,method)
            rows.append(dict(id=q['id'],text=text,gold=q['relevant'],**r))
        return rows
    def tune(self,mode,method):
        trials=[]
        for a in ([.5] if mode in ('proto','unique') else [0]):
            for th in ([0] if mode=='lex' else [.2,.3,.4,.5,.6,.7]):
                trials.append((summary(self.run('validation',mode,th,a,method))['correct'],th,-a))
        _,th,neg=max(trials)
        return th,-neg
def summary(rows):
    n=len(rows)
    covered=sum(r['citation'] is not None for r in rows)
    wrong=sum(r['citation'] is not None and r['citation']!=r['gold'] for r in rows)
    return dict(n=n,correct=sum(r['gold']==r['citation'] for r in rows),answered=covered,
                errors=wrong,hit3=sum(r['gold'] is not None and r['gold'] in [x[0] for x in r['top']] and dict(r['top'])[r['gold']]>0 for r in rows),
                visits=sum(len(r['trace']) for r in rows)/n)
MODES=[('lex','flat'),('dense','flat'),('proto','flat'),('proto','astar'),('unique','astar')]
def evaluate(st):
    out={}
    for m,method in MODES:
        th,a=st.tune(m,method)
        raw=st.run('test',m,th,a,method)
        changed=st.run('test',m,th,a,method,True)
        out[m+'_'+method]=dict(th=th,alpha=a,raw=summary(raw),masked=summary(changed),traces=raw,masked_traces=changed)
    return out
def main():
    st=Study();out=evaluate(st)
    for k,v in out.items():print(k,v['th'],v['alpha'],v['raw'],v['masked'])
    cfg=out['proto_astar'];a=cfg['alpha']
    bfs=st.run('test','proto',cfg['th'],a,'bfs')
    assert all(x['path']==y['path'] for x,y in zip(bfs,cfg['traces']))
    out['bfs']=summary(bfs)
    out['sweep']={str(t):summary(st.run('test','proto',t,a,'astar')) for t in [.2,.3,.4,.5,.6,.7,.8]}
    print(out['sweep'])
    (ROOT/'study.json').write_text(json.dumps(out,ensure_ascii=False,indent=2),encoding='utf8')
if __name__=='__main__':main()


