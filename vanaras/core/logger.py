import json
import time
import os
from typing import Any, Dict

LOG_FILE = "vanaras_events.jsonl"

class EventLogger:
    _instance = None

    def __new__(cls):
        if cls._instance is None:
            cls._instance = super(EventLogger, cls).__new__(cls)
            cls._instance._init()
        return cls._instance

    def _init(self):
        # Clear log file on start
        with open(LOG_FILE, "w") as f:
            f.write("")

    def log(self, event_type: str, data: Dict[str, Any]):
        event = {
            "timestamp": time.time(),
            "type": event_type,
            "data": data
        }
        with open(LOG_FILE, "a") as f:
            f.write(json.dumps(event) + "\n")

logger = EventLogger()
