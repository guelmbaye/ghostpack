"""Independent deterministic baseline for the human shipment scenario.

No imports of gp or human_gate. This is NOT an independent competitor product.
Inputs are manually transcribed YES/NO/BLANK; results are compared fairly with
GHOSTPACK after the same observations are extracted.
"""
import csv
import json
import argparse
from pathlib import Path

MARKS = {'YES','NO','BLANK'}

def single(value, predecessor=True):
    if value=='BLANK': return 'NOT_RECORDED'
    if value=='NO': return 'REJECTED'
    return 'DONE' if predecessor else 'BLOCKED'


def decide(a1,a2,b2,b3):
    vals=[a1,a2,b2,b3]
    if any(v not in MARKS for v in vals): raise ValueError('invalid mark')
    t1=single(a1)
    if {'YES','NO'}=={a2,b2}: t2='CONFLICT'
    elif 'NO' in (a2,b2): t2='REJECTED'
    elif 'BLANK' in (a2,b2): t2='NOT_RECORDED'
    else: t2=single('YES',t1=='DONE')
    t3=single(b3,t2=='DONE')
    return {'T01':t1,'T02':t2,'T03':t3}


def from_csv(csv_path):
    with open(csv_path,newline='',encoding='utf-8') as f: rows=list(csv.DictReader(f))
    values={}
    for row in rows:
        key=(row['page'],row['task'])
        if key in values: raise ValueError(f'duplicate transcription {key}')
        values[key]=row['mark'].upper()
    required=[('A','T01'),('A','T02'),('B','T02'),('B','T03')]
    if set(values)!=set(required): raise ValueError('missing or extra transcribed observations')
    return decide(*(values[k] for k in required))


def main():
    p=argparse.ArgumentParser(); p.add_argument('csv'); a=p.parse_args()
    states=from_csv(a.csv)
    print(json.dumps({'states':states,'dispatch_allowed':states['T03']=='DONE','baseline':'Manual transcription + independent rules oracle'},indent=2))
if __name__=='__main__':main()
