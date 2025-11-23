---
sidebar_position: 2
---

# Plugin System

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
