"""Run each seed independently in a temporary directory, leaving shipped weights intact."""
import tempfile,subprocess,sys,json,shutil
from study import Study,evaluate,ROOT
def main():
    output={}
    for seed in [42,43,44,45,46]:
        with tempfile.TemporaryDirectory() as tmp:
            for f in ['train.py','engine.py','seed_data.py','study.py']:
                shutil.copy2(ROOT/f,tmp)
            subprocess.run([sys.executable,'train.py',str(seed)],cwd=tmp,check=True)
            model=json.loads((__import__('pathlib').Path(tmp)/'encoder.json').read_text())
            if seed==42:
                assert model['embeddings']==json.loads((ROOT/'encoder.json').read_text())['embeddings']
            data=evaluate(Study(model))
            output[seed]={k:{x:y for x,y in v.items() if x not in ['traces','masked_traces']} for k,v in data.items()}
            print(seed,[(k,v['raw']['correct'],v['masked']['correct']) for k,v in data.items()],flush=True)
    (ROOT/'seeds.json').write_text(json.dumps(output,indent=2),encoding='utf8')
if __name__=='__main__':main()
