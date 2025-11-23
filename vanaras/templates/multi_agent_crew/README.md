# Multi-Agent Crew Template

Orchestrate multiple agents working together on complex tasks using Vanaras' DAG executor.

## Features

- **DAG-based Dependencies**: Define task dependencies for sequential or parallel execution
- **Multiple Agents**: Specialized agents for different roles (planner, researcher, writer, critic)
- **Automatic Orchestration**: DAG executor handles task scheduling and parallel execution
- **Flexible Workflows**: Create simple sequential, parallel, or complex dependency graphs

## Quick Start

### Sequential Workflow

```bash
python crew.py research
```

This creates a **Planner → Researcher → Writer → Critic** pipeline where each task waits for the previous one to complete.

### Parallel Execution

```bash
python crew.py parallel
```

This runs **Code Analyzer**, **Doc Writer**, and **Test Writer** in parallel (no dependencies).

### Complex DAG

```bash
python crew.py complex
```

This demonstrates a complex dependency graph with multiple branches and merge points.

## How It Works

```python
from vanaras.core.agent import Agent
from vanaras.core.task import Task
from vanaras.core.crew import Crew, Process

# Define agents
planner = Agent(role="Planner", goal="Plan research", ...)
researcher = Agent(role="Researcher", goal="Gather info", ...)
writer = Agent(role="Writer", goal="Write docs", ...)

# Define tasks with dependencies
plan_task = Task(description="Create plan", agent=planner)
research_task = Task(
    description="Do research",
    agent=researcher,
    dependencies=[plan_task]  # Waits for plan_task
)
write_task = Task(
    description="Write report",
    agent=writer,
    dependencies=[research_task]  # Waits for research_task
)

# Create crew with DAG process
crew = Crew(
    agents=[planner, researcher, writer],
    tasks=[plan_task, research_task, write_task],
    process=Process.DAG  # Use DAG executor
)

# Run
result = crew.kickoff()
```

## Dependency Patterns

### Sequential (Chain)
```
A → B → C → D
```

```python
task_b = Task(..., dependencies=[task_a])
task_c = Task(..., dependencies=[task_b])
task_d = Task(..., dependencies=[task_c])
```

### Parallel (Fan-out)
```
    ┌→ B
A ──┼→ C
    └→ D
```

```python
task_b = Task(..., dependencies=[task_a])
task_c = Task(..., dependencies=[task_a])
task_d = Task(..., dependencies=[task_a])
```

### Merge (Fan-in)
```
B ──┐
C ──┼→ E
D ──┘
```

```python
task_e = Task(..., dependencies=[task_b, task_c, task_d])
```

### Complex DAG
```
    ┌→ B ──┐
A ──┼→ C ──┼→ E → F
    └→ D ──┘
```

```python
task_b = Task(..., dependencies=[task_a])
task_c = Task(..., dependencies=[task_a])
task_d = Task(..., dependencies=[task_a])
task_e = Task(..., dependencies=[task_b, task_c, task_d])
task_f = Task(..., dependencies=[task_e])
```

## Customization

### Add More Agents

```python
validator = Agent(
    role="Validator",
    goal="Validate outputs",
    backstory="You ensure quality and correctness"
)
```

### Custom Tools

```python
agent = Agent(
    role="Custom Agent",
    tools=["custom_tool_1", "custom_tool_2"]
)
```

### Error Handling

```python
try:
    result = crew.kickoff()
except Exception as e:
    print(f"Crew failed: {e}")
```

## Advanced Features

### Metrics Tracking

```python
from vanaras.core.metrics import MetricsCollector

collector = MetricsCollector()
# Metrics are automatically tracked during crew execution
report = collector.generate_report()
```

### Event Logging

```python
from vanaras.core.logger import get_logger

logger = get_logger()
# Events are logged automatically (TASK_START, TASK_END, etc.)
```

## Learn More

- [Crew API](../../../vanaras/core/crew.py)
- [DAG Executor](../../../vanaras/core/dag_executor.py)
- [Agent API](../../../vanaras/core/agent.py)
- [Task API](../../../vanaras/core/task.py)
