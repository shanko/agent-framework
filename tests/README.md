# Integration Testing

## Overview
Comprehensive integration test suite that validates all core functionality before PR merges.

## Running Tests

### Locally
```bash
# From project root
python tests/integration_test.py
```

### In CI/CD
Tests run automatically on:
- Pull requests to `main` or `develop`
- Pushes to `main` or `develop`

## Test Coverage

### 1. Module Imports ✅
- Verifies all core modules can be imported
- Checks for missing dependencies

### 2. Agent Lifecycle ✅
- Agent creation with tools
- Method availability (`execute`, `execute_task`, `_build_system_prompt`)
- System prompt generation

### 3. Task Dependencies (DAG) ✅
- Task creation with dependencies
- DAG structure validation
- Status initialization

### 4. Crew Execution Processes ✅
- SEQUENTIAL process
- HIERARCHICAL process
- DAG process

### 5. Metrics Tracking ✅
- Token tracking (input/output)
- Tool usage tracking
- Error tracking
- Summary generation
- Report generation

### 6. DAG Executor ✅
- Valid DAG creation
- Cycle detection
- Graph validation

### 7. File Operations ✅
- File read/write
- Path safety checks
- File size limits (1MB)

### 8. LLM Retry Logic ✅
- Retry mechanism presence
- Metrics collector integration

### 9. Event Logging ✅
- Event logging to JSONL
- Log file creation

### 10. Resource Limits ✅
- Max task limit (10 tasks)
- Validation error handling

## Exit Codes
- `0`: All tests passed ✅
- `1`: One or more tests failed ❌

## Test Output Example
```
🧪 VANARAS INTEGRATION TEST SUITE
============================================================
Running comprehensive tests for PR validation...
============================================================

TEST 1: Module Imports
============================================================
✅ PASS: Module Imports

TEST 2: Agent Lifecycle
============================================================
✅ PASS: Agent Lifecycle

...

============================================================
RESULTS: 10/10 tests passed (100.0%)
============================================================

✅ ALL TESTS PASSED - PR is ready to merge!
```

## Adding New Tests

To add a new test:

1. Create a new method in `IntegrationTestSuite` class:
```python
def test_your_feature(self):
    """Test X: Description."""
    print("\n" + "=" * 60)
    print("TEST X: Your Feature")
    print("=" * 60)
    
    try:
        # Your test logic
        assert condition, "Error message"
        
        self.log_test("Your Feature", True)
        return True
    except Exception as e:
        self.log_test("Your Feature", False, str(e))
        return False
```

2. Add to `run_all_tests()` method:
```python
tests = [
    # ... existing tests ...
    self.test_your_feature,
]
```

## CI/CD Integration

The GitHub Actions workflow (`.github/workflows/integration-tests.yml`) automatically:
1. Sets up Python 3.11
2. Installs dependencies
3. Runs integration tests
4. Uploads test artifacts

## Requirements
- Python 3.8+
- All dependencies from `requirements.txt`
- `networkx` for DAG testing
