# vanaras/core/planner_agent.py
"""
PlannerAgent: uses LLM (stub) to create step list.
"""

import json
from vanaras.config import LLM_URL, LLM_MODEL
import requests


class PlannerAgent:
    def __init__(self):
        pass

    def plan(self, goal: str, workspace: str = "default") -> dict:
        # Minimal: one step create file if goal contains 'create file'
        steps = []
        if "create file" in goal.lower():
            # naive parse
            parts = goal.split("create file")
            if len(parts) > 1:
                rest = parts[1].strip()
                steps.append(
                    {
                        "id": "s1",
                        "type": "code",
                        "desc": f"create {rest}",
                        "tool": "write_file",
                    }
                )
        # fallback - single step ask
        if not steps:
            steps.append(
                {
                    "id": "s1",
                    "type": "code",
                    "desc": f"Investigate: {goal}",
                    "tool": "read_file",
                }
            )
        return {"goal": goal, "steps": steps}
