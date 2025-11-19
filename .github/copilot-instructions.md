# Vanaras — Copilot Instructions

These notes help AI coding agents get productive quickly in this repository. Focus on concrete, discoverable patterns and examples.

**Big Picture**
- **Core agents:** `vanaras/core/` contains `PlannerAgent`, `CodeAgent`, and `MemoryAgent`. The simple orchestrator entrypoint is `vanaras/core/agent_manager.py` -> `run_task(goal, workspace)`.
- **Tools layer:** `vanaras/tools/` implements sandboxed helpers (e.g., `builtin_tools.py`, `ast_engine.py`, `patch_engine.py`, `executor.py`). Agents call tools via `vanaras.tools.run_tool`.
- **LLM & prompts:** `vanaras/llm/` contains `llm_client.py` (HTTP wrapper) and `system_prompt.txt`. The system prompt enforces terse, JSON-only tool call behavior for tool-required answers.
- **Memory:** `vanaras/memory/` maintains FAISS index and metadata (`faiss.index`, `metadata.json`). Embedding backend chosen via env vars in `vanaras/config.py`.

**Key conventions & constraints**
- **Sandbox roots only:** Tools resolve paths with `_abs_path` in `vanaras/tools/builtin_tools.py`. Allowed roots are `sandbox/` (default) and `workspaces/`. Any path outside these roots raises `PermissionError`.
- **Tool API names:** Supported tool functions are: ``read_file``, ``write_file``, ``list_dir``, ``search_files`` (see `vanaras/tools/builtin_tools.py` and `TOOLS` mapping). `CodeAgent.execute` maps planned steps to these tool names.
- **Patch workflow:** `patch_engine.py` expects unified diffs (unidiff). It validates with `PatchSet`, writes a `.vanaras_tmp` file and validates AST via `ast_engine.parse_file` before committing changes.
- **AST parsing:** `ast_engine.py` uses tree-sitter and looks for a built shared object in `vanaras/tools/build/my-languages.so`. If parsing fails, the code surfaces errors — building grammars may require `git` and `tree-sitter` compilation.
- **Memory safety / concurrency:** `memory_store.py` uses a file lock (`fcntl`) on `metadata.json.lock` and writes both FAISS index and metadata under `vanaras/memory/`.

**Runtime & environment hints**
- Config is central: `vanaras/config.py` holds `BASE_SANDBOX`, `WORKSPACES_DIR`, `LLM_URL`, `LLM_MODEL`, `EMBEDDER_BACKEND`, `MEMORY_INDEX_PATH`, and `MEMORY_META_PATH`. Use env vars to override defaults (see file).
- LLM calls: `vanaras/llm/llm_client.py` posts to `LLM_URL` with `model` and `messages`. The system prompt (`system_prompt.txt`) requires JSON-only tool invocation when tools are needed.
- Embeddings: set `VANARAS_EMBEDDER_BACKEND` to `hf` or `nomic`. Default HF model is `sentence-transformers/all-MiniLM-L6-v2` (config shows env var names).

**Examples you can run programmatically**
- Programmatic orchestrator:
  - `from vanaras.core.agent_manager import run_task`
  - `run_task("create file sandbox/foo.txt with content: hello", workspace="default")`
  - This will produce a plan in `PlannerAgent`, then `CodeAgent` will call `run_tool('write_file', {'path': 'sandbox/foo.txt', 'content': 'hello'})`.
- Reading a file via tools: call `vanaras.tools.run_tool('read_file', {'path':'sandbox/README.md'})`.

**Tests and developer workflows**
- Run tests with `pytest` from repo root. The project includes tests under `tests/` (e.g., `test_ast.py`, `test_memory.py`, `test_patch.py`).
- If tree-sitter grammars are required, run a local build by ensuring `git` is available; `ast_engine._ensure_langs_built()` attempts to clone and build into `vanaras/tools/build`.

**What AI agents must remember when editing code here**
- Prefer modifying code under `vanaras/` and always respect sandbox path rules — do not access system directories.
- When creating or applying patches, follow `patch_engine` expectations: produce unified diffs, and ensure resulting files parse with `ast_engine` (or avoid syntax errors).
- When suggesting LLM behavior or tool-calling patterns, follow the rules in `vanaras/llm/system_prompt.txt` (terse, JSON-only tool calls when appropriate).

**Useful files to inspect for context**
- `vanaras/core/agent_manager.py`, `vanaras/core/planner_agent.py`, `vanaras/core/code_agent.py`, `vanaras/core/memory_agent.py`
- `vanaras/tools/builtin_tools.py`, `vanaras/tools/patch_engine.py`, `vanaras/tools/ast_engine.py`, `vanaras/tools/executor.py`
- `vanaras/llm/system_prompt.txt`, `vanaras/llm/llm_client.py`
- `vanaras/memory/memory_store.py`, `vanaras/config.py`

If any of these areas need more detail (examples of patch diffs, expected LLM messages, or common test commands), please tell me which section to expand.
