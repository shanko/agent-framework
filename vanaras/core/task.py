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

    def execute(self, metrics_collector=None) -> str:
        """
        Execute the task using the assigned agent.
        """
        if self.agent:
            return self.agent.execute(
                task=self.description,
                expected_output=self.expected_output,
                metrics_collector=metrics_collector
            )
        return "No agent assigned to this task."
