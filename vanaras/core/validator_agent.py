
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
                "1. If timeout: Report that input() calls must be removed\n"
                "2. If syntax/runtime errors: Report the EXACT error and line number\n"
                "3. DO NOT fix bugs yourself - report them clearly\n"
                "4. Return 'FINAL ANSWER: Validation Passed' when exit code is 0\n"
                "5. Return 'FINAL ANSWER: Bugs Found - [description]' if errors exist"
            ),
            tools=[RunScriptTool(), ReadFileTool()],  # Removed FileTool - validator should not modify code
            verbose=verbose
        )
