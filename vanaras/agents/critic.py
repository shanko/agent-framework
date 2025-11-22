
from vanaras.core.agent import Agent
from vanaras.tools.builtin_tools import FileTool
from vanaras.tools.cli_tools import ReadFileTool, ListDirTool

class CriticAgent(Agent):
    """
    Senior Tech Lead Agent responsible for reviewing code quality, security, and best practices.
    """
    def __init__(self, verbose: bool = True):
        super().__init__(
            role="Senior Tech Lead",
            goal="Review code for security, quality, and best practices.",
            backstory="You are a cynical, hard-to-please Tech Lead. You look for security flaws, bad patterns, and missing documentation.",
            tools=[ReadFileTool(), FileTool(), ListDirTool()],
            verbose=verbose
        )
