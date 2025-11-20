import sys
import os

# Add repo root to path
sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), "..")))

from vanaras.core.agent import Agent
from vanaras.core.task import Task
from vanaras.core.crew import Crew
from vanaras.tools.builtin_tools import FileTool

def main():
    print(f"🚀 Starting Human-in-the-Loop (HITL) Demo...")
    print("This agent will try to write a file. You will be asked to approve it.")
    
    # 1. Initialize Tool
    file_tool = FileTool()

    # 2. Define Agent with HITL enabled
    manager = Agent(
        role="Manager",
        goal="Manage important files",
        backstory="You are a careful manager who writes important memos.",
        tools=[file_tool],
        human_input=True, # <--- ENABLE HITL
        verbose=True
    )

    # 3. Define Task
    task = Task(
        description="Write a file named 'important_memo.txt' with the content 'This is a secret.'.",
        expected_output="Confirmation that the file was written.",
        agent=manager
    )

    # 4. Create Crew
    crew = Crew(
        agents=[manager],
        tasks=[task],
        verbose=True
    )

    # 5. Kickoff
    result = crew.kickoff()

    print("\n################################################")
    print("## Final Result ##")
    print("################################################\n")
    print(result)

if __name__ == "__main__":
    main()
