---
slug: orchestrating-a-marketing-campaign-with-multi-agent-crews
title: Orchestrating a Marketing Campaign with Multi-Agent Crews
authors: [vanaras-team]
tags: [multi-agent, marketing, templates]
---

Single agents are great, but teams of agents are unstoppable. Let's simulate a marketing agency using the Vanaras Multi-Agent Crew template.

<!--truncate-->

## The Goal

We want to launch a new product and need:
1.  **Market Research** on competitors.
2.  **Copywriting** for a blog post.
3.  **Social Media Strategy** for Twitter/LinkedIn.

## The Solution: A Crew of Agents

We'll use the `multi_agent_crew` template to orchestrate three specialized agents.

### Step 1: Initialize

```bash
vanaras init multi_agent_crew --output marketing_team
```

### Step 2: Define Agents

In `crew.py`, we define our team:

```python
researcher = Agent(role='Analyst', goal='Analyze competitor pricing')
writer = Agent(role='Copywriter', goal='Write engaging blog posts')
strategist = Agent(role='Social Media Manager', goal='Create viral tweet threads')
```

### Step 3: Define Process

We set up a sequential process:
1.  **Analyst** finds data -> passes to **Writer**.
2.  **Writer** creates content -> passes to **Strategist**.
3.  **Strategist** formats for social media.

### Step 4: Kickoff

```python
crew = Crew(agents=[researcher, writer, strategist], tasks=[...])
result = crew.kickoff()
```

## The Result

You get a comprehensive marketing package: a research report, a polished blog post, and a week's worth of tweets—all generated autonomously.
