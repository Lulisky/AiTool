"""Code analyzer using tree-sitter to extract simple profiles"""
import os
from tree_sitter import Language, Parser
import json

# Note: building language libs for tree-sitter requires generating a .so. For this MVP we attempt to use a prebuilt combined lib if available.
LIB_PATH = os.path.join(os.path.dirname(__file__), 'build', 'my-languages.so')


def ensure_parser_for_c():
    if not os.path.exists(LIB_PATH):
        # Not building languages in this sprint; fall back to a minimal heuristic parser
        return None
    Language.build_library(LIB_PATH, [])
    C_LANG = Language(LIB_PATH, 'c')
    p = Parser()
    p.set_language(C_LANG)
    return p


def analyze_path(root_path):
    """Scan the repo, collect C/C++ files, extract simple metrics"""
    stats = {'files': [], 'functions': [], 'includes': []}
    for dirpath, _, files in os.walk(root_path):
        for fn in files:
            if not fn.endswith(('.c', '.h', '.cpp', '.hpp')):
                continue
            pth = os.path.join(dirpath, fn)
            try:
                with open(pth, 'r', encoding='utf-8', errors='ignore') as fh:
                    src = fh.read()
            except Exception:
                continue
            # Simple heuristics: find includes and function signatures
            incs = []
            funcs = []
            for line in src.split('\n'):
                s = line.strip()
                if s.startswith('#include'):
                    incs.append(s)
                if '(' in s and s.endswith(')') and (';' not in s) and ('{' in src[src.find(s):src.find(s)+100] or s.endswith(')')):
                    # naive function signature match
                    funcs.append(s[:200])
            stats['files'].append(pth)
            stats['includes'].extend(incs)
            stats['functions'].extend(funcs)
    # dedupe and trim
    stats['includes'] = list(dict.fromkeys(stats['includes']))
    stats['functions'] = list(dict.fromkeys(stats['functions']))[:200]
    out = json.dumps(stats, ensure_ascii=False, indent=2)
    # also save to module-profile.json
    try:
        with open('module-profile.json', 'w', encoding='utf-8') as fh:
            fh.write(out)
    except Exception:
        pass
    return out
