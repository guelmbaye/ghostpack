"""Gate 0C: evidence recorder for manual transcription vs paper-photo recovery.

B0 is a human-transcribed CSV + independent rules oracle. This is NOT a
benchmark against ODK-X or qr-backup. Manual timing is user-supplied stopwatch
observations; automatic compute timing does NOT include camera or setup time.
"""
from __future__ import annotations

import argparse
import hashlib
import json
import time
from datetime import datetime, timezone
from pathlib import Path

import human_gate
import oracle_shipment


def digest(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def compare(
    a: Path, b: Path, manual_csv: Path, *,
    ghost_total_seconds: float | None = None,
    manual_total_seconds: float | None = None,
    ghost_steps: int | None = None,
    manual_steps: int | None = None,
    expected_case: str | None = None,
) -> dict:
    for path in (a, b, manual_csv):
        if not path.is_file():
            raise ValueError(f'missing input: {path}')
    for name, value in [('ghost_total_seconds', ghost_total_seconds), ('manual_total_seconds', manual_total_seconds)]:
        if value is not None and value <= 0:
            raise ValueError(f'{name} must be positive')
    for name, value in [('ghost_steps', ghost_steps), ('manual_steps', manual_steps)]:
        if value is not None and value < 0:
            raise ValueError(f'{name} must be >= 0')

    t0 = time.perf_counter()
    gp = human_gate.recover_images([a, b])
    compute_time = time.perf_counter()-t0
    oracle = oracle_shipment.from_csv(manual_csv)
    same = gp['states'] == oracle
    case_match = expected_case is None or gp['case'] == expected_case
    rejected = gp['reference_output']['rejected_images']
    valid_auto = case_match and not rejected and all(state in ('DONE', 'CONFLICT', 'BLOCKED', 'REJECTED', 'NOT_RECORDED', 'UNKNOWN_MISSING', 'UNCERTAIN') for state in gp['states'].values())
    output = {
        'protocol': 'GHOSTPACK-G0C-v1', 'timestamp_utc': datetime.now(timezone.utc).isoformat(),
        'inputs': {
            'A': {'path': str(a), 'sha256': digest(a)},
            'B': {'path': str(b), 'sha256': digest(b)},
            'manual_csv': {'path': str(manual_csv), 'sha256': digest(manual_csv)},
        },
        'expected_case': expected_case, 'actual_case': gp['case'],
        'same_sources': 'Photos and manual transcription of their physical paper observations; operator must attest',
        'automatic': {
            'states': gp['states'], 'status': gp['status'], 'reason': gp['reason'],
            'compute_only_seconds': round(compute_time, 4),
            'operator_total_seconds': ghost_total_seconds,
            'operator_manual_steps': ghost_steps,
            'valid_decode': valid_auto,
            'rejected_images': rejected,
        },
        'manual_B0': {
            'states': oracle, 'status': 'DISPATCH_ALLOWED' if oracle['T03']=='DONE' else 'DISPATCH_BLOCKED',
            'operator_total_seconds': manual_total_seconds,
            'operator_manual_steps': manual_steps,
            'operator_transcription_independently_verified': False,
        },
        'same_outcome': same,
        'time_comparison_valid': ghost_total_seconds is not None and manual_total_seconds is not None,
        'step_comparison_valid': ghost_steps is not None and manual_steps is not None,
        'time_reduction_percent': None,
        'step_reduction_percent': None,
        'integrated_competitor_B1': 'NOT_RUN',
        'physical_origin_independently_verified': False,
        'competitive_advantage_proven': False,
    }
    if output['time_comparison_valid']:
        output['time_reduction_percent']=round(100*(manual_total_seconds-ghost_total_seconds)/manual_total_seconds,2)
    if output['step_comparison_valid'] and manual_steps:
        output['step_reduction_percent']=round(100*(manual_steps-ghost_steps)/manual_steps,2)
    output['passed']=same and valid_auto
    return output


def main() -> int:
    p=argparse.ArgumentParser(description='G0C honest B0 manual baseline vs photo recovery evidence')
    p.add_argument('--a',type=Path,required=True)
    p.add_argument('--b',type=Path,required=True)
    p.add_argument('--manual-csv',type=Path,required=True)
    p.add_argument('--expected-case')
    p.add_argument('--ghost-total-seconds',type=float, help='Stopwatch from photo acquisition through final decision, NOT compute-only')
    p.add_argument('--manual-total-seconds',type=float, help='Stopwatch from looking at paper to completed manual decision')
    p.add_argument('--ghost-steps',type=int)
    p.add_argument('--manual-steps',type=int)
    p.add_argument('--out',type=Path,default=Path('evidence/gate0c-comparison.json'))
    a=p.parse_args()
    try:
        result=compare(a.a,a.b,a.manual_csv,
            ghost_total_seconds=a.ghost_total_seconds, manual_total_seconds=a.manual_total_seconds,
            ghost_steps=a.ghost_steps, manual_steps=a.manual_steps, expected_case=a.expected_case)
    except (ValueError,KeyError,TypeError,OSError,Exception) as err:
        p.exit(2,f'COMPARISON REFUSED: {type(err).__name__}: {err}\n')
    a.out.parent.mkdir(parents=True,exist_ok=True)
    a.out.write_text(json.dumps(result,indent=2,ensure_ascii=False)+'\n',encoding='utf-8')
    print(json.dumps({k: result[k] for k in ('passed','same_outcome','time_comparison_valid','time_reduction_percent','step_comparison_valid','step_reduction_percent','integrated_competitor_B1','competitive_advantage_proven')},indent=2))
    return 0 if result['passed'] else 1

if __name__=='__main__':
    raise SystemExit(main())
