---
sidebar_position: 1
---

# Architecture

This document explains the Vanaras project architecture, runtime flows, and code-level responsibilities.

## Overview

Vanaras is a compact, local agent framework focused on orchestrating programmatic tasks using small agents plus a sandboxed tools layer and a persistent memory store. It keeps responsibilities separated:

- **Planner**: convert a high-level goal into a short, verifiable plan of steps.
- **CodeAgent**: map plan steps to concrete tool calls.
- **Tools layer**: provide safe, deterministic operations that work only under sandbox/workspaces roots.
- **Memory store**: persist embeddings and metadata using FAISS and a metadata JSON file.
- **LLM client**: unopinionated wrapper to call an external LLM endpoint.

## Core Components

- **`vanaras/core/agent_manager.py`** — orchestrator entrypoint. Public API:
  - `run_task(goal: str, workspace: str = "default")` — calls the planner, executes each step via `CodeAgent`, and records execution logs in `MemoryAgent`.

- **`vanaras/core/planner_agent.py`** — PlannerAgent builds a plan:
  - `plan(goal)` -> returns a structured list of tasks `[{"description":..., "expected_output":..., "assigned_agent":...}]`.
  - Uses a specialized system prompt to decompose complex goals into sequential steps.

- **`vanaras/core/code_agent.py`** — (Legacy) Base for code execution.
- **`vanaras/core/critic_agent.py`** — CriticAgent (Senior Tech Lead):
  - Reviews code for security, quality, and best practices.
  - Produces a review report (`sandbox/review.md`).

- **`vanaras/core/validator_agent.py`** — ValidationAgent (QA Engineer):
  - Runs code using `RunScriptTool`.
  - Detects runtime errors and reports them for fixing.

- **`vanaras/core/memory_agent.py`** — MemoryAgent is a thin wrapper over `vanaras/memory/memory_store.py`.

- **`vanaras/tools/*`** — tools layer and helpers:
  - `builtin_tools.py`: sandbox path resolver `_abs_path`, tool implementations `tool_read_file`, `tool_write_file`, `tool_list_dir`, `tool_search_files`, and registry `TOOLS` with `run_tool(name,args)`.
  - `patch_engine.py`: accepts unified diffs (unidiff), validates them with `unidiff.PatchSet`, writes a temporary file `.vanaras_tmp`, runs AST validation (via `ast_engine.parse_file`), then commits changes.
  - `ast_engine.py`: tree-sitter wrapper to parse files and extract function/class/import summaries. It can attempt to build grammars into `vanaras/tools/build/my-languages.so` if missing.
  - `executor.py`: runs Python entrypoints inside the sandbox via `run_python(workspace, entrypoint, timeout)`.

- **`vanaras/memory/memory_store.py`** — FAISS-based memory store with file locking:
  - Stores `metadata.json` and `faiss.index` in `vanaras/memory/`.
  - `add_memory(role, text, emb=None, category='general')` — generates embedding if `emb` is None using `vanaras.llm.embedder.get_embedding`, normalizes and stores it and writes meta under a file lock using `fcntl`.
  - `search_memories(query_emb, top_k)` — searches FAISS index and returns matching metadata entries with scores.

- **`vanaras/llm/llm_client.py`** — a tiny HTTP wrapper to post `messages` to the configured `LLM_URL` and return JSON.
  - `vanaras/llm/system_prompt.txt` contains behavioral rules (e.g., JSON-only tool calls when tools are required) and must be respected by agent prompts.

## Data Flows

1. User calls `run_task(goal, workspace)` in `agent_manager`.
2. `PlannerAgent.plan(goal, workspace)` generates a plan (list of steps).
3. For each step in `plan['steps']` the orchestrator:
   - If step type is `code`, calls `CodeAgent.execute(step, workspace)`.
   - `CodeAgent` inspects `step['tool']` and `step['desc']` to determine which `vanaras.tools` function to call.
   - `vanaras.tools.run_tool` resolves the underlying implementation from `TOOLS` and executes it in a sandboxed fashion.
4. After execution, `MemoryAgent.add` records an execution log (or other metadata) into the memory store.

### Example: Create-file plan

Goal: "create file sandbox/hello.txt with content: hi"

- Planner -> steps = `[{"id":"s1","type":"code","tool":"write_file","desc":"create sandbox/hello.txt with content: hi"}]`
- Orchestrator sends step to CodeAgent -> CodeAgent parses desc -> `run_tool('write_file', {'path':'sandbox/hello.txt', 'content':'hi'})`
- `builtin_tools.tool_write_file` resolves `_abs_path` and writes file under `sandbox/`.

## Concurrency & Safety

- **Sandboxing**: All file operations are resolved through `_abs_path`, which prevents access outside `BASE_SANDBOX` or `workspaces/` roots.
- **Locking**: Memory writes use an OS-level advisory lock (`fcntl.flock`) via `FileLock`. This prevents concurrent meta corruption.
- **Validation**: Patch application uses AST validation to prevent writing syntactically invalid code.
- **Secrets**: External services (LLM endpoint) run over HTTP. Secrets are configured via `LLM_URL` and `LLM_MODEL` in `vanaras/config.py`.
