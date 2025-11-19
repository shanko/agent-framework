# vanaras/core/agent_manager.py
"""
Simple orchestrator. For now synchronous, minimal.
"""

from vanaras.core.planner_agent import PlannerAgent
from vanaras.core.code_agent import CodeAgent
from vanaras.core.memory_agent import MemoryAgent

planner = PlannerAgent()
code_agent = CodeAgent()
memory_agent = MemoryAgent()


def run_task(goal: str, workspace: str = "default"):
    plan = planner.plan(goal, workspace)
    logs = []
    for step in plan.get("steps", []):
        if step["type"] == "code":
            res = code_agent.execute(step, workspace)
            logs.append(res)
            memory_agent.add("system", f"Executed step: {step['id']} -> {res}", "task")
    return {"plan": plan, "logs": logs}
