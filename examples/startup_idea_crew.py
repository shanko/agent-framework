import sys
import os

# Add repo root to path so we can import vanaras
sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), "..")))

from vanaras.core.agent import Agent
from vanaras.core.task import Task
from vanaras.core.crew import Crew, Process

def main():
    print("🚀 Starting Startup Validation Crew...\n")

    # 1. Define Agents with distinct Personas
    founder = Agent(
        role="Visionary Founder",
        goal="Generate innovative AI startup ideas",
        backstory="You are a serial entrepreneur who loves disruptive technology.",
        verbose=True
    )

    analyst = Agent(
        role="Market Analyst",
        goal="Analyze market viability and competition",
        backstory="You are a cynical ex-VC who tears apart bad ideas with data.",
        verbose=True
    )

    tech_lead = Agent(
        role="CTO",
        goal="Propose a robust technical architecture",
        backstory="You are a pragmatic engineer who values stability and scalability.",
        verbose=True
    )

    # 2. Define Tasks
    task_idea = Task(
        description="Propose a unique AI startup idea for the education sector.",
        expected_output="A clear value proposition and elevator pitch.",
        agent=founder
    )

    task_analysis = Task(
        description="Analyze the proposed idea. Identify 3 major risks and 2 competitors.",
        expected_output="A risk assessment report.",
        agent=analyst
    )

    task_tech = Task(
        description="Outline the high-level architecture (frontend, backend, AI model) for this idea.",
        expected_output="A tech stack recommendation.",
        agent=tech_lead
    )

    # 3. Create Crew
    crew = Crew(
        agents=[founder, analyst, tech_lead],
        tasks=[task_idea, task_analysis, task_tech],
        process=Process.SEQUENTIAL,
        verbose=True
    )

    # 4. Kickoff
    result = crew.kickoff()

    print("\n################################################")
    print("## Final Result (Tech Stack Recommendation) ##")
    print("################################################\n")
    print(result)

if __name__ == "__main__":
    # Optional: Mock LLM for demonstration if no local LLM is running
    # To run with real LLM, comment out this block.
    from unittest.mock import patch
    print("⚠️  Running with MOCKED LLM for demonstration purposes. ⚠️\n")
    with patch("vanaras.core.agent.ask_llm") as mock_ask:
        mock_ask.side_effect = [
            {"message": {"content": "Idea: AI Tutor for Cats. Pitch: Duolingo for felines."}},
            {"message": {"content": "Risks: Cats can't read. Competitors: Laser pointers."}},
            {"message": {"content": "Stack: React Native (for owners), IoT Laser Projector, YOLOv8 for cat detection."}}
        ]
        main()
