# Documentation Generator Template

Auto-generate comprehensive documentation from Python code using AST analysis.

## Features

- **AST Analysis**: Extract functions, classes, and docstrings
- **Type Hints**: Support for type annotations
- **Markdown Output**: Clean, readable documentation
- **Cross-References**: Automatic linking
- **Zero Dependencies**: Uses built-in Python AST

## Quick Start

### Analyze a Project

```bash
vanaras init doc_generator --output my-docs
cd my-docs
python doc_generator.py analyze ../my-project
```

Output:
```
📊 Analyzing project: ../my-project
Found 15 Python files
  ✅ Analyzed: src/main.py
  ✅ Analyzed: src/utils.py
  ...

✨ Analyzed 15 modules

📊 Summary:
   Modules: 15
   Functions: 42
   Classes: 8
```

### Generate Documentation

```bash
python doc_generator.py generate ../my-project docs/
```

Output:
```
📝 Generating documentation in docs/
  ✅ Created: index.md
  ✅ Created: api/src.main.md
  ✅ Created: api/src.utils.md
  ...

✨ Documentation generated successfully!
   Open docs/index.md to get started
```

## Generated Documentation Structure

```
docs/
├── index.md              # Overview with module list
└── api/
    ├── module1.md        # Module 1 API reference
    ├── module2.md        # Module 2 API reference
    └── ...
```

## Example Output

### Function Documentation

```markdown
### calculate_total

```python
def calculate_total(items: List[Dict], tax_rate: float) -> float
```

Calculate the total price including tax.

**Parameters**:

- `items` (`List[Dict]`)
- `tax_rate` (`float`)

**Returns**: `float`
```

### Class Documentation

```markdown
### UserManager

**Inherits from**: BaseManager

Manage user accounts and authentication.

**Methods**:

#### create_user

```python
def create_user(username: str, email: str) -> User
```

Create a new user account.

**Parameters**:

- `username` (`str`)
- `email` (`str`)

**Returns**: `User`
```

## Features in Detail

### 1. **Type Hint Extraction**

Supports all Python type hints:
- Simple types: `str`, `int`, `float`
- Generic types: `List[str]`, `Dict[str, Any]`
- Optional types: `Optional[str]`
- Union types: `Union[str, int]`

### 2. **Docstring Parsing**

Extracts docstrings from:
- Modules
- Functions
- Classes
- Methods

### 3. **Class Inheritance**

Documents base classes and inheritance hierarchy.

### 4. **Async Functions**

Properly handles `async def` functions.

## Customization

### Add Custom Sections

Edit `_generate_module_doc()`:

```python
def _generate_module_doc(self, module_name, module_info):
    doc = f"# {module_name}\n\n"
    
    # Add custom section
    doc += "## Installation\n\n"
    doc += f"```bash\npip install {module_name}\n```\n\n"
    
    # ... rest of generation
```

### Filter Modules

Skip certain files:

```python
def analyze_project(self):
    py_files = list(self.project_path.rglob("*.py"))
    
    # Filter out test files
    py_files = [f for f in py_files if 'test_' not in f.name]
```

### Add Examples

Extract examples from docstrings:

```python
def _extract_examples(self, docstring):
    """Extract code examples from docstring."""
    import re
    examples = re.findall(r'```python\n(.*?)\n```', docstring, re.DOTALL)
    return examples
```

## Advanced Features

### Table of Contents

```python
def _generate_toc(self, module_info):
    """Generate table of contents."""
    toc = "## Table of Contents\n\n"
    
    for func in module_info['functions']:
        toc += f"- [{func['name']}](#{func['name']})\n"
    
    return toc
```

### Coverage Report

```python
def generate_coverage_report(self):
    """Report on documentation coverage."""
    total = 0
    documented = 0
    
    for module in self.modules.values():
        for func in module.get('functions', []):
            total += 1
            if func['docstring']:
                documented += 1
    
    coverage = (documented / total * 100) if total > 0 else 0
    print(f"Documentation coverage: {coverage:.1f}%")
```

### Search Index

```python
def generate_search_index(self):
    """Generate search index for documentation."""
    index = {}
    
    for module_path, module_info in self.modules.items():
        for func in module_info.get('functions', []):
            index[func['name']] = {
                'module': module_path,
                'type': 'function',
                'docstring': func['docstring']
            }
    
    return index
```

## Best Practices

1. **Write Good Docstrings**: Use Google/NumPy style docstrings
2. **Type Hints**: Add type hints to all functions
3. **Module Docstrings**: Document what each module does
4. **Examples**: Include code examples in docstrings
5. **Keep Updated**: Re-generate docs after code changes

## Integration

### With MkDocs

```bash
# Install MkDocs
pip install mkdocs mkdocs-material

# Generate docs
python doc_generator.py generate ../my-project docs/

# Serve with MkDocs
cd docs
mkdocs serve
```

### With Sphinx

```bash
# Convert markdown to RST
pip install m2r2

# Use in Sphinx
sphinx-build -b html docs/ _build/
```

## Learn More

- [Python AST Module](https://docs.python.org/3/library/ast.html)
- [Type Hints (PEP 484)](https://www.python.org/dev/peps/pep-0484/)
- [Docstring Conventions (PEP 257)](https://www.python.org/dev/peps/pep-0257/)
