# PlannerAgent Template

Purpose
- Produce a structured plan (JSON) of steps to achieve a high-level `goal`.

Responsibilities
- Translate user `goal` into ordered `steps`.
- Each step should be a dict: `{id: str, type: 'code'|'io'|'analysis', tool: str, desc: str}`.
- Prefer minimal, verifiable steps that map to existing tools (see `vanaras/tools/builtin_tools.py`).

Input/Output contract
- Input: plain text `goal` and optional `workspace` name.
- Output: JSON-like dict with keys: `goal` and `steps`.

Example implementation notes
- For simple goals use heuristics (as in current `PlannerAgent`) to detect phrases like "create file".
- If uncertain, produce an investigation step that reads a small file or directory.

Example output (copyable):

{
  "goal": "Add a CLI that greets the user and logs to sandbox/log.txt",
  "steps": [
    {"id":"s1","type":"code","tool":"write_file","desc":"create sandbox/cli.py with content: '...full script...'; make executable"},
    {"id":"s2","type":"code","tool":"run_python","desc":"run sandbox/cli.py to verify output"}
  ]
}

Hints
- Keep plans short (2-6 steps).
- Avoid speculative steps that require system access outside `sandbox/` or `workspaces/`.
- Use `tool` values that match `vanaras/tools` capabilities (e.g., `write_file`, `read_file`, `run_python`, `apply_patch`).
