"""Prepare blinded review sheets as UTF-8 TSV. Never overwrite annotations."""
import csv,random,json
from study import ROOT

def main():
    data=json.loads((ROOT/'study.json').read_text(encoding="utf8"))
    rows=[]
    for mode in ['lex_flat','dense_flat','proto_astar','unique_astar']:
        rows.extend((mode,x) for x in data[mode]['traces'])
    random.Random(23).shuffle(rows)
    folder=ROOT/"review"
    folder.mkdir(exist_ok=True)
    with (folder/'sheet.tsv').open('x',encoding='utf-8-sig',newline='') as a,(folder/'key.tsv').open('x',encoding='utf-8-sig',newline='') as b:
        sheet=csv.writer(a,delimiter='\t')
        key=csv.writer(b,delimiter='\t')
        sheet.writerow(['序号','问题','返回内容','引用切题','证据充分','拒答合理','备注'])
        key.writerow(['序号','方法','题号','参考文档','返回文档'])
        for i,(mode,row) in enumerate(rows,1):
            sheet.writerow([i,row['text'],row['answer'],'','','',''])
            key.writerow([i,mode,row['id'],row['gold'],row['citation']])
if __name__=="__main__":
    main()
