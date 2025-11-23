from vanaras.core.agent import Agent
from vanaras.core.task import Task
from vanaras.core.crew import Crew

def main():
    # Define your agents and tasks here
    print("Hello from Vanaras!")
    
    # Example Agent
    agent = Agent(
        role="Demo Agent", 
        goal="Demonstrate Vanaras capabilities", 
        backstory="You are a helpful assistant."
    )
    
    # Example Task
    task = Task(
        description="Say hello to the world and explain what you can do.", 
        expected_output="A friendly greeting and explanation.", 
        agent=agent
    )
    
    crew = Crew(agents=[agent], tasks=[task])
    
    # result = crew.kickoff()
    # print(result)

if __name__ == "__main__":
    main()
