"""Gate 0H honest benchmark: independent post-extraction oracle + optical A/B/A'.

Does not run ODK-X, qr-backup, Interlace, or human-timed baseline.
"""
import itertools
import json
import sys
from pathlib import Path
import gp
import human_gate as human
import oracle_shipment as oracle


def verify(root):
    root=Path(root)
    human.build_fixtures(root/'shipment')
    errs=[]
    for case in itertools.product(('YES','NO','BLANK'),repeat=4):
        expected=oracle.decide(*case)
        read={'A':{(case[0],case[1],'BLANK')}, 'B':{(case[2],case[3],'BLANK')}}
        observed=gp.reconcile(human.shipment_model('BENCHMARK'),read)
        actual={k:v['state'] for k,v in observed.items()}
        if actual!=expected: errs.append({'input':case,'oracle':expected,'gp':actual})
    optical={}
    for key in ('A','B','A_prime'):
        d=root/'shipment'/key/'filled_synthetic'
        p=human.recover_images([d/'A.png',d/'B.png'])
        expected='DISPATCH_BLOCKED' if key=='B' else 'DISPATCH_ALLOWED'
        optical[key]={'status':p['status'],'reason':p['reason'],'states':p['states'],'passed':p['status']==expected}
        if not optical[key]['passed']: errs.append({'optical_scenario':key,'expected':expected,'actual':p['status']})
    folder=root/'shipment'/'B'/'filled_synthetic'
    lost=human.recover_images([folder/'A.png',folder/'C.png'])
    if lost['status']!='DISPATCH_BLOCKED' or lost['states']['T02']!='UNKNOWN_MISSING':
        errs.append({'lost_marked_page':lost['states']})
    one_page_refused=False
    try: human.recover_images([folder/'A.png'])
    except ValueError: one_page_refused=True
    if not one_page_refused:errs.append({'single_page':'incorrectly accepted'})
    result={
        'scenario':'shipment-human-gate',
        'oracle_cases':81,'oracle_disagreements':len([x for x in errs if 'input' in x]),
        'optical_cases':optical,
        'lost_marked_page':{'states':lost['states'],'status':lost['status']},
        'single_page_refused':one_page_refused,
        'errors':errs,'passed':not errs,
        'competitor_integrated_benchmark':'NOT_RUN',
        'physical_camera_validation':'NOT_RUN',
        'comprehension_user_test':'NOT_RUN',
        'competitive_advantage_proven':False,
    }
    (root/'evidence').mkdir(parents=True,exist_ok=True)
    (root/'evidence'/'benchmark.json').write_text(json.dumps(result,indent=2)+'\n',encoding='utf-8')
    print(json.dumps(result,indent=2))
    return 0 if not errs else 1

if __name__=='__main__':sys.exit(verify(Path(sys.argv[1]) if len(sys.argv)>1 else Path('.')))
