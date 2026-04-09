"""
Command-line interface for trading bot
"""
import argparse
import sys
from pathlib import Path

from config.settings import config
from core.logger import get_logger
from data.database import Database
from execution.broker import BrokerClient

logger = get_logger(__name__)


def cmd_run(args):
    """Run the trading bot"""
    from bot import main
    main()


def cmd_daemon(args):
    """Run bot in daemon mode (continuous operation)"""
    from bot_daemon import main as daemon_main
    daemon_main()


def cmd_monitor(args):
    """Run external monitor"""
    from monitor import main as monitor_main
    monitor_main()


def cmd_watchdog(args):
    """Check watchdog status"""
    from core.watchdog import WatchdogFile
    
    watchdog = WatchdogFile()
    
    print("\n" + "=" * 60)
    print("WATCHDOG STATUS")
    print("=" * 60)
    
    if not watchdog.watchdog_file.exists():
        print("\n⚠️  Watchdog file not found - bot may not be running")
    else:
        try:
            with open(watchdog.watchdog_file, 'r') as f:
                content = f.read()
            
            print(f"\nWatchdog file: {watchdog.watchdog_file}")
            print(f"\nContent:")
            print(content)
            
            is_stale = watchdog.check_stale(max_age_minutes=60)
            
            if is_stale:
                print("\n⚠️  Watchdog is STALE - bot may be stuck")
            else:
                print("\n✓ Watchdog is HEALTHY")
                
        except Exception as e:
            print(f"\n✗ Error reading watchdog: {str(e)}")
    
    print("\n" + "=" * 60 + "\n")


def cmd_status(args):
    """Show bot status"""
    broker = BrokerClient(
        config.ALPACA_API_KEY,
        config.ALPACA_SECRET_KEY,
        config.ALPACA_BASE_URL
    )
    
    print("\n" + "=" * 60)
    print("TRADING BOT STATUS")
    print("=" * 60)
    
    # Account info
    account = broker.get_account()
    if account:
        print(f"\nAccount:")
        print(f"  Equity: ${account['equity']:,.2f}")
        print(f"  Cash: ${account['cash']:,.2f}")
        print(f"  Buying Power: ${account['buying_power']:,.2f}")
        print(f"  Trading Blocked: {account['trading_blocked']}")
    
    # Market status
    is_open = broker.is_market_open()
    print(f"\nMarket Status: {'OPEN' if is_open else 'CLOSED'}")
    
    # Positions
    positions = broker.get_positions()
    print(f"\nOpen Positions: {len(positions)}")
    if positions:
        for pos in positions:
            print(f"  {pos['symbol']}: {pos['qty']} shares @ ${pos['avg_entry_price']:.2f} "
                  f"(Current: ${pos['current_price']:.2f}, P/L: ${pos['unrealized_pl']:.2f})")
    
    # Open orders
    orders = broker.get_open_orders()
    print(f"\nOpen Orders: {len(orders)}")
    if orders:
        for order in orders:
            print(f"  {order['symbol']}: {order['side']} {order['qty']} shares ({order['status']})")
    
    print("\n" + "=" * 60 + "\n")


def cmd_positions(args):
    """Show positions from database"""
    db = Database(config.DB_PATH)
    positions = db.get_all_open_positions()
    
    print("\n" + "=" * 60)
    print("DATABASE POSITIONS")
    print("=" * 60)
    
    if not positions:
        print("\nNo open positions in database")
    else:
        for pos in positions:
            print(f"\n{pos['symbol']}:")
            print(f"  Side: {pos['side']}")
            print(f"  Qty: {pos['qty']}")
            print(f"  Entry: ${pos['entry_price']:.2f}")
            print(f"  Stop Loss: ${pos['stop_loss']:.2f}")
            print(f"  Take Profit: ${pos['take_profit']:.2f}")
            print(f"  Status: {pos['status']}")
            print(f"  Created: {pos['created_at']}")
    
    print("\n" + "=" * 60 + "\n")


def cmd_health(args):
    """Perform health check"""
    from bot import TradingBot
    
    print("\n" + "=" * 60)
    print("HEALTH CHECK")
    print("=" * 60 + "\n")
    
    try:
        bot = TradingBot()
        result = bot.health_check()
        
        if result:
            print("✓ Health check PASSED")
            print("\nBot is ready to trade!")
        else:
            print("✗ Health check FAILED")
            print("\nPlease check logs for details")
        
        print("\n" + "=" * 60 + "\n")
        
        sys.exit(0 if result else 1)
        
    except Exception as e:
        print(f"✗ Health check ERROR: {str(e)}")
        print("\n" + "=" * 60 + "\n")
        sys.exit(1)


def cmd_config(args):
    """Show configuration"""
    print("\n" + "=" * 60)
    print("CONFIGURATION")
    print("=" * 60)
    
    print(f"\nAPI Configuration:")
    print(f"  Base URL: {config.ALPACA_BASE_URL}")
    print(f"  API Key: {config.ALPACA_API_KEY[:8]}...")
    
    print(f"\nTrading Symbols:")
    print(f"  {', '.join(config.SYMBOLS)}")
    
    print(f"\nStrategy Parameters:")
    print(f"  EMA Short: {config.EMA_SHORT}")
    print(f"  EMA Long: {config.EMA_LONG}")
    print(f"  RSI Period: {config.RSI_PERIOD}")
    print(f"  RSI Oversold: {config.RSI_OVERSOLD}")
    
    print(f"\nRisk Management:")
    print(f"  Max Risk Per Trade: {config.MAX_RISK_PER_TRADE * 100}%")
    print(f"  Stop Loss: {config.STOP_LOSS_PCT * 100}%")
    print(f"  Take Profit: {config.TAKE_PROFIT_PCT * 100}%")
    print(f"  Max Open Positions: {config.MAX_OPEN_POSITIONS}")
    
    print(f"\nExecution:")
    print(f"  Dry Run: {config.DRY_RUN}")
    print(f"  Max Retries: {config.MAX_RETRIES}")
    
    print("\n" + "=" * 60 + "\n")


def main():
    parser = argparse.ArgumentParser(
        description="Alpaca Trading Bot - Production-Ready Automated Trading System"
    )
    
    subparsers = parser.add_subparsers(dest='command', help='Available commands')
    
    # Run command
    parser_run = subparsers.add_parser('run', help='Run the trading bot')
    parser_run.set_defaults(func=cmd_run)
    
    # Status command
    parser_status = subparsers.add_parser('status', help='Show bot status')
    parser_status.set_defaults(func=cmd_status)
    
    # Positions command
    parser_positions = subparsers.add_parser('positions', help='Show positions from database')
    parser_positions.set_defaults(func=cmd_positions)
    
    # Health command
    parser_health = subparsers.add_parser('health', help='Perform health check')
    parser_health.set_defaults(func=cmd_health)
    
    # Config command
    parser_config = subparsers.add_parser('config', help='Show configuration')
    parser_config.set_defaults(func=cmd_config)
    
    # Daemon command
    parser_daemon = subparsers.add_parser('daemon', help='Run bot in daemon mode (continuous)')
    parser_daemon.set_defaults(func=cmd_daemon)
    
    # Monitor command
    parser_monitor = subparsers.add_parser('monitor', help='Run external monitor')
    parser_monitor.set_defaults(func=cmd_monitor)
    
    # Watchdog command
    parser_watchdog = subparsers.add_parser('watchdog', help='Check watchdog status')
    parser_watchdog.set_defaults(func=cmd_watchdog)
    
    args = parser.parse_args()
    
    if not args.command:
        parser.print_help()
        sys.exit(1)
    
    args.func(args)


if __name__ == "__main__":
    main()
