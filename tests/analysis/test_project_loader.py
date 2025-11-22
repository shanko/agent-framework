#!/usr/bin/env python3
"""
Unit tests for ProjectLoader
"""

import sys
import os
import tempfile
import shutil

# Add parent directory to path
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))))

from vanaras.analysis.project_loader import ProjectLoader


class TestProjectLoader:
    """Test ProjectLoader functionality."""
    
    def setup_method(self):
        """Set up test fixtures."""
        self.fixtures_dir = os.path.join(
            os.path.dirname(__file__),
            "..",
            "fixtures"
        )
        self.simple_project = os.path.join(self.fixtures_dir, "simple_project")
    
    def test_init_valid_path(self):
        """Test initialization with valid path."""
        loader = ProjectLoader(self.simple_project)
        assert loader.root_path == os.path.abspath(self.simple_project)
        assert isinstance(loader.gitignore_patterns, list)
    
    def test_init_invalid_path(self):
        """Test initialization with invalid path."""
        try:
            ProjectLoader("/nonexistent/path")
            assert False, "Should have raised ValueError"
        except ValueError as e:
            assert "does not exist" in str(e)
    
    def test_load_gitignore(self):
        """Test .gitignore loading."""
        loader = ProjectLoader(self.simple_project)
        # Should have loaded patterns from .gitignore
        assert len(loader.gitignore_patterns) > 0
        assert "__pycache__/" in loader.gitignore_patterns or "*.pyc" in loader.gitignore_patterns
    
    def test_discover_files_all(self):
        """Test discovering all files."""
        loader = ProjectLoader(self.simple_project)
        files = loader.discover_files()
        
        # Should find main.py, utils.py, setup.py, .gitignore
        assert len(files) >= 3
        assert any("main.py" in f for f in files)
        assert any("utils.py" in f for f in files)
        assert any("setup.py" in f for f in files)
    
    def test_discover_files_by_extension(self):
        """Test discovering files by extension."""
        loader = ProjectLoader(self.simple_project)
        py_files = loader.discover_files(extensions=['.py'])
        
        # Should only find .py files
        assert all(f.endswith('.py') for f in py_files)
        assert len(py_files) >= 3  # main.py, utils.py, setup.py
    
    def test_gitignore_filtering(self):
        """Test that .gitignore patterns are respected."""
        # Create temp directory with files that should be ignored
        with tempfile.TemporaryDirectory() as tmpdir:
            # Create a file
            test_file = os.path.join(tmpdir, "test.py")
            with open(test_file, 'w') as f:
                f.write("print('test')")
            
            # Create __pycache__ directory (should be ignored)
            pycache_dir = os.path.join(tmpdir, "__pycache__")
            os.makedirs(pycache_dir)
            cache_file = os.path.join(pycache_dir, "test.pyc")
            with open(cache_file, 'w') as f:
                f.write("cached")
            
            loader = ProjectLoader(tmpdir)
            files = loader.discover_files()
            
            # Should find test.py but not cache_file
            assert any("test.py" in f for f in files)
            assert not any("__pycache__" in f for f in files)
    
    def test_get_file_count(self):
        """Test file count."""
        loader = ProjectLoader(self.simple_project)
        count = loader.get_file_count()
        assert count >= 3
        
        py_count = loader.get_file_count(extensions=['.py'])
        assert py_count >= 3
    
    def test_get_languages(self):
        """Test language detection."""
        loader = ProjectLoader(self.simple_project)
        languages = loader.get_languages()
        
        assert 'Python' in languages
        assert languages['Python'] >= 3
    
    def test_get_project_structure(self):
        """Test project structure generation."""
        loader = ProjectLoader(self.simple_project)
        structure = loader.get_project_structure()
        
        assert 'root' in structure
        assert 'name' in structure
        assert 'files' in structure
        assert 'directories' in structure


def run_tests():
    """Run all tests."""
    import pytest
    
    # Run with pytest if available
    try:
        pytest.main([__file__, '-v'])
    except ImportError:
        # Fallback to manual testing
        print("Running tests manually (pytest not available)...")
        test = TestProjectLoader()
        
        tests = [
            test.test_init_valid_path,
            test.test_init_invalid_path,
            test.test_load_gitignore,
            test.test_discover_files_all,
            test.test_discover_files_by_extension,
            test.test_gitignore_filtering,
            test.test_get_file_count,
            test.test_languages,
            test.test_get_project_structure,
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
