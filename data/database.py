"""
SQLite database for state management
"""
import sqlite3
from datetime import datetime
from pathlib import Path
from typing import Optional, List, Dict, Any
from contextlib import contextmanager


class Database:
    """SQLite database manager"""
    
    def __init__(self, db_path: str):
        self.db_path = Path(db_path) if db_path != ":memory:" else db_path
        self._memory_conn = None
        
        if db_path != ":memory:":
            Path(db_path).parent.mkdir(parents=True, exist_ok=True)
        else:
            # For in-memory database, keep a persistent connection
            self._memory_conn = sqlite3.connect(":memory:")
            self._memory_conn.row_factory = sqlite3.Row
        
        self.init_db()
    
    @contextmanager
    def get_connection(self):
        """Context manager for database connections"""
        if self._memory_conn:
            # For in-memory database, reuse the same connection
            try:
                yield self._memory_conn
                self._memory_conn.commit()
            except Exception as e:
                self._memory_conn.rollback()
                raise e
        else:
            # For file-based database, create new connection
            conn = sqlite3.connect(str(self.db_path))
            conn.row_factory = sqlite3.Row
            try:
                yield conn
                conn.commit()
            except Exception as e:
                conn.rollback()
                raise e
            finally:
                conn.close()
    
    def init_db(self):
        """Initialize database schema"""
        with self.get_connection() as conn:
            cursor = conn.cursor()
            
            # Positions table
            cursor.execute("""
                CREATE TABLE IF NOT EXISTS positions (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    symbol TEXT NOT NULL,
                    side TEXT NOT NULL,
                    qty REAL NOT NULL,
                    entry_price REAL NOT NULL,
                    stop_loss REAL,
                    take_profit REAL,
                    status TEXT NOT NULL,
                    order_id TEXT UNIQUE,
                    trade_id TEXT UNIQUE NOT NULL,
                    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
                )
            """)
            
            # Trades table
            cursor.execute("""
                CREATE TABLE IF NOT EXISTS trades (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    symbol TEXT NOT NULL,
                    side TEXT NOT NULL,
                    qty REAL NOT NULL,
                    price REAL NOT NULL,
                    order_id TEXT,
                    trade_id TEXT UNIQUE NOT NULL,
                    status TEXT NOT NULL,
                    error TEXT,
                    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
                )
            """)
            
            # Signals table
            cursor.execute("""
                CREATE TABLE IF NOT EXISTS signals (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    symbol TEXT NOT NULL,
                    signal_type TEXT NOT NULL,
                    price REAL NOT NULL,
                    executed BOOLEAN DEFAULT 0,
                    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
                )
            """)
            
            # Create indexes
            cursor.execute("CREATE INDEX IF NOT EXISTS idx_positions_symbol ON positions(symbol)")
            cursor.execute("CREATE INDEX IF NOT EXISTS idx_positions_status ON positions(status)")
            cursor.execute("CREATE INDEX IF NOT EXISTS idx_trades_symbol ON trades(symbol)")
            cursor.execute("CREATE INDEX IF NOT EXISTS idx_signals_symbol ON signals(symbol)")
    
    def save_position(self, symbol: str, side: str, qty: float, entry_price: float,
                     stop_loss: float, take_profit: float, order_id: str, trade_id: str) -> int:
        """Save new position"""
        with self.get_connection() as conn:
            cursor = conn.cursor()
            cursor.execute("""
                INSERT INTO positions (symbol, side, qty, entry_price, stop_loss, take_profit, 
                                     status, order_id, trade_id)
                VALUES (?, ?, ?, ?, ?, ?, 'OPEN', ?, ?)
            """, (symbol, side, qty, entry_price, stop_loss, take_profit, order_id, trade_id))
            return cursor.lastrowid
    
    def get_open_position(self, symbol: str) -> Optional[Dict[str, Any]]:
        """Get open position for symbol"""
        with self.get_connection() as conn:
            cursor = conn.cursor()
            cursor.execute("""
                SELECT * FROM positions 
                WHERE symbol = ? AND status = 'OPEN'
                ORDER BY created_at DESC LIMIT 1
            """, (symbol,))
            row = cursor.fetchone()
            return dict(row) if row else None
    
    def get_all_open_positions(self) -> List[Dict[str, Any]]:
        """Get all open positions"""
        with self.get_connection() as conn:
            cursor = conn.cursor()
            cursor.execute("SELECT * FROM positions WHERE status = 'OPEN'")
            return [dict(row) for row in cursor.fetchall()]
    
    def close_position(self, position_id: int):
        """Close position"""
        with self.get_connection() as conn:
            cursor = conn.cursor()
            cursor.execute("""
                UPDATE positions 
                SET status = 'CLOSED', updated_at = CURRENT_TIMESTAMP
                WHERE id = ?
            """, (position_id,))
    
    def save_trade(self, symbol: str, side: str, qty: float, price: float,
                   order_id: str, trade_id: str, status: str, error: str = None) -> int:
        """Save trade record"""
        with self.get_connection() as conn:
            cursor = conn.cursor()
            cursor.execute("""
                INSERT INTO trades (symbol, side, qty, price, order_id, trade_id, status, error)
                VALUES (?, ?, ?, ?, ?, ?, ?, ?)
            """, (symbol, side, qty, price, order_id, trade_id, status, error))
            return cursor.lastrowid
    
    def save_signal(self, symbol: str, signal_type: str, price: float) -> int:
        """Save trading signal"""
        with self.get_connection() as conn:
            cursor = conn.cursor()
            cursor.execute("""
                INSERT INTO signals (symbol, signal_type, price)
                VALUES (?, ?, ?)
            """, (symbol, signal_type, price))
            return cursor.lastrowid
    
    def get_last_signal(self, symbol: str) -> Optional[Dict[str, Any]]:
        """Get last signal for symbol"""
        with self.get_connection() as conn:
            cursor = conn.cursor()
            cursor.execute("""
                SELECT * FROM signals 
                WHERE symbol = ?
                ORDER BY created_at DESC LIMIT 1
            """, (symbol,))
            row = cursor.fetchone()
            return dict(row) if row else None
    
    def mark_signal_executed(self, signal_id: int):
        """Mark signal as executed"""
        with self.get_connection() as conn:
            cursor = conn.cursor()
            cursor.execute("""
                UPDATE signals SET executed = 1 WHERE id = ?
            """, (signal_id,))
