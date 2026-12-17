"""Standalone diagnostic for the paper. Place beside the CourseEvidence folder."""
from pathlib import Path
import sys, json
root = Path(__file__).resolve().parent
sys.path.insert(0, str(root / "CourseEvidence"))
from study import Study
from engine import tokens

s = Study()
assert s.engine.model["seed"] == 42
queries = [(q["text"], q["relevant"], "原题") for q in s.questions if q["split"] == "test"]
for k, doc in s.docs.items():
    if doc["quality"] != 1:
        continue
    title = doc["title"]
    definition = f"{title} ni nini?"
    schedule = f"Kozi ya {title} inaanza lini?"
    assert s.engine.encode(definition) == s.engine.encode(schedule)
    queries += [(definition,k,"定义"), (schedule,None,"开课时间")]

def score(q,ref,kind):
    ts = tokens(q)
    ratio = sum(t in s.engine.emb for t in ts) / max(1,len(ts))
    reply = s.query(q,"proto",.4)
    pred = reply["citation"]
    return dict(question=q,kind=kind,gold=ref,similarity=reply["score"],coverage=ratio,
                original=pred,filtered=pred if ratio >= .5 else None)

rows = [score(*item) for item in queries]
for kind in ["原题","定义","开课时间"]:
    subset=[row for row in rows if row["kind"]==kind]
    for method in ["original","filtered"]:
        correct=sum(row["gold"]==row[method] for row in subset)
        wrong=sum(row[method] is not None and row[method]!=row["gold"] for row in subset)
        missing=sum(row[method] is None and row["gold"] is not None for row in subset)
        print(kind,method,"correct",correct,"wrong citation",wrong,"false refusal",missing)
        assert correct + wrong + missing == len(subset)
(root/"probe.json").write_text(json.dumps(rows,ensure_ascii=False,indent=2),encoding="utf-8")
