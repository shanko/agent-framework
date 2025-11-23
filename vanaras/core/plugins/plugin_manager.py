"""
Plugin manager for enterprise features.
"""

from typing import Dict, Type, Optional, Any
import logging
from .base import AuthProvider, AuditLogger, StorageProvider, MonitoringProvider

logger = logging.getLogger(__name__)


class PluginManager:
    """Manage enterprise plugins and providers."""
    
    def __init__(self):
        """Initialize plugin manager."""
        self._auth_providers: Dict[str, Type[AuthProvider]] = {}
        self._audit_loggers: Dict[str, Type[AuditLogger]] = {}
        self._storage_providers: Dict[str, Type[StorageProvider]] = {}
        self._monitoring_providers: Dict[str, Type[MonitoringProvider]] = {}
        self._plugins: Dict[str, Any] = {}
    
    # Authentication Providers
    
    def register_auth_provider(self, name: str, provider: Type[AuthProvider]):
        """
        Register an authentication provider.
        
        Args:
            name: Provider name (e.g., 'saml', 'oauth', 'ldap')
            provider: AuthProvider class
        """
        self._auth_providers[name] = provider
        logger.info(f"Registered auth provider: {name}")
    
    def get_auth_provider(self, name: str) -> Optional[Type[AuthProvider]]:
        """
        Get an authentication provider.
        
        Args:
            name: Provider name
            
        Returns:
            AuthProvider class or None
        """
        return self._auth_providers.get(name)
    
    def list_auth_providers(self) -> list:
        """
        List all registered authentication providers.
        
        Returns:
            List of provider names
        """
        return list(self._auth_providers.keys())
    
    # Audit Loggers
    
    def register_audit_logger(self, name: str, logger_class: Type[AuditLogger]):
        """
        Register an audit logger.
        
        Args:
            name: Logger name
            logger_class: AuditLogger class
        """
        self._audit_loggers[name] = logger_class
        logger.info(f"Registered audit logger: {name}")
    
    def get_audit_logger(self, name: str = 'default') -> Optional[Type[AuditLogger]]:
        """
        Get an audit logger.
        
        Args:
            name: Logger name
            
        Returns:
            AuditLogger class or None
        """
        return self._audit_loggers.get(name)
    
    # Storage Providers
    
    def register_storage_provider(self, name: str, provider: Type[StorageProvider]):
        """
        Register a storage provider.
        
        Args:
            name: Provider name (e.g., 'postgresql', 's3')
            provider: StorageProvider class
        """
        self._storage_providers[name] = provider
        logger.info(f"Registered storage provider: {name}")
    
    def get_storage_provider(self, name: str) -> Optional[Type[StorageProvider]]:
        """
        Get a storage provider.
        
        Args:
            name: Provider name
            
        Returns:
            StorageProvider class or None
        """
        return self._storage_providers.get(name)
    
    # Monitoring Providers
    
    def register_monitoring_provider(self, name: str, provider: Type[MonitoringProvider]):
        """
        Register a monitoring provider.
        
        Args:
            name: Provider name (e.g., 'datadog', 'newrelic')
            provider: MonitoringProvider class
        """
        self._monitoring_providers[name] = provider
        logger.info(f"Registered monitoring provider: {name}")
    
    def get_monitoring_provider(self, name: str) -> Optional[Type[MonitoringProvider]]:
        """
        Get a monitoring provider.
        
        Args:
            name: Provider name
            
        Returns:
            MonitoringProvider class or None
        """
        return self._monitoring_providers.get(name)
    
    # Generic Plugins
    
    def register_plugin(self, name: str, plugin: Any):
        """
        Register a generic plugin.
        
        Args:
            name: Plugin name
            plugin: Plugin instance or class
        """
        self._plugins[name] = plugin
        logger.info(f"Registered plugin: {name}")
    
    def get_plugin(self, name: str) -> Optional[Any]:
        """
        Get a plugin.
        
        Args:
            name: Plugin name
            
        Returns:
            Plugin instance or None
        """
        return self._plugins.get(name)
    
    def has_plugin(self, name: str) -> bool:
        """
        Check if a plugin is registered.
        
        Args:
            name: Plugin name
            
        Returns:
            True if plugin exists
        """
        return name in self._plugins
    
    # Utility Methods
    
    def get_info(self) -> Dict[str, Any]:
        """
        Get information about registered plugins.
        
        Returns:
            Dict with plugin counts and names
        """
        return {
            'auth_providers': list(self._auth_providers.keys()),
            'audit_loggers': list(self._audit_loggers.keys()),
            'storage_providers': list(self._storage_providers.keys()),
            'monitoring_providers': list(self._monitoring_providers.keys()),
            'plugins': list(self._plugins.keys()),
            'total_plugins': (
                len(self._auth_providers) +
                len(self._audit_loggers) +
                len(self._storage_providers) +
                len(self._monitoring_providers) +
                len(self._plugins)
            )
        }


# Global plugin manager instance
plugin_manager = PluginManager()
