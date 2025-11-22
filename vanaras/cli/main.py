
import argparse
import sys
from vanaras.cli.interactive import main as interactive_main

def main():
    parser = argparse.ArgumentParser(description="Vanaras Agent Framework CLI")
    subparsers = parser.add_subparsers(dest="command", help="Available commands")
    
    # 'run' command
    run_parser = subparsers.add_parser("run", help="Start the interactive agent session")
    
    # 'init' command (alias for run in this MVP)
    init_parser = subparsers.add_parser("init", help="Initialize a new agent project")
    init_parser.add_argument("name", nargs="?", help="Project name")
    
    # 'dashboard' command
    dash_parser = subparsers.add_parser("dashboard", help="Launch the UI Dashboard")
    dash_parser.add_argument("--port", type=int, default=5001, help="Port to run the dashboard on")

    args = parser.parse_args()
    
    if args.command == "run":
        interactive_main()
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
