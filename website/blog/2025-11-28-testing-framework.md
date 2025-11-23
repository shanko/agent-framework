---
slug: reviving-legacy-code-with-automated-test-generation
title: Reviving Legacy Code with Automated Test Generation
authors: [vanaras-team]
tags: [testing, automation, templates]
---

Fear of breaking things is the main reason developers avoid touching legacy code. The cure is a robust test suite. Let's generate one automatically.

<!--truncate-->

## The Problem

You have a critical module `pricing_engine.py` with zero tests. It's 2000 lines of spaghetti code. You need to refactor it, but you're scared.

## The Solution: Testing Framework Template

The `testing_framework` template uses AI to analyze code paths and generate `pytest` cases.

### Step 1: Setup

```bash
vanaras init testing_framework --output test_suite
```

### Step 2: Generate Tests

```bash
python generate_tests.py --target ../src/pricing_engine.py
```

The agent:
1.  Parses the AST to find functions.
2.  Analyzes arguments and return types.
3.  Generates edge cases (e.g., negative prices, zero quantities).
4.  Writes a `test_pricing_engine.py` file.

### Step 3: Run and Refine

Run the tests:

```bash
pytest
```

You now have a safety net. You can refactor the code, run the tests, and ensure you haven't broken the logic.
