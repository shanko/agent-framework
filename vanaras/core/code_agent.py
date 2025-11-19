# vanaras/core/code_agent.py
from vanaras.tools import run_tool


class CodeAgent:
    def __init__(self):
        pass

    def execute(self, step: dict, workspace: str):
        # For now, map to tools
        if step.get("tool") == "write_file":
            # expects step.desc like "create sandbox/path/file.ext with content: ..."
            # naive parse: if contains 'with content:'
            desc = step.get("desc", "")
            if "with content:" in desc:
                parts = desc.split("with content:")
                path = parts[0].strip()
                content = parts[1].strip()
            else:
                # default placeholder file
                path = "sandbox/placeholder.txt"
                content = f"# created for step {step.get('id')}"
            return run_tool("write_file", {"path": path, "content": content})
        # read file step
        if step.get("tool") == "read_file":
            return run_tool("read_file", {"path": "sandbox/README.md"})
        return {"error": "unknown step"}
