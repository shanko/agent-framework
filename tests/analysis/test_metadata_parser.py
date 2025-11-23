#!/usr/bin/env python3
"""
Unit tests for MetadataParser
"""

import sys
import os
import json

# Add parent directory to path
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))))

from vanaras.analysis.metadata_parser import MetadataParser


class TestMetadataParser:
    """Test MetadataParser functionality."""
    
    def setup_method(self):
        """Set up test fixtures."""
        self.fixtures_dir = os.path.join(
            os.path.dirname(__file__),
            "..",
            "fixtures"
        )
        self.simple_project = os.path.join(self.fixtures_dir, "simple_project")
    
    def test_init(self):
        """Test initialization."""
        parser = MetadataParser(self.simple_project)
        assert parser.project_root == os.path.abspath(self.simple_project)
        assert isinstance(parser.metadata, dict)
    
    def test_parse_setup_py(self):
        """Test parsing setup.py."""
        parser = MetadataParser(self.simple_project)
        setup_data = parser.parse_setup_py()
        
        assert setup_data is not None
        assert setup_data['name'] == 'simple-project'
        assert setup_data['version'] == '1.0.0'
        assert 'dependencies' in setup_data
        assert 'requests' in setup_data['dependencies']
    
    def test_get_dependencies(self):
        """Test getting all dependencies."""
        parser = MetadataParser(self.simple_project)
        deps = parser.get_dependencies()
        
        assert isinstance(deps, list)
        assert 'requests' in deps
        assert 'numpy' in deps
    
    def test_get_project_name(self):
        """Test getting project name."""
        parser = MetadataParser(self.simple_project)
        name = parser.get_project_name()
        
        assert name == 'simple-project'
    
    def test_get_project_version(self):
        """Test getting project version."""
        parser = MetadataParser(self.simple_project)
        version = parser.get_project_version()
        
        assert version == '1.0.0'


def run_tests():
    """Run all tests."""
    import pytest
    
    # Run with pytest if available
    try:
        pytest.main([__file__, '-v'])
    except ImportError:
        # Fallback to manual testing
        print("Running tests manually (pytest not available)...")
        test = TestMetadataParser()
        
        tests = [
            test.test_init,
            test.test_parse_setup_py,
            test.test_get_dependencies,
            test.test_get_project_name,
            test.test_get_project_version,
        ]
        
        passed = 0
        failed = 0
        
        for test_func in tests:
            try:
                test.setup_method()
                test_func()
                print(f"✅ {test_func.__name__}")
                passed += 1
            except Exception as e:
                print(f"❌ {test_func.__name__}: {e}")
                failed += 1
        
        print(f"\n{passed}/{len(tests)} tests passed")
        return 0 if failed == 0 else 1


if __name__ == "__main__":
    sys.exit(run_tests())
