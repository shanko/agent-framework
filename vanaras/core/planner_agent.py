import os
import json
import re
from vanaras.llm.llm_client import ask_llm


class PlannerAgent:
    def __init__(self):
        # Load system prompt
        prompt_path = os.path.join(os.path.dirname(__file__), "../llm/system_prompt.txt")
        if os.path.exists(prompt_path):
            with open(prompt_path, "r") as f:
                self.system_prompt = f.read()
        else:
            self.system_prompt = (
                "You are an expert software architect. Your goal is to break down a complex coding task into smaller, sequential steps.\n"
                "Return ONLY a JSON object with a 'tasks' key containing a list of tasks.\n"
                "Each task must have:\n"
                "- 'description': Detailed instruction for the developer.\n"
                "- 'expected_output': What the task should produce (e.g. 'File created').\n"
                "- 'assigned_agent': 'Developer' (default).\n"
                "\nExample:\n"
                "{\n"
                "  \"tasks\": [\n"
                "    {\"description\": \"Create main.py with basic logic\", \"expected_output\": \"main.py created\", \"assigned_agent\": \"Developer\"},\n"
                "    {\"description\": \"Add database connection\", \"expected_output\": \"db.py created\", \"assigned_agent\": \"Developer\"}\n"
                "  ]\n"
                "}"
            )

    def plan(self, goal: str, workspace: str = "default") -> dict:
        messages = [
            {"role": "system", "content": self.system_prompt},
            {"role": "user", "content": f"Goal: {goal}\nWorkspace: {workspace}"}
        ]
        
        response = ask_llm(messages)
        
        if "error" in response:
            return {"goal": goal, "steps": [], "error": response["error"]}
            
        # Extract content from Ollama response
        # Ollama: response["message"]["content"]
        content = response.get("message", {}).get("content", "")
        print(f"[DEBUG] Planner Raw LLM Response: {content[:200]}...") # Debug print
        
        # Parse JSON from content
        try:
            # Try direct parse
            plan_data = json.loads(content)
        except json.JSONDecodeError:
            # Try to find JSON block
            match = re.search(r"\{.*\}", content, re.DOTALL)
            if match:
                try:
                    plan_data = json.loads(match.group(0))
                except:
                    return {"goal": goal, "tasks": [], "error": "Failed to parse JSON from LLM"}
            else:
                return {"goal": goal, "tasks": [], "error": "No JSON found in LLM response"}
                
        # Expecting {"tasks": [{"description": "...", "expected_output": "...", "assigned_agent": "..."}]}
        tasks = plan_data.get("tasks", [])
        
        # Log plan creation
        from vanaras.core.logger import logger
        logger.log("PLAN_CREATED", {"goal": goal, "tasks": tasks})
        
        return {"goal": goal, "tasks": tasks}
