#!/usr/bin/env python3
"""
Code Analyzer
Analyzes codebases using Vanaras' Project Loader and AST engine.
"""

from vanaras.analysis.project_loader import ProjectLoader
from vanaras.analysis.metadata_parser import MetadataParser
from vanaras.tools.ast_engine import parse_file
import os


def analyze_project(project_path: str):
    """
    Analyze a project and generate a comprehensive report.
    
    Args:
        project_path: Path to the project root
    """
    print(f"🔍 Analyzing project: {project_path}\n")
    
    # Load project
    loader = ProjectLoader(project_path)
    parser = MetadataParser(project_path)
    
    # Basic stats
    print("=" * 60)
    print("PROJECT OVERVIEW")
    print("=" * 60)
    print(f"Name: {parser.get_project_name() or 'Unknown'}")
    print(f"Version: {parser.get_project_version() or 'Unknown'}")
    print(f"Total files: {loader.get_file_count()}")
    
    # Language breakdown
    print("\n" + "=" * 60)
    print("LANGUAGES")
    print("=" * 60)
    languages = loader.get_languages()
    for lang, count in sorted(languages.items(), key=lambda x: x[1], reverse=True):
        print(f"  {lang}: {count} files")
    
    # Dependencies
    print("\n" + "=" * 60)
    print("DEPENDENCIES")
    print("=" * 60)
    deps = parser.get_dependencies()
    if deps:
        for dep in deps:
            print(f"  • {dep}")
    else:
        print("  No dependencies found")
    
    # Analyze Python files
    py_files = loader.discover_files(extensions=['.py'])
    if py_files:
        print("\n" + "=" * 60)
        print(f"PYTHON CODE ANALYSIS ({len(py_files)} files)")
        print("=" * 60)
        
        total_functions = 0
        total_classes = 0
        
        for py_file in py_files[:10]:  # Analyze first 10 files
            result = parse_file(py_file)
            if 'error' not in result:
                funcs = len(result.get('functions', []))
                classes = len(result.get('classes', []))
                total_functions += funcs
                total_classes += classes
                
                rel_path = os.path.relpath(py_file, project_path)
                print(f"\n  📄 {rel_path}")
                print(f"     Functions: {funcs}, Classes: {classes}")
                
                # Show function names
                if result.get('functions'):
                    func_names = [f['name'] for f in result['functions'][:5]]
                    print(f"     Functions: {', '.join(func_names)}")
        
        print(f"\n  Total: {total_functions} functions, {total_classes} classes")
    
    # Project structure
    print("\n" + "=" * 60)
    print("PROJECT STRUCTURE")
    print("=" * 60)
    structure = loader.get_project_structure()
    print_structure(structure, indent=0)
    
    print("\n✨ Analysis complete!")


def print_structure(node: dict, indent: int = 0):
    """Recursively print project structure."""
    prefix = "  " * indent
    
    # Print files
    for file in node.get('files', [])[:5]:  # Limit to 5 files per dir
        print(f"{prefix}📄 {file}")
    
    # Print directories
    for dir_name, dir_node in list(node.get('directories', {}).items())[:5]:
        print(f"{prefix}📁 {dir_name}/")
        print_structure(dir_node, indent + 1)


def find_issues(project_path: str):
    """
    Find potential issues in the codebase.
    
    Args:
        project_path: Path to the project root
    """
    print(f"🔍 Scanning for issues in: {project_path}\n")
    
    loader = ProjectLoader(project_path)
    py_files = loader.discover_files(extensions=['.py'])
    
    issues = []
    
    for py_file in py_files:
        result = parse_file(py_file)
        if 'error' in result:
            issues.append({
                'file': py_file,
                'type': 'parse_error',
                'message': result['error']
            })
            continue
        
        # Check for large files
        try:
            with open(py_file, 'r') as f:
                lines = len(f.readlines())
                if lines > 500:
                    issues.append({
                        'file': py_file,
                        'type': 'large_file',
                        'message': f'{lines} lines (consider splitting)'
                    })
        except:
            pass
        
        # Check for too many functions in one file
        funcs = len(result.get('functions', []))
        if funcs > 20:
            issues.append({
                'file': py_file,
                'type': 'too_many_functions',
                'message': f'{funcs} functions (consider refactoring)'
            })
    
    # Print issues
    if issues:
        print("⚠️  Found issues:\n")
        for issue in issues:
            rel_path = os.path.relpath(issue['file'], project_path)
            print(f"  {issue['type']}: {rel_path}")
            print(f"    → {issue['message']}\n")
    else:
        print("✅ No issues found!")


def main():
    """
    Main entry point for code analyzer.
    """
    import sys
    
    if len(sys.argv) < 2:
        print("Usage:")
        print("  python analyzer.py analyze <project_path>  # Full analysis")
        print("  python analyzer.py issues <project_path>   # Find issues")
        sys.exit(1)
    
    command = sys.argv[1]
    
    if command == "analyze":
        if len(sys.argv) < 3:
            print("❌ Please provide a project path")
            print("   Example: python analyzer.py analyze ./my-project")
            sys.exit(1)
        
        project_path = sys.argv[2]
        analyze_project(project_path)
    
    elif command == "issues":
        if len(sys.argv) < 3:
            print("❌ Please provide a project path")
            print("   Example: python analyzer.py issues ./my-project")
            sys.exit(1)
        
        project_path = sys.argv[2]
        find_issues(project_path)
    
    else:
        print(f"❌ Unknown command: {command}")
        print("   Use 'analyze' or 'issues'")
        sys.exit(1)


if __name__ == "__main__":
    main()
