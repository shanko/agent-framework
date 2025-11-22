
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
    dash_parser = subparsers.add_parser("dashboard", help="Launch the UI Dashboard")
    dash_parser.add_argument("--port", type=int, default=5001, help="Port to run the dashboard on")
    
    # Tools command
    tools_parser = subparsers.add_parser("tools", help="Tool registry commands")
    tools_subparsers = tools_parser.add_subparsers(dest="tools_command", help="Tools subcommands")
    
    # tools list
    list_parser = tools_subparsers.add_parser("list", help="List all available tools")
    list_parser.add_argument("--category", type=str, help="Filter by category (file, code, web, system, data)")
    
    # tools describe
    describe_parser = tools_subparsers.add_parser("describe", help="Describe a specific tool")
    describe_parser.add_argument("tool_name", type=str, help="Name of the tool to describe")
    
    # tools search
    search_parser = tools_subparsers.add_parser("search", help="Search for tools")
    search_parser.add_argument("query", type=str, help="Search query")
    
    # tools stats
    stats_parser = tools_subparsers.add_parser("stats", help="Show tool registry statistics")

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
    elif args.command == "tools":
        from vanaras.cli.tools import (
            list_tools_command,
            describe_tool_command,
            search_tools_command,
            tool_stats_command
        )
        
        if args.tools_command == "list":
            list_tools_command(category=args.category)
        elif args.tools_command == "describe":
            describe_tool_command(args.tool_name)
        elif args.tools_command == "search":
            search_tools_command(args.query)
        elif args.tools_command == "stats":
            tool_stats_command()
        else:
            tools_parser.print_help()
    else:
        # Default to help
        parser.print_help()

if __name__ == "__main__":
    main()
