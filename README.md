# Vanaras — Agent Framework
[![PyPI](https://img.shields.io/pypi/v/vanaras-agent-framework.svg)]()
[![License: MIT](https://img.shields.io/badge/license-MIT-blue.svg)]()

<p align="center">
  <img src="assets/logo.jpg" alt="Vanaras AI Agents" width="300">
</p>

# Vanaras Agent Framework 🐒

Vanaras is a small, extensible local agent framework for programmatic code tasks, tool execution, and memory-backed context. It provides a minimal planner, a code executor, a memory store (FAISS), and a sandboxed tools layer that agents call to read/write files, run code, and apply patches.

**Quick links**
- **Core**: `vanaras/core/` (`Agent`, `Crew`, `Task`)
- **Legacy**: `vanaras/core/` (`PlannerAgent`, `CodeAgent`)
- **Tools**: `vanaras/tools/` (`builtin_tools.py`, `adapter.py`)
- **LLM**: `vanaras/llm/` (`llm_client.py`)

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
