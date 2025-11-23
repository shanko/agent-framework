import os
import sys
import time

# Add the project root to the python path
sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), "..")))

from vanaras.core.agent import Agent
from vanaras.core.task import Task
from vanaras.core.crew import Crew
from vanaras.tools.builtin_tools import FileTool, PatchTool

def inject_bug():
    print("🐛 Injecting bug into sandbox/ping_pong.py...")
    file_path = "sandbox/ping_pong.py"
    
    if not os.path.exists(file_path):
        print(f"❌ Error: {file_path} does not exist. Please run create_ping_pong.py first.")
        return False

    with open(file_path, "r") as f:
        content = f.read()
    
    # The bug: Set ball velocity to 0
    if "self.vx = 5" in content:
        buggy_content = content.replace("self.vx = 5", "self.vx = 0")
        buggy_content = buggy_content.replace("self.vy = 5", "self.vy = 0")
        
        with open(file_path, "w") as f:
            f.write(buggy_content)
        print("✅ Bug injected: Ball velocity set to 0.")
        return True
    else:
        print("⚠️ Could not inject bug. Creating a simple buggy file instead...")
        # Create a simple test file
        buggy_code = '''import pygame

# Ball class with bug
class Ball:
    def __init__(self):
        self.x = 400
        self.y = 300
        self.vx = 0  # BUG: Should be 5
        self.vy = 0  # BUG: Should be 5
'''
        with open(file_path, "w") as f:
            f.write(buggy_code)
        print("✅ Created simple buggy file for demonstration.")
        return True

def main():
    # 1. Inject the bug
    if not inject_bug():
        return

    print("\n🔧 Starting Patch-Based Bug Fixer Agent...\n")
    time.sleep(1)

    # 2. Create the Bug Fixer Agent with PatchTool
    bug_fixer = Agent(
        role="Senior Python Bug Fixer",
        goal="Identify and fix bugs using minimal code changes.",
        backstory="You are an expert at identifying bugs and creating precise patches. You use the apply_patch tool to make surgical fixes.",
        tools=[FileTool(), PatchTool()],  # Give both tools
        verbose=True
    )

    # 3. Define the Task
    task = Task(
        description=(
            "The Ping Pong game in 'sandbox/ping_pong.py' has a bug: the ball is not moving.\n"
            "Steps:\n"
            "1. Use 'write_file' with path='sandbox/ping_pong.py' and content='' to READ the file (tool will show current content in error)\n"
            "   OR just analyze based on common bugs.\n"
            "2. Identify the likely bug (hint: check Ball velocity initialization).\n"
            "3. Use 'apply_patch' to fix it by replacing the buggy line(s).\n"
            "   - file_path: 'sandbox/ping_pong.py'\n"
            "   - old_text: the exact buggy line (e.g., 'self.vx = 0')\n"
            "   - new_text: the fixed line (e.g., 'self.vx = 5')\n"
            "IMPORTANT: For apply_patch, provide EXACT text to replace, including whitespace."
        ),
        expected_output="Confirmation that the bug is patched.",
        agent=bug_fixer
    )

    # 4. Run the Crew
    crew = Crew(
        agents=[bug_fixer],
        tasks=[task],
        verbose=True
    )

    result = crew.kickoff()

    print("\n\n########################")
    print("## Patch Result ##")
    print("########################\n")
    print(result)

    # Verification
    with open("sandbox/ping_pong.py", "r") as f:
        content = f.read()
        if "self.vx = 5" in content or "self.vx = -5" in content:
             print("\n✅ VERIFICATION PASSED: Bug fixed! Ball velocity is now non-zero.")
        elif "self.vx = 0" in content:
             print("\n❌ VERIFICATION FAILED: Bug still present. Velocity is still 0.")
        else:
             print("\n❓ VERIFICATION UNCERTAIN: Could not find velocity assignment.")

if __name__ == "__main__":
    main()
