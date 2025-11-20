"""
examples/memory_researcher.py

Demonstrates:
- Agent storing a fact into FAISS-backed memory
- Later query retrieving relevant facts to answer a new question
"""

from vanaras.core.agent import Agent
from vanaras.core.task import Task
from vanaras.core.crew import Crew

# Agent with memory enabled; assumes Agent has `memory` attribute exposing add/search API.
researcher = Agent(
    role="Researcher",
    goal="Collect and recall facts about European capitals",
    backstory="You store and retrieve facts to help answer questions later.",
    memory=True,
    verbose=True,
)

# Step 1: add some facts to memory using an ad-hoc task
facts = [
    "Paris is the capital of France.",
    "Berlin is the capital of Germany.",
    "Madrid is the capital of Spain.",
]

for fact in facts:
    t = Task(description=f"Store fact: {fact}", expected_output="ACK", agent=researcher)
    # We assume agent tooling provides a simple memory.add(...) call in task handling;
    # the agent's implementation should detect the intent and call memory.
    researcher.memory.add("user", fact)

print("Stored facts in memory.")

# Step 2: create a task that leverages memory
question_task = Task(
    description="Which capital is nearest to Paris in terms of cultural events? (Hint: use memory contents)",
    expected_output="A reasoned answer mentioning Berlin or Madrid if relevant.",
    agent=researcher,
)

crew = Crew(agents=[researcher], tasks=[question_task])
answer = crew.kickoff()

print("=== Answer ===")
print(answer)
