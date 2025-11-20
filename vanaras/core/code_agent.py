import re
from vanaras.tools import run_tool


class CodeAgent:
    def __init__(self):
        pass

    def execute(self, step: dict, workspace: str):
        # For now, map to tools
        if step.get("tool") == "write_file":
            # Check for direct args first
            path = step.get("path") or step.get("args", {}).get("path")
            content = step.get("content") or step.get("args", {}).get("content")
            
            if not (path and content):
                # Fallback to regex parsing
                desc = step.get("desc", "")
                match = re.search(r"create\s+(.+?)\s+with\s+content:\s*(.*)", desc, re.DOTALL | re.IGNORECASE)
                if match:
                    path = match.group(1).strip()
                    content = match.group(2).strip()
                else:
                    path = "sandbox/placeholder.txt"
                    content = f"# created for step {step.get('id')}"
            
            return run_tool("write_file", {"path": path, "content": content})

        # read file step
        if step.get("tool") == "read_file":
            # Check for direct args first
            path = step.get("path") or step.get("args", {}).get("path")
            
            if not path:
                # Fallback to regex parsing
                desc = step.get("desc", "")
                path = "sandbox/README.md"  # default
                match = re.search(r"read\s+(?:file\s+)?(.+)", desc, re.IGNORECASE)
                if match:
                    path = match.group(1).strip()
            
            return run_tool("read_file", {"path": path})
        return {"error": "unknown step"}
