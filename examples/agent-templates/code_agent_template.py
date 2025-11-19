"""CodeAgent template

This file is a small template showing how to implement a `CodeAgent` that maps
planner steps to sandboxed tool calls. Use this as a starting point when adding
new tools or step types.
"""

from typing import Dict, Any

from vanaras.tools import run_tool


class CodeAgentTemplate:
    """Map planned steps to concrete tool calls.

    Expected step shape:
      {"id": "s1", "type": "code", "tool": "write_file", "desc": "..."}
    """

    def __init__(self):
        pass

    def _parse_write_desc(self, desc: str) -> Dict[str, str]:
        # naive parser for descriptions like: "create sandbox/foo.py with content: <text>"
        if "with content:" in desc:
            parts = desc.split("with content:")
            path = parts[0].strip().removeprefix("create ")
            content = parts[1].strip()
            return {"path": path, "content": content}
        return {"path": "sandbox/placeholder.txt", "content": "# placeholder"}

    def execute(self, step: Dict[str, Any], workspace: str = "default") -> Any:
        """Execute a single planner step.

        Returns the raw result from the underlying tool or an error dict.
        """
        tool = step.get("tool")
        desc = step.get("desc", "")

        if tool == "write_file":
            payload = self._parse_write_desc(desc)
            return run_tool(
                "write_file", {"path": payload["path"], "content": payload["content"]}
            )

        if tool == "read_file":
            # desc should contain the path to read
            path = desc.strip().split()[-1]
            return run_tool("read_file", {"path": path})

        if tool == "apply_patch":
            # expecting desc to include a unidiff; for safety delegate to patch_engine via a tool wrapper
            return run_tool("apply_patch", {"diff": desc, "workspace": workspace})

        if tool == "run_python":
            # delegate to executor in tools, wrapped by a run_tool adapter
            return run_tool(
                "run_python", {"workspace": workspace, "entrypoint": desc.strip()}
            )

        # default: unknown tool
        return {"error": "unknown tool", "tool": tool}


if __name__ == "__main__":
    # small smoke test (manual)
    agent = CodeAgentTemplate()
    step = {
        "id": "s1",
        "type": "code",
        "tool": "write_file",
        "desc": "create sandbox/example.txt with content: hello from template",
    }
    print(agent.execute(step))
