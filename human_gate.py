"""GHOSTPACK Gate 0H: human-readable shipment recovery proof.

Disposable independent reference, NOT a Kiro hackathon submission.
Paper carries the manifest and filled marks; recovery does not need the generator.
"""
import argparse
import json
from pathlib import Path
import gp

CASE_STATES = {
    'A': {'A': {'T01': [0], 'T02': [0]}, 'B': {'T02': [0], 'T03': [0]}, 'C': {}},
    'B': {'A': {'T01': [0], 'T02': [0]}, 'B': {'T02': [1], 'T03': [0]}, 'C': {}},
    'A_prime': {'A': {'T01': [0], 'T02': [0]}, 'B': {'T02': [0], 'T03': [0]}, 'C': {}},
}


def shipment_model(case='ORD-1042'):
    return {
        'v': 1,
        'case': case,
        'scenario': 'SHIPMENT_OUTAGE',
        'tasks': [
            {'id': 'T01', 'label': 'Order packed', 'deps': []},
            {'id': 'T02', 'label': 'Stock available', 'deps': ['T01']},
            {'id': 'T03', 'label': 'Dispatch approved', 'deps': ['T02']},
        ],
        'pages': {'A': ['T01', 'T02'], 'B': ['T02', 'T03'], 'C': []},
        'warning': 'Training simulation only. No real shipments may be released by this prototype.',
    }


def generate_kit(folder, case, marks=None):
    folder = Path(folder)
    folder.mkdir(parents=True, exist_ok=True)
    manifest = shipment_model(case)
    for page, packet in gp.packets(manifest).items():
        gp.draw_page(manifest, page, packet, (marks or {}).get(page, {})).save(folder / f'{page}.png')
    return manifest


def build_fixtures(folder):
    root = Path(folder)
    for key in ('A', 'B', 'A_prime'):
        case = {'A':'ORD-1042-BASE', 'B':'ORD-1042-CONFLICT', 'A_prime':'ORD-1042-RESTORED'}[key]
        generate_kit(root / key / 'blank', case)
        generate_kit(root / key / 'filled_synthetic', case, CASE_STATES[key])
    return root


def recover_images(images):
    report = gp.recover(images)
    if report['manifest'].get('scenario') != 'SHIPMENT_OUTAGE':
        raise ValueError('not a shipment-outage kit')
    s = report['states']
    status = 'DISPATCH_ALLOWED' if s['T03']['state'] == 'DONE' else 'DISPATCH_BLOCKED'
    reason = ('STOCK_CONFLICT' if s['T02']['state'] == 'CONFLICT'
              else 'MISSING_PAPER_OBSERVATION' if 'UNKNOWN_MISSING' in [x['state'] for x in s.values()]
              else 'UNVERIFIED_OR_REJECTED') if status == 'DISPATCH_BLOCKED' else 'VERIFIED_CHAIN'
    return {
        'case': report['manifest']['case'],
        'status': status,
        'reason': reason,
        'states': {tid: value['state'] for tid, value in s.items()},
        'source_pages': report['received_pages'],
        'missing_pages': report['missing_pages'],
        'integrity': report['integrity'],
        'reference_output': report,
        'warning': 'Synthetic training proof; no real dispatch authorization.',
    }


def main():
    parser=argparse.ArgumentParser(description='GHOSTPACK Gate 0H shipment recovery reference')
    commands=parser.add_subparsers(dest='action',required=True)
    gen=commands.add_parser('generate'); gen.add_argument('folder'); gen.add_argument('--case',default='ORD-1042'); gen.add_argument('--demo',choices=['A','B','A_prime'])
    fixtures=commands.add_parser('fixtures'); fixtures.add_argument('folder',nargs='?',default='fixtures/shipment')
    rec=commands.add_parser('recover'); rec.add_argument('images',nargs='+'); rec.add_argument('--out')
    args=parser.parse_args()
    if args.action=='generate':
        generate_kit(args.folder,args.case,CASE_STATES[args.demo] if args.demo else None)
        print(f'Generated printable pages: {args.folder}')
    elif args.action=='fixtures':
        print(f'Built synthetic scenarios in {build_fixtures(args.folder)}')
    else:
        try:
            r=recover_images(args.images)
        except (ValueError,KeyError,TypeError,gp.zlib.error) as err:
            parser.exit(2,f'RECOVERY REFUSED: {err}\n')
        data=json.dumps(r,ensure_ascii=False,indent=2)
        print(data)
        if args.out: Path(args.out).write_text(data+'\n',encoding='utf-8')

if __name__=='__main__':main()
