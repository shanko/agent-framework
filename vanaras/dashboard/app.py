import os
import json
import time
from flask import Flask, render_template, Response, stream_with_context

# Define paths relative to this file
BASE_DIR = os.path.dirname(os.path.abspath(__file__))
TEMPLATE_DIR = os.path.join(BASE_DIR, "templates")

# The events file is at the repo root (or CWD when running)
# We'll look for it in CWD first, then fallback to package root if needed
EVENTS_FILE = "vanaras_events.jsonl"

app = Flask(__name__, template_folder=TEMPLATE_DIR)

def event_stream():
    """Yields new lines from the events file as SSE."""
    if not os.path.exists(EVENTS_FILE):
        # If no events file, just wait
        while not os.path.exists(EVENTS_FILE):
            time.sleep(1)
    
    with open(EVENTS_FILE, "r") as f:
        # Go to end of file to start (optional, or read all)
        # f.seek(0, 2) 
        while True:
            line = f.readline()
            if not line:
                time.sleep(0.1)
                continue
            yield f"data: {line}\n\n"

@app.route("/")
def index():
    return render_template("index.html")

@app.route("/events")
def events():
    return Response(stream_with_context(event_stream()), mimetype="text/event-stream")

# Executor for background tasks
from concurrent.futures import ThreadPoolExecutor
executor = ThreadPoolExecutor(max_workers=1)
task_running = False  # Flag to prevent concurrent tasks

@app.route("/api/command", methods=["POST"])
def command():
    from flask import request, jsonify
    from vanaras.cli.interactive import handle_request
    
    global task_running
    
    # Prevent concurrent tasks
    if task_running:
        return jsonify({"error": "A task is already running. Please wait for it to complete."}), 409
    
    data = request.json
    cmd = data.get("command")
    
    if not cmd:
        return jsonify({"error": "No command provided"}), 400
    
    # Mark task as running
    task_running = True
    
    def run_task():
        global task_running
        try:
            handle_request(cmd)
        finally:
            task_running = False
    
    # Run in background
    executor.submit(run_task)
    
    return jsonify({"status": "Command received", "command": cmd})

@app.route("/api/reset", methods=["POST"])
def reset():
    from flask import jsonify
    import os
    
    # Clear the events file
    if os.path.exists(EVENTS_FILE):
        os.remove(EVENTS_FILE)
    
    return jsonify({"status": "Dashboard reset"})

@app.route("/api/metrics", methods=["GET"])
def get_metrics():
    """Get current execution metrics."""
    from flask import jsonify
    import os
    
    # Try to load metrics from the most recent metrics_report.md
    metrics_path = "metrics_report.md"
    if os.path.exists(metrics_path):
        with open(metrics_path, "r") as f:
            report = f.read()
        return jsonify({"status": "success", "report": report})
    else:
        return jsonify({"status": "no_metrics", "message": "No metrics available yet"})

def run_dashboard(port=5001):
    print(f"🚀 Vanaras Dashboard running at http://localhost:{port}")
    app.run(debug=True, port=port, use_reloader=False)

if __name__ == "__main__":
    run_dashboard()
