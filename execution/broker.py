"""
Broker interface with idempotency and error handling
"""
import time
import uuid
from typing import Optional, Dict, List
from alpaca.trading.client import TradingClient
from alpaca.trading.requests import MarketOrderRequest, GetOrdersRequest
from alpaca.trading.enums import OrderSide, TimeInForce, QueryOrderStatus
from core.logger import get_logger

logger = get_logger(__name__)


class BrokerClient:
    """Wrapper for Alpaca trading with safety checks"""
    
    def __init__(self, api_key: str, secret_key: str, base_url: str, 
                 max_retries: int = 3, retry_delay: int = 5):
        self.client = TradingClient(api_key, secret_key, paper=True)
        self.base_url = base_url
        self.max_retries = max_retries
        self.retry_delay = retry_delay
    
    def get_account(self) -> Optional[Dict]:
        """Get account information with retry"""
        for attempt in range(self.max_retries):
            try:
                account = self.client.get_account()
                return {
                    'equity': float(account.equity),
                    'cash': float(account.cash),
                    'buying_power': float(account.buying_power),
                    'portfolio_value': float(account.portfolio_value),
                    'trading_blocked': account.trading_blocked
                }
            except Exception as e:
                logger.error(f"Attempt {attempt + 1}/{self.max_retries} failed: {str(e)}", 
                           error=type(e).__name__)
                if attempt < self.max_retries - 1:
                    time.sleep(self.retry_delay * (2 ** attempt))
                else:
                    logger.error("Failed to get account info")
                    return None
        return None
    
    def get_positions(self) -> List[Dict]:
        """Get all open positions"""
        try:
            positions = self.client.get_all_positions()
            return [{
                'symbol': pos.symbol,
                'qty': float(pos.qty),
                'side': pos.side,
                'avg_entry_price': float(pos.avg_entry_price),
                'current_price': float(pos.current_price),
                'unrealized_pl': float(pos.unrealized_pl)
            } for pos in positions]
        except Exception as e:
            logger.error(f"Failed to get positions: {str(e)}")
            return []
    
    def get_position(self, symbol: str) -> Optional[Dict]:
        """Get position for specific symbol"""
        try:
            position = self.client.get_open_position(symbol)
            return {
                'symbol': position.symbol,
                'qty': float(position.qty),
                'side': position.side,
                'avg_entry_price': float(position.avg_entry_price),
                'current_price': float(position.current_price)
            }
        except Exception as e:
            # Position not found is not an error
            if "position does not exist" in str(e).lower():
                return None
            logger.error(f"Failed to get position: {str(e)}", symbol=symbol)
            return None
    
    def get_open_orders(self, symbol: Optional[str] = None) -> List[Dict]:
        """Get open orders"""
        try:
            request = GetOrdersRequest(status=QueryOrderStatus.OPEN)
            orders = self.client.get_orders(filter=request)
            
            result = []
            for order in orders:
                if symbol is None or order.symbol == symbol:
                    result.append({
                        'id': order.id,
                        'symbol': order.symbol,
                        'qty': float(order.qty),
                        'side': order.side,
                        'type': order.type,
                        'status': order.status
                    })
            return result
        except Exception as e:
            logger.error(f"Failed to get open orders: {str(e)}")
            return []
    
    def check_duplicate_order(self, symbol: str, side: str) -> bool:
        """Check if duplicate order exists"""
        open_orders = self.get_open_orders(symbol)
        
        for order in open_orders:
            if order['symbol'] == symbol and order['side'] == side:
                logger.warning(f"Duplicate order detected", symbol=symbol, side=side, order_id=order['id'])
                return True
        
        return False
    
    def place_order(self, symbol: str, qty: int, side: str, 
                   dry_run: bool = False) -> Optional[Dict]:
        """
        Place market order with idempotency check
        Returns: {'order_id': str, 'status': str} or None
        """
        
        # Check for duplicate orders
        if self.check_duplicate_order(symbol, side):
            logger.error(f"Preventing duplicate order", symbol=symbol, side=side)
            return None
        
        # Check existing position
        existing_position = self.get_position(symbol)
        if existing_position:
            logger.warning(f"Position already exists", symbol=symbol, 
                         qty=existing_position['qty'], side=existing_position['side'])
            # Decide whether to skip or allow (for now, we skip)
            return None
        
        if dry_run:
            logger.info(f"DRY RUN: Would place order", symbol=symbol, qty=qty, side=side)
            return {
                'order_id': f"DRY_RUN_{uuid.uuid4().hex[:8]}",
                'status': 'DRY_RUN',
                'symbol': symbol,
                'qty': qty,
                'side': side
            }
        
        # Place actual order
        for attempt in range(self.max_retries):
            try:
                order_side = OrderSide.BUY if side == 'BUY' else OrderSide.SELL
                
                order_request = MarketOrderRequest(
                    symbol=symbol,
                    qty=qty,
                    side=order_side,
                    time_in_force=TimeInForce.DAY
                )
                
                order = self.client.submit_order(order_request)
                
                logger.info(f"Order placed successfully", 
                          symbol=symbol, qty=qty, side=side, order_id=order.id)
                
                return {
                    'order_id': order.id,
                    'status': order.status,
                    'symbol': symbol,
                    'qty': qty,
                    'side': side
                }
                
            except Exception as e:
                logger.error(f"Attempt {attempt + 1}/{self.max_retries} failed: {str(e)}", 
                           symbol=symbol, error=type(e).__name__)
                
                if attempt < self.max_retries - 1:
                    wait_time = self.retry_delay * (2 ** attempt)
                    logger.info(f"Retrying in {wait_time}s", symbol=symbol)
                    time.sleep(wait_time)
                else:
                    logger.error(f"All retry attempts failed", symbol=symbol)
                    return None
        
        return None
    
    def close_position(self, symbol: str, dry_run: bool = False) -> bool:
        """Close position for symbol"""
        if dry_run:
            logger.info(f"DRY RUN: Would close position", symbol=symbol)
            return True
        
        try:
            self.client.close_position(symbol)
            logger.info(f"Position closed", symbol=symbol)
            return True
        except Exception as e:
            logger.error(f"Failed to close position: {str(e)}", symbol=symbol)
            return False
    
    def is_market_open(self) -> bool:
        """Check if market is open"""
        try:
            clock = self.client.get_clock()
            return clock.is_open
        except Exception as e:
            logger.error(f"Failed to check market status: {str(e)}")
            return False
