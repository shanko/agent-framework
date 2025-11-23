# test_dag_execution.py
"""
Test script for DAG execution engine.
"""
from vanaras.core.crew import Crew, Process
from vanaras.core.task import Task
from vanaras.core.agent import Agent
from vanaras.tools.builtin_tools import FileTool

# Create simple agents
agent1 = Agent(
    role="Writer",
    goal="Write content",
    backstory="You are a content writer.",
    tools=[FileTool()],
    verbose=True
)

agent2 = Agent(
    role="Reviewer",
    goal="Review content",
    backstory="You are a content reviewer.",
    tools=[FileTool()],
    verbose=True
)

# Create tasks with dependencies
# Task 1: No dependencies (runs first)
task1 = Task(
    description="Write a simple hello world message to sandbox/hello.txt",
    expected_output="File created with hello world message",
    agent=agent1,
    task_id="t1"
)

# Task 2: Depends on task1 (runs after task1)
task2 = Task(
    description="Read sandbox/hello.txt and verify it contains 'hello'",
    expected_output="Verification complete",
    agent=agent2,
    dependencies=[task1],
    task_id="t2"
)

# Task 3: Depends on task1 (runs in parallel with task2)
task3 = Task(
    description="Write a goodbye message to sandbox/goodbye.txt",
    expected_output="File created with goodbye message",
    agent=agent1,
    dependencies=[task1],
    task_id="t3"
)

# Task 4: Depends on both task2 and task3 (runs last)
task4 = Task(
    description="List all files in sandbox/ directory",
    expected_output="List of files",
    agent=agent2,
    dependencies=[task2, task3],
    task_id="t4"
)

print("=" * 60)
print("DAG Execution Test")
print("=" * 60)
print("\nExpected execution order:")
print("1. Task 1 (no dependencies)")
print("2. Task 2 and Task 3 (parallel - both depend on Task 1)")
print("3. Task 4 (depends on Task 2 and Task 3)")
print("=" * 60)

# Create crew with DAG process
crew = Crew(
    agents=[agent1, agent2],
    tasks=[task1, task2, task3, task4],
    process=Process.DAG,
    verbose=True
)

# Execute
try:
    result = crew.kickoff()
    print("\n" + "=" * 60)
    print("RESULT:")
    print("=" * 60)
    print(result)
except Exception as e:
    print(f"\n❌ Error: {e}")
    import traceback
    traceback.print_exc()
