import threading
import logging
from flask import Flask, request, jsonify
from vanaras.core.agent import Agent
from vanaras.core.task import Task
from vanaras.core.crew import Crew
from vanaras.llm.llm_client import ask_llm

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

app = Flask(__name__)

# Global state for simple MVP
active_crew = None

@app.route('/health', methods=['GET'])
def health():
    """Check if the server is running."""
    return jsonify({"status": "ok", "version": "2.1.0"})

@app.route('/chat', methods=['POST'])
def chat():
    """
    Execute a chat/task request using a temporary agent.
    Payload: {"message": "Create a python script..."}
    """
    data = request.json
    message = data.get("message")
    
    if not message:
        return jsonify({"error": "Message is required"}), 400

    try:
        # Create a temporary agent for this request
        agent = Agent(
            role="Assistant",
            goal="Help the user with their request",
            backstory="You are a helpful AI assistant connected to an IDE."
        )
        
        task = Task(
            description=message,
            expected_output="The result of the request",
            agent=agent
        )
        
        crew = Crew(
            agents=[agent],
            tasks=[task],
            verbose=True
        )
        
        result = crew.kickoff()
        return jsonify({"result": result})
        
    except Exception as e:
        logger.error(f"Error processing chat request: {e}")
        return jsonify({"error": str(e)}), 500

@app.route('/tools', methods=['GET'])
def list_tools():
    """List all available tools from the registry."""
    try:
        from vanaras.tools.registry import registry
        tools = registry.list_tools()
        
        # Format tools for JSON response
        tools_list = []
        for tool_metadata in tools:
            tools_list.append({
                "name": tool_metadata.name,
                "description": tool_metadata.description,
                "category": tool_metadata.category.value if tool_metadata.category else None,
                "destructive": tool_metadata.destructive,
                "requires_confirmation": tool_metadata.requires_confirmation
            })
        
        return jsonify({"tools": tools_list, "count": len(tools_list)})
        
    except Exception as e:
        logger.error(f"Error listing tools: {e}")
        return jsonify({"error": str(e)}), 500

def start_server(host='127.0.0.1', port=5000):
    """Start the Flask server."""
    print(f"🚀 Vanaras Bridge running at http://{host}:{port}")
    app.run(host=host, port=port)

if __name__ == '__main__':
    start_server()
