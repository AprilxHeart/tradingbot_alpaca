"""
Tests for memory management
"""
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent.parent))

from core.memory import MemoryManager, cleanup_after_run, ResourceLimiter
import gc


def test_memory_manager_init():
    """Test memory manager initialization"""
    manager = MemoryManager()
    
    assert manager.gc_threshold == (700, 10, 10)
    assert gc.isenabled()
    
    print("✓ Memory manager init test passed")


def test_force_cleanup():
    """Test force cleanup"""
    manager = MemoryManager()
    
    # Create some objects
    test_list = [i for i in range(1000)]
    test_dict = {i: i*2 for i in range(1000)}
    
    # Delete references
    del test_list
    del test_dict
    
    # Force cleanup
    manager.force_cleanup()
    
    print("✓ Force cleanup test passed")


def test_cleanup_decorator():
    """Test cleanup decorator"""
    
    @cleanup_after_run
    def test_function():
        # Create some objects
        temp_list = [i for i in range(10000)]
        return len(temp_list)
    
    result = test_function()
    assert result == 10000
    
    print("✓ Cleanup decorator test passed")


def test_get_object_count():
    """Test object count tracking"""
    manager = MemoryManager()
    
    counts = manager.get_object_count()
    
    assert isinstance(counts, dict)
    assert len(counts) > 0
    
    print("✓ Object count test passed")


def test_check_for_leaks():
    """Test leak detection"""
    manager = MemoryManager()
    
    has_leaks = manager.check_for_leaks()
    
    # Should not have leaks in test
    assert has_leaks is False
    
    print("✓ Leak detection test passed")


def test_resource_limiter():
    """Test resource limiter"""
    limiter = ResourceLimiter(max_open_files=100)
    
    open_files = limiter.check_open_files()
    assert isinstance(open_files, int)
    assert open_files >= 0
    
    thread_count = limiter.check_threads()
    assert isinstance(thread_count, int)
    assert thread_count > 0
    
    print("✓ Resource limiter test passed")


if __name__ == "__main__":
    print("Running memory management tests...\n")
    
    test_memory_manager_init()
    test_force_cleanup()
    test_cleanup_decorator()
    test_get_object_count()
    test_check_for_leaks()
    test_resource_limiter()
    
    print("\n✅ All memory management tests passed!")
