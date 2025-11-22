# vanaras/core/dag_executor.py
from concurrent.futures import ThreadPoolExecutor, wait, FIRST_COMPLETED
from typing import List, Dict, Any
import networkx as nx
from vanaras.core.task import Task

class DAGExecutor:
    """
    Executes tasks in parallel respecting dependencies using a DAG (Directed Acyclic Graph).
    """
    
    def __init__(self, tasks: List[Task], max_parallel: int = 3, metrics_collector=None):
        self.tasks = {task.task_id: task for task in tasks}
        self.max_parallel = max_parallel
        self.metrics = metrics_collector
        self.graph = self._build_graph()
        
    def _build_graph(self) -> nx.DiGraph:
        """Build directed graph from tasks and check for cycles."""
        G = nx.DiGraph()
        
        # Add all nodes
        for task_id in self.tasks.keys():
            G.add_node(task_id)
        
        # Add edges for dependencies
        for task_id, task in self.tasks.items():
            for dep in task.dependencies:
                G.add_edge(dep.task_id, task_id)
        
        # Check for cycles
        if not nx.is_directed_acyclic_graph(G):
            cycles = list(nx.simple_cycles(G))
            raise ValueError(f"Circular dependencies detected: {cycles}")
        
        return G
    
    def get_ready_tasks(self) -> List[Task]:
        """Get tasks whose dependencies are all completed."""
        ready = []
        for task_id, task in self.tasks.items():
            if task.status == "pending":
                # Check if all dependencies are completed
                deps_met = all(
                    dep.status == "completed" 
                    for dep in task.dependencies
                )
                if deps_met:
                    ready.append(task)
        return ready
    
    def execute(self) -> Dict[str, Any]:
        """Execute tasks in parallel respecting dependencies."""
        from vanaras.core.logger import logger
        
        with ThreadPoolExecutor(max_workers=self.max_parallel) as executor:
            futures = {}
            
            while not self._all_done():
                # Get tasks ready to run
                ready = self.get_ready_tasks()
                
                # Submit to thread pool
                for task in ready:
                    task.status = "running"
                    logger.log("TASK_START", {
                        "task_id": task.task_id,
                        "description": task.description,
                        "agent": task.agent.role if task.agent else None
                    })
                    
                    future = executor.submit(
                        task.execute, 
                        metrics_collector=self.metrics
                    )
                    futures[future] = task
                
                if not futures:
                    # No tasks ready and none running - check for failures blocking progress
                    if not self._all_done():
                        pending = [t for t in self.tasks.values() if t.status == "pending"]
                        failed = [t for t in self.tasks.values() if t.status == "failed"]
                        if failed and pending:
                            # Some tasks failed, blocking others
                            for task in pending:
                                task.status = "failed"
                                task.error = "Dependency failed"
                    break
                
                # Wait for any task to complete
                done, _ = wait(futures.keys(), return_when=FIRST_COMPLETED)
                
                for future in done:
                    task = futures.pop(future)
                    try:
                        task.result = future.result()
                        task.status = "completed"
                        logger.log("TASK_END", {
                            "task_id": task.task_id,
                            "description": task.description,
                            "status": "completed"
                        })
                    except Exception as e:
                        task.status = "failed"
                        task.error = str(e)
                        logger.log("TASK_END", {
                            "task_id": task.task_id,
                            "description": task.description,
                            "status": "failed",
                            "error": str(e)
                        })
        
        # Return summary
        return self._get_summary()
    
    def _all_done(self) -> bool:
        """Check if all tasks are completed or failed."""
        return all(
            task.status in ["completed", "failed"] 
            for task in self.tasks.values()
        )
    
    def _get_summary(self) -> Dict[str, Any]:
        """Get execution summary."""
        completed = [t for t in self.tasks.values() if t.status == "completed"]
        failed = [t for t in self.tasks.values() if t.status == "failed"]
        
        # Combine results from completed tasks
        combined_result = "\n\n".join([
            f"Task: {task.description}\nResult: {task.result}"
            for task in completed
        ])
        
        if failed:
            combined_result += "\n\n=== FAILED TASKS ===\n"
            combined_result += "\n".join([
                f"Task: {task.description}\nError: {task.error}"
                for task in failed
            ])
        
        return {
            "total": len(self.tasks),
            "completed": len(completed),
            "failed": len(failed),
            "summary": combined_result
        }
