"""
Base classes for enterprise plugins.
"""

from abc import ABC, abstractmethod
from typing import Dict, Any, Optional, List
from datetime import datetime


class AuthProvider(ABC):
    """Base class for authentication providers."""
    
    @abstractmethod
    def authenticate(self, credentials: Dict[str, Any]) -> Optional[Dict[str, Any]]:
        """
        Authenticate user with credentials.
        
        Args:
            credentials: Authentication credentials
            
        Returns:
            User info dict if successful, None otherwise
        """
        pass
    
    @abstractmethod
    def validate_token(self, token: str) -> Optional[Dict[str, Any]]:
        """
        Validate authentication token.
        
        Args:
            token: Authentication token
            
        Returns:
            User info dict if valid, None otherwise
        """
        pass


class AuditLogger(ABC):
    """Base class for audit logging."""
    
    @abstractmethod
    def log_event(
        self,
        event_type: str,
        user_id: str,
        resource_type: Optional[str] = None,
        resource_id: Optional[str] = None,
        action: Optional[str] = None,
        result: str = "success",
        metadata: Optional[Dict] = None
    ):
        """
        Log an audit event.
        
        Args:
            event_type: Type of event (e.g., 'auth.login', 'resource.create')
            user_id: User who performed the action
            resource_type: Type of resource affected
            resource_id: ID of resource affected
            action: Action performed
            result: Result of action ('success' or 'failure')
            metadata: Additional event metadata
        """
        pass
    
    @abstractmethod
    def query_events(
        self,
        user_id: Optional[str] = None,
        event_type: Optional[str] = None,
        start_time: Optional[datetime] = None,
        end_time: Optional[datetime] = None,
        limit: int = 100
    ) -> List[Dict]:
        """
        Query audit events.
        
        Args:
            user_id: Filter by user ID
            event_type: Filter by event type
            start_time: Filter by start time
            end_time: Filter by end time
            limit: Maximum number of results
            
        Returns:
            List of audit events
        """
        pass


class StorageProvider(ABC):
    """Base class for storage providers."""
    
    @abstractmethod
    def store(self, key: str, value: Any):
        """Store a value."""
        pass
    
    @abstractmethod
    def retrieve(self, key: str) -> Optional[Any]:
        """Retrieve a value."""
        pass
    
    @abstractmethod
    def delete(self, key: str):
        """Delete a value."""
        pass


class MonitoringProvider(ABC):
    """Base class for monitoring/observability providers."""
    
    @abstractmethod
    def record_metric(self, name: str, value: float, tags: Optional[Dict] = None):
        """Record a metric."""
        pass
    
    @abstractmethod
    def start_trace(self, name: str) -> str:
        """Start a distributed trace and return trace ID."""
        pass
    
    @abstractmethod
    def end_trace(self, trace_id: str):
        """End a distributed trace."""
        pass
