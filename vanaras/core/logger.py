
import json
import time
import os
from typing import Any, Dict

EVENTS_FILE = "vanaras_events.jsonl"

class Logger:
    """
    Logs events to a JSONL file for the dashboard to consume.
    """
    
    @staticmethod
    def log(event_type: str, data: Dict[str, Any]):
        """
        Log an event.
        Args:
            event_type: The type of event (e.g., "AGENT_START", "TASK_END")
            data: The data associated with the event.
        """
        event = {
            "timestamp": time.time(),
            "event": event_type,
            "data": data
        }
        
        try:
            with open(EVENTS_FILE, "a") as f:
                f.write(json.dumps(event) + "\n")
        except Exception as e:
            # Fail silently to not disrupt execution
            print(f"[Logger Error] Failed to log event: {e}")

logger = Logger()
