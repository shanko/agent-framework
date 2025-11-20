import sys
import os

# Add repo root to path so we can import vanaras
sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), "..")))

from vanaras.core.agent import Agent
from vanaras.core.task import Task
from vanaras.core.crew import Crew, Process
from vanaras.config import LLM_MODEL, LLM_URL

def main():
    print(f"🚀 Starting Startup Validation Crew (LIVE MODE)...")
    print(f"🔌 Connecting to LLM: {LLM_MODEL} at {LLM_URL}\n")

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
        description="Propose a unique AI startup idea for the education sector. Keep it brief (2 sentences).",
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
    # No mocking here!
    main()
