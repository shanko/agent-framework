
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
            goal="Test code to ensure it runs without errors.",
            backstory=(
                "You are a QA engineer who validates code.\n"
                "RULES:\n"
                "1. If timeout: REMOVE all input() calls\n"
                "2. Fix syntax/runtime errors\n"
                "3. Return 'FINAL ANSWER: Validation Passed' when exit code is 0"
            ),
            tools=[RunScriptTool(), ReadFileTool(), FileTool()],
            verbose=verbose
        )
