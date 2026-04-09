"""
Watchdog mechanism for monitoring bot health
"""
import os
import time
import psutil
from datetime import datetime, timedelta
from pathlib import Path
from typing import Dict, Optional
from core.logger import get_logger

logger = get_logger(__name__)


class HealthMetrics:
    """Track health metrics"""
    
    def __init__(self):
        self.start_time = datetime.now()
        self.last_successful_run = None
        self.consecutive_failures = 0
        self.total_runs = 0
        self.total_errors = 0
        self.memory_samples = []
        self.max_memory_samples = 100
    
    def record_success(self):
        """Record successful run"""
        self.last_successful_run = datetime.now()
        self.consecutive_failures = 0
        self.total_runs += 1
    
    def record_failure(self):
        """Record failed run"""
        self.consecutive_failures += 1
        self.total_errors += 1
        self.total_runs += 1
    
    def record_memory(self, memory_mb: float):
        """Record memory usage"""
        self.memory_samples.append({
            'timestamp': datetime.now(),
            'memory_mb': memory_mb
        })
        
        # Keep only recent samples
        if len(self.memory_samples) > self.max_memory_samples:
            self.memory_samples.pop(0)
    
    def get_uptime(self) -> timedelta:
        """Get bot uptime"""
        return datetime.now() - self.start_time
    
    def get_average_memory(self) -> float:
        """Get average memory usage"""
        if not self.memory_samples:
            return 0.0
        return sum(s['memory_mb'] for s in self.memory_samples) / len(self.memory_samples)
    
    def get_memory_trend(self) -> str:
        """Detect memory leak trend"""
        if len(self.memory_samples) < 10:
            return "insufficient_data"
        
        # Compare first half vs second half
        mid = len(self.memory_samples) // 2
        first_half_avg = sum(s['memory_mb'] for s in self.memory_samples[:mid]) / mid
        second_half_avg = sum(s['memory_mb'] for s in self.memory_samples[mid:]) / (len(self.memory_samples) - mid)
        
        increase_pct = ((second_half_avg - first_half_avg) / first_half_avg) * 100
        
        if increase_pct > 20:
            return "increasing"
        elif increase_pct < -10:
            return "decreasing"
        else:
            return "stable"


class Watchdog:
    """Monitor bot health and prevent issues"""
    
    def __init__(self, max_memory_mb: int = 500, max_consecutive_failures: int = 5,
                 max_run_time_hours: int = 168):  # 1 week
        self.max_memory_mb = max_memory_mb
        self.max_consecutive_failures = max_consecutive_failures
        self.max_run_time_hours = max_run_time_hours
        self.metrics = HealthMetrics()
        self.process = psutil.Process(os.getpid())
    
    def check_memory(self) -> Dict:
        """Check memory usage"""
        try:
            memory_info = self.process.memory_info()
            memory_mb = memory_info.rss / 1024 / 1024
            
            self.metrics.record_memory(memory_mb)
            
            status = {
                'current_mb': round(memory_mb, 2),
                'max_mb': self.max_memory_mb,
                'average_mb': round(self.metrics.get_average_memory(), 2),
                'trend': self.metrics.get_memory_trend(),
                'healthy': memory_mb < self.max_memory_mb
            }
            
            if not status['healthy']:
                logger.error(f"Memory limit exceeded", 
                           current=status['current_mb'],
                           max=self.max_memory_mb)
            
            if status['trend'] == 'increasing':
                logger.warning(f"Memory usage increasing trend detected",
                             current=status['current_mb'],
                             average=status['average_mb'])
            
            return status
            
        except Exception as e:
            logger.error(f"Error checking memory: {str(e)}")
            return {'healthy': True, 'error': str(e)}
    
    def check_uptime(self) -> Dict:
        """Check if bot has been running too long"""
        uptime = self.metrics.get_uptime()
        uptime_hours = uptime.total_seconds() / 3600
        
        status = {
            'uptime_hours': round(uptime_hours, 2),
            'max_hours': self.max_run_time_hours,
            'healthy': uptime_hours < self.max_run_time_hours
        }
        
        if not status['healthy']:
            logger.warning(f"Bot has been running for too long",
                         uptime_hours=status['uptime_hours'],
                         max_hours=self.max_run_time_hours)
        
        return status
    
    def check_failure_rate(self) -> Dict:
        """Check consecutive failures"""
        status = {
            'consecutive_failures': self.metrics.consecutive_failures,
            'max_failures': self.max_consecutive_failures,
            'total_runs': self.metrics.total_runs,
            'total_errors': self.metrics.total_errors,
            'healthy': self.metrics.consecutive_failures < self.max_consecutive_failures
        }
        
        if not status['healthy']:
            logger.error(f"Too many consecutive failures",
                       consecutive=status['consecutive_failures'],
                       max=self.max_consecutive_failures)
        
        return status
    
    def check_stale_run(self, max_hours_since_success: int = 24) -> Dict:
        """Check if last successful run was too long ago"""
        if self.metrics.last_successful_run is None:
            return {'healthy': True, 'message': 'No runs yet'}
        
        time_since_success = datetime.now() - self.metrics.last_successful_run
        hours_since_success = time_since_success.total_seconds() / 3600
        
        status = {
            'hours_since_success': round(hours_since_success, 2),
            'max_hours': max_hours_since_success,
            'healthy': hours_since_success < max_hours_since_success
        }
        
        if not status['healthy']:
            logger.error(f"No successful run in too long",
                       hours=status['hours_since_success'])
        
        return status
    
    def perform_health_check(self) -> Dict:
        """Perform comprehensive health check"""
        memory_status = self.check_memory()
        uptime_status = self.check_uptime()
        failure_status = self.check_failure_rate()
        stale_status = self.check_stale_run()
        
        all_healthy = (
            memory_status.get('healthy', True) and
            uptime_status.get('healthy', True) and
            failure_status.get('healthy', True) and
            stale_status.get('healthy', True)
        )
        
        health_report = {
            'timestamp': datetime.now().isoformat(),
            'overall_healthy': all_healthy,
            'memory': memory_status,
            'uptime': uptime_status,
            'failures': failure_status,
            'stale_check': stale_status,
            'metrics': {
                'total_runs': self.metrics.total_runs,
                'total_errors': self.metrics.total_errors,
                'uptime_days': round(self.metrics.get_uptime().total_seconds() / 86400, 2)
            }
        }
        
        if not all_healthy:
            logger.warning("Health check failed", report=health_report)
        else:
            logger.info("Health check passed", 
                       memory_mb=memory_status.get('current_mb'),
                       uptime_hours=uptime_status.get('uptime_hours'))
        
        return health_report
    
    def should_restart(self) -> tuple[bool, str]:
        """Determine if bot should restart"""
        health = self.perform_health_check()
        
        if not health['memory']['healthy']:
            return True, "Memory limit exceeded"
        
        if not health['uptime']['healthy']:
            return True, "Maximum uptime reached"
        
        if not health['failures']['healthy']:
            return True, "Too many consecutive failures"
        
        if not health['stale_check']['healthy']:
            return True, "No successful runs in too long"
        
        return False, "Healthy"
    
    def cleanup(self):
        """Cleanup resources to prevent memory leaks"""
        try:
            # Force garbage collection
            import gc
            gc.collect()
            
            # Clear old memory samples
            if len(self.metrics.memory_samples) > 50:
                self.metrics.memory_samples = self.metrics.memory_samples[-50:]
            
            logger.debug("Cleanup completed")
            
        except Exception as e:
            logger.error(f"Error during cleanup: {str(e)}")


class WatchdogFile:
    """File-based watchdog for external monitoring"""
    
    def __init__(self, watchdog_file: str = "data/watchdog.txt"):
        self.watchdog_file = Path(watchdog_file)
        self.watchdog_file.parent.mkdir(parents=True, exist_ok=True)
    
    def update(self, status: str = "alive"):
        """Update watchdog file with timestamp"""
        try:
            with open(self.watchdog_file, 'w') as f:
                f.write(f"{datetime.now().isoformat()}\n")
                f.write(f"status={status}\n")
                f.write(f"pid={os.getpid()}\n")
        except Exception as e:
            logger.error(f"Failed to update watchdog file: {str(e)}")
    
    def check_stale(self, max_age_minutes: int = 60) -> bool:
        """Check if watchdog file is stale"""
        try:
            if not self.watchdog_file.exists():
                return True
            
            with open(self.watchdog_file, 'r') as f:
                timestamp_str = f.readline().strip()
            
            timestamp = datetime.fromisoformat(timestamp_str)
            age = datetime.now() - timestamp
            
            return age.total_seconds() > (max_age_minutes * 60)
            
        except Exception as e:
            logger.error(f"Error checking watchdog file: {str(e)}")
            return True
