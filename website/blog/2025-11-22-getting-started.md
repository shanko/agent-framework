---
slug: getting-started-building-your-first-ai-agent
title: Building Your First AI Agent with Vanaras
authors: [vanaras-team]
tags: [getting-started, tutorial, agents]
---

Welcome to the world of autonomous AI agents! In this post, we'll walk through building your very first agent using the Vanaras framework.

<!--truncate-->

## Why Vanaras?

Vanaras is designed to be the simplest way to get started with local AI agents. Unlike other frameworks that require complex configuration, Vanaras works out of the box with a focus on simplicity and developer experience.

## Prerequisites

- Python 3.10+
- An OpenAI API Key (or a local LLM running)

## Step 1: Installation

First, install the framework:

```bash
pip install vanaras-agent-framework
```

## Step 2: Initialize Your Project

The easiest way to start is with the CLI:

```bash
vanaras-init
```

When prompted, ask it to create a simple agent:

```
> create a python script that summarizes text files
```

## Step 3: The Code

The CLI will generate something like this:

```python
from vanaras import Agent, Task

# Define the agent
researcher = Agent(
    role='Researcher',
    goal='Summarize complex documents',
    backstory='You are an expert at synthesizing information.'
)

# Define the task
task = Task(
    description='Read report.txt and provide a 3-bullet summary',
    expected_output='A concise summary',
    agent=researcher
)

# Execute
result = task.execute()
print(result)
```

## Conclusion

That's it! You've just built your first autonomous agent. In the next posts, we'll explore more complex use cases like RAG and Multi-Agent systems.
