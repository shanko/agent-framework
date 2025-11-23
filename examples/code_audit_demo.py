import os
import sys
import time

# Add the project root to the python path
sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), "..")))

from vanaras.core.agent import Agent
from vanaras.core.task import Task
from vanaras.core.crew import Crew
from vanaras.tools.builtin_tools import FileTool

def inject_bug():
    print("🐛 Injecting bug into sandbox/ping_pong.py...")
    file_path = "sandbox/ping_pong.py"
    
    if not os.path.exists(file_path):
        print(f"❌ Error: {file_path} does not exist. Please run create_ping_pong.py first.")
        return False

    with open(file_path, "r") as f:
        content = f.read()
    
    # The bug: Set ball velocity to 0 so it doesn't move
    if "self.vx = 5" in content:
        buggy_content = content.replace("self.vx = 5", "self.vx = 0")
        buggy_content = buggy_content.replace("self.vy = 5", "self.vy = 0")
        
        with open(file_path, "w") as f:
            f.write(buggy_content)
        print("✅ Bug injected: Ball velocity set to 0.")
        return True
    else:
        print("⚠️ Could not find 'self.vx = 5' to inject bug. File might already be modified.")
        return True

def main():
    # 1. Inject the bug
    if not inject_bug():
        return

    print("\n🕵️‍♂️ Starting Code Auditor Agent...\n")
    time.sleep(1)

    # 2. Create the Auditor Agent
    # Note: We don't tell it about the specific bug. Just "Audit code".
    auditor = Agent(
        role="Senior Python Code Auditor",
        goal="Ensure code quality, correctness, and functionality.",
        backstory="You are a meticulous code reviewer. You read code, simulate its execution in your mind to find logic errors, and fix them.",
        tools=[FileTool()],
        verbose=True
    )

    # 3. Define the Task
    # Generic instructions to find ANY bug.
    task = Task(
        description=(
            "Perform a comprehensive code audit of 'sandbox/ping_pong.py'.\n"
            "1. Read the file.\n"
            "2. Analyze the logic for any bugs, infinite loops, or non-functional components (e.g., objects that should move but don't).\n"
            "3. If you find any CRITICAL issues that prevent the game from working correctly, fix them.\n"
            "4. Overwrite the file with the fixed code using 'write_file'.\n"
            "IMPORTANT: Provide the COMPLETE fixed code."
        ),
        expected_output="A report of issues found and confirmation that the code has been fixed.",
        agent=auditor
    )

    # 4. Run the Crew
    crew = Crew(
        agents=[auditor],
        tasks=[task],
        verbose=True
    )

    result = crew.kickoff()

    print("\n\n########################")
    print("## Audit Result ##")
    print("########################\n")
    print(result)

    # Verification
    with open("sandbox/ping_pong.py", "r") as f:
        content = f.read()
        if "self.vx = 5" in content or "self.vx = -5" in content:
             print("\n✅ VERIFICATION PASSED: Auditor found and fixed the velocity bug!")
        elif "self.vx = 0" in content:
             print("\n❌ VERIFICATION FAILED: Auditor missed the bug. Velocity is still 0.")
        else:
             print("\n❓ VERIFICATION UNCERTAIN: Velocity is neither 0 nor 5. Check file manually.")

if __name__ == "__main__":
    main()
