# vanaras/core/metrics.py
import time
import json
from typing import Dict, Any, Optional
from datetime import datetime

class MetricsCollector:
    """
    Collects and tracks metrics for agent execution including tokens, time, tools, and errors.
    """
    
    def __init__(self):
        self.metrics = {
            "tokens": {
                "input": 0,
                "output": 0,
                "total": 0
            },
            "time": {
                "start": time.time(),
                "end": None,
                "duration": 0,
                "tasks": {}  # {task_name: duration}
            },
            "tools": {},  # {tool_name: {count, success, failures, total_time}}
            "steps": {
                "iterations": 0,
                "max_reached": 0,
                "retries": 0
            },
            "errors": [],
            "agents": {}  # {agent_role: {iterations, time, status}}
        }
    
    def track_llm_call(self, input_tokens: int, output_tokens: int):
        """Track tokens from an LLM call."""
        self.metrics["tokens"]["input"] += input_tokens
        self.metrics["tokens"]["output"] += output_tokens
        self.metrics["tokens"]["total"] += (input_tokens + output_tokens)
    
    def track_tool_call(self, tool_name: str, success: bool, duration: float):
        """Track a tool execution."""
        if tool_name not in self.metrics["tools"]:
            self.metrics["tools"][tool_name] = {
                "count": 0,
                "success": 0,
                "failures": 0,
                "total_time": 0
            }
        
        self.metrics["tools"][tool_name]["count"] += 1
        if success:
            self.metrics["tools"][tool_name]["success"] += 1
        else:
            self.metrics["tools"][tool_name]["failures"] += 1
        self.metrics["tools"][tool_name]["total_time"] += duration
    
    def track_iteration(self):
        """Track an agent iteration."""
        self.metrics["steps"]["iterations"] += 1
    
    def track_max_iterations_reached(self):
        """Track when max iterations is reached."""
        self.metrics["steps"]["max_reached"] += 1
    
    def track_retry(self):
        """Track a retry attempt."""
        self.metrics["steps"]["retries"] += 1
    
    def track_error(self, error_type: str, message: str, agent: Optional[str] = None):
        """Track an error."""
        self.metrics["errors"].append({
            "type": error_type,
            "message": message,
            "agent": agent,
            "timestamp": time.time()
        })
    
    def track_agent(self, role: str, iterations: int, duration: float, status: str):
        """Track agent performance."""
        self.metrics["agents"][role] = {
            "iterations": iterations,
            "duration": duration,
            "status": status
        }
    
    def track_task_time(self, task_name: str, duration: float):
        """Track time for a specific task."""
        self.metrics["time"]["tasks"][task_name] = duration
    
    def finalize(self):
        """Finalize metrics collection."""
        self.metrics["time"]["end"] = time.time()
        self.metrics["time"]["duration"] = self.metrics["time"]["end"] - self.metrics["time"]["start"]
    
    def get_summary(self) -> Dict[str, Any]:
        """Get a summary of metrics."""
        total_tools = sum(tool["count"] for tool in self.metrics["tools"].values())
        total_errors = len(self.metrics["errors"])
        
        return {
            "duration": f"{self.metrics['time']['duration']:.1f}s",
            "tokens": self.metrics["tokens"]["total"],
            "tools_used": total_tools,
            "iterations": self.metrics["steps"]["iterations"],
            "errors": total_errors,
            "cost_estimate": self._estimate_cost()
        }
    
    def _estimate_cost(self) -> str:
        """Estimate cost based on tokens (Ollama is free, but show $0.00)."""
        # For Ollama (local): $0.00
        # For future OpenAI integration: calculate based on pricing
        return "$0.00 (Ollama)"
    
    def generate_report(self) -> str:
        """Generate a detailed markdown report."""
        self.finalize()
        
        duration_str = f"{int(self.metrics['time']['duration'] // 60)}m {int(self.metrics['time']['duration'] % 60)}s"
        
        report = f"""# Execution Metrics Report

**Duration:** {duration_str}
**Status:** ✅ Success

## Token Usage
- Input Tokens: {self.metrics['tokens']['input']:,}
- Output Tokens: {self.metrics['tokens']['output']:,}
- Total: {self.metrics['tokens']['total']:,}
- Estimated Cost: {self._estimate_cost()}

## Tool Usage
| Tool | Calls | Success | Failures | Avg Time |
|------|-------|---------|----------|----------|
"""
        
        for tool_name, stats in self.metrics["tools"].items():
            avg_time = stats["total_time"] / stats["count"] if stats["count"] > 0 else 0
            report += f"| {tool_name} | {stats['count']} | {stats['success']} | {stats['failures']} | {avg_time:.2f}s |\n"
        
        if self.metrics["agents"]:
            report += "\n## Agent Performance\n"
            report += "| Agent | Iterations | Time | Status |\n"
            report += "|-------|------------|------|--------|\n"
            
            for role, stats in self.metrics["agents"].items():
                duration = f"{stats['duration']:.1f}s"
                report += f"| {role} | {stats['iterations']} | {duration} | {stats['status']} |\n"
        
        if self.metrics["errors"]:
            report += "\n## Errors\n"
            for i, error in enumerate(self.metrics["errors"], 1):
                agent_str = f" ({error['agent']})" if error['agent'] else ""
                report += f"{i}. **{error['type']}**{agent_str}: {error['message']}\n"
        
        report += f"\n## Summary\n"
        report += f"- Total Iterations: {self.metrics['steps']['iterations']}\n"
        report += f"- Retries: {self.metrics['steps']['retries']}\n"
        report += f"- Max Iterations Reached: {self.metrics['steps']['max_reached']}\n"
        
        return report
    
    def save_report(self, path: str = "metrics_report.md"):
        """Save the metrics report to a file."""
        report = self.generate_report()
        with open(path, "w") as f:
            f.write(report)
        return path
    
    def to_dict(self) -> Dict[str, Any]:
        """Convert metrics to dictionary for JSON serialization."""
        return self.metrics
