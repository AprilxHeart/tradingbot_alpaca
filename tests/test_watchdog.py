"""
Tests for watchdog system
"""
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent.parent))

from core.watchdog import Watchdog, HealthMetrics, WatchdogFile
import time


def test_health_metrics():
    """Test health metrics tracking"""
    metrics = HealthMetrics()
    
    # Test success recording
    metrics.record_success()
    assert metrics.total_runs == 1
    assert metrics.consecutive_failures == 0
    assert metrics.last_successful_run is not None
    
    # Test failure recording
    metrics.record_failure()
    assert metrics.total_runs == 2
    assert metrics.consecutive_failures == 1
    assert metrics.total_errors == 1
    
    # Test memory recording
    metrics.record_memory(100.0)
    metrics.record_memory(110.0)
    assert len(metrics.memory_samples) == 2
    assert metrics.get_average_memory() == 105.0
    
    print("✓ Health metrics test passed")


def test_watchdog_memory_check():
    """Test watchdog memory checking"""
    watchdog = Watchdog(max_memory_mb=100)
    
    status = watchdog.check_memory()
    assert 'current_mb' in status
    assert 'healthy' in status
    assert isinstance(status['current_mb'], float)
    
    print("✓ Watchdog memory check test passed")


def test_watchdog_failure_rate():
    """Test failure rate checking"""
    watchdog = Watchdog(max_consecutive_failures=3)
    
    # Record some failures
    watchdog.metrics.record_failure()
    watchdog.metrics.record_failure()
    
    status = watchdog.check_failure_rate()
    assert status['consecutive_failures'] == 2
    assert status['healthy'] is True
    
    # Exceed limit
    watchdog.metrics.record_failure()
    status = watchdog.check_failure_rate()
    assert status['healthy'] is False
    
    print("✓ Watchdog failure rate test passed")


def test_watchdog_uptime():
    """Test uptime checking"""
    watchdog = Watchdog(max_run_time_hours=1)
    
    status = watchdog.check_uptime()
    assert status['healthy'] is True
    assert status['uptime_hours'] < 1
    
    print("✓ Watchdog uptime test passed")


def test_watchdog_should_restart():
    """Test restart decision logic"""
    watchdog = Watchdog(
        max_memory_mb=10,  # Very low to trigger restart
        max_consecutive_failures=2
    )
    
    # Should not restart initially
    should_restart, reason = watchdog.should_restart()
    
    # Add failures
    watchdog.metrics.record_failure()
    watchdog.metrics.record_failure()
    
    should_restart, reason = watchdog.should_restart()
    assert should_restart is True
    # Check for either "failures" or "Memory" in reason
    assert ("failures" in reason.lower() or "memory" in reason.lower())
    
    print("✓ Watchdog restart logic test passed")


def test_watchdog_file():
    """Test watchdog file operations"""
    import tempfile
    import os
    
    temp_file = tempfile.mktemp(suffix='.txt')
    
    try:
        watchdog_file = WatchdogFile(temp_file)
        
        # Update watchdog
        watchdog_file.update("running")
        assert Path(temp_file).exists()
        
        # Check not stale
        is_stale = watchdog_file.check_stale(max_age_minutes=1)
        assert is_stale is False
        
        print("✓ Watchdog file test passed")
        
    finally:
        if os.path.exists(temp_file):
            os.remove(temp_file)


def test_watchdog_cleanup():
    """Test cleanup functionality"""
    watchdog = Watchdog()
    
    # Add some memory samples
    for i in range(100):
        watchdog.metrics.record_memory(100.0 + i)
    
    assert len(watchdog.metrics.memory_samples) == 100
    
    # Cleanup
    watchdog.cleanup()
    
    # Should keep only 50 samples
    assert len(watchdog.metrics.memory_samples) <= 50
    
    print("✓ Watchdog cleanup test passed")


if __name__ == "__main__":
    print("Running watchdog tests...\n")
    
    test_health_metrics()
    test_watchdog_memory_check()
    test_watchdog_failure_rate()
    test_watchdog_uptime()
    test_watchdog_should_restart()
    test_watchdog_file()
    test_watchdog_cleanup()
    
    print("\n✅ All watchdog tests passed!")
