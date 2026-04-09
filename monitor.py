"""
External monitoring script for watchdog
"""
import sys
import time
from datetime import datetime
from pathlib import Path
from core.watchdog import WatchdogFile
from core.logger import get_logger

logger = get_logger(__name__)


def check_bot_health():
    """Check if bot is healthy"""
    watchdog = WatchdogFile()
    
    if watchdog.check_stale(max_age_minutes=120):  # 2 hours
        logger.error("Bot watchdog is stale - bot may be stuck or crashed")
        return False
    
    logger.info("Bot watchdog is healthy")
    return True


def main():
    """Main monitoring loop"""
    print("=" * 60)
    print("Trading Bot Monitor")
    print("=" * 60)
    print()
    
    while True:
        try:
            healthy = check_bot_health()
            
            if not healthy:
                print(f"[{datetime.now()}] ⚠️  Bot is unhealthy!")
                # Here you could send alerts, restart bot, etc.
            else:
                print(f"[{datetime.now()}] ✓ Bot is healthy")
            
            # Check every 5 minutes
            time.sleep(300)
            
        except KeyboardInterrupt:
            print("\nMonitor stopped")
            break
        
        except Exception as e:
            logger.error(f"Monitor error: {str(e)}")
            time.sleep(60)


if __name__ == "__main__":
    main()
