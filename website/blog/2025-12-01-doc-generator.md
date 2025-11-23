---
slug: keeping-documentation-fresh-automatically
title: Keeping Documentation Fresh Automatically
authors: [vanaras-team]
tags: [documentation, automation, templates]
---

Stale documentation is worse than no documentation. Let's ensure your docs always match your code using the Vanaras Documentation Generator.

<!--truncate-->

## The Problem

Developers update the code but forget to update the docs. Over time, the `README.md` describes a version of the software that no longer exists.

## The Solution: Doc Generator Template

The `doc_generator` template reads your code and generates up-to-date markdown documentation.

### Step 1: Setup

```bash
vanaras init doc_generator --output docs_bot
```

### Step 2: Run

```bash
python generate_docs.py --source ../src --output ../docs
```

### Step 3: What Happens?

The agent:
1.  Reads function signatures and type hints.
2.  Extracts docstrings.
3.  Generates formatted Markdown files (compatible with Docusaurus!).
4.  Creates a table of contents.

### CI/CD Integration

Run this agent in your CI pipeline. Every time code is merged, the docs are regenerated and pushed. Your documentation never rots again.
