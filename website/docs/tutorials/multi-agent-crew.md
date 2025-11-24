---
sidebar_position: 6
---

# Orchestrating a Multi-Agent Crew

<img src="/img/logo.jpg" alt="Vanaras Logo" width="100" align="right" />

Single agents are powerful, but teams of agents are unstoppable. In this tutorial, we'll build a **Marketing Crew** consisting of a Researcher, a Writer, and a Social Media Manager.

> **Source Code**: [View on GitHub](https://github.com/vanarasai/agent-framework/tree/main/vanaras/cli/templates.py)


## Step 1: Initialize

```bash
vanaras init multi_agent_crew --output marketing_team
cd marketing_team
```

## Step 2: Define the Crew with AI

The template gives us a generic crew. Let's specialize it for marketing using the CLI.

```bash
vanaras run "Update crew.py to define 3 agents:
1. 'Researcher': Searches for the latest trends in AI Agents.
2. 'Writer': Writes a blog post based on the research.
3. 'Social Media Manager': Creates a LinkedIn post and a Twitter thread from the blog post.

Define tasks that link these agents sequentially.
The input topic should be 'The Future of Autonomous Agents'."
```

**The Agent will:**
- Define the `Agent` objects with appropriate roles and backstories.
- Define `Task` objects with dependencies (Writer waits for Researcher).
- Configure the `Crew` to run sequentially.

## Step 3: Run the Crew

```bash
python crew.py
```

## Step 4: Review the Output

The crew will generate:
1. A research summary.
2. A full blog post.
3. Social media content.

All orchestrated automatically!
