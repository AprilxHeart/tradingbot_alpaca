"""
Main trading bot orchestrator
"""
import uuid
from datetime import datetime, timedelta
from typing import List
from alpaca.data.timeframe import TimeFrame

from config.settings import config
from core.logger import get_logger
from core.lock import ProcessLock
from data.database import Database
from data.market_data import MarketDataClient
from execution.broker import BrokerClient
from risk.manager import RiskManager
from strategy.signals import SignalGenerator

logger = get_logger(__name__, config.LOG_FILE, config.LOG_LEVEL)


class TradingBot:
    """Main trading bot"""
    
    def __init__(self):
        # Validate config
        config.validate()
        
        # Initialize components
        self.db = Database(config.DB_PATH)
        self.market_data = MarketDataClient(
            config.ALPACA_API_KEY, 
            config.ALPACA_SECRET_KEY,
            config.MAX_RETRIES,
            config.RETRY_DELAY
        )
        self.broker = BrokerClient(
            config.ALPACA_API_KEY,
            config.ALPACA_SECRET_KEY,
            config.ALPACA_BASE_URL,
            config.MAX_RETRIES,
            config.RETRY_DELAY
        )
        self.risk_manager = RiskManager(
            config.MAX_RISK_PER_TRADE,
            config.STOP_LOSS_PCT,
            config.TAKE_PROFIT_PCT,
            config.MAX_OPEN_POSITIONS
        )
        self.signal_generator = SignalGenerator(
            config.EMA_SHORT,
            config.EMA_LONG,
            config.RSI_PERIOD,
            config.RSI_OVERSOLD
        )
        
        logger.info("Trading bot initialized", 
                   dry_run=config.DRY_RUN, 
                   symbols=config.SYMBOLS)
    
    def health_check(self) -> bool:
        """Perform health check"""
        logger.info("Performing health check")
        
        # Check account
        account = self.broker.get_account()
        if not account:
            logger.error("Health check failed: Cannot get account info")
            return False
        
        if account['trading_blocked']:
            logger.error("Health check failed: Trading is blocked")
            return False
        
        # Check market status
        if not config.SKIP_MARKET_CHECK and not self.broker.is_market_open():
            logger.warning("Market is closed")
            return False
        
        logger.info("Health check passed", 
                   equity=account['equity'],
                   buying_power=account['buying_power'])
        return True
    
    def process_symbol(self, symbol: str, account_value: float):
        """Process single symbol"""
        logger.info(f"Processing symbol", symbol=symbol)
        
        try:
            # Get historical data
            # WORKAROUND: System clock is set to 2026, use known date with data
            # TODO: Fix system clock or use NTP time
            end_date = datetime(2025, 1, 15)  # Use a recent date that has data
            start_date = end_date - timedelta(days=90)  # 3 months ago
            
            logger.info(f"Using date range for data", symbol=symbol, 
                       start=start_date.strftime("%Y-%m-%d"), 
                       end=end_date.strftime("%Y-%m-%d"))
            
            df = self.market_data.get_bars(
                symbol, 
                TimeFrame.Day,
                start_date,
                end_date
            )
            
            if df is None or df.empty:
                logger.warning(f"No data available", symbol=symbol)
                return
            
            # Generate signal
            signal_data = self.signal_generator.generate_signal(df, symbol)
            
            if not signal_data or signal_data['signal'] == 'HOLD':
                logger.info(f"No actionable signal", symbol=symbol)
                return
            
            signal_type = signal_data['signal']
            price = signal_data['price']
            
            # Save signal to database
            self.db.save_signal(symbol, signal_type, price)
            
            # Check existing position
            existing_position = self.db.get_open_position(symbol)
            open_positions_count = len(self.db.get_all_open_positions())
            
            # Risk check
            if signal_type == 'BUY':
                if not self.risk_manager.can_open_position(
                    open_positions_count, symbol, existing_position
                ):
                    logger.warning(f"Risk check failed", symbol=symbol)
                    return
                
                # Calculate risk parameters
                stop_loss = self.risk_manager.calculate_stop_loss(price, 'BUY')
                take_profit = self.risk_manager.calculate_take_profit(price, 'BUY')
                qty = self.risk_manager.calculate_position_size(account_value, price, stop_loss)
                
                if qty <= 0:
                    logger.warning(f"Invalid position size", symbol=symbol, qty=qty)
                    return
                
                # Validate trade
                if not self.risk_manager.validate_trade(symbol, qty, price, account_value):
                    logger.error(f"Trade validation failed", symbol=symbol)
                    return
                
                # Execute order
                trade_id = f"{symbol}_{uuid.uuid4().hex[:8]}"
                order_result = self.broker.place_order(symbol, qty, 'BUY', config.DRY_RUN)
                
                if order_result:
                    # Save to database
                    self.db.save_trade(
                        symbol, 'BUY', qty, price,
                        order_result['order_id'], trade_id, 
                        order_result['status']
                    )
                    
                    if not config.DRY_RUN:
                        self.db.save_position(
                            symbol, 'BUY', qty, price,
                            stop_loss, take_profit,
                            order_result['order_id'], trade_id
                        )
                    
                    logger.info(f"BUY order executed", 
                              symbol=symbol, qty=qty, price=price,
                              stop_loss=stop_loss, take_profit=take_profit,
                              order_id=order_result['order_id'])
                else:
                    logger.error(f"Failed to execute BUY order", symbol=symbol)
                    self.db.save_trade(
                        symbol, 'BUY', qty, price,
                        None, trade_id, 'FAILED', 'Order execution failed'
                    )
            
            elif signal_type == 'SELL' and existing_position:
                # Close existing position
                trade_id = f"{symbol}_{uuid.uuid4().hex[:8]}"
                
                if self.broker.close_position(symbol, config.DRY_RUN):
                    self.db.close_position(existing_position['id'])
                    self.db.save_trade(
                        symbol, 'SELL', existing_position['qty'], price,
                        None, trade_id, 'CLOSED'
                    )
                    logger.info(f"Position closed", symbol=symbol)
                else:
                    logger.error(f"Failed to close position", symbol=symbol)
        
        except Exception as e:
            logger.error(f"Error processing symbol: {str(e)}", 
                        symbol=symbol, error=type(e).__name__)
    
    def run(self):
        """Main execution loop"""
        logger.info("=" * 80)
        logger.info("Starting trading bot execution")
        logger.info("=" * 80)
        
        try:
            # Health check
            if not self.health_check():
                logger.error("Health check failed, aborting execution")
                return
            
            # Get account info
            account = self.broker.get_account()
            if not account:
                logger.error("Cannot get account info, aborting")
                return
            
            account_value = account['equity']
            
            # Process each symbol
            for symbol in config.SYMBOLS:
                self.process_symbol(symbol.strip(), account_value)
            
            logger.info("Trading bot execution completed successfully")
            
        except Exception as e:
            logger.error(f"Fatal error in bot execution: {str(e)}", 
                        error=type(e).__name__)
        
        logger.info("=" * 80)


def main():
    """Entry point with process lock"""
    try:
        with ProcessLock(config.LOCK_FILE):
            bot = TradingBot()
            bot.run()
    except RuntimeError as e:
        logger.error(f"Cannot start bot: {str(e)}")
    except KeyboardInterrupt:
        logger.info("Bot stopped by user")
    except Exception as e:
        logger.error(f"Unexpected error: {str(e)}", error=type(e).__name__)


if __name__ == "__main__":
    main()
