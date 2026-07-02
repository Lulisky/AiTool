"""Prompt templates and helpers"""

def codegen_prompt(task_description, context_passages):
    ctx = "\n---\n".join(context_passages)
    prompt = f"""
You are an expert embedded systems engineer. Use the following context from datasheets and code to propose small, safe source code patches to address the task.
Context:
{ctx}

Task: {task_description}

Produce a JSON object with a top-level key 'patches' which is a list of objects with fields:
- file: path relative to repo
- patch: unified diff text to apply
- explain: short explanation of the change
- risk: brief risk assessment

Only output valid JSON.
"""
    return prompt
