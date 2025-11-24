import os
import sys

# Add the project root to the python path so we can import vanaras
sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), "..")))

from vanaras.core.agent import Agent
from vanaras.core.task import Task
from vanaras.core.crew import Crew
from vanaras.tools.builtin_tools import FileTool

def main():
    # 1. Create the Agent
    # We give the agent the 'FileTool' so it can write the code to a file.
    developer = Agent(
        role="Senior Python Game Developer",
        goal="Create a fully functional Ping Pong game in Python.",
        backstory="You are an expert in Python and Pygame. You write clean, commented, and bug-free code.",
        tools=[FileTool()],
        verbose=True
    )

    # 2. Define the Task
    # We explicitly tell the agent where to save the file.
    task = Task(
        description=(
            "Write a complete, single-file Python script for a Ping Pong game using the 'pygame' library. "
            "The game should have:\n"
            "- A paddle for the player (controlled by keys).\n"
            "- A ball that bounces off walls and the paddle.\n"
            "- A simple AI opponent or a second player paddle.\n"
            "- Score tracking.\n"
            "IMPORTANT: You MUST use the 'write_file' tool to save the code to 'sandbox/ping_pong.py'. "
            "Do not just print the code.\n"
            "CRITICAL: Do NOT use 'input()' or any blocking calls that wait for user interaction. "
            "The game should run automatically or be playable without initial blocking prompts."
        ),
        expected_output="A confirmation that the file 'sandbox/ping_pong.py' has been created successfully.",
        agent=developer
    )

    # 3. Create the Crew
    crew = Crew(
        agents=[developer],
        tasks=[task],
        verbose=True
    )

    # 4. Kickoff!
    print("🏓 Kicking off the Ping Pong Game Generator Crew...")
    result = crew.kickoff()
    
    print("\n\n########################")
    print("## Execution Result ##")
    print("########################\n")
    print(result)
    
    # Check if file exists
    if os.path.exists("sandbox/ping_pong.py"):
        print("\n✅ Success! 'sandbox/ping_pong.py' was created.")
        print("You can run it with: python sandbox/ping_pong.py")
    else:
        print("\n❌ Warning: 'sandbox/ping_pong.py' was NOT found. The agent might have failed to save it.")

if __name__ == "__main__":
    main()
