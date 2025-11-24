import os
import json
import time
from flask import Flask, render_template, Response, stream_with_context, send_from_directory

# Define paths relative to this file
BASE_DIR = os.path.dirname(os.path.abspath(__file__))
# Point to the React build output
DIST_DIR = os.path.join(BASE_DIR, "frontend", "dist")

# The events file is at the repo root (or CWD when running)
EVENTS_FILE = "vanaras_events.jsonl"
GRAPH_FILE = "vanaras_graph.json"

app = Flask(__name__, static_folder="../../vanaras-flow/dist", static_url_path="")

def event_stream():
    """Yields new lines from the events file as SSE."""
    if not os.path.exists(EVENTS_FILE):
        while not os.path.exists(EVENTS_FILE):
            time.sleep(1)
    
    with open(EVENTS_FILE, "r") as f:
        f.seek(0, 2) 
        while True:
            line = f.readline()
            if not line:
                time.sleep(0.1)
                continue
            yield f"data: {line}\n\n"

@app.route("/")
def index():
    """Serve the React App."""
    return send_from_directory(DIST_DIR, "index.html")

@app.route("/<path:path>")
def static_proxy(path):
    """Serve static files from the React build."""
    return send_from_directory(DIST_DIR, path)

@app.route("/events")
def events():
    return Response(stream_with_context(event_stream()), mimetype="text/event-stream")

# Graph API Endpoints
@app.route("/api/graph", methods=["GET"])
def get_graph():
    from flask import jsonify
    if os.path.exists(GRAPH_FILE):
        with open(GRAPH_FILE, "r") as f:
            return jsonify(json.load(f))
    return jsonify({"nodes": [], "edges": []})

@app.route("/api/graph", methods=["POST"])
def save_graph():
    from flask import request, jsonify
    data = request.json
    with open(GRAPH_FILE, "w") as f:
        json.dump(data, f, indent=2)
    return jsonify({"status": "saved"})

# Executor for background tasks
from concurrent.futures import ThreadPoolExecutor
executor = ThreadPoolExecutor(max_workers=1)
task_running = False

@app.route("/api/command", methods=["POST"])
def command():
    from flask import request, jsonify
    from vanaras.cli.interactive import handle_request
    
    global task_running
    if task_running:
        return jsonify({"error": "A task is already running."}), 409
    
    data = request.json
    cmd = data.get("command")
    
    if not cmd:
        return jsonify({"error": "No command provided"}), 400
    
    task_running = True
    
    def run_task():
        global task_running
        try:
            handle_request(cmd)
        finally:
            task_running = False
    
    executor.submit(run_task)
    return jsonify({"status": "Command received", "command": cmd})

@app.route("/api/execute", methods=["POST"])
def execute_pipeline():
    from flask import request, jsonify
    from vanaras.core.agent import Agent
    from vanaras.core.task import Task
    from vanaras.core.crew import Crew
    from vanaras.tools.builtin_tools import FileTool
    import sys
    import io
    
    global task_running
    if task_running:
        return jsonify({"error": "A task is already running."}), 409
        
    data = request.json
    nodes = data.get("nodes", [])
    edges = data.get("edges", [])
    
    # Check for "Manager Mode" (Dynamic Orchestration)
    # If we have a "Manager" agent and it's the only agent, we treat it as a meta-agent.
    agent_nodes = [n for n in nodes if n["type"] == "agent"]
    is_manager_mode = False
    user_prompt = ""
    
    if len(agent_nodes) == 1 and agent_nodes[0]["data"].get("label") == "Manager":
        is_manager_mode = True
        # Find the prompt from the first task
        task_nodes = [n for n in nodes if n["type"] == "task"]
        if task_nodes:
            # Sort by position (roughly) or just take the first one that looks like a request
            # For now, just take the first task's description
            user_prompt = task_nodes[0]["data"].get("description", "")
            
        def run_dynamic_crew():
            global task_running
            import sys
            import json
            import uuid
            # Import core components
            from vanaras.cli.interactive import classify_intent, detect_language, create_agent_for_intent, extract_project_name
            from vanaras.core.task import Task
            from vanaras.core.crew import Crew
            from vanaras.core.planner_agent import PlannerAgent
            from vanaras.core.critic_agent import CriticAgent
            from vanaras.core.validator_agent import ValidationAgent
            
            # Redirect stdout to events file
            class EventWriter:
                def write(self, text):
                    if text.strip():
                        with open(EVENTS_FILE, "a") as f:
                            msg = json.dumps({"message": text.strip(), "type": "info"})
                            f.write(f"{msg}\n")
                def flush(self): pass
            
            # Helper to send graph updates
            def send_graph_update(new_nodes, new_edges):
                with open(EVENTS_FILE, "a") as f:
                    msg = json.dumps({
                        "type": "graph_update",
                        "nodes": new_nodes,
                        "edges": new_edges
                    })
                    f.write(f"{msg}\n")

            # Helper to set active node
            def set_active_node(node_id):
                with open(EVENTS_FILE, "a") as f:
                    msg = json.dumps({
                        "type": "active_node",
                        "nodeId": node_id
                    })
                    f.write(f"{msg}\n")

            # Helper to set node status
            def set_node_status(node_id, status):
                with open(EVENTS_FILE, "a") as f:
                    msg = json.dumps({
                        "type": "node_status",
                        "nodeId": node_id,
                        "status": status # 'thinking', 'success', 'error'
                    })
                    f.write(f"{msg}\n")

            original_stdout = sys.stdout
            sys.stdout = EventWriter()
            
            try:
                print(f"🚀 Manager detected. Analyzing request: '{user_prompt}'")
                set_active_node(agent_nodes[0]["id"]) # Manager active
                set_node_status(agent_nodes[0]["id"], "thinking")
                
                # 1. Analyze Intent & Language
                intent = classify_intent(user_prompt)
                language, file_ext = detect_language(user_prompt)
                print(f"ℹ️  Intent: {intent}, Language: {language}")
                
                # 2. Create Primary Agent (Developer)
                agent = create_agent_for_intent(intent, language)
                
                # Generate Node for Developer
                dev_node_id = str(uuid.uuid4())
                dev_node = {
                    "id": dev_node_id,
                    "type": "agent",
                    "position": {"x": 400, "y": 300}, # Position below Manager
                    "data": {"label": agent.role, "role": agent.role, "goal": agent.goal, "status": "idle"}
                }
                
                # Edge from Manager to Developer
                manager_id = agent_nodes[0]["id"]
                edge_mgr_dev = {
                    "id": f"e-{manager_id}-{dev_node_id}",
                    "source": manager_id,
                    "target": dev_node_id,
                    "animated": True
                }
                
                send_graph_update([dev_node], [edge_mgr_dev])
                
                tasks = []
                current_nodes = [dev_node]
                current_edges = [edge_mgr_dev]
                
                target_file = None
                
                # 3. Planning
                if intent == "CREATE":
                    project_name = extract_project_name(user_prompt)
                    filename = project_name.replace(' ', '_') + file_ext
                    target_file = f"sandbox/{filename}"
                    
                    # Spawn Planner
                    planner = PlannerAgent()
                    planner_node_id = str(uuid.uuid4())
                    planner_node = {
                        "id": planner_node_id,
                        "type": "agent",
                        "position": {"x": 100, "y": 300},
                        "data": {"label": "Planner", "role": "Planner", "goal": "Plan tasks", "status": "idle"}
                    }
                    edge_mgr_planner = {
                        "id": f"e-{manager_id}-{planner_node_id}",
                        "source": manager_id,
                        "target": planner_node_id,
                        "animated": True
                    }
                    send_graph_update([planner_node], [edge_mgr_planner])
                    
                    print(f"🤔 Planner Agent spawned. Planning tasks for '{project_name}'...")
                    set_active_node(planner_node_id) # Planner active
                    set_node_status(planner_node_id, "thinking")
                    
                    plan = planner.plan(user_prompt)
                    set_node_status(planner_node_id, "success")
                    
                    planned_tasks = plan.get("tasks", [])
                    
                    # Create Task Nodes from Plan
                    if planned_tasks:
                        print(f"📋 Plan created with {len(planned_tasks)} steps.")
                        for i, t in enumerate(planned_tasks):
                            task_desc = t.get('description')
                            # Enhance task description to ensure file creation
                            enhanced_desc = (
                                f"{task_desc}\n"
                                f"CRITICAL: If this task involves creating code, you MUST use the 'write_file' tool to save it to '{target_file}'.\n"
                                f"Do NOT just describe or plan - actually create the file.\n"
                                f"(Context: Project '{project_name}')"
                            )
                            task_obj = Task(
                                description=enhanced_desc,
                                expected_output=t.get("expected_output", "Task completed"),
                                agent=agent
                            )
                            tasks.append(task_obj)
                            
                            # Visual Task Node
                            task_node_id = str(uuid.uuid4())
                            task_node = {
                                "id": task_node_id,
                                "type": "task",
                                "position": {"x": 400 + (i*50), "y": 450 + (i*100)},
                                "data": {"label": f"Step {i+1}", "description": task_desc, "status": "idle"}
                            }
                            # Connect Developer -> Task
                            edge_dev_task = {
                                "id": f"e-{dev_node_id}-{task_node_id}",
                                "source": dev_node_id,
                                "target": task_node_id
                            }
                            send_graph_update([task_node], [edge_dev_task])
                    else:
                        # Fallback Task
                        task_obj = Task(
                            description=(
                                f"CRITICAL: You MUST create a {language} program for '{project_name}' and save it to '{target_file}'.\n"
                                f"MANDATORY STEPS:\n"
                                f"1. Write the complete, functional code\n"
                                f"2. Use the 'write_file' tool to save it to '{target_file}'\n"
                                f"3. Verify the file was created successfully\n"
                                f"DO NOT just describe the code - you MUST actually create the file using write_file.\n"
                                f"Your task is NOT complete until the file exists at '{target_file}'."
                            ),
                            expected_output=f"Confirmation that '{target_file}' was created successfully",
                            agent=agent
                        )
                        tasks.append(task_obj)
                
                else:
                    # Non-CREATE intent fallback
                    task_obj = Task(
                        description=user_prompt,
                        expected_output="Task completed",
                        agent=agent
                    )
                    tasks.append(task_obj)

                # 4. Critic (Review)
                if target_file:
                    critic_agent = CriticAgent(verbose=True)
                    critic_node_id = str(uuid.uuid4())
                    critic_node = {
                        "id": critic_node_id,
                        "type": "agent",
                        "position": {"x": 700, "y": 300},
                        "data": {"label": "Critic", "role": "Critic", "goal": "Review code", "status": "idle"}
                    }
                    edge_dev_critic = {
                        "id": f"e-{dev_node_id}-{critic_node_id}",
                        "source": dev_node_id,
                        "target": critic_node_id,
                        "animated": True
                    }
                    send_graph_update([critic_node], [edge_dev_critic])
                    
                    critic_task = Task(
                        description=f"Review '{target_file}' for security and quality.",
                        expected_output="Review report",
                        agent=critic_agent
                    )
                    tasks.append(critic_task)
                    
                # 5. Validator (QA)
                if language == "Python" and target_file:
                    validation_agent = ValidationAgent(verbose=True)
                    qa_node_id = str(uuid.uuid4())
                    qa_node = {
                        "id": qa_node_id,
                        "type": "agent",
                        "position": {"x": 1000, "y": 300},
                        "data": {"label": "QA / Validator", "role": "QA", "goal": "Validate code", "status": "idle"}
                    }
                    edge_critic_qa = {
                        "id": f"e-{critic_node_id}-{qa_node_id}" if target_file else f"e-{dev_node_id}-{qa_node_id}",
                        "source": critic_node_id if target_file else dev_node_id,
                        "target": qa_node_id,
                        "animated": True
                    }
                    send_graph_update([qa_node], [edge_critic_qa])
                    
                    validation_task = Task(
                        description=(
                            f"IMPORTANT: You MUST use the 'run_script' tool to execute '{target_file}' and show the output to the user.\n"
                            f"1. Run the script using: run_script('{target_file}')\n"
                            f"2. Display the complete output (stdout and stderr) in your response\n"
                            f"3. Report the exit code and any errors found\n"
                            f"4. If the script runs successfully (exit code 0), report 'FINAL ANSWER: Validation Passed'\n"
                            f"5. If there are errors, report 'FINAL ANSWER: Bugs Found - [description]'"
                        ),
                        expected_output="Validation report with script execution output",
                        agent=validation_agent
                    )
                    tasks.append(validation_task)

                # Execute
                if tasks:
                    # Collect all agents involved
                    all_agents = [agent]
                    if 'critic_agent' in locals(): all_agents.append(critic_agent)
                    if 'validation_agent' in locals(): all_agents.append(validation_agent)
                    
                    crew = Crew(
                        agents=all_agents,
                        tasks=tasks,
                        verbose=True
                    )
                    
                    print(f"✨ Executing {len(tasks)} tasks...")
                    
                    # Manual Execution Loop for Granular UI Updates
                    context = ""
                    for i, task in enumerate(tasks):
                        # Determine current node
                        current_node_id = None
                        if task.agent == agent:
                            current_node_id = dev_node_id
                        elif 'critic_agent' in locals() and task.agent == critic_agent:
                            current_node_id = critic_node_id
                        elif 'validation_agent' in locals() and task.agent == validation_agent:
                            current_node_id = qa_node_id
                        
                        # Update Status: Thinking
                        if current_node_id:
                            set_active_node(current_node_id)
                            set_node_status(current_node_id, "thinking")
                        
                        print(f"▶️ Executing Task {i+1}: {task.description[:50]}...")
                        
                        # Execute Task
                        try:
                            result = task.execute(context)
                            context += f"\nTask {i+1} Output:\n{result}\n"
                        except Exception as e:
                            print(f"❌ Task failed: {e}")
                            if current_node_id:
                                set_node_status(current_node_id, "error")
                            raise e

                        # Update Status: Success
                        # Only set to success if the next task is for a different agent, or if this is the last task
                        is_last_task = (i == len(tasks) - 1)
                        next_task_agent = tasks[i+1].agent if not is_last_task else None
                        
                        if current_node_id:
                            if is_last_task or next_task_agent != task.agent:
                                set_node_status(current_node_id, "success")
                    
                    set_node_status(manager_id, "success")
                    
                    # Display saved file path
                    if target_file:
                        import os
                        abs_path = os.path.abspath(target_file)
                        print(f"\n📁 File saved to: {abs_path}")
                    
                    print("✅ Dynamic execution completed.")
                else:
                    print("⚠️ No tasks generated.")
                    set_node_status(manager_id, "error")

            except Exception as e:
                print(f"❌ Error in dynamic execution: {e}")
                import traceback
                traceback.print_exc()
                set_node_status(manager_id, "error")
            finally:
                sys.stdout = original_stdout
                task_running = False
                
        executor.submit(run_dynamic_crew)
        return jsonify({"status": "Dynamic Pipeline started", "mode": "manager"})

    # Standard Execution (Static Graph)
    # 1. Create Agents
    agents_map = {} # id -> Agent
    agents = []
    
    for node in nodes:
        if node["type"] == "agent":
            role = node["data"].get("role", "Agent")
            goal = node["data"].get("goal", "Help the user")
            backstory = node["data"].get("backstory", "You are a helpful AI assistant.")
            
            agent = Agent(
                role=role,
                goal=goal,
                backstory=backstory,
                tools=[FileTool()], # Default tools
                verbose=True
            )
            agents_map[node["id"]] = agent
            agents.append(agent)
            
    # 2. Create Tasks & Link to Agents
    tasks = []
    
    for node in nodes:
        if node["type"] == "task":
            description = node["data"].get("description", "Do something")
            expected_output = node["data"].get("expected_output", "Task completion")
            human_input = node["data"].get("human_input", False)
            
            # Find connected agent
            assigned_agent = None
            # Look for edge: Agent -> Task
            for edge in edges:
                if edge["target"] == node["id"]:
                    source_id = edge["source"]
                    if source_id in agents_map:
                        assigned_agent = agents_map[source_id]
                        break
            
            # If no agent connected, use the first one or default
            if not assigned_agent and agents:
                assigned_agent = agents[0]
            
            task = Task(
                description=description,
                expected_output=expected_output,
                agent=assigned_agent
            )
            tasks.append(task)
            
    if not tasks:
        return jsonify({"error": "No tasks defined in the graph."}), 400
        
    # 3. Execute Crew
    task_running = True
    
    def run_crew():
        global task_running
        
        # Redirect stdout for static execution too
        class EventWriter:
            def write(self, text):
                if text.strip():
                    with open(EVENTS_FILE, "a") as f:
                        import json
                        msg = json.dumps({"message": text.strip(), "type": "info"})
                        f.write(f"{msg}\n")
            def flush(self): pass
            
        original_stdout = sys.stdout
        sys.stdout = EventWriter()
        
        try:
            crew = Crew(
                agents=agents,
                tasks=tasks,
                verbose=True
            )
            crew.kickoff()
        except Exception as e:
            print(f"Pipeline execution failed: {e}")
        finally:
            sys.stdout = original_stdout
            task_running = False
            
    executor.submit(run_crew)
    
    return jsonify({"status": "Pipeline started", "tasks": len(tasks), "agents": len(agents)})

@app.route("/api/reset", methods=["POST"])
def reset():
    from flask import jsonify
    if os.path.exists(EVENTS_FILE):
        os.remove(EVENTS_FILE)
    return jsonify({"status": "Dashboard reset"})

def run_dashboard(port=5001):
    print(f"🚀 Vanaras Dashboard running at http://localhost:{port}")
    app.run(debug=True, port=port, use_reloader=False)

if __name__ == "__main__":
    run_dashboard()
