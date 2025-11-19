# Vanaras — LLM Prompt Templates

These concise templates follow the repository rules in `vanaras/llm/system_prompt.txt` (tool-calling: output ONLY JSON when a tool is required). Paths must be under `sandbox/` or `workspaces/`.

1) Planner prompt — produce a JSON plan

System (use repo `system_prompt.txt` rules)

User: "Create a JSON plan to accomplish this goal: 'Add a CLI that greets the user by name and logs to sandbox/log.txt'. Return only JSON with keys: `goal`, `steps` where `steps` is an array of {id,type,tool,desc}."

Expected JSON example:

{
  "goal": "Add a CLI that greets the user by name and logs to sandbox/log.txt",
  "steps": [
    {"id":"s1","type":"code","tool":"write_file","desc":"create sandbox/cli.py with content: \"#!/usr/bin/env python\\nimport sys\\nname = sys.argv[1] if len(sys.argv)>1 else 'world'\\nprint(f'hello {name}')\\nopen('sandbox/log.txt','a').write(f'ran {name}\\n')\""},
    {"id":"s2","type":"code","tool":"read_file","desc":"read sandbox/cli.py to verify content"}
  ]
}

2) Direct tool-call prompt — single tool invocation (tool-only JSON required)

User: "Create `sandbox/notes.txt` with the content 'remember to review tests'. If a tool is required, output ONLY the JSON tool call."

Expected output (exact JSON):

{"tool":"write_file","args":{"path":"sandbox/notes.txt","content":"remember to review tests"}}

User (read file): "Return the contents of `sandbox/README.md`. If a tool is required, output ONLY the JSON tool call."

Expected output:

{"tool":"read_file","args":{"path":"sandbox/README.md"}}

3) Patch / unified-diff prompt (for `patch_engine.py`)

Instruction: Request a unified diff (unidiff) only. Keep changes small and syntactically valid. `patch_engine` validates with `unidiff.PatchSet` and `ast_engine.parse_file`.

User: "Modify `vanaras/core/code_agent.py` to add a docstring to class `CodeAgent`. Output ONLY a unified diff (git-style) that `patch_engine` can apply."

Example (unidiff snippet):

*** Begin Patch
*** Update File: vanaras/core/code_agent.py
@@
 class CodeAgent:
     def __init__(self):
-        pass
+        """CodeAgent maps planner steps to sandboxed tool calls via `vanaras.tools.run_tool`."""
*** End Patch

4) Executor run example (use `vanaras/tools/executor.py`)

User: "Run `sandbox/test/a.py` with the Python executor. If you need to run a tool, output the JSON call."

Example tool-call JSON:

{"tool":"run_python","args":{"workspace":"default","entrypoint":"sandbox/test/a.py"}}

Note: `executor.run_python(workspace, entrypoint)` resolves the path via `builtin_tools._abs_path`.

5) Memory prompts (add & search)

- Add memory (agent should NOT produce embeddings):

User: "Store memory: role='system', text='User prefers concise responses', category='preference'. Output ONLY JSON with keys {role,text,category}."

Expected JSON (examples only):

{"role":"system","text":"User prefers concise responses","category":"preference"}

- Search memory (LLM should return a short query string for embedding):

User: "Produce a one-sentence query for searching memories about 'locking and concurrency in memory_store'. Return JSON: {\"query\":\"...\"}."

6) Tool discovery prompt

User: "List available tool names and a one-line description in JSON using the repository as ground truth. Return: {\"tools\":[{\"name\":...,\"desc\":...}]}".

Quick reference (ground truth from `vanaras/tools/builtin_tools.py`):

{"tools":[{"name":"read_file","desc":"Read a file under sandbox/ or workspaces/"},{"name":"write_file","desc":"Write a file under sandbox/ or workspaces/"},{"name":"list_dir","desc":"List directory contents under sandbox/ or workspaces/"},{"name":"search_files","desc":"Search filenames containing keyword under path"}]}

7) Safety & sandboxing system reminder (include in system prompt)

Always enforce: paths must start with `sandbox/` or `workspaces/`. If a user requests access outside those roots, respond with a JSON error, for example:

{"error":"ACCESS DENIED: paths outside sandbox/workspaces are forbidden"}

8) Example `ask_llm` message arrays (ready to send to `vanaras/llm/llm_client.ask_llm`)

- Planner example:

messages = [
  {"role":"system","content":open('vanaras/llm/system_prompt.txt').read()},
  {"role":"user","content":"Create a JSON plan to accomplish this goal: 'Add a CLI that greets the user by name and logs to sandbox/log.txt'. Return only JSON with keys: goal, steps."}
]

- Direct tool call example:

messages = [
  {"role":"system","content":open('vanaras/llm/system_prompt.txt').read()},
  {"role":"user","content":"Create sandbox/notes.txt with content 'remember to review tests'. Output ONLY the JSON tool call."}
]

If you'd like, I can add this file to the repo (done) or adapt templates to your preferred LLM style (more/less constrained outputs). 
