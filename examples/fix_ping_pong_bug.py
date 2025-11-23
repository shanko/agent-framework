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
        return True # Proceed anyway, maybe it's already buggy

def main():
    # 1. Inject the bug
    if not inject_bug():
        return

    print("\n🕵️‍♂️ Starting QA Agent to find and fix the bug...\n")
    time.sleep(1)

    # 2. Create the QA Agent
    qa_engineer = Agent(
        role="Senior Python QA Engineer",
        goal="Fix bugs in the Ping Pong game code.",
        backstory="You are an expert at debugging Python code. You read files, identify logical errors, and rewrite the file with the fix.",
        tools=[FileTool()],
        verbose=True
    )

    # 3. Define the Task
    task = Task(
        description=(
            "The Ping Pong game in 'sandbox/ping_pong.py' has a bug: the ball is not moving at all.\n"
            "1. Read 'sandbox/ping_pong.py' to understand the code.\n"
            "2. Identify why the ball velocity is zero or why it's not updating.\n"
            "3. Fix the bug by setting a non-zero velocity (e.g., 5).\n"
            "4. Overwrite 'sandbox/ping_pong.py' with the FIXED code using the 'write_file' tool.\n"
            "IMPORTANT: You MUST provide the COMPLETE fixed code in the 'write_file' call."
        ),
        expected_output="Confirmation that the bug is fixed and the file is updated.",
        agent=qa_engineer
    )

    # 4. Run the Crew
    crew = Crew(
        agents=[qa_engineer],
        tasks=[task],
        verbose=True
    )

    result = crew.kickoff()

    print("\n\n########################")
    print("## Execution Result ##")
    print("########################\n")
    print(result)

    # Verification
    with open("sandbox/ping_pong.py", "r") as f:
        content = f.read()
        if "self.vx = 5" in content or "self.vx = -5" in content:
             print("\n✅ VERIFICATION PASSED: Ball velocity restored to non-zero value.")
        else:
             print("\n❌ VERIFICATION FAILED: Ball velocity still seems to be 0 or missing.")

if __name__ == "__main__":
    main()
