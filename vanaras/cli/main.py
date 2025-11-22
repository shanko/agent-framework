
import argparse
import sys
from vanaras.cli.interactive import main as interactive_main

def main():
    parser = argparse.ArgumentParser(description="Vanaras Agent Framework CLI")
    subparsers = parser.add_subparsers(dest="command", help="Available commands")
    
    # Run command
    run_parser = subparsers.add_parser("run", help="Run a task")
    run_parser.add_argument("request", nargs="+", help="Task description (e.g., vanaras run create a hello world script)")
    
    # Init command
    init_parser = subparsers.add_parser("init", help="Initialize a new project")
    init_parser.add_argument("project_name", nargs="?", default="my_project", help="Project name")
    
    # Dashboard command
    subparsers.add_parser("dashboard", help="Start the dashboard")
    
    args = parser.parse_args()
    
    if args.command == "run":
        # Join the request parts into a single string
        request = " ".join(args.request)
        from vanaras.cli.interactive import handle_request
        handle_request(request)
    elif args.command == "init":
        # For now, init just starts the interactive session, 
        # but we could add scaffolding logic here later.
        print(f"🚀 Initializing Vanaras Agent...")
        interactive_main()
    elif args.command == "dashboard":
        from vanaras.dashboard.app import run_dashboard
        run_dashboard(port=args.port)
    else:
        # Default to help
        parser.print_help()

if __name__ == "__main__":
    main()
