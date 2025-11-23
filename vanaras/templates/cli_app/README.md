# CLI App Generator Template

Generate production-ready CLI applications with argparse, config management, and logging.

## Features

- **Argparse-based CLI**: Built-in Python argument parsing
- **Subcommands**: Support for multiple commands
- **Config Management**: YAML configuration files
- **Logging**: Structured logging with levels
- **Production-Ready**: Complete project structure with setup.py

## Quick Start

### Generate a CLI App

```bash
vanaras init cli_app --output my-generator
cd my-generator
python cli_generator.py create --name myapp --commands init,run,deploy
```

Output:
```
🔧 Generating CLI app: myapp

✅ Generated 9 files:
  • myapp/myapp.py
  • myapp/config.py
  • myapp/logger.py
  • myapp/commands/__init__.py
  • myapp/commands/init.py
  • myapp/commands/run.py
  • myapp/commands/deploy.py
  • myapp/setup.py
  • myapp/README.md
  • myapp/config.yaml.example

🚀 Next steps:
  cd myapp
  python myapp.py --help
  python myapp.py init --help
```

### Use Generated CLI

```bash
cd myapp
python myapp.py --help
python myapp.py init
python myapp.py run --verbose
python myapp.py deploy --config production.yaml
```

## Generated Structure

```
myapp/
├── myapp.py              # Main CLI entry point
├── config.py             # Configuration management
├── logger.py             # Logging setup
├── commands/
│   ├── __init__.py
│   ├── init.py           # Init command
│   ├── run.py            # Run command
│   └── deploy.py         # Deploy command
├── config.yaml.example   # Sample configuration
├── setup.py              # Package setup
└── README.md             # Generated documentation
```

## Features in Detail

### 1. **Argument Parsing**

Generated CLI uses argparse with:
- Global options (`--config`, `--verbose`, `--version`)
- Subcommands with individual parsers
- Help text auto-generation

### 2. **Configuration**

YAML-based config with dot notation:

```python
config = Config('config.yaml')
db_host = config.get('database.host', 'localhost')
```

### 3. **Logging**

Structured logging with levels:

```python
logger.info("Starting operation")
logger.debug("Debug details")
logger.error("Error occurred")
```

### 4. **Command Structure**

Each command has two functions:

```python
def setup_parser(parser):
    """Setup arguments for this command."""
    parser.add_argument('--option', help='Example option')

def execute(args):
    """Execute the command."""
    print(f"Running with option: {args.option}")
```

## Customization

### Add New Commands

1. **Generate with more commands**:
   ```bash
   python cli_generator.py create --name myapp --commands init,run,deploy,test,build
   ```

2. **Or add manually**:
   ```bash
   # Create commands/newcmd.py
   # Implement setup_parser() and execute()
   # Import in myapp.py
   ```

### Customize Config

Edit `config.yaml`:

```yaml
app:
  name: myapp
  version: 1.0.0

database:
  host: localhost
  port: 5432

logging:
  level: INFO
```

### Add Dependencies

Edit `setup.py`:

```python
install_requires=[
    "pyyaml",
    "requests",  # Add your deps
    "click",
],
```

## Advanced Features

### Environment Variables

```python
# In config.py
import os

class Config:
    def get(self, key, default=None):
        # Check environment first
        env_key = key.upper().replace('.', '_')
        env_value = os.getenv(env_key)
        if env_value:
            return env_value
        
        # Then check config file
        return super().get(key, default)
```

### Shell Completion

Add to generated CLI:

```python
# In myapp.py
parser.add_argument(
    '--install-completion',
    action='store_true',
    help='Install shell completion'
)
```

### Plugin System

```python
# In myapp.py
def load_plugins():
    """Load plugins from plugins/ directory."""
    import importlib
    for plugin in os.listdir('plugins'):
        if plugin.endswith('.py'):
            importlib.import_module(f'plugins.{plugin[:-3]}')
```

## Best Practices

1. **Error Handling**: Add try/except in execute() functions
2. **Validation**: Validate arguments before execution
3. **Documentation**: Keep help text clear and concise
4. **Testing**: Write tests for each command
5. **Versioning**: Use semantic versioning

## Learn More

- [argparse Documentation](https://docs.python.org/3/library/argparse.html)
- [PyYAML Documentation](https://pyyaml.org/wiki/PyYAMLDocumentation)
- [Python Logging](https://docs.python.org/3/library/logging.html)
