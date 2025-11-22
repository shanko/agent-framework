
from vanaras.core.agent import Agent
from vanaras.tools.builtin_tools import FileTool
from vanaras.tools.cli_tools import ReadFileTool, RunScriptTool

class ValidationAgent(Agent):
    """
    Senior QA Engineer Agent responsible for running and validating code.
    """
    def __init__(self, verbose: bool = True):
        super().__init__(
            role="Senior QA Engineer",
            goal="Rigorously test the code to ensure it runs without errors and meets requirements.",
            backstory="You are a meticulous QA engineer who checks every detail. You run the code and verify it works.",
            tools=[RunScriptTool(), ReadFileTool(), FileTool()],
            verbose=verbose
        )
