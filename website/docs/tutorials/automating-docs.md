---
sidebar_position: 3
---

# Automating Documentation

<img src="/img/logo.jpg" alt="Vanaras Logo" width="100" align="right" />

In this tutorial, we will build an agent that automatically generates documentation for your codebase. We'll use the `doc_generator` template.

> **Source Code**: [View on GitHub](https://github.com/vanarasai/agent-framework/tree/main/vanaras/cli/templates.py) to automatically generate up-to-date documentation for a Python project.

Documentation is often the last priority for developers, leading to outdated or missing docs. In this tutorial, we'll use the `doc_generator` template to automatically generate up-to-date documentation for a Python project.

## Prerequisites

- Vanaras Framework installed
- A Python project (we'll create a dummy one)

## Step 1: Create a Dummy Project with AI

Let's create a simple math library that needs documentation. We'll ask the agent to write it for us.

```bash
vanaras run "Create a folder named 'my_math_lib' and inside it create a python file 'math_ops.py'.
The file should contain:
1. An 'add' function (adds two numbers)
2. A 'subtract' function (subtracts two numbers)
3. A 'complex_calculation' function (does some math) WITHOUT a docstring (so we can test auto-documentation)."
```

The agent will create the folder and the file with the requested functions.

## Step 2: Initialize the Doc Generator

```bash
vanaras init doc_generator --output doc_bot
cd doc_bot
```

## Step 3: Configure the Generator with AI

The template created `generate_docs.py`, but it defaults to a placeholder path. Let's ask the agent to point it to our new library.

```bash
vanaras run "Update generate_docs.py to read source code from '../my_math_lib/math_ops.py' instead of the default path."
```

The agent will locate the file reading logic in the script and update the path for you.

## Step 4: Run the Generator

Now that the configuration is set, run the generator:

```bash
python generate_docs.py
```

## Step 5: Review the Output

Open `MATH_OPS_DOCS.md`. You should see professional-looking documentation. Notice how it handled `complex_calculation`:

```markdown
### `complex_calculation(x, y, z)`

Performs a complex calculation involving multiplication and division.

**Parameters:**
- `x` (float): First operand.
- `y` (float): Second operand.
- `z` (float): Divisor adjustment.

**Returns:**
- `float`: The result of `(x * y) / (z + 1)`.
```

The agent understood the code logic and generated a description even though none existed!

## CI/CD Integration

To keep docs fresh, you can add this script to your GitHub Actions workflow:

```yaml
- name: Generate Docs
  run: python doc_bot/generate_docs.py
- name: Commit Changes
  run: |
    git config --local user.email "action@github.com"
    git config --local user.name "GitHub Action"
    git add MATH_OPS_DOCS.md
    git commit -m "Update docs" || exit 0
    git push
```

Now your documentation will always match your code.
