---
sidebar_position: 7
---

# Auto-Generating Test Suites

<img src="/img/logo.jpg" alt="Vanaras Logo" width="100" align="right" />

Writing tests for legacy code is tedious. Let's use the `testing_framework` template to have an agent write `pytest` cases for us.

> **Source Code**: [View on GitHub](https://github.com/vanarasai/agent-framework/tree/main/vanaras/cli/templates.py)


## Step 1: Initialize

```bash
vanaras init testing_framework --output test_suite
cd test_suite
```

## Step 2: Create Code to Test

```bash
vanaras run "Create a file 'calculator.py' with:
1. A 'divide(a, b)' function that raises ValueError if b is 0.
2. A 'sqrt(x)' function that raises ValueError if x is negative.
3. A 'power(a, b)' function."
```

## Step 3: Generate Tests

Now, ask the agent to write the tests.

```bash
vanaras run "Update generate_tests.py to:
1. Analyze 'calculator.py'.
2. Generate a 'test_calculator.py' file using pytest.
3. Include edge cases (division by zero, negative sqrt).
4. Include happy path tests."
```

## Step 4: Run the Tests

First run the generator:
```bash
python generate_tests.py
```

Then run the tests:
```bash
pytest
```

You should see all tests passing (or failing if the agent found a bug!).
