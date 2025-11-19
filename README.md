# Vanaras — Agent Framework


![IMG_8128](https://github.com/user-attachments/assets/f883dad5-0eb2-406a-b26f-be974a05b9c7)
<img src = "assets/f883dad5-0eb2-406a-b26f-be974a05b9c7)" width = "60%">


Vanaras is a small, extensible local agent framework for programmatic code tasks, tool execution, and memory-backed context. It provides a minimal planner, a code executor, a memory store (FAISS), and a sandboxed tools layer that agents call to read/write files, run code, and apply patches.

**Quick links**
- Core agents: `vanaras/core/` (`PlannerAgent`, `CodeAgent`, `MemoryAgent`)
- Tools: `vanaras/tools/` (`builtin_tools.py`, `patch_engine.py`, `ast_engine.py`, `executor.py`)
- LLM helpers: `vanaras/llm/` (`llm_client.py`, `system_prompt.txt`)
- Memory: `vanaras/memory/` (`memory_store.py`, `faiss.index`, `metadata.json`)

---

**Getting started (local development)**

1. Create a virtual environment and install dependencies:

```bash
python -m venv venv
source venv/bin/activate
python -m pip install -r requirements.txt
```

2. Run tests:

```bash
pytest -q
```

3. Run a quick orchestrator example (creates `sandbox/hello.txt`):

```bash
python -c "from vanaras.core.agent_manager import run_task; print(run_task('create file sandbox/hello.txt with content: hello world', workspace='default'))"
```

4. Format code (developer workflow):

```bash
# using the project venv
venv/bin/python -m black .
venv/bin/python -m ruff format .
```

---

**Big picture architecture**

- Planner: `vanaras/core/planner_agent.py` — turns a natural-language goal into a small ordered plan of steps (lightweight heuristics by default).
- Orchestrator: `vanaras/core/agent_manager.py` — executes a plan by invoking `CodeAgent` and recording logs in `MemoryAgent`.
- Code agent: `vanaras/core/code_agent.py` — maps plan steps to sandboxed tools via `vanaras.tools.run_tool`.
- Tools layer: `vanaras/tools/builtin_tools.py` exposes a safe, sandboxed API (`read_file`, `write_file`, `list_dir`, `search_files`) and path resolution rules via `_abs_path`.
- Patch engine: `vanaras/tools/patch_engine.py` applies unified diffs (unidiff) and validates ASTs using `vanaras/tools/ast_engine.py` (Tree-sitter).
- Memory: `vanaras/memory/memory_store.py` stores embeddings and metadata, persists a FAISS index, and uses a file lock to guard writes.

**Important conventions**

- Sandbox roots only: tools only accept paths under `sandbox/` or `workspaces/`. The `_abs_path` resolver enforces this and raises `PermissionError` for outside access.
- Tool names: use `read_file`, `write_file`, `list_dir`, `search_files` (see `vanaras/tools/builtin_tools.py`). Additional tools live in `vanaras/tools` and can be registered in `TOOLS`.
- LLM tool-calling: the repository includes `vanaras/llm/system_prompt.txt` which mandates terse behavior and JSON-only tool call outputs when tools are required. Follow that pattern when building prompts or adapters.
- Patching: `patch_engine` expects unified diffs; it validates diffs with `unidiff.PatchSet` and performs AST validation using Tree-sitter before committing changes.
- Memory safety: `memory_store.py` uses `fcntl` file locks on `metadata.json.lock` to avoid concurrent updates; embeddings are generated outside the lock.

---

**Developer workflows & tips**

- Formatting: use `black` and `ruff` (prefer running inside the project venv). Some files in `vanaras/tools/build/` are intentionally nonstandard corpora for tree-sitter and may cause parse errors with formatters — skip those paths if needed.
- Tree-sitter grammars: `vanaras/tools/ast_engine.py` attempts to build grammars into `vanaras/tools/build/my-languages.so`. If parsing fails, ensure `git` and a C toolchain are available or pre-build the shared object.
- Running code: use `vanaras/tools/executor.run_python(workspace, entrypoint)` to execute scripts inside the sandbox/workspace safely.
- Applying patches: create unified diffs and apply them via `vanaras/tools/patch_engine.apply_patch(workspace, diff_text)`; keep diffs small and syntactically valid so AST validation passes.

---

**Examples & templates**

- Orchestrator examples: `examples/orchestrator-usecases.md` contains copy-paste commands to run `run_task`, call tools directly, apply patches, and use memory.
- Agent templates: `examples/agent-templates/` contains starter templates for `PlannerAgent`, `CodeAgent`, and `MemoryAgent`.
- LLM prompt templates: `.github/llm-prompts.md` provides ready-to-use prompts that comply with `system_prompt.txt`.

---

**Extending Vanaras**

Suggestions for next work:
- Add a CI workflow that runs `pytest`, `black --check`, and `ruff check` on PRs.
- Provide a Docker dev container for reproducible LLM and FAISS setups.
- Expand the tools layer (add `apply_patch` wrapper, `run_tests`, `format_code`, and git helpers) and expose them through the `TOOLS` registry.
- Add LLM adapters for OpenAI/Hugging Face/Ollama with explicit tool-calling support and optional streaming.
- Factor memory backends behind an interface to allow switching FAISS to Chroma/Weaviate.

---

If you want, I can scaffold any of the above (CI, Docker, tool adapters, examples) and run tests/format checks. Open an issue or request a task and I’ll implement it.

Project layout (high level):

```
vanaras/
	core/            # Planner, CodeAgent, MemoryAgent, orchestrator
	tools/           # builtin tools, patch engine, ast engine, executor
	llm/             # llm client, embedder, system prompt
	memory/          # memory store and FAISS index
examples/          # orchestrator use-cases and agent templates
tests/             # unit tests
sandbox/           # user-accessible sandbox for running code
```

License & contributing
- This repo follows standard Python packaging. Add a `CONTRIBUTING.md` and CI if you plan to accept external contributions.

---

Happy hacking — tell me which extension or example you want scaffolded next.

