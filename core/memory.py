"""
Memory leak prevention utilities
"""
import gc
import sys
from typing import Any, Callable
from functools import wraps
from core.logger import get_logger

logger = get_logger(__name__)


def cleanup_after_run(func: Callable) -> Callable:
    """Decorator to cleanup memory after function execution"""
    @wraps(func)
    def wrapper(*args, **kwargs):
        try:
            result = func(*args, **kwargs)
            return result
        finally:
            # Force garbage collection
            gc.collect()
    
    return wrapper


class MemoryManager:
    """Manage memory and prevent leaks"""
    
    def __init__(self):
        self.gc_threshold = (700, 10, 10)  # More aggressive GC
        self._setup_gc()
    
    def _setup_gc(self):
        """Configure garbage collector"""
        gc.set_threshold(*self.gc_threshold)
        gc.enable()
        logger.info("Garbage collector configured", threshold=self.gc_threshold)
    
    def force_cleanup(self):
        """Force memory cleanup"""
        try:
            # Collect all generations
            collected = gc.collect()
            logger.debug(f"Garbage collection freed {collected} objects")
            
            # Get memory stats
            stats = gc.get_stats()
            logger.debug(f"GC stats: {stats}")
            
        except Exception as e:
            logger.error(f"Error during force cleanup: {str(e)}")
    
    def get_object_count(self) -> dict:
        """Get count of objects by type"""
        try:
            type_counts = {}
            for obj in gc.get_objects():
                obj_type = type(obj).__name__
                type_counts[obj_type] = type_counts.get(obj_type, 0) + 1
            
            # Return top 10
            sorted_counts = sorted(type_counts.items(), key=lambda x: x[1], reverse=True)
            return dict(sorted_counts[:10])
            
        except Exception as e:
            logger.error(f"Error getting object count: {str(e)}")
            return {}
    
    def check_for_leaks(self) -> bool:
        """Check for potential memory leaks"""
        try:
            # Get objects that can't be collected
            gc.collect()
            uncollectable = gc.garbage
            
            if uncollectable:
                logger.warning(f"Found {len(uncollectable)} uncollectable objects")
                return True
            
            return False
            
        except Exception as e:
            logger.error(f"Error checking for leaks: {str(e)}")
            return False
    
    def clear_caches(self):
        """Clear various caches"""
        try:
            # Clear function caches
            import functools
            for obj in gc.get_objects():
                if isinstance(obj, functools._lru_cache_wrapper):
                    obj.cache_clear()
            
            logger.debug("Caches cleared")
            
        except Exception as e:
            logger.error(f"Error clearing caches: {str(e)}")


class ResourceLimiter:
    """Limit resource usage"""
    
    def __init__(self, max_open_files: int = 100):
        self.max_open_files = max_open_files
    
    def check_open_files(self) -> int:
        """Check number of open files"""
        try:
            import psutil
            process = psutil.Process()
            open_files = len(process.open_files())
            
            if open_files > self.max_open_files:
                logger.warning(f"Too many open files", 
                             count=open_files, 
                             max=self.max_open_files)
            
            return open_files
            
        except Exception as e:
            logger.error(f"Error checking open files: {str(e)}")
            return 0
    
    def check_threads(self) -> int:
        """Check number of threads"""
        try:
            import threading
            thread_count = threading.active_count()
            
            if thread_count > 20:
                logger.warning(f"High thread count", count=thread_count)
            
            return thread_count
            
        except Exception as e:
            logger.error(f"Error checking threads: {str(e)}")
            return 0


# Global memory manager instance
memory_manager = MemoryManager()
