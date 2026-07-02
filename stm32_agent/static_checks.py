"""Static checks wrapper: clang-tidy, cppcheck (if installed)"""
import subprocess
import json


def run_checks(path):
    results = {'clang-tidy': None, 'cppcheck': None}
    # clang-tidy (best-effort)
    try:
        r = subprocess.run(['clang-tidy', path, '--'], capture_output=True, text=True, check=False)
        results['clang-tidy'] = r.stdout + '\n' + r.stderr
    except FileNotFoundError:
        results['clang-tidy'] = 'clang-tidy not found'
    # cppcheck
    try:
        r = subprocess.run(['cppcheck', '--enable=all', path], capture_output=True, text=True, check=False)
        results['cppcheck'] = r.stdout + '\n' + r.stderr
    except FileNotFoundError:
        results['cppcheck'] = 'cppcheck not found'
    return json.dumps(results, ensure_ascii=False, indent=2)
