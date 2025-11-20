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
            self.system_prompt = "You are a coding agent. Return JSON steps."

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
                    return {"goal": goal, "steps": [], "error": "Failed to parse JSON from LLM"}
            else:
                return {"goal": goal, "steps": [], "error": "No JSON found in LLM response"}
                
        return {"goal": goal, "steps": plan_data.get("steps", [])}
