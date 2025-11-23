# Code Analyzer Template

Analyze codebases using Vanaras' Project Loader and AST engine.

## Features

- **Project Overview**: Name, version, file count, languages used
- **Dependency Analysis**: Extract dependencies from package.json, setup.py, pyproject.toml
- **Code Metrics**: Count functions, classes, and lines of code
- **Issue Detection**: Find large files, complex modules, and potential problems
- **Project Structure**: Visualize directory tree

## Quick Start

### Full Analysis

```bash
python analyzer.py analyze ./my-project
```

Output:
```
🔍 Analyzing project: ./my-project

============================================================
PROJECT OVERVIEW
============================================================
Name: my-project
Version: 1.0.0
Total files: 42

============================================================
LANGUAGES
============================================================
  Python: 35 files
  JavaScript: 5 files
  Markdown: 2 files

============================================================
DEPENDENCIES
============================================================
  • requests
  • numpy
  • flask

============================================================
PYTHON CODE ANALYSIS (35 files)
============================================================

  📄 src/main.py
     Functions: 5, Classes: 2
     Functions: main, setup, run, cleanup, handle_error

  📄 src/utils.py
     Functions: 12, Classes: 0
     Functions: parse_config, validate_input, format_output, ...

  Total: 87 functions, 15 classes
```

### Find Issues

```bash
python analyzer.py issues ./my-project
```

Output:
```
⚠️  Found issues:

  large_file: src/legacy_module.py
    → 823 lines (consider splitting)

  too_many_functions: src/utils.py
    → 25 functions (consider refactoring)
```

## How It Works

```python
from vanaras.analysis.project_loader import ProjectLoader
from vanaras.analysis.metadata_parser import MetadataParser
from vanaras.tools.ast_engine import parse_file

# Load project
loader = ProjectLoader("./my-project")
parser = MetadataParser("./my-project")

# Get stats
files = loader.discover_files(extensions=['.py'])
languages = loader.get_languages()
deps = parser.get_dependencies()

# Analyze code
for file in files:
    result = parse_file(file)
    print(f"Functions: {len(result['functions'])}")
    print(f"Classes: {len(result['classes'])}")
```

## Customization

### Add More Languages

```python
# Analyze JavaScript files
js_files = loader.discover_files(extensions=['.js', '.ts'])
```

### Custom Issue Detection

```python
def find_custom_issues(project_path):
    # Check for missing docstrings
    # Check for unused imports
    # Check for security issues
    pass
```

### Export Reports

```python
import json

report = {
    'name': parser.get_project_name(),
    'files': loader.get_file_count(),
    'languages': loader.get_languages(),
    'dependencies': parser.get_dependencies()
}

with open('report.json', 'w') as f:
    json.dump(report, f, indent=2)
```

## Integration with Agents

```python
from vanaras.core.agent import Agent

analyzer_agent = Agent(
    role="Code Analyzer",
    goal="Analyze codebases and provide insights",
    tools=["analyze_project", "find_issues"]
)
```

## Learn More

- [Project Loader API](../../../vanaras/analysis/project_loader.py)
- [AST Engine](../../../vanaras/tools/ast_engine.py)
- [Metadata Parser](../../../vanaras/analysis/metadata_parser.py)
