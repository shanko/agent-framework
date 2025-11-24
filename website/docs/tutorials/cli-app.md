---
sidebar_position: 9
---

# Building CLI Tools

<img src="/img/logo.jpg" alt="Vanaras Logo" width="100" align="right" />

Every developer needs custom CLI tools. The `cli_app` template makes building them trivial.

> **Source Code**: [View on GitHub](https://github.com/vanarasai/agent-framework/tree/main/vanaras/cli/templates.py)


## Step 1: Initialize

```bash
vanaras init cli_app --output user_manager
cd user_manager
```

## Step 2: Define the CLI

We want a tool to manage users.

```bash
vanaras run "Update main.py to implement a CLI with 'argparse' that supports:
1. 'create <username> --email <email>'
2. 'delete <username>'
3. 'list --role <role>'
Implement dummy logic (print statements) for each command."
```

## Step 3: Test the CLI

The agent writes the `argparse` boilerplate for you.

```bash
python main.py create john_doe --email john@example.com
python main.py list --role admin
```

## Conclusion

You went from idea to working CLI tool in one command.
