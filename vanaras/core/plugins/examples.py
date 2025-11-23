"""
Example implementations showing how to use the plugin system.

These are basic implementations for the open-source version.
Enterprise implementations would be in the vanaras-enterprise package.
"""

from typing import Dict, Optional, Any, List
from datetime import datetime
from .base import AuthProvider, AuditLogger


class BasicAuthProvider(AuthProvider):
    """
    Basic authentication provider (open source).
    
    This is a simple username/password authentication.
    Enterprise versions would use SAML, OAuth, LDAP, etc.
    """
    
    def __init__(self):
        # In production, this would be a database
        self._users = {
            'admin': {
                'password': 'admin123',  # In production: hashed password
                'user_id': 'user_001',
                'email': 'admin@example.com',
                'role': 'admin'
            }
        }
    
    def authenticate(self, credentials: Dict[str, Any]) -> Optional[Dict[str, Any]]:
        """
        Authenticate with username/password.
        
        Args:
            credentials: {'username': str, 'password': str}
            
        Returns:
            User info if successful
        """
        username = credentials.get('username')
        password = credentials.get('password')
        
        if not username or not password:
            return None
        
        user = self._users.get(username)
        if not user:
            return None
        
        # In production: use bcrypt or similar
        if user['password'] != password:
            return None
        
        return {
            'user_id': user['user_id'],
            'email': user['email'],
            'role': user['role'],
            'username': username
        }
    
    def validate_token(self, token: str) -> Optional[Dict[str, Any]]:
        """
        Validate authentication token.
        
        In production, this would validate JWT or session token.
        """
        # Basic implementation - just return None
        # Enterprise version would validate JWT
        return None


class ConsoleAuditLogger(AuditLogger):
    """
    Console audit logger (open source).
    
    Logs audit events to console/file.
    Enterprise versions would use database, ELK stack, etc.
    """
    
    def __init__(self, log_file: Optional[str] = None):
        """
        Initialize console audit logger.
        
        Args:
            log_file: Optional file to write logs to
        """
        self.log_file = log_file
        self._events = []
    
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
        """Log an audit event to console."""
        event = {
            'timestamp': datetime.utcnow().isoformat(),
            'event_type': event_type,
            'user_id': user_id,
            'resource_type': resource_type,
            'resource_id': resource_id,
            'action': action,
            'result': result,
            'metadata': metadata or {}
        }
        
        self._events.append(event)
        
        # Print to console
        print(f"[AUDIT] {event_type} | User: {user_id} | Result: {result}")
        
        # Write to file if specified
        if self.log_file:
            import json
            with open(self.log_file, 'a') as f:
                f.write(json.dumps(event) + '\n')
    
    def query_events(
        self,
        user_id: Optional[str] = None,
        event_type: Optional[str] = None,
        start_time: Optional[datetime] = None,
        end_time: Optional[datetime] = None,
        limit: int = 100
    ) -> List[Dict]:
        """Query audit events from in-memory store."""
        results = self._events.copy()
        
        # Filter by user_id
        if user_id:
            results = [e for e in results if e['user_id'] == user_id]
        
        # Filter by event_type
        if event_type:
            results = [e for e in results if e['event_type'] == event_type]
        
        # Filter by time range
        if start_time:
            start_iso = start_time.isoformat()
            results = [e for e in results if e['timestamp'] >= start_iso]
        
        if end_time:
            end_iso = end_time.isoformat()
            results = [e for e in results if e['timestamp'] <= end_iso]
        
        # Limit results
        return results[:limit]
