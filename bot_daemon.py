"""
Daemon mode for continuous bot operation with auto-restart
"""
import time
import sys
import signal
from datetime import datetime
from config.settings import config
from core.logger import get_logger
from core.lock import ProcessLock
from core.watchdog import Watchdog, WatchdogFile
from core.memory import memory_manager, cleanup_after_run
from bot import TradingBot

logger = get_logger(__name__, config.LOG_FILE, config.LOG_LEVEL)

# Global flag for graceful shutdown
shutdown_requested = False


def signal_handler(signum, frame):
    """Handle shutdown signals"""
    global shutdown_requested
    logger.info(f"Received signal {signum}, initiating graceful shutdown")
    shutdown_requested = True


@cleanup_after_run
def run_bot_once(bot: TradingBot, watchdog: Watchdog) -> bool:
    """Run bot once with cleanup"""
    try:
        bot.run()
        watchdog.metrics.record_success()
        return True
    except Exception as e:
        logger.error(f"Bot run failed: {str(e)}", error=type(e).__name__)
        watchdog.metrics.record_failure()
        return False


def main():
    """Main daemon loop"""
    global shutdown_requested
    
    # Register signal handlers
    signal.signal(signal.SIGINT, signal_handler)
    signal.signal(signal.SIGTERM, signal_handler)
    
    logger.info("=" * 80)
    logger.info("Starting Trading Bot Daemon")
    logger.info("=" * 80)
    
    # Initialize watchdog
    watchdog = Watchdog(
        max_memory_mb=int(config.__dict__.get('MAX_MEMORY_MB', 500)),
        max_consecutive_failures=int(config.__dict__.get('MAX_CONSECUTIVE_FAILURES', 5)),
        max_run_time_hours=int(config.__dict__.get('MAX_RUN_TIME_HOURS', 168))
    )
    
    watchdog_file = WatchdogFile()
    
    # Run interval in seconds
    run_interval = int(config.__dict__.get('RUN_INTERVAL_SECONDS', 3600))  # Default 1 hour
    
    try:
        with ProcessLock(config.LOCK_FILE):
            bot = TradingBot()
            
            logger.info("Daemon started successfully",
                       run_interval=run_interval,
                       max_memory_mb=watchdog.max_memory_mb)
            
            while not shutdown_requested:
                try:
                    # Update watchdog file
                    watchdog_file.update("running")
                    
                    # Check if restart is needed
                    should_restart, reason = watchdog.should_restart()
                    if should_restart:
                        logger.warning(f"Restart required: {reason}")
                        break
                    
                    # Run bot
                    logger.info("Starting bot execution cycle")
                    success = run_bot_once(bot, watchdog)
                    
                    if success:
                        logger.info("Bot execution completed successfully")
                    else:
                        logger.error("Bot execution failed")
                    
                    # Perform health check
                    health = watchdog.perform_health_check()
                    
                    # Memory cleanup
                    watchdog.cleanup()
                    memory_manager.force_cleanup()
                    
                    # Check for memory leaks
                    if memory_manager.check_for_leaks():
                        logger.warning("Potential memory leak detected")
                    
                    # Wait for next run
                    if not shutdown_requested:
                        logger.info(f"Waiting {run_interval} seconds until next run")
                        
                        # Sleep in small intervals to allow quick shutdown
                        for _ in range(run_interval):
                            if shutdown_requested:
                                break
                            time.sleep(1)
                            
                            # Update watchdog every 60 seconds
                            if _ % 60 == 0:
                                watchdog_file.update("waiting")
                
                except KeyboardInterrupt:
                    logger.info("Keyboard interrupt received")
                    shutdown_requested = True
                    break
                
                except Exception as e:
                    logger.error(f"Error in daemon loop: {str(e)}", 
                               error=type(e).__name__)
                    watchdog.metrics.record_failure()
                    
                    # Wait before retry
                    time.sleep(60)
            
            # Graceful shutdown
            logger.info("Shutting down daemon gracefully")
            watchdog_file.update("stopped")
            
            # Final cleanup
            watchdog.cleanup()
            memory_manager.force_cleanup()
            
            logger.info("Daemon stopped")
            
    except RuntimeError as e:
        logger.error(f"Cannot start daemon: {str(e)}")
        sys.exit(1)
    
    except Exception as e:
        logger.error(f"Fatal error in daemon: {str(e)}", error=type(e).__name__)
        sys.exit(1)


if __name__ == "__main__":
    main()
