"""
Feature flags for enterprise features.
"""

import os
from typing import Dict, Set


class FeatureFlags:
    """Manage feature availability."""
    
    def __init__(self):
        """Initialize feature flags."""
        self._features: Dict[str, bool] = {
            # Open source features (always enabled)
            'basic_auth': True,
            'local_execution': True,
            'templates': True,
            'tool_registry': True,
            'memory_store': True,
            'dag_executor': True,
            
            # Enterprise features (disabled by default)
            'sso': False,
            'saml_auth': False,
            'oauth_auth': False,
            'ldap_auth': False,
            'rbac': False,
            'audit_logging': False,
            'data_encryption': False,
            'secret_management': False,
            'distributed_execution': False,
            'auto_scaling': False,
            'monitoring': False,
            'tracing': False,
            'compliance_gdpr': False,
            'compliance_soc2': False,
            'compliance_hipaa': False,
        }
        
        self._enabled_features: Set[str] = set()
    
    def is_enabled(self, feature: str) -> bool:
        """
        Check if a feature is enabled.
        
        Args:
            feature: Feature name
            
        Returns:
            True if enabled, False otherwise
        """
        # Check environment variable override
        env_key = f"VANARAS_FEATURE_{feature.upper()}"
        env_value = os.getenv(env_key)
        if env_value is not None:
            return env_value.lower() in ('true', '1', 'yes')
        
        # Check if explicitly enabled
        if feature in self._enabled_features:
            return True
        
        # Check default value
        return self._features.get(feature, False)
    
    def enable(self, feature: str):
        """
        Enable a feature.
        
        This is called by enterprise packages to enable their features.
        
        Args:
            feature: Feature name to enable
        """
        self._enabled_features.add(feature)
        self._features[feature] = True
    
    def disable(self, feature: str):
        """
        Disable a feature.
        
        Args:
            feature: Feature name to disable
        """
        self._enabled_features.discard(feature)
        self._features[feature] = False
    
    def get_enabled_features(self) -> Set[str]:
        """
        Get all enabled features.
        
        Returns:
            Set of enabled feature names
        """
        return {
            feature for feature, enabled in self._features.items()
            if enabled or feature in self._enabled_features
        }
    
    def is_enterprise(self) -> bool:
        """
        Check if any enterprise features are enabled.
        
        Returns:
            True if running with enterprise features
        """
        enterprise_features = {
            'sso', 'saml_auth', 'oauth_auth', 'ldap_auth',
            'rbac', 'audit_logging', 'data_encryption',
            'secret_management', 'distributed_execution',
            'auto_scaling', 'monitoring', 'tracing',
            'compliance_gdpr', 'compliance_soc2', 'compliance_hipaa'
        }
        
        return any(self.is_enabled(f) for f in enterprise_features)


# Global feature flags instance
features = FeatureFlags()
