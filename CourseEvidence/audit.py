"""Enumerate ordered pairs and test same-topic semantic errors separately."""
from study import Study,ROOT,json,mask
import statistics
s=Study();e=s.engine
docs=[d for d in e.docs if d['quality']==1]
cases=[]
def run(k,c,kind):
    txt=s.docs[k]['text']
    cases.append(dict(kind=kind,key=k,claim=c,whole=bool(e.check(c,txt)['issues']),
                      enhanced=bool(e.review_sentences(c,txt)['issues'])))
for d in docs:
    for other in docs:
        if d!=other:
            run(d['id'],d['text']+' '+other['text'],'two')
            run(d['id'],d['text'].rstrip('.')+' and '+other['text'],'joined')
    run(d['id'],d['text'],'clean')
    run(d['id'],d['claim'],'paraphrase')
for k,old,new in [('bfs','FIFO','LIFO'),('astar','plus','minus'),('prototype','mean','maximum'),('contrastive','together','apart'),('contrastive','apart','together'),('rag','before','after'),('overfit','poorly','well')]:
    assert old in s.docs[k]['text']
    run(k,s.docs[k]['text'].replace(old,new),'replacement')
for kind in sorted(set(r['kind'] for r in cases)):
    rows=[x for x in cases if x['kind']==kind]
    print(kind,len(rows),sum(x['whole'] for x in rows),sum(x['enhanced'] for x in rows))
(ROOT/'audit.json').write_text(json.dumps(cases,indent=2),encoding='utf8')
seed=json.loads((ROOT/'seeds.json').read_text())
for k in seed['42']:
    for part in ['raw','masked']:
        x=[v[k][part]['correct']/26*100 for v in seed.values()]
        print(k,part,round(statistics.mean(x),2),round(statistics.stdev(x),2))
for mode in ['lex','dense','proto']:
    cfg='flat' if mode!='proto' else 'astar'
    rows=s.run('test',mode,.4,.5,cfg)
    changed=s.run('test',mode,.4,.5,cfg,True)
    a=[(x,y) for x,y in zip(rows,changed) if x['text']!=y['text']]
    print(mode,len(a),[sum(pair[i]['citation']==pair[i]['gold'] for pair in a) for i in (0,1)])
print('BFS, A*',sum(len(s.search(s.rank(q['text']),'bfs')[2]) for q in s.questions if q['split']=='test'),sum(len(s.search(s.rank(q['text']))[2]) for q in s.questions if q['split']=='test'))

