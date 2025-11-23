---
sidebar_position: 1
---

# API Reference

This document provides a detailed reference for the core components, tools, and memory APIs in the Vanaras Agent Framework.

## Core Components

### 1. Agent (`vanaras.core.agent.Agent`)

The `Agent` class represents an autonomous entity capable of performing tasks, using tools, and maintaining memory.

#### Constructor
```python
Agent(
    role: str,
    goal: str,
    backstory: str,
    tools: List[Any] = None,
    memory: bool = False,
    human_input: bool = False,
    verbose: bool = False
)
```
- **role** (`str`): The role of the agent (e.g., "Researcher", "Writer").
- **goal** (`str`): The primary objective of the agent.
- **backstory** (`str`): A description of the agent's background and personality.
- **tools** (`List[Any]`, optional): A list of tools available to the agent. Can be custom functions, LangChain tools, or dictionaries.
- **memory** (`bool`, optional): If `True`, enables long-term memory using FAISS. Defaults to `False`.
- **human_input** (`bool`, optional): If `True`, asks for human approval before executing tools. Defaults to `False`.
- **verbose** (`bool`, optional): If `True`, prints detailed execution logs. Defaults to `False`.

#### Methods
- **`execute_task(task: Task, context: str = None) -> str`**
  Executes a specific task.
  - `task`: The `Task` object to execute.
  - `context`: Optional context string from previous tasks.

---

### 2. Task (`vanaras.core.task.Task`)

The `Task` class defines a specific unit of work to be performed by an agent.

#### Constructor
```python
Task(
    description: str,
    expected_output: str,
    agent: Optional[Agent] = None
)
```
- **description** (`str`): A clear description of what needs to be done.
- **expected_output** (`str`): A description of the desired result.
- **agent** (`Agent`, optional): The agent assigned to this task.

#### Methods
- **`execute(context: str = "") -> str`**
  Runs the task using the assigned agent.
  - `context`: Optional context to provide to the agent.

---

### 3. Crew (`vanaras.core.crew.Crew`)

The `Crew` class orchestrates a group of agents to perform a sequence of tasks.

#### Constructor
```python
Crew(
    agents: List[Agent],
    tasks: List[Task],
    process: Process = Process.SEQUENTIAL,
    manager_agent: Optional[Agent] = None,
    verbose: bool = False
)
```
- **agents** (`List[Agent]`): The list of agents in the crew.
- **tasks** (`List[Task]`): The list of tasks to be executed.
- **process** (`Process`, optional): The execution process (`Process.SEQUENTIAL` or `Process.HIERARCHICAL`). Defaults to `SEQUENTIAL`.
- **manager_agent** (`Agent`, optional): Required if `process` is `HIERARCHICAL`. The agent that manages the crew.
- **verbose** (`bool`, optional): If `True`, prints detailed execution logs. Defaults to `False`.

#### Methods
- **`kickoff() -> str`**
  Starts the execution of the crew and returns the final result.

---

## Tools

Tools are functions or objects that agents can use to interact with the environment.

### Built-in Tools (`vanaras.tools.builtin_tools`)

The framework comes with a set of built-in tools for file system operations.

| Tool Name | Description | Arguments |
| :--- | :--- | :--- |
| `read_file` | Reads the content of a file. | `path` (str) |
| `write_file` | Writes content to a file. | `path` (str), `content` (str) |
| `list_dir` | Lists files in a directory. | `path` (str) |
| `search_files` | Searches for files by name. | `path` (str), `keyword` (str) |

### Custom Tools

You can create custom tools by defining a function or a class with a `name`, `description`, and `execute` method.

#### Example: Function-based Tool
```python
def my_tool(arg1: str) -> str:
    """Description of what the tool does."""
    return "Result"

agent = Agent(..., tools=[my_tool])
```

#### Example: Class-based Tool
```python
class MyTool:
    name = "my_tool"
    description = "Description of tool"
    
    def execute(self, arg1: str) -> str:
        return "Result"
```

---

## Memory (`vanaras.memory.memory_store`)

The memory module provides long-term persistence using FAISS vector store.

### Public API

- **`add_memory(role: str, text: str, emb: Optional[List[float]] = None, category: str = "general") -> Dict`**
  Adds a new memory entry.
  
- **`list_memories() -> List[Dict]`**
  Lists all stored memories.
  
- **`get_memory(uuid_str: str) -> Optional[Dict]`**
  Retrieves a specific memory by UUID.
  
- **`search_memories(query_emb: List[float], top_k: int = 5) -> List[Dict]`**
  Searches for memories semantically similar to the query embedding.
  
- **`delete_memory_by_uuid(uuid_str: str) -> bool`**
  Deletes a memory by UUID.
