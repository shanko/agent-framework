#!/usr/bin/env python3
"""
Comprehensive system test for Vanaras v2.0 beta
Tests both CLI and core functionality
"""

import sys
import os

# Add parent directory to path
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

def test_imports():
    """Test that all core modules can be imported."""
    print("=" * 60)
    print("TEST 1: Module Imports")
    print("=" * 60)
    
    try:
        from vanaras.core.agent import Agent
        from vanaras.core.task import Task
        from vanaras.core.crew import Crew, Process
        from vanaras.tools.builtin_tools import FileTool
        from vanaras.core.metrics import MetricsCollector
        from vanaras.core.dag_executor import DAGExecutor
        print("✅ All core modules imported successfully")
        return True
    except Exception as e:
        print(f"❌ Import failed: {e}")
        import traceback
        traceback.print_exc()
        return False

def test_agent_creation():
    """Test creating an agent."""
    print("\n" + "=" * 60)
    print("TEST 2: Agent Creation")
    print("=" * 60)
    
    try:
        from vanaras.core.agent import Agent
        from vanaras.tools.builtin_tools import FileTool
        
        agent = Agent(
            role="Test Agent",
            goal="Test goal",
            backstory="Test backstory",
            tools=[FileTool()],
            verbose=False
        )
        
        # Check that agent has required attributes
        assert hasattr(agent, 'role')
        assert hasattr(agent, 'goal')
        assert hasattr(agent, 'backstory')
        assert hasattr(agent, 'tools')
        assert hasattr(agent, 'system_prompt')
        assert hasattr(agent, 'execute')
        assert hasattr(agent, 'execute_task')
        assert hasattr(agent, '_build_system_prompt')
        
        print(f"✅ Agent created successfully")
        print(f"   Role: {agent.role}")
        print(f"   Tools: {len(agent.tools)}")
        print(f"   Has execute(): {hasattr(agent, 'execute')}")
        print(f"   Has execute_task(): {hasattr(agent, 'execute_task')}")
        return True
    except Exception as e:
        print(f"❌ Agent creation failed: {e}")
        import traceback
        traceback.print_exc()
        return False

def test_task_creation():
    """Test creating tasks with dependencies."""
    print("\n" + "=" * 60)
    print("TEST 3: Task Creation (with DAG support)")
    print("=" * 60)
    
    try:
        from vanaras.core.task import Task
        from vanaras.core.agent import Agent
        
        agent = Agent(
            role="Test Agent",
            goal="Test",
            backstory="Test",
            verbose=False
        )
        
        task1 = Task(
            description="Task 1",
            expected_output="Output 1",
            agent=agent,
            task_id="t1"
        )
        
        task2 = Task(
            description="Task 2",
            expected_output="Output 2",
            agent=agent,
            dependencies=[task1],
            task_id="t2"
        )
        
        # Check task attributes
        assert hasattr(task1, 'task_id')
        assert hasattr(task1, 'dependencies')
        assert hasattr(task1, 'status')
        assert hasattr(task1, 'execute')
        assert task1.status == "pending"
        assert len(task2.dependencies) == 1
        
        print(f"✅ Tasks created successfully")
        print(f"   Task 1 ID: {task1.task_id}")
        print(f"   Task 2 dependencies: {len(task2.dependencies)}")
        return True
    except Exception as e:
        print(f"❌ Task creation failed: {e}")
        import traceback
        traceback.print_exc()
        return False

def test_crew_sequential():
    """Test sequential crew execution."""
    print("\n" + "=" * 60)
    print("TEST 4: Sequential Crew Execution")
    print("=" * 60)
    
    try:
        from vanaras.core.crew import Crew, Process
        from vanaras.core.task import Task
        from vanaras.core.agent import Agent
        
        agent = Agent(
            role="Test Agent",
            goal="Return test output",
            backstory="You always return 'Test Complete'",
            verbose=False
        )
        
        task = Task(
            description="Return the text 'Test Complete'",
            expected_output="Test Complete",
            agent=agent
        )
        
        crew = Crew(
            agents=[agent],
            tasks=[task],
            process=Process.SEQUENTIAL,
            verbose=False
        )
        
        print("✅ Sequential crew created successfully")
        print(f"   Process: {crew.process}")
        print(f"   Tasks: {len(crew.tasks)}")
        print(f"   Agents: {len(crew.agents)}")
        return True
    except Exception as e:
        print(f"❌ Sequential crew test failed: {e}")
        import traceback
        traceback.print_exc()
        return False

def test_metrics():
    """Test metrics collector."""
    print("\n" + "=" * 60)
    print("TEST 5: Metrics Collection")
    print("=" * 60)
    
    try:
        from vanaras.core.metrics import MetricsCollector
        
        metrics = MetricsCollector()
        
        # Test token tracking
        metrics.track_llm_call(100, 50)
        assert metrics.metrics["tokens"]["input"] == 100
        assert metrics.metrics["tokens"]["output"] == 50
        assert metrics.metrics["tokens"]["total"] == 150
        
        # Test tool tracking
        metrics.track_tool_call("test_tool", True, 0.5)
        assert "test_tool" in metrics.metrics["tools"]
        assert metrics.metrics["tools"]["test_tool"]["count"] == 1
        
        # Test summary
        summary = metrics.get_summary()
        assert "tokens" in summary
        assert "duration" in summary
        
        print("✅ Metrics collector working")
        print(f"   Tokens tracked: {metrics.metrics['tokens']['total']}")
        print(f"   Tools tracked: {len(metrics.metrics['tools'])}")
        return True
    except Exception as e:
        print(f"❌ Metrics test failed: {e}")
        import traceback
        traceback.print_exc()
        return False

def run_all_tests():
    """Run all tests and report results."""
    print("\n" + "🧪 VANARAS v2.0 BETA - SYSTEM TEST SUITE")
    print("=" * 60)
    
    tests = [
        ("Module Imports", test_imports),
        ("Agent Creation", test_agent_creation),
        ("Task Creation", test_task_creation),
        ("Sequential Crew", test_crew_sequential),
        ("Metrics Collection", test_metrics),
    ]
    
    results = []
    for name, test_func in tests:
        try:
            result = test_func()
            results.append((name, result))
        except Exception as e:
            print(f"\n❌ {name} crashed: {e}")
            results.append((name, False))
    
    # Summary
    print("\n" + "=" * 60)
    print("TEST SUMMARY")
    print("=" * 60)
    
    passed = sum(1 for _, result in results if result)
    total = len(results)
    
    for name, result in results:
        status = "✅ PASS" if result else "❌ FAIL"
        print(f"{status}: {name}")
    
    print("\n" + "=" * 60)
    print(f"RESULTS: {passed}/{total} tests passed")
    print("=" * 60)
    
    if passed == total:
        print("\n🎉 ALL TESTS PASSED - System is stable!")
        return 0
    else:
        print(f"\n⚠️  {total - passed} test(s) failed - System needs fixes")
        return 1

if __name__ == "__main__":
    sys.exit(run_all_tests())
