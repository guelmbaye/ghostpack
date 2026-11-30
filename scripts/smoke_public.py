#!/usr/bin/env python3
"""GHOSTPACK Gate 2: read-only public smoke test. Python stdlib only.

Usage: python scripts/smoke_public.py https://your-demo.example
No images or data are sent by this script.
"""
import json
import sys
import urllib.error
import urllib.parse
import urllib.request


def main(argv):
    if len(argv) != 2:
        print('USAGE: python scripts/smoke_public.py https://your-demo.example')
        return 2
    base = argv[1].rstrip('/')
    parsed = urllib.parse.urlsplit(base)
    if parsed.scheme not in ('https', 'http') or not parsed.netloc:
        print('FAIL: invalid URL')
        return 2
    if parsed.scheme != 'https' and parsed.hostname not in ('localhost', '127.0.0.1'):
        print('FAIL: public URL must use HTTPS')
        return 2

    errors = []

    def fetch(path, json_only=True):
        req = urllib.request.Request(base + path, headers={'User-Agent': 'GHOSTPACK-Gate2-Smoke/1.0', 'Accept': 'application/json' if json_only else 'text/html'})
        try:
            with urllib.request.urlopen(req, timeout=20) as response:
                data = response.read(1_000_001)
                if len(data) > 1_000_000:
                    raise ValueError('response too large')
                return (response.status, json.loads(data) if json_only else data.decode('utf-8', errors='replace'))
        except Exception as exc:
            errors.append(f'{path}: {type(exc).__name__}: {exc}')
            return (None, {})

    _, html = fetch('/', json_only=False)
    if not isinstance(html, str) or 'GHOSTPACK' not in html.upper():
        errors.append('/ must render GHOSTPACK UI')
    _, health = fetch('/api/health')
    if health.get('status') != 'ok' or health.get('demo_only') is not True:
        errors.append('health must report status=ok and demo_only=true')
    _, bad = fetch('/api/demo/conflict')
    if bad.get('status') != 'DISPATCH_BLOCKED' or bad.get('states', {}).get('T02') != 'CONFLICT' or bad.get('states', {}).get('T03') != 'BLOCKED' or bad.get('demo_only') is not True:
        errors.append('conflict scenario mismatch')
    _, clean = fetch('/api/demo/clean')
    if clean.get('status') != 'DISPATCH_ALLOWED' or clean.get('states', {}).get('T03') != 'DONE' or clean.get('demo_only') is not True:
        errors.append('clean scenario mismatch')
    print(f'GHOSTPACK public smoke: {base}')
    for name, value in [('UI','GHOSTPACK' in html.upper() if isinstance(html,str) else False),('health',health.get('status')=='ok'),('conflict',bad.get('status')=='DISPATCH_BLOCKED'),('clean',clean.get('status')=='DISPATCH_ALLOWED')]:
        print(f'  {name}: {"PASS" if value else "FAIL"}')
    if errors:
        print('FAIL:')
        for err in errors:
            print(' -', err)
        return 1
    print('PASS — read-only public smoke check (not a security audit)')
    return 0


if __name__ == '__main__':
    sys.exit(main(sys.argv))
