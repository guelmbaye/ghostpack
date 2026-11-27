"""GHOSTPACK Gate 0P: auditable paper-photo verification, without success inflation.

Run from the Gate 0H project folder after copying this file beside gp.py and
human_gate.py. The process uses only supplied image files for reconstruction;
it does NOT read the original scenario model nor generate a paper kit.

This is a training prototype, not a dispatch authorization system.
"""
from __future__ import annotations

import argparse
import hashlib
import json
import sys
import time
from datetime import datetime, timezone
from pathlib import Path

import cv2
import human_gate
import oracle_shipment

EXPECTED = {
    'AB': {'T01': 'DONE', 'T02': 'CONFLICT', 'T03': 'BLOCKED'},
    'AC': {'T01': 'DONE', 'T02': 'UNKNOWN_MISSING', 'T03': 'UNKNOWN_MISSING'},
}


def fingerprint(path: Path) -> dict:
    if not path.is_file():
        raise FileNotFoundError(str(path))
    raw = path.read_bytes()
    # Metadata is captured solely as evidence; no OCR or transformation.
    im = cv2.imread(str(path), cv2.IMREAD_UNCHANGED)
    return {
        'file': str(path), 'sha256': hashlib.sha256(raw).hexdigest(),
        'bytes': len(raw),
        'pixels': [int(im.shape[1]), int(im.shape[0])] if im is not None else None,
    }


def scenario(label: str, paths: list[Path], expected: dict | None = None, expected_case: str | None = None) -> dict:
    t0 = time.perf_counter()
    try:
        result = human_gate.recover_images(paths)
        elapsed = round(time.perf_counter() - t0, 4)
        assert_same_case = expected_case is None or result['case'] == expected_case
        observed = result['states']
        expected_ok = expected is None or observed == expected
        rejected = result['reference_output']['rejected_images']
        checks = {
            'expected_states_match': expected_ok,
            'status_blocked': result['status'] == 'DISPATCH_BLOCKED',
            'no_rejected_images': len(rejected) == 0,
            'expected_case_match': assert_same_case,
            'integrity_hash_match_only': result['integrity'] == 'HASH_MATCH_NOT_AUTHENTICATED',
        }
        return {
            'label': label, 'input_files': [str(x) for x in paths],
            'elapsed_compute_seconds': elapsed,
            'status': result['status'], 'reason': result['reason'],
            'states': observed, 'case': result['case'],
            'received_pages': result['source_pages'], 'missing_pages': result['missing_pages'],
            'rejected_images': rejected, 'integrity': result['integrity'],
            'checks': checks, 'passed': all(checks.values()),
        }
    except Exception as exc:
        return {
            'label': label, 'input_files': [str(x) for x in paths],
            'elapsed_compute_seconds': round(time.perf_counter() - t0, 4),
            'passed': False, 'error': f'{type(exc).__name__}: {exc}',
        }


def run(a: Path, b: Path, c: Path | None = None,
        manual_csv: Path | None = None,
        capture_source: str = 'UNDECLARED',
        operator_offline_attestation: bool = False,
        expected_case: str | None = 'ORD-1042-CONFLICT') -> dict:
    inputs = {'A': a, 'B': b}
    if c is not None:
        inputs['C'] = c
    report = {
        'protocol': 'GHOSTPACK-G0P-v1',
        'created_utc': datetime.now(timezone.utc).isoformat(),
        'capture_source': capture_source,
        'operator_offline_attestation': operator_offline_attestation,
        'offline_independently_verified': False,
        'inputs': {k: fingerprint(v) for k, v in inputs.items()},
        'expected_case': expected_case,
        'scenarios': {},
        'baseline': {'status': 'NOT_RUN'},
        'speed_advantage_proven': False,
        'competitor_integrated_benchmark': 'NOT_RUN',
        'independent_human_comprehension': 'NOT_RUN',
        'physical_validation': 'NOT_VERIFIED',
        'ready_for_gate1': False,
        'warnings': [
            'Do not use this prototype to authorize real shipments.',
            'SHA-256 is not an authenticated signature.',
            'Compute time excludes photographing, collecting, installing and correcting scans.',
            'Synthetic fixtures cannot establish physical paper-camera reliability.',
        ],
    }
    result = report['scenarios']
    result['AB_conflict'] = scenario('AB_conflict', [a, b], EXPECTED['AB'], expected_case)
    result['ABB_duplicate'] = scenario('ABB_duplicate', [a, b, b], EXPECTED['AB'], expected_case)
    if c is not None:
        result['AC_missing_marked_page'] = scenario('AC_missing_marked_page', [a, c], EXPECTED['AC'], expected_case)
        result['ABC_complete'] = scenario('ABC_complete', [a, b, c], EXPECTED['AB'], expected_case)
    else:
        result['AC_missing_marked_page'] = {'passed': False, 'status': 'NOT_RUN', 'reason': 'No C image supplied'}
        result['ABC_complete'] = {'passed': False, 'status': 'NOT_RUN', 'reason': 'No C image supplied'}

    if manual_csv is not None:
        try:
            states = oracle_shipment.from_csv(manual_csv)
            report['baseline'] = {
                'status': 'RULES_ORACLE_PARITY_ONLY',
                'file': str(manual_csv),
                'sha256': hashlib.sha256(manual_csv.read_bytes()).hexdigest(),
                'states': states,
                'matches_AB': states == result['AB_conflict'].get('states'),
                'time_comparison_performed': False,
                'observed_manually_transcribed': 'UNVERIFIED_BY_RUNNER',
            }
        except Exception as exc:
            report['baseline'] = {'status': 'ERROR', 'error': f'{type(exc).__name__}: {exc}'}
    if capture_source == 'PHYSICAL_PAPER_CAMERA':
        # Only operator attestation: the tool cannot verify origin or offline state.
        report['physical_validation'] = 'OPERATOR_CLAIMED' if operator_offline_attestation else 'PHOTO_ORIGIN_UNVERIFIED'
    else:
        report['physical_validation'] = 'NOT_RUN' if capture_source == 'SYNTHETIC' else 'ORIGIN_UNDECLARED'
    report['all_protocol_scenarios_passed'] = all(r.get('passed', False) for r in result.values())
    # By design, no self-certified passing physical/commercial GO from test execution.
    return report


def main() -> int:
    p = argparse.ArgumentParser(description='GHOSTPACK Gate 0P physical-photo evidence recorder')
    p.add_argument('--a', required=True, type=Path, help='Original photo of printed sheet A')
    p.add_argument('--b', required=True, type=Path, help='Original photo of printed sheet B')
    p.add_argument('--c', type=Path, help='Original photo of redundancy sheet C; required for all tests')
    p.add_argument('--manual-csv', type=Path, help='Independent human transcription of four observed cells')
    p.add_argument('--capture-source', choices=['PHYSICAL_PAPER_CAMERA','SYNTHETIC','UNDECLARED'], default='UNDECLARED')
    p.add_argument('--operator-offline-attestation', action='store_true', help='Operator affirms the network was disconnected; not independently verifiable')
    p.add_argument('--expected-case', default='ORD-1042-CONFLICT', help='Paper case identifier, not a source model')
    p.add_argument('--out', type=Path, default=Path('evidence/physical-gate.json'))
    args = p.parse_args()
    try:
        report = run(args.a, args.b, args.c, args.manual_csv, args.capture_source,
                     args.operator_offline_attestation, args.expected_case)
    except (FileNotFoundError, OSError, ValueError) as exc:
        p.exit(2, f'PRECHECK REFUSED: {exc}\n')
    args.out.parent.mkdir(parents=True, exist_ok=True)
    args.out.write_text(json.dumps(report, indent=2, ensure_ascii=False) + '\n', encoding='utf-8')
    summary = {
        'evidence_file': str(args.out),
        'scenarios': {k: {'passed': v.get('passed', False), 'status': v.get('status'), 'error': v.get('error')} for k, v in report['scenarios'].items()},
        'all_protocol_scenarios_passed': report['all_protocol_scenarios_passed'],
        'physical_validation': report['physical_validation'],
        'competitor_integrated_benchmark': 'NOT_RUN',
        'ready_for_gate1': False,
    }
    print(json.dumps(summary, indent=2, ensure_ascii=False))
    return 0 if report['all_protocol_scenarios_passed'] else 1


if __name__ == '__main__':
    sys.exit(main())
