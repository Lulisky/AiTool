"""Generate patches by prompting LLM with context and formatting JSON output into patch files"""
import os
import json
from .prompt_library import codegen_prompt
from .openai_client import OpenAIClient


def propose_patches(task_description, context_passages, client: OpenAIClient=None, out_dir='patches'):
    client = client or OpenAIClient()
    prompt = codegen_prompt(task_description, context_passages)
    messages = [{"role":"system","content":"You are an expert embedded firmware engineer."},{"role":"user","content":prompt}]
    resp = client.chat(messages, max_tokens=1200)
    # Expect JSON output; attempt to parse
    try:
        data = json.loads(resp)
    except Exception:
        # Try to extract JSON substring
        import re
        m = re.search(r"\{.*\}", resp, re.S)
        if m:
            data = json.loads(m.group(0))
        else:
            raise
    patches = []
    os.makedirs(out_dir, exist_ok=True)
    for i, p in enumerate(data.get('patches', [])):
        fname = p.get('file', f'patch_{i}.diff')
        patchtext = p.get('patch', '')
        outpath = os.path.join(out_dir, fname if fname.endswith('.diff') else f'{fname}.diff')
        with open(outpath, 'w', encoding='utf-8') as fh:
            fh.write(patchtext)
        patches.append(outpath)
    return patches
