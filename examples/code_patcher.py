"""
examples/code_patcher.py

Simple example that:
- reads a small target file
- asks an Agent to add a docstring to a function
- produces a patch and applies it using the tools layer

Assumptions:
- vanaras exposes a sandboxed file read/write & patch tool API.
- This example is intentionally minimal and deterministic for demo purposes.
"""

import sys
import os

# Add repo root to path to ensure it works in dev environment
sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), "..")))

from vanaras.core.agent import Agent
from vanaras.core.task import Task
from vanaras.core.crew import Crew

# TARGET: write a small file that we will patch (demo)
# We use the 'sandbox/' directory because Vanaras tools are sandboxed by default.
TARGET_PATH = "sandbox/target_module.py"

# Ensure sandbox exists for this setup script
os.makedirs("sandbox", exist_ok=True)

with open(TARGET_PATH, "w", encoding="utf-8") as f:
    f.write(
        """def greet(name):
    return f"Hello, {name}!"
"""
    )

# Create an Agent that will generate a patch
coder = Agent(
    role="Coder",
    goal="Add a docstring to the greet function and a unit test",
    backstory="You are a concise python developer. Return unified patch in unified-diff format.",
    verbose=True,
)

task = Task(
    description=f"Add a one-line docstring to greet() in {TARGET_PATH} and add a pytest test that checks greet('World') == 'Hello, World!'",
    expected_output="A unified-diff patch that adds docstring and test file.",
    agent=coder,
)

crew = Crew(agents=[coder], tasks=[task])

result = crew.kickoff()

print("=== AGENT RESULT ===")
print(result)

# The tools layer in Vanaras is expected to accept the patch and apply it.
# If your tools expose a direct API, call it here. Otherwise, this prints the patch
# so maintainers/users can apply it manually for demo purposes.
