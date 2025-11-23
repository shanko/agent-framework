#!/usr/bin/env python3
"""
API Client Generator
Generate type-safe API clients from OpenAPI/Swagger specifications.
"""

import requests
import json
from typing import Dict, List, Any
from vanaras.core.agent import Agent
from vanaras.core.task import Task
from vanaras.core.crew import Crew, Process


class APIClientGenerator:
    """Generate API client code from OpenAPI spec."""
    
    def __init__(self, spec_url_or_path: str):
        """
        Initialize generator with OpenAPI spec.
        
        Args:
            spec_url_or_path: URL or file path to OpenAPI spec
        """
        self.spec = self._load_spec(spec_url_or_path)
        self.base_url = self.spec.get('servers', [{}])[0].get('url', '')
        self.title = self.spec.get('info', {}).get('title', 'API')
        self.version = self.spec.get('info', {}).get('version', '1.0.0')
    
    def _load_spec(self, spec_url_or_path: str) -> Dict:
        """Load OpenAPI spec from URL or file."""
        if spec_url_or_path.startswith('http'):
            response = requests.get(spec_url_or_path)
            return response.json()
        else:
            with open(spec_url_or_path, 'r') as f:
                return json.load(f)
    
    def generate_client(self, output_file: str = "api_client.py"):
        """
        Generate Python API client.
        
        Args:
            output_file: Output file path
        """
        print(f"🔧 Generating API client for {self.title} v{self.version}")
        
        # Generate client code
        code = self._generate_client_code()
        
        # Write to file
        with open(output_file, 'w') as f:
            f.write(code)
        
        print(f"✅ Generated: {output_file}")
        return output_file
    
    def _generate_client_code(self) -> str:
        """Generate the client code."""
        code = f'''"""
{self.title} API Client
Auto-generated from OpenAPI spec
Version: {self.version}
"""

import requests
from typing import Dict, List, Any, Optional


class {self._to_class_name(self.title)}Client:
    """Client for {self.title} API."""
    
    def __init__(self, base_url: str = "{self.base_url}", api_key: Optional[str] = None):
        """
        Initialize API client.
        
        Args:
            base_url: Base URL for API
            api_key: Optional API key for authentication
        """
        self.base_url = base_url.rstrip('/')
        self.session = requests.Session()
        
        if api_key:
            self.session.headers['Authorization'] = f'Bearer {{api_key}}'
    
'''
        
        # Generate methods for each endpoint
        paths = self.spec.get('paths', {})
        for path, methods in paths.items():
            for method, details in methods.items():
                if method.lower() in ['get', 'post', 'put', 'delete', 'patch']:
                    code += self._generate_method(path, method, details)
        
        return code
    
    def _generate_method(self, path: str, method: str, details: Dict) -> str:
        """Generate a method for an API endpoint."""
        operation_id = details.get('operationId', f"{method}_{path.replace('/', '_')}")
        summary = details.get('summary', '')
        description = details.get('description', summary)
        
        # Extract parameters
        params = details.get('parameters', [])
        path_params = [p for p in params if p.get('in') == 'path']
        query_params = [p for p in params if p.get('in') == 'query']
        
        # Generate method signature
        method_name = self._to_method_name(operation_id)
        args = []
        
        for param in path_params:
            param_name = param['name']
            args.append(f"{param_name}: str")
        
        for param in query_params:
            param_name = param['name']
            required = param.get('required', False)
            if required:
                args.append(f"{param_name}: str")
            else:
                args.append(f"{param_name}: Optional[str] = None")
        
        if method.lower() in ['post', 'put', 'patch']:
            args.append("data: Optional[Dict] = None")
        
        args_str = ", ".join(args) if args else ""
        
        # Generate method body
        method_code = f'''    def {method_name}(self{", " + args_str if args_str else ""}):
        """
        {description}
        
        Args:
'''
        
        for param in path_params + query_params:
            param_name = param['name']
            param_desc = param.get('description', '')
            method_code += f"            {param_name}: {param_desc}\n"
        
        if method.lower() in ['post', 'put', 'patch']:
            method_code += "            data: Request body data\n"
        
        method_code += '''        
        Returns:
            API response
        """
'''
        
        # Build URL
        url_path = path
        for param in path_params:
            param_name = param['name']
            url_path = url_path.replace(f"{{{param_name}}}", f"{{{param_name}}}")
        
        method_code += f'        url = f"{{self.base_url}}{url_path}"\n'
        
        # Build query params
        if query_params:
            method_code += "        params = {}\n"
            for param in query_params:
                param_name = param['name']
                method_code += f'        if {param_name} is not None:\n'
                method_code += f'            params["{param_name}"] = {param_name}\n'
        
        # Make request
        if method.lower() in ['post', 'put', 'patch']:
            if query_params:
                method_code += f'        response = self.session.{method.lower()}(url, json=data, params=params)\n'
            else:
                method_code += f'        response = self.session.{method.lower()}(url, json=data)\n'
        else:
            if query_params:
                method_code += f'        response = self.session.{method.lower()}(url, params=params)\n'
            else:
                method_code += f'        response = self.session.{method.lower()}(url)\n'
        
        method_code += '        response.raise_for_status()\n'
        method_code += '        return response.json()\n\n'
        
        return method_code
    
    def _to_class_name(self, name: str) -> str:
        """Convert string to PascalCase class name."""
        return ''.join(word.capitalize() for word in name.replace('-', ' ').replace('_', ' ').split())
    
    def _to_method_name(self, name: str) -> str:
        """Convert string to snake_case method name."""
        return name.replace('-', '_').replace(' ', '_').lower()


def create_api_generation_crew(spec_url: str):
    """
    Create a multi-agent API client generation crew.
    
    Workflow:
    1. Spec Analyzer: Analyze OpenAPI spec
    2. Client Generator: Generate client code
    3. Test Generator: Generate test cases
    4. Documenter: Generate usage documentation
    """
    # Agents
    analyzer = Agent(
        role="API Spec Analyzer",
        goal="Analyze OpenAPI specification",
        backstory="You understand API specifications deeply.",
        tools=["read_file"]
    )
    
    generator = Agent(
        role="Client Code Generator",
        goal="Generate type-safe API client code",
        backstory="You write clean, maintainable client code.",
        tools=["write_file"]
    )
    
    test_gen = Agent(
        role="Test Generator",
        goal="Generate comprehensive test cases",
        backstory="You ensure API clients are well-tested.",
        tools=["write_file"]
    )
    
    documenter = Agent(
        role="Documentation Writer",
        goal="Create clear usage documentation",
        backstory="You write excellent API documentation.",
        tools=["write_file"]
    )
    
    # Tasks
    analyze_task = Task(
        description=f"Analyze OpenAPI spec from {spec_url}",
        agent=analyzer,
        expected_output="Spec analysis"
    )
    
    generate_task = Task(
        description="Generate API client code",
        agent=generator,
        expected_output="Client code",
        dependencies=[analyze_task]
    )
    
    test_task = Task(
        description="Generate test cases for client",
        agent=test_gen,
        expected_output="Test code",
        dependencies=[generate_task]
    )
    
    doc_task = Task(
        description="Generate usage documentation",
        agent=documenter,
        expected_output="Documentation",
        dependencies=[generate_task]
    )
    
    # Create crew
    crew = Crew(
        agents=[analyzer, generator, test_gen, documenter],
        tasks=[analyze_task, generate_task, test_task, doc_task],
        process=Process.DAG,
        verbose=True
    )
    
    return crew


def main():
    """
    Main entry point for API client generator.
    """
    import sys
    
    if len(sys.argv) < 2:
        print("Usage:")
        print("  python api_generator.py generate <spec_url> [output]  # Generate client")
        print("  python api_generator.py crew <spec_url>               # Multi-agent generation")
        sys.exit(1)
    
    command = sys.argv[1]
    
    if command == "generate":
        if len(sys.argv) < 3:
            print("❌ Please provide OpenAPI spec URL or file path")
            print("   Example: python api_generator.py generate https://petstore.swagger.io/v2/swagger.json")
            sys.exit(1)
        
        spec_url = sys.argv[2]
        output_file = sys.argv[3] if len(sys.argv) > 3 else "api_client.py"
        
        generator = APIClientGenerator(spec_url)
        generator.generate_client(output_file)
    
    elif command == "crew":
        if len(sys.argv) < 3:
            print("❌ Please provide OpenAPI spec URL")
            print("   Example: python api_generator.py crew https://petstore.swagger.io/v2/swagger.json")
            sys.exit(1)
        
        spec_url = sys.argv[2]
        print(f"🚀 Starting multi-agent API client generation\n")
        
        crew = create_api_generation_crew(spec_url)
        result = crew.kickoff()
        print(f"\n✨ Generation complete!")
    
    else:
        print(f"❌ Unknown command: {command}")
        print("   Use 'generate' or 'crew'")
        sys.exit(1)


if __name__ == "__main__":
    main()
