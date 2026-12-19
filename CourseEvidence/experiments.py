"""Additional experiments. Default mode needs only the standard library.
python experiments.py --train  regenerates every score, using PyTorch in a temp dir.
python experiments.py          verifies saved scores and recomputes summary statistics.
"""
import argparse
import json
import random
import statistics
import tempfile
from collections import Counter
from pathlib import Path
from study import Study, ROOT, mask, evaluate
from engine import tokens
from extra_cases import CASES

SEEDS = range(42, 47)
METHODS = ('previous', 'random', 'topic')
SCORES = ROOT / 'paired_scores.json'
OUTPUT = ROOT / 'experiments.json'


def read(path):
    return json.loads(path.read_text(encoding='utf8'))


def save(path, data):
    path.write_text(json.dumps(data, ensure_ascii=False, indent=2, allow_nan=False)+'\n', encoding='utf8')


def record(st, mode, subset, masked=False):
    rows = []
    for q in st.questions:
        if q['split'] != subset:
            continue
        text = mask(q['text']) if masked else q['text']
        k, score = st.rank(text, mode)[0]
        rows.append([q['id'], q['relevant'], k, score])
    return rows


def accepted(row, threshold):
    # Identical rule in both arms. Zero similarity always leads to abstention.
    _, gold, k, score = row
    return int((k if score > 0 and score >= threshold else None) == gold)


def compare(st, mode):
    if mode == 'lex':
        # Local Study instance. Suppress title, but preserve the original body.
        for d in st.docs.values():
            d['title'] = ''
    return {'validation': record(st, mode, 'validation'), 'raw': record(st, mode, 'test'),
            'masked': record(st, mode, 'test', True)}


def train_all():
    from train import train
    result = {'lex': compare(Study(), 'lex')}
    ref = read(ROOT/'seeds.json')
    for method in METHODS:
        result[method] = {}
        for seed in SEEDS:
            with tempfile.TemporaryDirectory() as tmp:
                model = train(Path(tmp), seed, method)
            st = Study(model)
            result[method][str(seed)] = compare(st, 'dense')
            if method == 'previous':
                if seed == 42:
                    assert model['embeddings'] == Study().engine.emb
                for key, value in evaluate(st).items():
                    for part in ['raw', 'masked']:
                        assert value[part] == ref[str(seed)][key][part]
    return result


def evaluate_arm(scores, tuned=True):
    grid = [i/100 for i in range(71)] if tuned else [0]
    best, t = max((sum(accepted(r, x) for r in scores['validation']), x) for x in grid)
    out = {'threshold': t, 'val': best}
    for part in ('raw', 'masked'):
        out[part] = [accepted(r, t) for r in scores[part]]
    return out


def bootstrap(arms, ids, left, right, part):
    # Unit: concept (two test questions). Hold the two zero-vector controls fixed.
    # Average correctness over initializations before resampling paired differences.
    by_key = {}
    controls = []
    for i, (_, key, *_) in enumerate(ids):
        diff = (statistics.mean(row[part][i] for row in arms[left]) -
                statistics.mean(row[part][i] for row in arms[right]))
        if key is None:
            controls.append(diff)
        else:
            by_key.setdefault(key, []).append(diff)
    assert len(controls)==2 and len(by_key)==12 and all(len(v)==2 for v in by_key.values())
    groups = [sum(v) for v in by_key.values()]
    rng = random.Random(2026)
    def pct(v):
        return 100 * (sum(controls) + sum(v)) / len(ids)
    draws = sorted(pct(rng.choices(groups, k=12)) for _ in range(10000))
    return [round(v, 4) for v in (pct(groups), draws[249], draws[9749])]


def summarize(scores, tuned):
    arms = {'lex': [evaluate_arm(scores['lex'], tuned)]}
    for key in METHODS:
        arms[key] = []
        for seed in SEEDS:
            trial = scores[key][str(seed)]
            for field in ['raw', 'validation', 'masked']:
                assert [r[:2] for r in trial[field]] == [r[:2] for r in scores['lex'][field]]
            arms[key].append(evaluate_arm(trial, tuned))
    report = {}
    for key, runs in arms.items():
        report[key] = {'thresholds': [r['threshold'] for r in runs]}
        for part in ('raw', 'masked'):
            counts = [sum(r[part]) for r in runs]
            rates = [x*100/26 for x in counts]
            report[key][part] = dict(counts=counts, mean=statistics.mean(rates),
                                      sd=statistics.stdev(rates) if len(rates)>1 else None)
    for x,y in [('previous','lex'),('topic','previous'),('random','previous')]:
        report[x+'-'+y] = {p:bootstrap(arms, scores['lex']['raw'], x, y, p) for p in ('raw','masked')}
    return report


def classify(gold, pred):
    if pred is None:
        return 'refusal' if gold is None else 'miss'
    return 'correct' if pred == gold else 'wrong'


def counts(pairs):
    c = Counter(classify(g, p) for g,p in pairs)
    return [c[k] for k in ('correct','refusal','wrong','miss')]


def probe(st):
    items = []
    def add(group, x, gold):
        ts = tokens(x)
        coverage = sum(w in st.engine.emb for w in ts)/max(1,len(ts))
        ans = st.query(x,'proto',.4)
        items.append(dict(group=group, question=x, gold=gold, coverage=coverage,
                          score=ans['score'], citation=ans['citation']))
    for q in st.questions:
        if q['split']=='test':
            add('original', q['text'], q['relevant'])
    for key, (_,yes,no) in CASES.items():
        title=st.docs[key]['title']
        a,b=f'{title} ni nini?',f'Kozi ya {title} inaanza lini?'
        assert st.engine.encode(a) == st.engine.encode(b)
        add('definition',a,key)
        add('schedule',b,None)
        add('new_in',yes,key)
        add('new_out',no,None)
    assert len({r['question'] for r in items})==len(items)==74
    sweep={}
    for threshold in (0, .25, .3, .4, .45, .5, .55, .6, .7, .8, 1):
        sweep[str(threshold)] = {
            group:counts((r['gold'], r['citation'] if r['coverage'] >= threshold else None)
                         for r in items if r['group']==group)
            for group in ('original','definition','schedule','new_in','new_out')}
    return dict(rows=items, sweep=sweep)


def retrieval_checks(st):
    groups={}
    for split in ('validation','test'):
        groups[split]={}
        for t in (.2,.3,.4,.5,.6,.7):
            groups[split][str(t)]=counts((r['gold'],r['citation']) for r in st.run(split,'proto',t,.5,'astar'))
    for penalty in (0,.1,.2,.3,.4):
        visits, outcomes = [], []
        for q in st.questions:
            if q['split']!='test':
                continue
            ranking=st.rank(q['text'],'proto')
            a=st.search(ranking,'astar',penalty)
            b=st.search(ranking,'bfs',penalty)
            assert a[:2]==b[:2]
            visits.append([len(ranking),len(a[2]),len(b[2])])
            outcomes.append((q['relevant'],a[0] if dict(ranking)[a[0]]>=.4 else None))
        groups['penalty_'+str(penalty)] = dict(counts=counts(outcomes),
                                                averages=list(map(statistics.mean,zip(*visits))))
    return groups


def heldout(st):
    result=[]
    training={x[field] for x in st.docs.values() for field in ('claim','text')}
    for k,(sent,_,_) in CASES.items():
        assert sent not in training
        body=st.docs[k]['text']
        checks=[fun(sent,body) for fun in (st.engine.check,st.engine.review_sentences)]
        result.append(dict(id=k,reference=body,paraphrase=sent,flags=[x['issues'] for x in checks]))
    return result


def audit_sensitivity():
    """One-at-a-time perturbations on the archived, constructed test cases."""
    st=Study()
    rows=read(ROOT/'audit.json')
    grid=[(.25,.65,.12),(.15,.65,.12),(.35,.65,.12),(.25,.55,.12),
          (.25,.75,.12),(.25,.65,.06),(.25,.65,.18)]
    result=[]
    for cutoff,nearest,gap in grid:
        st.engine.model['fact_threshold']=cutoff
        flags=Counter()
        for row in rows:
            check=st.engine.review_sentences(row['claim'],st.docs[row['key']]['text'],nearest,gap)
            hit=bool(check['issues'])
            if (cutoff,nearest,gap)==grid[0]:
                assert hit==row['enhanced']
            flags[row['kind']]+=int(hit)
        result.append(dict(parameters=[cutoff,nearest,gap],flags=dict(flags)))
    return result


def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--train',action='store_true')
    args=parser.parse_args()
    scores=train_all() if args.train else read(SCORES)
    assert compare(Study(),'lex')==scores['lex']
    assert compare(Study(),'dense')==scores['previous']['42']
    st=Study()
    report={'tuned':summarize(scores,True),'positive':summarize(scores,False),
            'order':['correct citation','correct refusal','wrong citation','false refusal'],
            'probe':probe(st),'retrieval':retrieval_checks(st),'heldout':heldout(st)}
    report['audit_sensitivity']=audit_sensitivity()
    if args.train:
        save(SCORES,scores)
    save(OUTPUT,report)
    print(report['tuned'])
    print('See', OUTPUT)


if __name__=='__main__':
    main()
