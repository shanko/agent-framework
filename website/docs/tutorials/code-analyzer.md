---
sidebar_position: 5
---

# Automating Code Reviews

<img src="/img/logo.jpg" alt="Vanaras Logo" width="100" align="right" />

Legacy codebases can be daunting. In this tutorial, we'll use the `code_analyzer` template to build an agent that audits Python code for complexity and style issues.

> **Source Code**: [View on GitHub](https://github.com/vanarasai/agent-framework/tree/main/vanaras/cli/templates.py)


## Step 1: Initialize

```bash
vanaras init code_analyzer --output legacy_auditor
cd legacy_auditor
```

## Step 2: Create a "Legacy" File

Let's create a messy Python file to analyze.

```bash
vanaras run "Create a file named 'messy_code.py' with:
1. A function 'process_data' that has 10 nested if-statements (high cyclomatic complexity).
2. Variables named 'a', 'b', 'x' (poor naming).
3. No docstrings.
4. A hardcoded API key variable."
```

## Step 3: Configure the Analyzer

Now, let's tell our agent to look for these specific issues.

```bash
vanaras run "Update analyze.py to:
1. Scan 'messy_code.py'.
2. Calculate Cyclomatic Complexity for each function.
3. Check for hardcoded secrets (like 'API_KEY').
4. Generate a markdown report 'audit_report.md'."
```

## Step 4: Run the Analysis

```bash
python analyze.py
```

## Step 5: View the Report

Open `audit_report.md`. You should see the agent flagging the nested ifs and the hardcoded key.

> **Critical Issue**: `process_data` has a complexity score of 15. Refactor immediately.
> **Security Warning**: Hardcoded secret found on line 4.

## Conclusion

You've built a custom static analysis tool in minutes using Vanaras.
