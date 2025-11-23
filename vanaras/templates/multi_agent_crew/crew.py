#!/usr/bin/env python3
"""
Multi-Agent Crew
Demonstrates orchestrating multiple agents with DAG-based task dependencies.
"""

from vanaras.core.agent import Agent
from vanaras.core.task import Task
from vanaras.core.crew import Crew, Process


def create_research_crew():
    """
    Create a research crew with Planner → Researcher → Writer → Critic workflow.
    """
    # Define agents
    planner = Agent(
        role="Research Planner",
        goal="Break down research topics into actionable subtasks",
        backstory="You excel at decomposing complex questions into clear research steps.",
        tools=["read_file", "list_dir"]
    )
    
    researcher = Agent(
        role="Researcher",
        goal="Gather comprehensive information on assigned topics",
        backstory="You are thorough and fact-oriented, always citing sources.",
        tools=["search_memories", "read_file"]
    )
    
    writer = Agent(
        role="Technical Writer",
        goal="Transform research into clear, concise documentation",
        backstory="You write with clarity and precision, making complex topics accessible.",
        tools=["write_file", "read_file"]
    )
    
    critic = Agent(
        role="Quality Critic",
        goal="Review and improve the final output",
        backstory="You have high standards and provide constructive feedback.",
        tools=["read_file"]
    )
    
    # Define tasks with dependencies
    plan_task = Task(
        description="Create a research plan for: 'How does the Vanaras Tool Registry work?'",
        agent=planner,
        expected_output="A structured list of research subtasks"
    )
    
    research_task = Task(
        description="Execute the research plan and gather information",
        agent=researcher,
        expected_output="Comprehensive research notes with sources",
        dependencies=[plan_task]  # Waits for plan_task to complete
    )
    
    write_task = Task(
        description="Write a technical document based on the research",
        agent=writer,
        expected_output="A well-structured markdown document",
        dependencies=[research_task]  # Waits for research_task
    )
    
    review_task = Task(
        description="Review the document and suggest improvements",
        agent=critic,
        expected_output="Feedback and final approval",
        dependencies=[write_task]  # Waits for write_task
    )
    
    # Create crew
    crew = Crew(
        agents=[planner, researcher, writer, critic],
        tasks=[plan_task, research_task, write_task, review_task],
        process=Process.DAG,  # Use DAG executor for dependency resolution
        verbose=True
    )
    
    return crew


def create_parallel_crew():
    """
    Create a crew with parallel tasks (no dependencies).
    """
    # Define agents
    code_analyzer = Agent(
        role="Code Analyzer",
        goal="Analyze code quality and structure",
        backstory="You find bugs and suggest improvements.",
        tools=["read_file", "list_dir"]
    )
    
    doc_writer = Agent(
        role="Documentation Writer",
        goal="Write API documentation",
        backstory="You create clear, comprehensive docs.",
        tools=["read_file", "write_file"]
    )
    
    test_writer = Agent(
        role="Test Writer",
        goal="Write unit tests",
        backstory="You ensure code is well-tested.",
        tools=["read_file", "write_file"]
    )
    
    # Define parallel tasks (no dependencies)
    analyze_task = Task(
        description="Analyze the codebase for issues",
        agent=code_analyzer,
        expected_output="Code quality report"
    )
    
    doc_task = Task(
        description="Write API documentation",
        agent=doc_writer,
        expected_output="API reference document"
    )
    
    test_task = Task(
        description="Write unit tests",
        agent=test_writer,
        expected_output="Test suite"
    )
    
    # Create crew - tasks will run in parallel
    crew = Crew(
        agents=[code_analyzer, doc_writer, test_writer],
        tasks=[analyze_task, doc_task, test_task],
        process=Process.DAG,
        verbose=True
    )
    
    return crew


def create_complex_dag_crew():
    """
    Create a crew with complex DAG dependencies.
    
    Dependency graph:
        A (plan)
        ├── B (research_1)
        ├── C (research_2)
        └── D (research_3)
            ├── E (synthesize)
            └── F (write)
                └── G (review)
    """
    # Agents
    planner = Agent(role="Planner", goal="Plan research", backstory="Strategic thinker")
    researcher_1 = Agent(role="Researcher 1", goal="Research topic 1", backstory="Expert in area 1")
    researcher_2 = Agent(role="Researcher 2", goal="Research topic 2", backstory="Expert in area 2")
    researcher_3 = Agent(role="Researcher 3", goal="Research topic 3", backstory="Expert in area 3")
    synthesizer = Agent(role="Synthesizer", goal="Combine research", backstory="Integrative thinker")
    writer = Agent(role="Writer", goal="Write report", backstory="Clear communicator")
    reviewer = Agent(role="Reviewer", goal="Review quality", backstory="Detail-oriented")
    
    # Tasks
    task_a = Task(description="Create research plan", agent=planner, expected_output="Plan")
    task_b = Task(description="Research topic 1", agent=researcher_1, expected_output="Notes", dependencies=[task_a])
    task_c = Task(description="Research topic 2", agent=researcher_2, expected_output="Notes", dependencies=[task_a])
    task_d = Task(description="Research topic 3", agent=researcher_3, expected_output="Notes", dependencies=[task_a])
    task_e = Task(description="Synthesize findings", agent=synthesizer, expected_output="Summary", dependencies=[task_b, task_c, task_d])
    task_f = Task(description="Write report", agent=writer, expected_output="Report", dependencies=[task_e])
    task_g = Task(description="Review report", agent=reviewer, expected_output="Approval", dependencies=[task_f])
    
    crew = Crew(
        agents=[planner, researcher_1, researcher_2, researcher_3, synthesizer, writer, reviewer],
        tasks=[task_a, task_b, task_c, task_d, task_e, task_f, task_g],
        process=Process.DAG,
        verbose=True
    )
    
    return crew


def main():
    """
    Run different crew configurations.
    """
    import sys
    
    if len(sys.argv) < 2:
        print("Usage:")
        print("  python crew.py research   # Sequential research workflow")
        print("  python crew.py parallel   # Parallel tasks")
        print("  python crew.py complex    # Complex DAG")
        sys.exit(1)
    
    mode = sys.argv[1]
    
    if mode == "research":
        print("🚀 Starting Research Crew (Sequential DAG)\n")
        crew = create_research_crew()
        result = crew.kickoff()
        print(f"\n✨ Result:\n{result}")
    
    elif mode == "parallel":
        print("🚀 Starting Parallel Crew\n")
        crew = create_parallel_crew()
        result = crew.kickoff()
        print(f"\n✨ Result:\n{result}")
    
    elif mode == "complex":
        print("🚀 Starting Complex DAG Crew\n")
        crew = create_complex_dag_crew()
        result = crew.kickoff()
        print(f"\n✨ Result:\n{result}")
    
    else:
        print(f"❌ Unknown mode: {mode}")
        print("   Use 'research', 'parallel', or 'complex'")
        sys.exit(1)


if __name__ == "__main__":
    main()
