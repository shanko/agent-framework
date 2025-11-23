---
sidebar_position: 1
---

# Multi-Language Support

The `vanaras-init` CLI now supports multiple programming languages!

## Supported Languages

- 🐍 Python (`.py`) - Default
- 🟨 JavaScript (`.js`)
- 🔷 TypeScript (`.ts`)
- 🦀 Rust (`.rs`)
- 🐹 Go (`.go`)
- ➕ C++ (`.cpp`)
- ☕ Java (`.java`)
- 🌐 HTML (`.html`)
- 🎨 CSS (`.css`)

## Examples

### C++ Game
```bash
$ vanaras-init

💬 How can I help you today?
> create a tic-tac-toe game in C++

✨ Working on it (C++)...
✅ Done!

Created: sandbox/tic_tac_toe_game.cpp
Compile with: g++ sandbox/tic_tac_toe_game.cpp -o game
```

### JavaScript Web App
```bash
> make a todo list app in javascript

✨ Working on it (JavaScript)...
✅ Done!

Created: sandbox/todo_list_app.js
```

### Rust CLI Tool
```bash
> build a file encryption tool in rust

✨ Working on it (Rust)...
✅ Done!

Created: sandbox/file_encryption_tool.rs
```

### Go Server
```bash
> create an http server in golang

✨ Working on it (Go)...
✅ Done!

Created: sandbox/http_server.go
```

### TypeScript Calculator
```bash
> write a scientific calculator in typescript

✨ Working on it (TypeScript)...
✅ Done!

Created: sandbox/scientific_calculator.ts
```

## How It Works

The CLI automatically detects the language from keywords in your request:
- "in C++", "cpp", "c++" → C++ (.cpp)
- "in JavaScript", "js", "nodejs" → JavaScript (.js)
- "in TypeScript", "ts" → TypeScript (.ts)
- "in Rust" → Rust (.rs)
- "in Go", "golang" → Go (.go)
- Default: Python (.py)

The agent adapts its expertise to the detected language!
