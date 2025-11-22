#!/usr/bin/env python3
"""
Vanaras Interactive CLI - Natural language interface for agent orchestration
"""
import os
import sys
from typing import Literal

# Add project root to path for imports
project_root = os.path.abspath(os.path.join(os.path.dirname(__file__), "../.."))
if project_root not in sys.path:
    sys.path.insert(0, project_root)

from vanaras.core.agent import Agent
from vanaras.core.task import Task
from vanaras.core.crew import Crew
from vanaras.tools.builtin_tools import FileTool, PatchTool


IntentType = Literal["CREATE", "FIX", "ANALYZE", "UNKNOWN"]


def classify_intent(user_input: str) -> IntentType:
    """
    Simple keyword-based intent classification.
    """
    lower_input = user_input.lower()
    
    # Create intent
    if any(word in lower_input for word in ["create", "make", "generate", "build", "write"]):
        return "CREATE"
    
    # Fix intent
    if any(word in lower_input for word in ["fix", "bug", "repair", "patch", "broken"]):
        return "FIX"
    
    # Analyze intent
    if any(word in lower_input for word in ["analyze", "review", "audit", "check", "inspect"]):
        return "ANALYZE"
    
    # Default to create for now
    return "CREATE"


def extract_project_name(user_input: str) -> str:
    """
    Extract what the user wants to create (e.g., "snake game" from "create a snake game")
    """
    # Simple extraction - take words after create/make/etc
    lower_input = user_input.lower()
    
    for trigger in ["create a ", "create ", "make a ", "make ", "build a ", "build ", "generate a ", "generate "]:
        if trigger in lower_input:
            return lower_input.split(trigger, 1)[1].strip()
    
    return user_input.strip()


def create_agent_for_intent(intent: IntentType) -> Agent:
    """
    Create an appropriate agent based on the classified intent.
    """
    if intent == "CREATE":
        return Agent(
            role="Senior Python Developer",
            goal="Create high-quality, functional Python applications.",
            backstory="You are an expert Python developer who writes clean, well-documented code.",
            tools=[FileTool()],
            verbose=False  # Clean output for CLI
        )
    
    elif intent == "FIX":
        return Agent(
            role="Senior Python Bug Fixer",
            goal="Identify and fix bugs efficiently using minimal changes.",
            backstory="You are an expert at debugging and creating precise patches.",
            tools=[PatchTool(), FileTool()],
            verbose=False
        )
    
    elif intent == "ANALYZE":
        return Agent(
            role="Senior Code Auditor",
            goal="Analyze code for issues and provide recommendations.",
            backstory="You are a meticulous code reviewer.",
            tools=[FileTool()],
            verbose=False
        )
    
    else:
        # Default
        return Agent(
            role="Python Developer",
            goal="Help with Python development tasks.",
            backstory="You are a helpful Python developer.",
            tools=[FileTool()],
            verbose=False
        )


def handle_request(user_input: str):
    """
    Process a user request and orchestrate agents to fulfill it.
    """
    # Classify intent
    intent = classify_intent(user_input)
    
    # Create agent
    agent = create_agent_for_intent(intent)
    
    # Build task description based on intent
    if intent == "CREATE":
        project_name = extract_project_name(user_input)
        task_description = (
            f"Create a complete, functional Python program for: {project_name}\n"
            f"Requirements:\n"
            f"- Save to 'sandbox/{project_name.replace(' ', '_')}.py'\n"
            f"- Include proper documentation\n"
            f"- Make it runnable immediately\n"
            f"- Use standard libraries or pygame if appropriate\n"
            f"IMPORTANT: Use write_file tool with the COMPLETE code."
        )
        expected_output = f"Confirmation that the file was created successfully."
        
    elif intent == "FIX":
        task_description = (
            f"User request: {user_input}\n"
            f"Analyze the issue, identify the bug, and fix it using apply_patch or write_file."
        )
        expected_output = "Confirmation that the bug is fixed."
        
    else:  # ANALYZE or UNKNOWN
        task_description = user_input
        expected_output = "Analysis results or completed task."
    
    # Create task
    task = Task(
        description=task_description,
        expected_output=expected_output,
        agent=agent
    )
    
    # Create crew
    crew = Crew(
        agents=[agent],
        tasks=[task],
        verbose=False  # Clean output
    )
    
    # Execute
    print(f"✨ Working on it...")
    try:
        result = crew.kickoff()
        print(f"\n✅ Done!")
        print(f"\n{result}")
    except Exception as e:
        print(f"\n❌ Error: {e}")


def interactive_cli():
    """
    Main interactive CLI loop.
    """
    print("🤖 Vanaras Agent Framework")
    print("   Type your request in natural language, or 'quit' to exit.\n")
    
    while True:
        try:
            user_input = input("💬 How can I help you today?\n> ").strip()
            
            if not user_input:
                continue
                
            if user_input.lower() in ['quit', 'exit', 'q']:
                print("\n👋 Goodbye!")
                break
            
            handle_request(user_input)
            print()  # Blank line for readability
            
        except KeyboardInterrupt:
            print("\n\n👋 Goodbye!")
            break
        except EOFError:
            print("\n\n👋 Goodbye!")
            break


def main():
    """
    Entry point for the vanaras init command.
    """
    interactive_cli()


if __name__ == "__main__":
    main()
