import sys
import os

# Add repo root to path
sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), "..")))

from vanaras.core.agent import Agent
from vanaras.core.task import Task
from vanaras.core.crew import Crew
from vanaras.tools.adapter import LangChainToolAdapter

# Import a safe local tool from LangChain
from langchain_community.tools import WikipediaQueryRun
from langchain_community.utilities import WikipediaAPIWrapper

def main():
    print(f"🚀 Starting LangChain Tool Demo...")
    
    # 1. Initialize LangChain Tool
    try:
        api_wrapper = WikipediaAPIWrapper(top_k_results=1, doc_content_chars_max=500)
        wiki_tool = WikipediaQueryRun(api_wrapper=api_wrapper)
        vanaras_tool = LangChainToolAdapter(wiki_tool)
        print(f"✅ Loaded Tool: {wiki_tool.name}")
    except Exception as e:
        print(f"❌ Failed to load tool: {e}")
        return

    # 2. Define Agent with Tool Access
    researcher = Agent(
        role="Tech Researcher",
        goal="Find current information about AI frameworks",
        backstory="You are a researcher who uses Wikipedia to find definitions.",
        tools=[vanaras_tool], # Pass the adapted tool
        verbose=True
    )

    # 3. Define Task
    task = Task(
        description="Search for 'Artificial Intelligence' and summarize the first paragraph.",
        expected_output="A summary of the definition.",
        agent=researcher
    )

    # 4. Create Crew
    crew = Crew(
        agents=[researcher],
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
