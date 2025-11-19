# Orchestrator Use Cases (manual runs)

This document contains small, copy-pastable examples for running the orchestrator and related components manually. Use these when experimenting or building demos.

Notes
- The simple orchestrator entrypoint is `vanaras.core.agent_manager.run_task(goal, workspace='default')`.
- The built-in `PlannerAgent` does a very small amount of parsing: it recognizes goals containing "create file" and will produce a `write_file` step; otherwise it produces a `read_file` fallback step.
- Tool calls and paths must be under `sandbox/` or `workspaces/` (see `vanaras/tools/builtin_tools._abs_path`).

1) Quick file creation (fast smoke test)

Run this one-liner to ask the orchestrator to create a file under `sandbox/`:

```bash
python -c "from vanaras.core.agent_manager import run_task; print(run_task('create file sandbox/hello.txt with content: hello world', workspace='default'))"
```

Expected behavior:
- Planner creates a step to `write_file`.
- `CodeAgent` executes the step by calling `vanaras.tools.run_tool('write_file', ...)`.
- The output printed is a dict with the produced `plan` and `logs` from execution.

2) Inspect a file via orchestrator (fallback)

If the planner doesn't match a create-file pattern it will fall back to a read step. Example:

```bash
python -c "from vanaras.core.agent_manager import run_task; print(run_task('inspect repository for README', workspace='default'))"
```

This calls the `read_file` tool as the default action and returns the plan + logs.

3) Use tools directly (recommended for precise control)

Write and then read a file using the tool layer (bypasses planner):

```bash
python - <<'PY'
from vanaras.tools import run_tool
print(run_tool('write_file', {'path':'sandbox/direct.txt','content':'direct write\n'}))
print(run_tool('read_file', {'path':'sandbox/direct.txt'}))
PY
```

4) Apply a unified-diff patch programmatically (use `patch_engine`)

Create a small unified diff that adds or modifies `sandbox/from_patch.txt`, then apply it via `vanaras.tools.patch_engine.apply_patch`.

Example (copy-paste into a shell):

```bash
python - <<'PY'
from vanaras.tools.patch_engine import apply_patch
diff = '''--- a/sandbox/from_patch.txt
+++ b/sandbox/from_patch.txt
@@
+hello from patch
'''
print(apply_patch('default', diff))
PY
```

Notes:
- `patch_engine` validates the diff with `unidiff.PatchSet` and runs AST validation via `vanaras.tools.ast_engine.parse_file` on any patched files (it writes a `.vanaras_tmp` and parses it).
- Keep patches small and syntactically valid for `ast_engine` to parse successfully.

5) Run a Python entrypoint inside workspace (executor)

Use the executor to run scripts inside the allowed roots. Example:

```bash
python - <<'PY'
from vanaras.tools.executor import run_python
res = run_python('default', 'sandbox/test/a.py', timeout=5)
print(res)
PY
```

`run_python` resolves paths with `builtin_tools._abs_path` so be sure the file is under `sandbox/` or `workspaces/`.

6) Memory: add a memory and search it (MemoryAgent)

Add a memory entry:

```bash
python - <<'PY'
from vanaras.core.memory_agent import MemoryAgent
ma = MemoryAgent()
print(ma.add('system','User prefers concise responses','preference'))
PY
```

Search memories (the agent uses the repo embedder to convert queries to vectors):

```bash
python - <<'PY'
from vanaras.core.memory_agent import MemoryAgent
ma = MemoryAgent()
print(ma.search('concise responses'))
PY
```

7) Orchestrator troubleshooting tips

- If `ast_engine.parse_file` reports parser not available, run a local tree-sitter build or ensure `vanaras/tools/build/my-languages.so` exists. `ast_engine._ensure_langs_built()` attempts to `git clone` grammars into the `build/` folder.
- If `patch_engine.apply_patch` fails with AST errors, open the `.vanaras_tmp` file (created in the working directory) to inspect the patched content and fix syntax.
- If file access is denied, confirm the path starts with `sandbox/` or `workspaces/`.

8) Example small helper script

Create a tiny script `examples/run_orchestrator.py` (recommended) to experiment interactively:

```python
#!/usr/bin/env python3
from vanaras.core.agent_manager import run_task
import sys

if __name__ == '__main__':
    goal = ' '.join(sys.argv[1:]) or "create file sandbox/demo.txt with content: demo"
    print(run_task(goal, workspace='default'))
```

Run it:

```bash
python examples/run_orchestrator.py "create file sandbox/demo2.txt with content: demo2"
```

If you want, I can create the helper script and a small demo patch file and run them to verify. Which example should I scaffold and test first?
