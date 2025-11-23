#!/usr/bin/env python3
"""
Documentation Generator
Auto-generate comprehensive documentation from Python code using AST analysis.
"""

import os
import ast
from typing import Dict, List, Any
from pathlib import Path


class DocGenerator:
    """Generate documentation from Python code."""
    
    def __init__(self, project_path: str):
        """
        Initialize documentation generator.
        
        Args:
            project_path: Path to Python project
        """
        self.project_path = Path(project_path)
        self.modules = {}
    
    def analyze_project(self):
        """Analyze all Python files in the project."""
        print(f"📊 Analyzing project: {self.project_path}")
        
        py_files = list(self.project_path.rglob("*.py"))
        print(f"Found {len(py_files)} Python files")
        
        for py_file in py_files:
            if '__pycache__' in str(py_file) or 'venv' in str(py_file):
                continue
            
            try:
                module_info = self.analyze_file(py_file)
                rel_path = py_file.relative_to(self.project_path)
                self.modules[str(rel_path)] = module_info
                print(f"  ✅ Analyzed: {rel_path}")
            except Exception as e:
                print(f"  ❌ Failed to analyze {py_file}: {e}")
        
        print(f"\n✨ Analyzed {len(self.modules)} modules")
        return self.modules
    
    def analyze_file(self, file_path: Path) -> Dict:
        """
        Analyze a single Python file.
        
        Args:
            file_path: Path to Python file
            
        Returns:
            Dict with module documentation
        """
        with open(file_path, 'r', encoding='utf-8') as f:
            source = f.read()
        
        try:
            tree = ast.parse(source)
        except SyntaxError as e:
            return {'error': str(e)}
        
        module_doc = ast.get_docstring(tree) or ""
        
        functions = []
        classes = []
        
        for node in ast.walk(tree):
            if isinstance(node, ast.FunctionDef):
                # Skip nested functions
                if not any(isinstance(parent, (ast.FunctionDef, ast.AsyncFunctionDef, ast.ClassDef)) 
                          for parent in ast.walk(tree) if node in ast.walk(parent) and node != parent):
                    functions.append(self._extract_function_info(node))
            
            elif isinstance(node, ast.ClassDef):
                classes.append(self._extract_class_info(node))
        
        return {
            'docstring': module_doc,
            'functions': functions,
            'classes': classes
        }
    
    def _extract_function_info(self, node: ast.FunctionDef) -> Dict:
        """Extract information from a function node."""
        docstring = ast.get_docstring(node) or ""
        
        # Extract parameters
        params = []
        for arg in node.args.args:
            param_info = {
                'name': arg.arg,
                'type': self._get_type_annotation(arg.annotation) if arg.annotation else None
            }
            params.append(param_info)
        
        # Extract return type
        return_type = self._get_type_annotation(node.returns) if node.returns else None
        
        return {
            'name': node.name,
            'docstring': docstring,
            'params': params,
            'returns': return_type,
            'is_async': isinstance(node, ast.AsyncFunctionDef)
        }
    
    def _extract_class_info(self, node: ast.ClassDef) -> Dict:
        """Extract information from a class node."""
        docstring = ast.get_docstring(node) or ""
        
        # Extract methods
        methods = []
        for item in node.body:
            if isinstance(item, (ast.FunctionDef, ast.AsyncFunctionDef)):
                methods.append(self._extract_function_info(item))
        
        # Extract base classes
        bases = [self._get_name(base) for base in node.bases]
        
        return {
            'name': node.name,
            'docstring': docstring,
            'bases': bases,
            'methods': methods
        }
    
    def _get_type_annotation(self, annotation) -> str:
        """Get string representation of type annotation."""
        if annotation is None:
            return None
        
        if isinstance(annotation, ast.Name):
            return annotation.id
        elif isinstance(annotation, ast.Constant):
            return repr(annotation.value)
        elif isinstance(annotation, ast.Subscript):
            value = self._get_name(annotation.value)
            slice_val = self._get_name(annotation.slice)
            return f"{value}[{slice_val}]"
        else:
            return ast.unparse(annotation)
    
    def _get_name(self, node) -> str:
        """Get name from AST node."""
        if isinstance(node, ast.Name):
            return node.id
        elif isinstance(node, ast.Attribute):
            return f"{self._get_name(node.value)}.{node.attr}"
        elif isinstance(node, ast.Constant):
            return repr(node.value)
        else:
            return ast.unparse(node)
    
    def generate_docs(self, output_dir: str = "docs"):
        """
        Generate markdown documentation.
        
        Args:
            output_dir: Directory to write documentation
        """
        print(f"\n📝 Generating documentation in {output_dir}/")
        
        output_path = Path(output_dir)
        output_path.mkdir(parents=True, exist_ok=True)
        
        # Generate index
        index_path = output_path / "index.md"
        with open(index_path, 'w') as f:
            f.write(self._generate_index())
        print(f"  ✅ Created: index.md")
        
        # Generate API reference for each module
        api_dir = output_path / "api"
        api_dir.mkdir(exist_ok=True)
        
        for module_path, module_info in self.modules.items():
            if 'error' in module_info:
                continue
            
            # Convert path to module name
            module_name = module_path.replace('/', '.').replace('.py', '')
            doc_path = api_dir / f"{module_name}.md"
            
            with open(doc_path, 'w') as f:
                f.write(self._generate_module_doc(module_name, module_info))
            print(f"  ✅ Created: api/{module_name}.md")
        
        print(f"\n✨ Documentation generated successfully!")
        print(f"   Open {output_dir}/index.md to get started")
    
    def _generate_index(self) -> str:
        """Generate index.md."""
        modules_list = "\n".join([
            f"- [{path}](api/{path.replace('/', '.').replace('.py', '')}.md)"
            for path in sorted(self.modules.keys())
            if 'error' not in self.modules[path]
        ])
        
        return f'''# Project Documentation

Auto-generated documentation using Vanaras Documentation Generator.

## Modules

{modules_list}

## Overview

This documentation was automatically generated from Python source code using AST analysis.

### Features

- **Function Documentation**: All functions with signatures and docstrings
- **Class Documentation**: Classes with methods and inheritance
- **Type Hints**: Extracted type annotations
- **Cross-References**: Links between related components

### Navigation

Browse the modules above to explore the API reference.
'''
    
    def _generate_module_doc(self, module_name: str, module_info: Dict) -> str:
        """Generate documentation for a single module."""
        doc = f"# {module_name}\n\n"
        
        # Module docstring
        if module_info.get('docstring'):
            doc += f"{module_info['docstring']}\n\n"
        
        # Functions
        if module_info.get('functions'):
            doc += "## Functions\n\n"
            for func in module_info['functions']:
                doc += self._generate_function_doc(func)
        
        # Classes
        if module_info.get('classes'):
            doc += "## Classes\n\n"
            for cls in module_info['classes']:
                doc += self._generate_class_doc(cls)
        
        return doc
    
    def _generate_function_doc(self, func: Dict) -> str:
        """Generate documentation for a function."""
        # Signature
        params_str = ", ".join([
            f"{p['name']}: {p['type']}" if p['type'] else p['name']
            for p in func['params']
        ])
        
        async_prefix = "async " if func.get('is_async') else ""
        returns_str = f" -> {func['returns']}" if func['returns'] else ""
        
        doc = f"### {func['name']}\n\n"
        doc += f"```python\n{async_prefix}def {func['name']}({params_str}){returns_str}\n```\n\n"
        
        # Docstring
        if func['docstring']:
            doc += f"{func['docstring']}\n\n"
        
        # Parameters
        if func['params']:
            doc += "**Parameters**:\n\n"
            for param in func['params']:
                type_info = f" (`{param['type']}`)" if param['type'] else ""
                doc += f"- `{param['name']}`{type_info}\n"
            doc += "\n"
        
        # Returns
        if func['returns']:
            doc += f"**Returns**: `{func['returns']}`\n\n"
        
        doc += "---\n\n"
        return doc
    
    def _generate_class_doc(self, cls: Dict) -> str:
        """Generate documentation for a class."""
        doc = f"### {cls['name']}\n\n"
        
        # Inheritance
        if cls['bases']:
            bases_str = ", ".join(cls['bases'])
            doc += f"**Inherits from**: {bases_str}\n\n"
        
        # Docstring
        if cls['docstring']:
            doc += f"{cls['docstring']}\n\n"
        
        # Methods
        if cls['methods']:
            doc += "**Methods**:\n\n"
            for method in cls['methods']:
                doc += self._generate_function_doc(method)
        
        return doc


def main():
    """Main entry point for documentation generator."""
    import sys
    
    if len(sys.argv) < 2:
        print("Usage:")
        print("  python doc_generator.py analyze <project_path>")
        print("  python doc_generator.py generate <project_path> [output_dir]")
        print("\nExample:")
        print("  python doc_generator.py analyze ../my-project")
        print("  python doc_generator.py generate ../my-project docs/")
        sys.exit(1)
    
    command = sys.argv[1]
    
    if command == "analyze":
        if len(sys.argv) < 3:
            print("❌ Please provide a project path")
            sys.exit(1)
        
        project_path = sys.argv[2]
        generator = DocGenerator(project_path)
        modules = generator.analyze_project()
        
        # Print summary
        total_functions = sum(len(m.get('functions', [])) for m in modules.values() if 'error' not in m)
        total_classes = sum(len(m.get('classes', [])) for m in modules.values() if 'error' not in m)
        
        print(f"\n📊 Summary:")
        print(f"   Modules: {len(modules)}")
        print(f"   Functions: {total_functions}")
        print(f"   Classes: {total_classes}")
    
    elif command == "generate":
        if len(sys.argv) < 3:
            print("❌ Please provide a project path")
            sys.exit(1)
        
        project_path = sys.argv[2]
        output_dir = sys.argv[3] if len(sys.argv) > 3 else "docs"
        
        generator = DocGenerator(project_path)
        generator.analyze_project()
        generator.generate_docs(output_dir)
    
    else:
        print(f"❌ Unknown command: {command}")
        print("   Use 'analyze' or 'generate'")
        sys.exit(1)


if __name__ == "__main__":
    main()
