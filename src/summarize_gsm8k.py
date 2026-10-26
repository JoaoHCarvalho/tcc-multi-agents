"""Gera CSV de resultados e médias por arquitetura, sem dependências externas."""
import argparse
import csv
import json
from collections import defaultdict
from pathlib import Path

FIELDS = ['architecture','question_id','status','correct','prediction','reference_answer','execution_time_seconds','input_tokens','output_tokens','total_tokens','llm_calls','messages_sent','error']

def main():
    p=argparse.ArgumentParser()
    p.add_argument('--input', type=Path, default=Path('results/gsm8k_results.jsonl'))
    p.add_argument('--output-dir', type=Path, default=Path('results'))
    args=p.parse_args()
    args.output_dir.mkdir(parents=True,exist_ok=True)
    records={}
    for line in args.input.read_text(encoding='utf-8').splitlines():
        if line.strip():
            item=json.loads(line)
            records[(item['architecture'],item['question_id'])]=item
    rows=[]
    for item in records.values():
        metrics=item.get('metrics',{})
        rows.append({**{k:item.get(k,'') for k in FIELDS},**{k:metrics.get(k,'') for k in FIELDS if k in ('execution_time_seconds','input_tokens','output_tokens','total_tokens','llm_calls','messages_sent')}})
    with (args.output_dir/'gsm8k_details.csv').open('w',encoding='utf-8-sig',newline='') as f:
        w=csv.DictWriter(f,fieldnames=FIELDS,extrasaction='ignore');w.writeheader();w.writerows(rows)
    groups=defaultdict(list)
    for item in records.values():
        if item['status']=='ok':groups[item['architecture']].append(item)
    summaries=[]
    for arch, items in groups.items():
        n=len(items)
        row={'architecture':arch,'completed':n,'accuracy_percent':round(100*sum(bool(i.get('correct')) for i in items)/n,2)}
        for key in ['execution_time_seconds','input_tokens','output_tokens','total_tokens','llm_calls','messages_sent']:
            values=[i.get('metrics',{}).get(key) for i in items]
            values=[v for v in values if isinstance(v,(int,float))]
            row['mean_'+key]=round(sum(values)/len(values),2) if values else ''
        summaries.append(row)
    if summaries:
        with (args.output_dir/'gsm8k_summary.csv').open('w',encoding='utf-8-sig',newline='') as f:
            w=csv.DictWriter(f,fieldnames=list(summaries[0]));w.writeheader();w.writerows(summaries)
    print(json.dumps(summaries,ensure_ascii=False,indent=2))

if __name__=='__main__':main()
