# Ruby Language Support Implementation Plan

## Overview
The Vanaras framework is a local-first agent framework for code tasks that currently supports Python and JavaScript. This plan outlines the changes needed to add full Ruby support across all framework components.

---

## Phase 1: Core Language Processing

### 1.1 AST Engine Enhancement (`vanaras/tools/ast_engine.py`)
**Current State:** Uses tree-sitter to parse Python and JavaScript files, extracting functions, classes, and imports.

**Required Changes:**
- Add tree-sitter-ruby grammar to `LANGS` dictionary:
  ```python
  "ruby": ("https://github.com/tree-sitter/tree-sitter-ruby.git", "ruby")
  ```
- Update `_detect_language_from_path()` to recognize `.rb` extension
- Enhance `parse_file()` to handle Ruby-specific node types:
  - `method` (Ruby methods)
  - `class` (Ruby classes)
  - `module` (Ruby modules)
  - `singleton_method` (Ruby class methods)
  - `require` / `require_relative` statements
  - `gem` dependencies (from Gemfile)
- Add Ruby-specific AST traversal logic in the `walk()` function

**Files to Modify:**
- `vanaras/tools/ast_engine.py:14-20` (LANGS dict)
- `vanaras/tools/ast_engine.py:71-77` (_detect_language_from_path)
- `vanaras/tools/ast_engine.py:101-141` (walk function)

---

### 1.2 Code Executor (`vanaras/tools/executor.py`)
**Current State:** Only executes Python scripts.

**Required Changes:**
- Create new function `run_ruby()` similar to `run_python()`:
  ```python
  def run_ruby(workspace: str, entrypoint: str, timeout: int = 10) -> Dict[str, Any]
  ```
- Use Ruby interpreter (`ruby` command) instead of `python`
- Handle Ruby-specific error messages
- Support Ruby bundler context (`bundle exec ruby`)

**New Function:**
```python
def run_ruby(workspace: str, entrypoint: str, timeout: int = 10, use_bundler: bool = False) -> Dict[str, Any]:
    """
    Run a Ruby script inside workspace.
    Args:
        workspace: workspace directory
        entrypoint: path to .rb file
        timeout: execution timeout in seconds
        use_bundler: whether to use bundle exec
    """
```

**Files to Modify:**
- `vanaras/tools/executor.py` (add new function)

---

### 1.3 Patch Engine Enhancement (`vanaras/tools/patch_engine.py`)
**Current State:** Validates patches using AST parsing after application.

**Required Changes:**
- No direct changes needed - the patch engine is language-agnostic
- The enhanced AST engine will automatically handle Ruby files when `parse_file()` is called
- May need to handle Ruby-specific patch patterns if they differ from Python

**Files to Monitor:**
- `vanaras/tools/patch_engine.py:60-70` (AST validation section)

---

## Phase 2: Project Analysis

### 2.1 Metadata Parser (`vanaras/analysis/metadata_parser.py`)
**Current State:** Parses package.json (Node.js), setup.py and pyproject.toml (Python).

**Required Changes:**
- Add `parse_gemfile()` method to parse Gemfile:
  ```python
  def parse_gemfile(self) -> Optional[Dict[str, Any]]:
      """Parse Gemfile for Ruby dependencies."""
  ```
- Add `parse_gemspec()` method to parse .gemspec files:
  ```python
  def parse_gemspec(self) -> Optional[Dict[str, Any]]:
      """Parse .gemspec file for Ruby gem metadata."""
  ```
- Update `_parse_all()` to include Ruby files
- Update `get_dependencies()` to include Ruby gems
- Parse common fields:
  - Gem name
  - Version
  - Dependencies (runtime and development)
  - Ruby version requirements
  - Source (rubygems.org, git, path)

**New Methods to Add:**
- `parse_gemfile()` - Extract gem dependencies using regex
- `parse_gemspec()` - Extract gem metadata from .gemspec files
- `parse_gemfile_lock()` - Optional: parse locked versions

**Files to Modify:**
- `vanaras/analysis/metadata_parser.py:26-41` (_parse_all method)
- `vanaras/analysis/metadata_parser.py:195-224` (get_dependencies method)

---

### 2.2 Project Loader (`vanaras/analysis/project_loader.py`)
**Current State:** Already detects Ruby via `.rb` extension in `get_languages()` at line 188.

**Required Changes:**
- Add Ruby-specific ignore patterns:
  - `.bundle/`
  - `vendor/bundle/`
  - `.gem`
  - `*.gem`
- Enhance file discovery to prioritize Ruby entry points:
  - `Rakefile`
  - `Gemfile`
  - `config.ru`
  - `bin/` directory scripts

**Files to Modify:**
- `vanaras/analysis/project_loader.py:50-54` (default_ignores list)

---

## Phase 3: Tool System

### 3.1 Builtin Tools (`vanaras/tools/builtin_tools.py`)
**Current State:** Validates Python syntax before writing .py files.

**Required Changes:**
- Update `tool_write_file()` to validate Ruby syntax for `.rb` files:
  ```python
  if p.endswith('.rb'):
      try:
          # Use Ruby syntax checker
          subprocess.run(['ruby', '-c'], input=content, text=True,
                        capture_output=True, check=True)
      except subprocess.CalledProcessError as e:
          return f"ERROR: Invalid Ruby syntax: {e.stderr}"
  ```
- Consider using Ruby's built-in syntax checker (`ruby -c`)

**Files to Modify:**
- `vanaras/tools/builtin_tools.py:58-67` (syntax validation section)

---

### 3.2 Tool Registry (`vanaras/tools/registry.py`)
**Current State:** Generic tool registry system.

**Required Changes:**
- Add Ruby-specific tools to the registry:
  - `run_ruby` tool
  - `bundle_install` tool
  - `rake_task` tool
  - `rubocop_check` tool (linting)
  - `rspec_test` tool (testing)

**New Tools to Register:**
```python
registry.register(ToolMetadata(
    name="run_ruby",
    description="Execute Ruby script with optional bundler support",
    category=ToolCategory.CODE,
    function=run_ruby,
    ...
))
```

---

## Phase 4: Templates & Examples

### 4.1 Ruby Templates
**Current State:** 9 templates for Python use cases.

**Required Changes:**
- Create Ruby-specific template directory: `vanaras/templates/ruby/`
- Add Ruby template variants:
  1. `ruby_web_scraper` - Using Nokogiri
  2. `ruby_api_client` - Using Faraday/HTTParty
  3. `ruby_cli_app` - Using Thor or OptionParser
  4. `ruby_data_pipeline` - Using Ruby ETL patterns
  5. `ruby_test_framework` - Using RSpec
  6. `rails_generator` - Rails-specific code generation

**New Template Structure:**
```
vanaras/templates/ruby/
├── __init__.py
├── web_scraper.py
├── api_client.py
├── cli_app.py
└── test_framework.py
```

---

### 4.2 Examples
**Current State:** Examples demonstrate Python code generation and patching.

**Required Changes:**
- Add Ruby examples to `examples/` directory:
  - `examples/ruby/ruby_code_patcher.py`
  - `examples/ruby/ruby_gem_analyzer.py`
  - `examples/ruby/rails_agent_demo.py`

---

## Phase 5: Configuration & CLI

### 5.1 Configuration (`vanaras/config.py`)
**Current State:** Basic configuration with Python-centric settings.

**Required Changes:**
- Add Ruby-specific configuration options:
  ```python
  RUBY_EXECUTABLE = os.getenv("VANARAS_RUBY_EXECUTABLE", "ruby")
  BUNDLE_EXECUTABLE = os.getenv("VANARAS_BUNDLE_EXECUTABLE", "bundle")
  RUBY_VERSION = os.getenv("VANARAS_RUBY_VERSION", None)
  ```

**Files to Modify:**
- `vanaras/config.py` (add Ruby configuration variables)

---

### 5.2 CLI Enhancement (`vanaras/cli/`)
**Current State:** Generic CLI that works with current tools.

**Required Changes:**
- Update `vanaras init` to support Ruby templates
- Add language detection and appropriate template suggestions
- Update help text to mention Ruby support

**Files to Modify:**
- `vanaras/cli/templates.py` (add Ruby templates)
- `vanaras/cli/main.py` (update help text)

---

## Phase 6: Testing

### 6.1 AST Tests
**Location:** `tests/test_ast.py`

**New Tests Needed:**
```python
def test_parse_simple_ruby(tmp_path):
    """Test parsing a simple Ruby file"""
    p = tmp_path / "t.rb"
    p.write_text("def hello\n  puts 'Hello'\nend\n")
    res = parse_file(str(p))
    assert 'functions' in res or 'error' in res

def test_parse_ruby_class(tmp_path):
    """Test parsing Ruby class with methods"""
    p = tmp_path / "user.rb"
    p.write_text("class User\n  def initialize(name)\n    @name = name\n  end\nend\n")
    res = parse_file(str(p))
    assert 'classes' in res
```

---

### 6.2 Executor Tests
**Location:** `tests/test_executor.py` (new file)

**New Tests Needed:**
```python
def test_run_ruby_simple():
    """Test running a simple Ruby script"""

def test_run_ruby_with_bundler():
    """Test running Ruby with bundle exec"""

def test_run_ruby_timeout():
    """Test Ruby execution timeout"""
```

---

### 6.3 Metadata Parser Tests
**Location:** `tests/analysis/test_metadata_parser.py`

**New Tests Needed:**
```python
def test_parse_gemfile():
    """Test parsing Gemfile"""

def test_parse_gemspec():
    """Test parsing .gemspec file"""

def test_get_ruby_dependencies():
    """Test extracting Ruby gem dependencies"""
```

---

### 6.4 Integration Tests
**Location:** `tests/test_integration.py`

**New Tests Needed:**
- End-to-end test creating a Ruby file
- Test patching Ruby code
- Test analyzing a Ruby project

---

## Phase 7: Documentation

### 7.1 Update Core Documentation
**Files to Update:**
- `README.md` - Add Ruby to supported languages
- `website/docs/getting-started/installation.md` - Add Ruby installation instructions
- `website/docs/core-concepts/architecture.md` - Document Ruby support
- `website/docs/api-reference/api-reference.md` - Add Ruby-specific APIs

---

### 7.2 Add Ruby Tutorials
**New Tutorial Files:**
- `website/docs/tutorials/ruby-web-scraper.md`
- `website/docs/tutorials/ruby-api-client.md`
- `website/docs/tutorials/rails-code-generator.md`
- `website/docs/tutorials/ruby-test-automation.md`

---

## Phase 8: Dependencies & Requirements

### 8.1 Python Dependencies
**File:** `requirements.txt`

**Note:** No new Python dependencies needed - tree-sitter handles Ruby grammar

---

### 8.2 System Dependencies
**Documentation Update:**
- Ruby interpreter (2.7+)
- Bundler
- Optional: RuboCop, RSpec

---

## Implementation Priority

### High Priority (Core Functionality)
1. AST Engine Ruby support (Phase 1.1)
2. Ruby Executor (Phase 1.2)
3. Builtin Tools validation (Phase 3.1)
4. Basic tests (Phase 6.1, 6.2)

### Medium Priority (Project Analysis)
5. Metadata Parser Gemfile support (Phase 2.1)
6. Configuration updates (Phase 5.1)
7. Tool Registry additions (Phase 3.2)

### Low Priority (Polish & Templates)
8. Ruby templates (Phase 4)
9. Documentation (Phase 7)
10. Advanced integration tests (Phase 6.4)

---

## Estimated Effort

- **Phase 1-3 (Core):** 3-5 days
- **Phase 4-5 (Templates/CLI):** 2-3 days
- **Phase 6 (Testing):** 2-3 days
- **Phase 7 (Documentation):** 1-2 days
- **Total:** 8-13 days of development time

---

## Risks & Considerations

1. **Tree-sitter Ruby Grammar:** May have differences in node naming compared to Python/JS
2. **Ruby Version Compatibility:** Need to test across Ruby 2.7, 3.0, 3.1+
3. **Bundler Integration:** Complex dependency resolution may require additional handling
4. **Rails Support:** Rails projects have special structure - may need dedicated support
5. **Gemfile.lock:** Should parse for exact versions but adds complexity

---

## Success Criteria

✅ Users can analyze Ruby projects with AST parsing
✅ Users can execute Ruby scripts through the framework
✅ Users can apply patches to Ruby files with validation
✅ Framework detects Ruby dependencies from Gemfile
✅ Ruby syntax validation works for file writes
✅ At least 2 Ruby templates available
✅ All tests pass for Ruby functionality
✅ Documentation covers Ruby usage

---

## Key Files Summary

### Files to Create
- `vanaras/templates/ruby/__init__.py`
- `vanaras/templates/ruby/web_scraper.py`
- `vanaras/templates/ruby/api_client.py`
- `tests/test_executor.py`
- `examples/ruby/ruby_code_patcher.py`

### Files to Modify
- `vanaras/tools/ast_engine.py` - Add Ruby grammar and parsing
- `vanaras/tools/executor.py` - Add run_ruby() function
- `vanaras/analysis/metadata_parser.py` - Add Gemfile parsing
- `vanaras/analysis/project_loader.py` - Add Ruby ignore patterns
- `vanaras/tools/builtin_tools.py` - Add Ruby syntax validation
- `vanaras/config.py` - Add Ruby configuration
- `tests/test_ast.py` - Add Ruby tests
- `README.md` - Update with Ruby support

---

## Next Steps

1. Review this plan with the team
2. Set up development branch: `feature/ruby-support`
3. Start with Phase 1 (Core Language Processing)
4. Implement incrementally with tests
5. Update documentation as features are completed
6. Beta test with sample Ruby projects
7. Gather feedback and iterate
8. Release as part of next minor version

---

**Plan Created:** 2025-11-24
**Framework Version:** 0.1.1
**Target Version:** 0.2.0 (with Ruby support)
