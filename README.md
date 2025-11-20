<<<<<<< HEAD
# Vanaras — Agent Framework
=======
<p align="center">
  <img src="assets/logo.jpg" alt="Vanaras AI Agents" width="300">
</p>

# Vanaras Agent Framework 🐒
>>>>>>> 7930e09 (docs: Update README with official logo)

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
pip install vanaras-agent-framework
```

## Quick Start

```python
from vanaras.core.agent import Agent
from vanaras.core.task import Task
from vanaras.core.crew import Crew

# 1. Create an Agent
researcher = Agent(
    role="Researcher",
    goal="Find interesting facts",
    backstory="You are a curious researcher.",
    verbose=True
)

# 2. Define a Task
task = Task(
    description="What is the capital of France?",
    expected_output="The name of the city.",
    agent=researcher
)

# 3. Run the Crew
crew = Crew(
    agents=[researcher],
    tasks=[task]
)

result = crew.kickoff()
print(result)
```

## Architecture

Vanaras follows a modular architecture:
-   **Agents**: The "brains" that use LLMs and Tools.
-   **Tasks**: Units of work assigned to agents.
-   **Crew**: The engine that manages the workflow.
-   **Tools**: Capabilities (File I/O, Search, etc.).

## License

MIT
