#!/usr/bin/env python3
"""
Vanaras Integration Test Suite
Runs comprehensive tests before PR merges
"""

import sys
import os
import subprocess
import tempfile
import shutil
from pathlib import Path

# Add parent directory to path
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

class IntegrationTestSuite:
    def __init__(self):
        self.passed = 0
        self.failed = 0
        self.test_results = []
        
    def log_test(self, name, passed, message=""):
        """Log test result."""
        status = "✅ PASS" if passed else "❌ FAIL"
        self.test_results.append((name, passed, message))
        if passed:
            self.passed += 1
        else:
            self.failed += 1
        print(f"{status}: {name}")
        if message and not passed:
            print(f"  Error: {message}")
    
    def test_imports(self):
        """Test 1: All core modules can be imported."""
        print("\n" + "=" * 60)
        print("TEST 1: Module Imports")
        print("=" * 60)
        
        try:
            from vanaras.core.agent import Agent
            from vanaras.core.task import Task
            from vanaras.core.crew import Crew, Process
            from vanaras.core.planner_agent import PlannerAgent
            from vanaras.core.validator_agent import ValidationAgent
            from vanaras.core.critic_agent import CriticAgent
            from vanaras.tools.builtin_tools import FileTool, PatchTool
            from vanaras.tools.cli_tools import ReadFileTool, RunScriptTool, ListDirTool
            from vanaras.core.metrics import MetricsCollector
            from vanaras.core.dag_executor import DAGExecutor
            from vanaras.llm.llm_client import ask_llm
            from vanaras.core.logger import logger
            
            self.log_test("Module Imports", True)
            return True
        except Exception as e:
            self.log_test("Module Imports", False, str(e))
            return False
    
    def test_agent_lifecycle(self):
        """Test 2: Agent creation, execution, and cleanup."""
        print("\n" + "=" * 60)
        print("TEST 2: Agent Lifecycle")
        print("=" * 60)
        
        try:
            from vanaras.core.agent import Agent
            from vanaras.core.task import Task
            from vanaras.tools.builtin_tools import FileTool
            
            # Create agent
            agent = Agent(
                role="Test Agent",
                goal="Test execution",
                backstory="Testing agent lifecycle",
                tools=[FileTool()],
                verbose=False
            )
            
            # Verify attributes
            assert hasattr(agent, 'execute'), "Missing execute method"
            assert hasattr(agent, 'execute_task'), "Missing execute_task method"
            assert hasattr(agent, '_build_system_prompt'), "Missing _build_system_prompt method"
            assert agent.system_prompt is not None, "System prompt not built"
            
            self.log_test("Agent Lifecycle", True)
            return True
        except Exception as e:
            self.log_test("Agent Lifecycle", False, str(e))
            return False
    
    def test_task_dependencies(self):
        """Test 3: Task creation with DAG dependencies."""
        print("\n" + "=" * 60)
        print("TEST 3: Task Dependencies (DAG)")
        print("=" * 60)
        
        try:
            from vanaras.core.task import Task
            from vanaras.core.agent import Agent
            
            agent = Agent(role="Test", goal="Test", backstory="Test", verbose=False)
            
            # Create task chain
            task1 = Task("Task 1", "Output 1", agent, task_id="t1")
            task2 = Task("Task 2", "Output 2", agent, dependencies=[task1], task_id="t2")
            task3 = Task("Task 3", "Output 3", agent, dependencies=[task1], task_id="t3")
            task4 = Task("Task 4", "Output 4", agent, dependencies=[task2, task3], task_id="t4")
            
            # Verify DAG structure
            assert task1.status == "pending", "Task status not initialized"
            assert len(task2.dependencies) == 1, "Task2 dependencies incorrect"
            assert len(task4.dependencies) == 2, "Task4 dependencies incorrect"
            assert task2.dependencies[0] == task1, "Dependency reference incorrect"
            
            self.log_test("Task Dependencies (DAG)", True)
            return True
        except Exception as e:
            self.log_test("Task Dependencies (DAG)", False, str(e))
            return False
    
    def test_crew_processes(self):
        """Test 4: All crew execution processes."""
        print("\n" + "=" * 60)
        print("TEST 4: Crew Execution Processes")
        print("=" * 60)
        
        try:
            from vanaras.core.crew import Crew, Process
            from vanaras.core.task import Task
            from vanaras.core.agent import Agent
            
            agent = Agent(role="Test", goal="Test", backstory="Test", verbose=False)
            task = Task("Test task", "Test output", agent)
            
            # Test SEQUENTIAL
            crew_seq = Crew(agents=[agent], tasks=[task], process=Process.SEQUENTIAL, verbose=False)
            assert crew_seq.process == Process.SEQUENTIAL, "Sequential process not set"
            
            # Test HIERARCHICAL
            manager = Agent(role="Manager", goal="Manage", backstory="Manager", verbose=False)
            crew_hier = Crew(agents=[agent], tasks=[task], process=Process.HIERARCHICAL, manager_agent=manager, verbose=False)
            assert crew_hier.process == Process.HIERARCHICAL, "Hierarchical process not set"
            
            # Test DAG
            crew_dag = Crew(agents=[agent], tasks=[task], process=Process.DAG, verbose=False)
            assert crew_dag.process == Process.DAG, "DAG process not set"
            
            self.log_test("Crew Execution Processes", True)
            return True
        except Exception as e:
            self.log_test("Crew Execution Processes", False, str(e))
            return False
    
    def test_metrics_tracking(self):
        """Test 5: Metrics collection and reporting."""
        print("\n" + "=" * 60)
        print("TEST 5: Metrics Tracking")
        print("=" * 60)
        
        try:
            from vanaras.core.metrics import MetricsCollector
            
            metrics = MetricsCollector()
            
            # Test token tracking
            metrics.track_llm_call(100, 50)
            assert metrics.metrics["tokens"]["total"] == 150, "Token tracking failed"
            
            # Test tool tracking
            metrics.track_tool_call("test_tool", True, 0.5)
            assert "test_tool" in metrics.metrics["tools"], "Tool tracking failed"
            
            # Test error tracking
            metrics.track_error("TestError", "Test error message", "TestAgent")
            assert len(metrics.metrics["errors"]) == 1, "Error tracking failed"
            
            # Test summary generation
            summary = metrics.get_summary()
            assert "tokens" in summary, "Summary missing tokens"
            assert "duration" in summary, "Summary missing duration"
            
            # Test report generation
            report = metrics.generate_report()
            assert "Token Usage" in report, "Report missing token section"
            assert "Tool Usage" in report, "Report missing tool section"
            
            self.log_test("Metrics Tracking", True)
            return True
        except Exception as e:
            self.log_test("Metrics Tracking", False, str(e))
            return False
    
    def test_dag_executor(self):
        """Test 6: DAG executor with cycle detection."""
        print("\n" + "=" * 60)
        print("TEST 6: DAG Executor")
        print("=" * 60)
        
        try:
            from vanaras.core.dag_executor import DAGExecutor
            from vanaras.core.task import Task
            from vanaras.core.agent import Agent
            import networkx as nx
            
            agent = Agent(role="Test", goal="Test", backstory="Test", verbose=False)
            
            # Test valid DAG
            task1 = Task("Task 1", "Output 1", agent, task_id="t1")
            task2 = Task("Task 2", "Output 2", agent, dependencies=[task1], task_id="t2")
            
            executor = DAGExecutor(tasks=[task1, task2], max_parallel=2)
            assert isinstance(executor.graph, nx.DiGraph), "Graph not created"
            assert nx.is_directed_acyclic_graph(executor.graph), "Graph has cycles"
            
            # Test cycle detection
            task3 = Task("Task 3", "Output 3", agent, dependencies=[task2], task_id="t3")
            task2.dependencies.append(task3)  # Create cycle: task2 -> task3 -> task2
            
            try:
                executor_cycle = DAGExecutor(tasks=[task1, task2, task3], max_parallel=2)
                self.log_test("DAG Executor", False, "Cycle detection failed - should have raised ValueError")
                return False
            except ValueError as e:
                if "Circular dependencies" in str(e):
                    self.log_test("DAG Executor", True)
                    return True
                else:
                    self.log_test("DAG Executor", False, f"Wrong error: {e}")
                    return False
                    
        except Exception as e:
            self.log_test("DAG Executor", False, str(e))
            return False
    
    def test_file_operations(self):
        """Test 7: File tool operations with safety checks."""
        print("\n" + "=" * 60)
        print("TEST 7: File Operations")
        print("=" * 60)
        
        try:
            from vanaras.tools.builtin_tools import tool_write_file
            import os
            
            # Use sandbox directory (allowed path)
            os.makedirs("sandbox", exist_ok=True)
            
            # Test file size limit (main safety feature)
            large_content = "x" * (2 * 1024 * 1024)  # 2MB (over 1MB limit)
            result = tool_write_file("sandbox/large_test.txt", large_content)
            
            # Verify size limit is enforced
            assert "too large" in result.lower() or "exceeds" in result.lower() or "denied" in result.lower(), \
                f"File size limit not enforced. Got: {result}"
            
            self.log_test("File Operations", True)
            return True
        except Exception as e:
            self.log_test("File Operations", False, str(e))
            return False
    
    def test_llm_retry_logic(self):
        """Test 8: LLM client retry mechanism."""
        print("\n" + "=" * 60)
        print("TEST 8: LLM Retry Logic")
        print("=" * 60)
        
        try:
            from vanaras.llm.llm_client import ask_llm
            
            # Test that ask_llm accepts metrics_collector parameter
            import inspect
            sig = inspect.signature(ask_llm)
            assert 'metrics_collector' in sig.parameters, "ask_llm missing metrics_collector parameter"
            assert 'max_retries' in sig.parameters, "ask_llm missing max_retries parameter"
            
            self.log_test("LLM Retry Logic", True)
            return True
        except Exception as e:
            self.log_test("LLM Retry Logic", False, str(e))
            return False
    
    def test_logger_events(self):
        """Test 9: Event logging system."""
        print("\n" + "=" * 60)
        print("TEST 9: Event Logging")
        print("=" * 60)
        
        try:
            from vanaras.core.logger import logger
            import os
            
            # Test logging
            logger.log("TEST_EVENT", {"test": "data"})
            
            # Verify log file exists
            log_file = "vanaras_events.jsonl"
            assert os.path.exists(log_file), "Log file not created"
            
            # Read and verify
            with open(log_file, 'r') as f:
                lines = f.readlines()
                assert len(lines) > 0, "No events logged"
            
            self.log_test("Event Logging", True)
            return True
        except Exception as e:
            self.log_test("Event Logging", False, str(e))
            return False
    
    def test_resource_limits(self):
        """Test 10: Resource limit enforcement."""
        print("\n" + "=" * 60)
        print("TEST 10: Resource Limits")
        print("=" * 60)
        
        try:
            from vanaras.core.crew import Crew
            from vanaras.core.task import Task
            from vanaras.core.agent import Agent
            
            agent = Agent(role="Test", goal="Test", backstory="Test", verbose=False)
            
            # Test max task limit
            tasks = [Task(f"Task {i}", f"Output {i}", agent) for i in range(15)]
            
            try:
                crew = Crew(agents=[agent], tasks=tasks, verbose=False)
                self.log_test("Resource Limits", False, "Max task limit not enforced")
                return False
            except ValueError as e:
                if "Too many tasks" in str(e) or "Maximum is" in str(e):
                    self.log_test("Resource Limits", True)
                    return True
                else:
                    self.log_test("Resource Limits", False, f"Wrong error: {e}")
                    return False
                    
        except Exception as e:
            self.log_test("Resource Limits", False, str(e))
            return False
    
    def test_tool_registry(self):
        """Test 11: Tool Registry system."""
        print("\n" + "=" * 60)
        print("TEST 11: Tool Registry")
        print("=" * 60)
        
        try:
            from vanaras.tools.registry import registry, ToolCategory
            
            # Check tools are registered
            assert registry.get_tool_count() >= 4, "Expected at least 4 tools registered"
            
            # Check specific tools
            write_file = registry.get("write_file")
            assert write_file is not None, "write_file not registered"
            assert write_file.destructive == True, "write_file should be destructive"
            
            read_file = registry.get("read_file")
            assert read_file is not None, "read_file not registered"
            assert read_file.destructive == False, "read_file should not be destructive"
            
            # Test search
            results = registry.search("file")
            assert len(results) > 0, "Search returned no results"
            
            # Test categories
            file_tools = registry.list_tools(category=ToolCategory.FILE)
            assert len(file_tools) >= 3, "Expected at least 3 FILE tools"
            
            # Test argument validation
            try:
                registry.execute("write_file", path="test.txt")  # Missing content
                assert False, "Should have raised ValueError"
            except ValueError as e:
                assert "Missing required argument" in str(e)
            
            self.log_test("Tool Registry", True)
            return True
        except Exception as e:
            self.log_test("Tool Registry", False, str(e))
            return False
    
    def test_project_loader(self):
        """Test 12: Project Loader."""
        print("\n" + "=" * 60)
        print("TEST 12: Project Loader")
        print("=" * 60)
        
        try:
            from vanaras.analysis.project_loader import ProjectLoader
            from vanaras.analysis.metadata_parser import MetadataParser
            import os
            
            # Test with simple_project fixture
            fixtures_dir = os.path.join(os.path.dirname(__file__), "fixtures", "simple_project")
            
            # Test ProjectLoader
            loader = ProjectLoader(fixtures_dir)
            assert loader.root_path == os.path.abspath(fixtures_dir)
            
            files = loader.discover_files(extensions=['.py'])
            assert len(files) >= 3, "Should find at least 3 Python files"
            
            languages = loader.get_languages()
            assert 'Python' in languages, "Should detect Python"
            
            # Test MetadataParser
            parser = MetadataParser(fixtures_dir)
            name = parser.get_project_name()
            assert name == 'simple-project', f"Expected 'simple-project', got '{name}'"
            
            deps = parser.get_dependencies()
            assert 'requests' in deps, "Should find requests dependency"
            
            self.log_test("Project Loader", True)
            return True
        except Exception as e:
            self.log_test("Project Loader", False, str(e))
            return False
    
    def run_all_tests(self):
        """Run all integration tests."""
        print("\n" + "🧪 VANARAS INTEGRATION TEST SUITE")
        print("=" * 60)
        print("Running comprehensive tests for PR validation...")
        print("=" * 60)
        
        tests = [
            self.test_imports,
            self.test_agent_lifecycle,
            self.test_task_dependencies,
            self.test_crew_processes,
            self.test_metrics_tracking,
            self.test_dag_executor,
            self.test_file_operations,
            self.test_llm_retry_logic,
            self.test_logger_events,
            self.test_resource_limits,
            self.test_tool_registry,
            self.test_project_loader,
        ]
        
        for test in tests:
            try:
                test()
            except Exception as e:
                print(f"\n❌ Test crashed: {test.__name__}")
                print(f"   Error: {e}")
                import traceback
                traceback.print_exc()
                self.failed += 1
        
        # Print summary
        print("\n" + "=" * 60)
        print("TEST SUMMARY")
        print("=" * 60)
        
        for name, passed, message in self.test_results:
            status = "✅" if passed else "❌"
            print(f"{status} {name}")
            if message and not passed:
                print(f"   {message}")
        
        print("\n" + "=" * 60)
        total = self.passed + self.failed
        pass_rate = (self.passed / total * 100) if total > 0 else 0
        print(f"RESULTS: {self.passed}/{total} tests passed ({pass_rate:.1f}%)")
        print("=" * 60)
        
        if self.passed == total:
            print("\n✅ ALL TESTS PASSED - PR is ready to merge!")
            return 0
        else:
            print(f"\n❌ {self.failed} test(s) failed - PR needs fixes")
            return 1

if __name__ == "__main__":
    suite = IntegrationTestSuite()
    sys.exit(suite.run_all_tests())
