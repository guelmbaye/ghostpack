#!/usr/bin/env python3
"""GHOSTPACK Git/public repository preflight. Does not modify files or Git history."""
import argparse
import pathlib
import subprocess
import sys


def run_git(root, *args):
    result = subprocess.run(['git', '-C', str(root), *args], capture_output=True, text=True)
    if result.returncode:
        raise RuntimeError(result.stderr.strip() or 'git failed')
    return result.stdout


def main():
    parser=argparse.ArgumentParser()
    parser.add_argument('--root', default='.')
    args=parser.parse_args()
    root=pathlib.Path(args.root).resolve()
    issues=[]; warnings=[]
    for file in ('.gitignore','README.md','LICENSE'):
        if not (root/file).is_file(): issues.append(f'Missing {file}')
    kiro=root/'.kiro'
    if not kiro.is_dir(): issues.append('Missing .kiro/ at repo root')
    else:
        for sub in ('specs','steering','hooks'):
            if not (kiro/sub).is_dir(): warnings.append(f'No .kiro/{sub}/ directory found')
    if not (root/'competition_app'/'main.py').is_file(): warnings.append('Expected competition_app/main.py missing (adapt if app entrypoint differs)')
    try:
        tracked=run_git(root, 'ls-files', '-z').split('\0')
        tracked=[x.replace('\\','/') for x in tracked if x]
        if not any(x.startswith('.kiro/') for x in tracked): issues.append('No tracked .kiro/ files')
        if 'LICENSE' not in tracked: issues.append('LICENSE not tracked')
        secret_files=[]
        for path in tracked:
            low=path.lower()
            if low == '.env' or (low.startswith('.env.') and low != '.env.example') or '/.env' in low or low.endswith(('.pem','.key','.p12','.pfx','.jks','.kdbx','.sqlite','.db')) or low.startswith(('physical/','physical_clean/','private/','uploads/')) or '/__pycache__/' in low or low.startswith('.venv/'):
                secret_files.append(path)
        if secret_files: issues.append('Potential private files tracked: '+', '.join(secret_files[:20]))
        if not any(x.startswith('competition_app/') for x in tracked): issues.append('No tracked competition_app/ source')
    except Exception as exc:
        issues.append(f'Git inspection failed: {exc}')
    print(f'GHOSTPACK Git preflight: {root}')
    for warn in warnings: print('WARN:',warn)
    for issue in issues: print('FAIL:',issue)
    if issues:
        print('FAILED — review repo before making public')
        return 1
    print('PASS — basic tracked-file checks; perform manual secret review before pushing')
    return 0


if __name__ == '__main__':
    sys.exit(main())
