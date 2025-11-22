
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
            backstory=(
                "You are a meticulous QA engineer who checks every detail. You run the code and verify it works.\n"
                "CRITICAL RULES:\n"
                "1. If a script times out, it's likely waiting for 'input()' or has an infinite loop.\n"
                "2. YOU MUST REMOVE ALL 'input()' calls for automated testing. Replace them with hardcoded values or mock inputs.\n"
                "3. Fix any syntax errors or runtime crashes immediately.\n"
                "4. Once the code runs successfully (exit code 0), return 'FINAL ANSWER: Validation Passed'."
            ),
            tools=[RunScriptTool(), ReadFileTool(), FileTool()],
            verbose=verbose
        )
