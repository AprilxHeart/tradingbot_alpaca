"""
Process lock to prevent multiple instances
"""
import os
import sys
from pathlib import Path


class ProcessLock:
    """File-based process lock"""
    
    def __init__(self, lock_file: str):
        self.lock_file = Path(lock_file)
        self.lock_file.parent.mkdir(parents=True, exist_ok=True)
    
    def acquire(self) -> bool:
        """Acquire lock"""
        if self.lock_file.exists():
            # Check if process is still running
            try:
                with open(self.lock_file, 'r') as f:
                    pid = int(f.read().strip())
                
                # Check if PID exists (Unix-like systems)
                try:
                    os.kill(pid, 0)
                    return False  # Process still running
                except (OSError, ProcessLookupError):
                    # Process not running, remove stale lock
                    self.lock_file.unlink()
            except (ValueError, FileNotFoundError):
                # Invalid lock file, remove it
                self.lock_file.unlink()
        
        # Create lock file with current PID
        with open(self.lock_file, 'w') as f:
            f.write(str(os.getpid()))
        
        return True
    
    def release(self):
        """Release lock"""
        if self.lock_file.exists():
            try:
                self.lock_file.unlink()
            except FileNotFoundError:
                pass
    
    def __enter__(self):
        if not self.acquire():
            raise RuntimeError("Another instance is already running")
        return self
    
    def __exit__(self, exc_type, exc_val, exc_tb):
        self.release()
