# Vanaras — Architecture & Design (Code-level)

This document explains the Vanaras project architecture, runtime flows, and code-level responsibilities with references to concrete files and functions in the repository. It is intended for engineers who will extend or maintain the framework.

Table of contents
- Overview
- Core components and responsibilities
- Data flows and execution sequences
- Key modules and code-level explanation
- Concurrency, safety, and sandboxing
- Extension points and recommended patterns
- Developer workflows and testing

Overview
--------
Vanaras is a compact, local agent framework focused on orchestrating programmatic tasks using small agents plus a sandboxed tools layer and a persistent memory store. It keeps responsibilities separated:

- Planner: convert a high-level goal into a short, verifiable plan of steps.
- CodeAgent: map plan steps to concrete tool calls.
- Tools layer: provide safe, deterministic operations that work only under sandbox/workspaces roots.
- Memory store: persist embeddings and metadata using FAISS and a metadata JSON file.
- LLM client: unopinionated wrapper to call an external LLM endpoint.

Core components and responsibilities
----------------------------------
- `vanaras/core/agent_manager.py` — orchestrator entrypoint. Public API:
  - `run_task(goal: str, workspace: str = "default")` — calls the planner, executes each step via `CodeAgent`, and records execution logs in `MemoryAgent`.

- `vanaras/core/planner_agent.py` — PlannerAgent builds a plan:
  - `plan(goal)` -> returns a structured list of tasks `[{"description":..., "expected_output":..., "assigned_agent":...}]`.
  - Uses a specialized system prompt to decompose complex goals into sequential steps.

- `vanaras/core/code_agent.py` — (Legacy) Base for code execution.
- `vanaras/core/critic_agent.py` — CriticAgent (Senior Tech Lead):
  - Reviews code for security, quality, and best practices.
  - Produces a review report (`sandbox/review.md`).

- `vanaras/core/validator_agent.py` — ValidationAgent (QA Engineer):
  - Runs code using `RunScriptTool`.
  - Detects runtime errors and reports them for fixing.

- `vanaras/core/memory_agent.py` — MemoryAgent is a thin wrapper over `vanaras/memory/memory_store.py`.

- `vanaras/tools/*` — tools layer and helpers:
  - `builtin_tools.py`: sandbox path resolver `_abs_path`, tool implementations `tool_read_file`, `tool_write_file`, `tool_list_dir`, `tool_search_files`, and registry `TOOLS` with `run_tool(name,args)`.
  - `patch_engine.py`: accepts unified diffs (unidiff), validates them with `unidiff.PatchSet`, writes a temporary file `.vanaras_tmp`, runs AST validation (via `ast_engine.parse_file`), then commits changes.
  - `ast_engine.py`: tree-sitter wrapper to parse files and extract function/class/import summaries. It can attempt to build grammars into `vanaras/tools/build/my-languages.so` if missing.
  - `executor.py`: runs Python entrypoints inside the sandbox via `run_python(workspace, entrypoint, timeout)`.

- `vanaras/memory/memory_store.py` — FAISS-based memory store with file locking:
  - Stores `metadata.json` and `faiss.index` in `vanaras/memory/`.
  - `add_memory(role, text, emb=None, category='general')` — generates embedding if `emb` is None using `vanaras.llm.embedder.get_embedding`, normalizes and stores it and writes meta under a file lock using `fcntl`.
  - `search_memories(query_emb, top_k)` — searches FAISS index and returns matching metadata entries with scores.

- `vanaras/llm/llm_client.py` — a tiny HTTP wrapper to post `messages` to the configured `LLM_URL` and return JSON.
  - `vanaras/llm/system_prompt.txt` contains behavioral rules (e.g., JSON-only tool calls when tools are required) and must be respected by agent prompts.

Data flows and execution sequences
--------------------------------
1. User calls `run_task(goal, workspace)` in `agent_manager`.
2. `PlannerAgent.plan(goal, workspace)` generates a plan (list of steps).
3. For each step in `plan['steps']` the orchestrator:
   - If step type is `code`, calls `CodeAgent.execute(step, workspace)`.
   - `CodeAgent` inspects `step['tool']` and `step['desc']` to determine which `vanaras.tools` function to call.
   - `vanaras.tools.run_tool` resolves the underlying implementation from `TOOLS` and executes it in a sandboxed fashion.
4. After execution, `MemoryAgent.add` records an execution log (or other metadata) into the memory store.

Example: Create-file plan

Goal: "create file sandbox/hello.txt with content: hi"

- Planner -> steps = [{"id":"s1","type":"code","tool":"write_file","desc":"create sandbox/hello.txt with content: hi"}]
- Orchestrator sends step to CodeAgent -> CodeAgent parses desc -> run_tool('write_file', {'path':'sandbox/hello.txt', 'content':'hi'})
- `builtin_tools.tool_write_file` resolves `_abs_path` and writes file under `sandbox/`.

Key modules and code-level explanation
-------------------------------------
Below are the most relevant code-level behaviors and what to look for when changing them.

1) `vanaras/config.py`
   - Central configuration values and env var mappings: `BASE_SANDBOX`, `WORKSPACES_DIR`, `EMBEDDER_BACKEND`, `LLM_URL`, `LLM_MODEL`, `MEMORY_INDEX_PATH`, `MEMORY_META_PATH`.
   - Change here to alter defaults (e.g., point `LLM_URL` to a local server).

2) `vanaras/tools/builtin_tools.py`
   - `_abs_path(workspace, path)` enforces security: only allows `sandbox/` and `workspaces/` roots.
   - All tool functions call `_abs_path` to resolve and validate paths.
   - `TOOLS` maps tool names -> functions; `run_tool` selects the function and executes.
   - When adding a new tool (e.g., `apply_patch` wrapper), register it in `TOOLS` so `CodeAgent` can call it.

3) `vanaras/tools/patch_engine.py`
   - `validate_patch(workspace, diff_text)` uses `PatchSet` to parse unidiff.
   - `apply_patch(workspace, diff_text)` will write a `.vanaras_tmp`, call `ast_engine.parse_file` for AST validation and then write the final file.
   - Important: the engine expects unified diffs (git-style). Keep patches small and syntactically valid to avoid AST validation failure.

4) `vanaras/tools/ast_engine.py`
   - Uses `tree_sitter` to parse files. The compiled languages library is expected at `vanaras/tools/build/my-languages.so`.
   - `_ensure_langs_built()` attempts to git-clone grammars and build them if missing — this requires `git` and a C buildchain. When parsing fails, the parser returns errors gracefully.
   - `parse_file(path)` returns a summary dict with `functions`, `classes`, `imports`.

5) `vanaras/memory/memory_store.py`
   - File-level lock via `FileLock` (fcntl) on `metadata.json.lock` ensures safe concurrent writes.
   - Embeddings are generated before acquiring lock (to avoid long-held locks).
   - `_rebuild_index_from_meta` can rebuild FAISS index from stored vectors; used as fallback if index write fails.
   - When adding a memory, the `_vector` is stored in metadata but omitted when returning results to avoid leaking raw vectors.

6) `vanaras/llm/` and prompt rules
   - `llm_client.ask_llm(messages, tools=None)` posts to configured `LLM_URL` and returns the LLM response.
   - `system_prompt.txt` imposes strict rules for agent LLM behavior. Notably: when a tool is required, the LLM must output ONLY JSON describing the tool call: `{"tool":"name","args":{...}}`.
   - Agents that auto-generate prompts must incorporate this system prompt content.

Concurrency, safety, and sandboxing
----------------------------------
- All file operations are resolved through `_abs_path`, which prevents access outside `BASE_SANDBOX` or `workspaces/` roots. Never call `open()` with paths constructed without `_abs_path` when servicing agent/tool requests.
- Memory writes use an OS-level advisory lock (`fcntl.flock`) via `FileLock`. This prevents concurrent meta corruption but relies on cooperative locking by all processes that touch the meta file.
- Patch application uses AST validation to prevent writing syntactically invalid code. This reduces the risk of breaking parsing-based tools but does not guarantee semantic correctness.
- External services (LLM endpoint) run over HTTP. Secrets or private models are configured via `LLM_URL` and `LLM_MODEL` in `vanaras/config.py` — treat these as sensitive configuration and do not commit credentials.

Extension points and recommended patterns
---------------------------------------
1. Tools registry: to add capabilities, implement a new tool function in `vanaras/tools/` and register it in `builtin_tools.TOOLS`.
   - Example additions: `apply_patch` wrapper (calls `patch_engine.apply_patch`), `run_tests` (runs pytest on subset), `format_code` (black/ruff), `git_status` helper.

2. LLM adapters: factor `llm_client.ask_llm` into an adapter layer supporting multiple backends (OpenAI, HF, Ollama). Provide a common interface that returns the same JSON tool-call schema.

3. Memory backends: split `memory_store` into a backend interface and a FAISS implementation. This allows adding Chroma/Weaviate easily.

4. Planner improvements: replace heuristics with a prompt-driven planner that returns the strict plan JSON (use the `system_prompt.txt` rules). Provide validators for produced plans.

5. Tests: add unit tests for new tools and integration tests for `patch_engine.apply_patch` and `ast_engine.parse_file`. Keep tests in `tests/`.

Developer workflows and testing
------------------------------
- Formatting: use `black` and `ruff` in the venv. Some tree-sitter corpora under `vanaras/tools/build/` are intentionally nonconforming; skip formatting those with `--exclude` if needed.
- Run unit tests: `pytest -q` from repo root.
- Local LLM: run an HTTP mock or local LLM service and set `VANARAS_LLM_URL` to point at it for end-to-end testing.

Quick file pointers (start here)
- `vanaras/core/agent_manager.py` — orchestrator and entrypoint for automation.
- `vanaras/core/planner_agent.py` — plan creation and heuristics.
- `vanaras/core/code_agent.py` — mapping plans to `vanaras.tools`.
- `vanaras/tools/builtin_tools.py` — sandboxed IO and `run_tool`.
- `vanaras/tools/patch_engine.py` — unified-diff-based patch application.
- `vanaras/tools/ast_engine.py` — tree-sitter based parsing.
- `vanaras/memory/memory_store.py` — FAISS + metadata store with file locks.
- `vanaras/llm/system_prompt.txt` — behavioral rules for prompt design.

Appendix: common pitfalls & recommendations
-----------------------------------------
- When adding new tools that write files, always route file writes through `_abs_path` to avoid security issues.
- Keep planner steps small and idempotent where possible. Prefer verify-and-then-act sequences.
- When generating embeddings use asynchronous or out-of-lock generation to avoid blocking metadata updates.
- For CI: run `black --check` and `ruff check` and `pytest` to catch formatting and regression issues early.

If you want, I can:
- scaffold a `vanaras/tools/apply_patch_tool.py` wrapper and register it in `TOOLS`.
- add a `docs/diagrams/` folder with sequence diagrams (textual PlantUML) for major flows.
- create a CI workflow file `.github/workflows/ci.yml` that runs formatting checks and tests on PRs.

End of document.
