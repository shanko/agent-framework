---
sidebar_position: 1
---

# Installation & Quick Start

## Installation

Install Vanaras using pip:

```bash
pip install vanaras-agent-framework
```

## Configure LLM (Local First)

Vanaras is designed to be **Local First**. By default, it expects [Ollama](https://ollama.com/) to be running locally with `llama3.1`.

1.  **Install Ollama**: Download from [ollama.com](https://ollama.com).
2.  **Pull the Model**:
    ```bash
    ollama pull llama3.1
    ```
3.  **Run Vanaras**: It will automatically connect to `http://localhost:11434`.

### Using OpenAI (Optional)

If you prefer to use OpenAI models:

1.  Set the environment variables:
    ```bash
    export VANARAS_LLM_URL="https://api.openai.com/v1/chat/completions"
    export VANARAS_LLM_MODEL="gpt-4o"
    export VANARAS_API_KEY="sk-..."
    ```


The easiest way to start is using the `vanaras-init` CLI.

### Usage

Start the interactive CLI:
```bash
vanaras-init
```

### Example Session

```
$ vanaras-init
🤖 Vanaras Agent Framework
   Type your request in natural language, or 'quit' to exit.

💬 How can I help you today?
> create a snake game

✨ Working on it...
[Agent creates the game...]
✅ Done!
File 'sandbox/snake_game.py' created successfully.

💬 How can I help you today?
> quit

👋 Goodbye!
```

## Supported Commands

### Code Generation
- "create a snake game"
- "make a calculator app"
- "build a todo list"
- "generate a tic tac toe game"

### Bug Fixing  
- "fix bug in sandbox/my_file.py"
- "repair the broken function in my_app.py"

### Code Analysis
- "analyze sandbox/my_code.py"
- "review the code in my_project.py"

## How It Works

1. **Intent Classification**: Analyzes your request to determine the task type (create/fix/analyze)
2. **Agent Selection**: Chooses the appropriate agent with the right tools
3. **Orchestration**: Executes the task using the Vanaras framework
4. **Results**: Shows you what was created/fixed

## Features

- ✅ Natural language interface
- ✅ No code required
- ✅ Automatic file management
- ✅ Clean, user-friendly output
- ✅ Interactive loop for multiple requests

## Tips

- Be specific: "create a snake game with score tracking" is better than "make a game"
- For fixes: mention the file path if known
- Type 'quit', 'exit', or 'q' to leave
- Press Ctrl+C to exit immediately
