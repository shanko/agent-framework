from typing import Optional, Any, List
import uuid

class Task:
    def __init__(
        self, 
        description: str, 
        expected_output: str, 
        agent: Optional[Any] = None,
        dependencies: Optional[List['Task']] = None,
        task_id: Optional[str] = None
    ):
        self.task_id = task_id or str(uuid.uuid4())
        self.description = description
        self.expected_output = expected_output
        self.agent = agent
        self.dependencies = dependencies or []
        self.output = None
        
        # DAG execution fields
        self.status = "pending"  # pending, running, completed, failed
        self.result = None
        self.error = None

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
