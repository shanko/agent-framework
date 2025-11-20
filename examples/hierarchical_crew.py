import sys
import os

# Add repo root to path
sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), "..")))

from vanaras.core.agent import Agent
from vanaras.core.task import Task
from vanaras.core.crew import Crew, Process
from vanaras.config import LLM_MODEL, LLM_URL

def main():
    print(f"🚀 Starting Hierarchical Crew (Manager Mode)...")
    
    # 1. Define the Manager
    manager = Agent(
        role="Project Manager",
        goal="Plan and oversee the execution of complex projects.",
        backstory="You are an experienced PM who knows how to break down goals into actionable tasks.",
        verbose=True
    )

    # 2. Define the Workers
    researcher = Agent(
        role="Researcher",
        goal="Find accurate information",
        backstory="You are a meticulous researcher.",
        verbose=True
    )

    writer = Agent(
        role="Writer",
        goal="Write engaging content",
        backstory="You are a creative writer.",
        verbose=True
    )

    # 3. Define the Goal (as a single high-level task)
    # In hierarchical mode, we don't need to define every step. Just the goal.
    goal_task = Task(
        description="Research the history of the Internet and write a short blog post about it.",
        expected_output="A blog post.",
        agent=None # Manager will assign
    )

    # 4. Create Crew
    crew = Crew(
        agents=[researcher, writer],
        tasks=[goal_task], # The main goal
        process=Process.HIERARCHICAL,
        manager_agent=manager,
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
