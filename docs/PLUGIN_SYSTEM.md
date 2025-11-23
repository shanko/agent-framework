# Plugin System Documentation

## Overview

The Vanaras plugin system enables enterprise features to be added without modifying the core open-source codebase. This implements the **Open Core** model where:

- **Open Source**: Core framework with extension points
- **Enterprise**: Plugins that add premium features

## Architecture

```
vanaras/core/plugins/
├── __init__.py           # Package exports
├── base.py               # Base classes for plugins
├── features.py           # Feature flags
├── plugin_manager.py     # Plugin registration & discovery
└── examples.py           # Example implementations
```

## Core Components

### 1. Feature Flags

Control which features are enabled:

```python
from vanaras.core.plugins import features

# Check if feature is enabled
if features.is_enabled('rbac'):
    # Use RBAC
    pass

# Enable a feature (done by enterprise package)
features.enable('sso')

# Check if running enterprise version
if features.is_enterprise():
    print("Enterprise features available")
```

**Available Features**:

**Open Source** (always enabled):
- `basic_auth`
- `local_execution`
- `templates`
- `tool_registry`
- `memory_store`
- `dag_executor`

**Enterprise** (disabled by default):
- `sso`, `saml_auth`, `oauth_auth`, `ldap_auth`
- `rbac`
- `audit_logging`
- `data_encryption`
- `secret_management`
- `distributed_execution`
- `auto_scaling`
- `monitoring`, `tracing`
- `compliance_gdpr`, `compliance_soc2`, `compliance_hipaa`

### 2. Plugin Manager

Register and retrieve plugins:

```python
from vanaras.core.plugins import plugin_manager

# Register an auth provider
plugin_manager.register_auth_provider('saml', SAMLProvider)

# Get an auth provider
provider_class = plugin_manager.get_auth_provider('saml')
provider = provider_class()

# List all providers
providers = plugin_manager.list_auth_providers()
```

### 3. Base Classes

Extend these to create enterprise plugins:

#### AuthProvider

```python
from vanaras.core.plugins import AuthProvider

class SAMLProvider(AuthProvider):
    def authenticate(self, credentials):
        # SAML authentication logic
        pass
    
    def validate_token(self, token):
        # Token validation logic
        pass
```

#### AuditLogger

```python
from vanaras.core.plugins import AuditLogger

class DatabaseAuditLogger(AuditLogger):
    def log_event(self, event_type, user_id, **kwargs):
        # Log to database
        pass
    
    def query_events(self, **filters):
        # Query from database
        pass
```

#### StorageProvider

```python
from vanaras.core.plugins import StorageProvider

class S3StorageProvider(StorageProvider):
    def store(self, key, value):
        # Store in S3
        pass
    
    def retrieve(self, key):
        # Retrieve from S3
        pass
```

#### MonitoringProvider

```python
from vanaras.core.plugins import MonitoringProvider

class DatadogProvider(MonitoringProvider):
    def record_metric(self, name, value, tags=None):
        # Send to Datadog
        pass
    
    def start_trace(self, name):
        # Start distributed trace
        pass
```

## Usage Examples

### For Open Source Users

The plugin system is transparent - it just works:

```python
from vanaras import Agent

# Create agent (works without enterprise features)
agent = Agent(
    role="Researcher",
    goal="Research topics",
    backstory="Expert researcher"
)
```

### For Enterprise Users

Enterprise package enables features automatically:

```python
# Install enterprise package
# pip install vanaras-enterprise

import vanaras_enterprise  # Enables enterprise features
from vanaras import Agent

# Now has audit logging, RBAC, etc.
agent = Agent(
    role="Researcher",
    goal="Research topics",
    backstory="Expert researcher"
)
# Agent creation is automatically logged to audit system
```

### Creating Enterprise Plugins

**In vanaras-enterprise package**:

```python
# vanaras_enterprise/__init__.py

from vanaras.core.plugins import plugin_manager, features
from .security.auth import SAMLProvider, OAuthProvider
from .security.audit import DatabaseAuditLogger

# Register plugins
plugin_manager.register_auth_provider('saml', SAMLProvider)
plugin_manager.register_auth_provider('oauth', OAuthProvider)
plugin_manager.register_audit_logger('database', DatabaseAuditLogger)

# Enable features
features.enable('sso')
features.enable('saml_auth')
features.enable('oauth_auth')
features.enable('audit_logging')
features.enable('rbac')
```

## Integration with Core

The core framework checks for enterprise features:

```python
# vanaras/core/agent.py

class Agent:
    def __init__(self, ...):
        # ... initialization ...
        
        # Setup plugins if available
        self._setup_plugins()
    
    def _setup_plugins(self):
        """Setup enterprise plugins if available."""
        try:
            from vanaras.core.plugins import features, plugin_manager
            
            if features.is_enabled('audit_logging'):
                audit_logger_class = plugin_manager.get_audit_logger()
                if audit_logger_class:
                    self.audit_logger = audit_logger_class()
                    self._log_audit('agent.created', 'system')
        except ImportError:
            # Plugin system not available
            pass
```

## Testing

Run plugin system tests:

```bash
pytest tests/test_plugins.py -v
```

All tests should pass:
```
tests/test_plugins.py::test_feature_flags PASSED
tests/test_plugins.py::test_plugin_manager_auth_providers PASSED
tests/test_plugins.py::test_plugin_manager_audit_loggers PASSED
tests/test_plugins.py::test_basic_auth_provider PASSED
tests/test_plugins.py::test_console_audit_logger PASSED
tests/test_plugins.py::test_plugin_info PASSED
tests/test_plugins.py::test_is_enterprise PASSED
```

## Benefits

### For Open Source
✅ Clean, simple core framework  
✅ No enterprise code bloat  
✅ Easy to understand and contribute  
✅ MIT/Apache license  

### For Enterprise
✅ Add features without forking  
✅ Proprietary code stays private  
✅ Easy to maintain and update  
✅ Clear separation of concerns  

### For Both
✅ Graceful degradation (works without enterprise)  
✅ No breaking changes  
✅ Easy to test  
✅ Well-documented extension points  

## Next Steps

1. **For Open Source**: Plugin system is ready, no action needed
2. **For Enterprise**: Create `vanaras-enterprise` package with:
   - SAML/OAuth providers
   - Database audit logger
   - RBAC implementation
   - Encryption providers
   - Monitoring integrations

## See Also

- [Open Core Strategy](../open_core_strategy.md)
- [Enterprise Readiness Analysis](../enterprise_readiness_analysis.md)
- [Security Implementation Plan](../security_implementation_plan.md)
