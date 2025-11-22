from typing import List, Optional
from enum import Enum
from vanaras.core.agent import Agent
from vanaras.core.task import Task

class Process(Enum):
    SEQUENTIAL = "sequential"
    HIERARCHICAL = "hierarchical"
    DAG = "dag"

class Crew:
    def __init__(
        self,
        agents: List[Agent],
        tasks: List[Task],
        process: Process = Process.SEQUENTIAL,
        manager_agent: Optional[Agent] = None,
        verbose: bool = False
    ):
        MAX_TASKS = 10  # Prevent resource exhaustion
        
        if len(tasks) > MAX_TASKS:
            raise ValueError(
                f"Too many tasks ({len(tasks)}). Maximum is {MAX_TASKS} tasks per crew.\n"
                f"Consider breaking your request into smaller chunks."
            )
        
        self.agents = agents
        self.tasks = tasks
        self.process = process
        self.manager_agent = manager_agent
        self.verbose = verbose
        
        # Initialize metrics collector
        from vanaras.core.metrics import MetricsCollector
        self.metrics = MetricsCollector()

    def kickoff(self) -> str:
        """
        Starts the execution of the crew.
        """
        import time
        start_time = time.time()
        
        if self.process == Process.SEQUENTIAL:
            result = self._execute_sequential()
        elif self.process == Process.HIERARCHICAL:
            result = self._execute_hierarchical()
        elif self.process == Process.DAG:
            result = self._execute_dag()
        else:
            raise NotImplementedError(f"Process {self.process} not implemented yet.")
        
        # Finalize metrics and save report
        self.metrics.finalize()
        try:
            report_path = self.metrics.save_report("metrics_report.md")
            print(f"\n📊 Metrics report saved to: {report_path}")
        except Exception as e:
            print(f"\n⚠️  Could not save metrics report: {e}")
        
        # Print summary
        summary = self.metrics.get_summary()
        print(f"\n📈 Execution Summary: {summary['duration']} | Tokens: {summary['tokens']:,} | Tools: {summary['tools_used']} | Errors: {summary['errors']}")
        
        return result

    def _execute_dag(self) -> str:
        """Execute tasks using DAG with parallel execution."""
        from vanaras.core.dag_executor import DAGExecutor
        from vanaras.core.logger import logger
        import json
        
        logger.log("CREW_START", {"process": "dag", "tasks": len(self.tasks)})
        
        if self.verbose:
            print(f"\n[Crew] Executing {len(self.tasks)} tasks using DAG (parallel) execution...")
        
        # Create DAG executor
        executor = DAGExecutor(
            tasks=self.tasks,
            max_parallel=3,  # TODO: Make configurable
            metrics_collector=self.metrics
        )
        
        # Execute
        summary = executor.execute()
        
        logger.log("CREW_END", {"process": "dag", "summary": summary})
        
        if self.verbose:
            print(f"\n[Crew] DAG execution complete: {summary['completed']}/{summary['total']} tasks completed")
        
        # Return combined results
        return summary.get("summary", json.dumps(summary, indent=2))

    def _execute_hierarchical(self) -> str:
        from vanaras.core.logger import logger
        import json
        
        logger.log("CREW_START", {"process": "hierarchical", "manager": self.manager_agent.role if self.manager_agent else "None"})
        
        if not self.manager_agent:
            raise ValueError("Hierarchical process requires a manager_agent.")

        # 1. Planning Phase
        if self.verbose:
            print(f"\n[Crew] Manager {self.manager_agent.role} is planning the tasks...")

        agents_info = [a.to_dict() for a in self.agents]
        
        # If tasks are provided, use the first one's description as the goal, otherwise generic
        goal = self.tasks[0].description if self.tasks else "Achieve the user's objective."
        
        planning_task = Task(
            description=(
                f"Goal: {goal}\n"
                f"Available Agents: {json.dumps(agents_info, indent=2)}\n"
                f"Create a detailed plan. Break the goal into sequential tasks.\n"
                f"For each task, specify the 'description', 'expected_output', and 'assigned_agent' (must match a role from the list).\n"
                f"Return ONLY a JSON object with a 'tasks' key containing the list of tasks."
            ),
            expected_output="JSON list of tasks",
            agent=self.manager_agent
        )
        
        plan_json = planning_task.execute()
        
        # Parse Plan
        try:
            # Clean up potential markdown code blocks
            if "```json" in plan_json:
                plan_json = plan_json.split("```json")[1].split("```")[0].strip()
            elif "```" in plan_json:
                plan_json = plan_json.split("```")[1].split("```")[0].strip()
                
            plan_data = json.loads(plan_json)
            tasks_data = plan_data.get("tasks", [])
        except Exception as e:
            logger.log("CREW_ERROR", {"error": f"Failed to parse plan: {e}"})
            return f"Error parsing manager plan: {e}"

        if self.verbose:
            print(f"[Crew] Manager created {len(tasks_data)} tasks.")

        # 2. Execution Phase
        context = ""
        final_result = ""
        
        for i, task_data in enumerate(tasks_data):
            # Find agent
            agent_role = task_data.get("assigned_agent")
            agent = next((a for a in self.agents if a.role == agent_role), None)
            
            if not agent:
                if self.verbose:
                    print(f"[Crew] Warning: Agent {agent_role} not found. Assigning to first agent.")
                agent = self.agents[0]

            task = Task(
                description=task_data.get("description"),
                expected_output=task_data.get("expected_output"),
                agent=agent
            )
            
            logger.log("TASK_START", {
                "task_index": i,
                "description": task.description,
                "agent": agent.role
            })
            
            if self.verbose:
                print(f"\n[Crew] Starting Task {i+1}: {task.description[:50]}...")

            result = task.execute(context)
            
            logger.log("TASK_END", {
                "task_index": i,
                "output": result[:100] + "..." if len(result) > 100 else result
            })

            context += f"\nTask {i+1} Output:\n{result}\n"
            final_result = result # Last task result is the final result for now
            
            if self.verbose:
                print(f"[Crew] Task {i+1} Completed.")

        logger.log("CREW_END", {"result": "completed"})
        return final_result

    def _execute_sequential(self) -> str:
        from vanaras.core.logger import logger
        
        logger.log("CREW_START", {"process": "sequential", "task_count": len(self.tasks)})
        
        context = ""
        result = ""
        
        for i, task in enumerate(self.tasks):
            if self.verbose:
                print(f"\n[Crew] Starting Task {i+1}: {task.description[:50]}...")
            
            # Ensure task has an agent
            if not task.agent:
                if self.agents:
                    task.agent = self.agents[0]
                else:
                    raise ValueError("Task has no agent and crew has no agents.")

            logger.log("TASK_START", {
                "task_index": i,
                "description": task.description,
                "agent": task.agent.role
            })

            # Execute task with context from previous tasks
            if self.verbose:
                print(f"\n✨ Working on it ({task.agent.role})...")
            result = task.execute(context)
            task.output = result
            
            logger.log("TASK_END", {
                "task_index": i,
                "output": result[:100] + "..." if len(result) > 100 else result
            })
            
            # Update context for next task
            context += f"\nTask {i+1} Output:\n{result}\n"
            
            if self.verbose:
                print(f"[Crew] Task {i+1} Completed.")
        
        logger.log("CREW_END", {"result": "completed"})
        return result
