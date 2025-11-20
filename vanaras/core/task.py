from typing import Optional, Any

class Task:
    def __init__(
        self, 
        description: str, 
        expected_output: str, 
        agent: Optional[Any] = None
    ):
        self.description = description
        self.expected_output = expected_output
        self.agent = agent
        self.output = None

    def execute(self, context: str = "") -> str:
        if not self.agent:
            raise ValueError("Task has no agent assigned.")
        return self.agent.execute_task(self, context)
