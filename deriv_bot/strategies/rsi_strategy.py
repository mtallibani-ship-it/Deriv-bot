"""RSI (Relative Strength Index) Trading Strategy"""

import logging
from typing import Dict, Any, Optional, Tuple
import pandas as pd
import numpy as np

logger = logging.getLogger(__name__)


class RSIStrategy:
    """RSI-based trading strategy implementation"""

    def __init__(self, config: Dict[str, Any]):
        """
        Initialize RSI Strategy
        
        Args:
            config: Strategy configuration dictionary
        """
        self.rsi_period = config.get("rsi_period", 14)
        self.oversold = config.get("rsi_oversold", 30)
        self.overbought = config.get("rsi_overbought", 70)
        self.stake_amount = config.get("stake_amount", 10)
        self.stop_loss_pips = config.get("stop_loss_pips", 50)
        self.take_profit_pips = config.get("take_profit_pips", 100)
        self.max_open_positions = config.get("max_open_positions", 3)
        
        self.open_positions = 0
        self.last_signal = None

    def calculate_rsi(self, prices: list, period: int = 14) -> float:
        """
        Calculate RSI indicator
        
        Args:
            prices: List of closing prices
            period: RSI period (default 14)
            
        Returns:
            RSI value (0-100)
        """
        if len(prices) < period + 1:
            return None

        prices = np.array(prices[-period - 1:])
        changes = np.diff(prices)
        
        gains = np.where(changes > 0, changes, 0)
        losses = np.where(changes < 0, -changes, 0)
        
        avg_gain = np.mean(gains)
        avg_loss = np.mean(losses)
        
        if avg_loss == 0:
            return 100 if avg_gain > 0 else 50
        
        rs = avg_gain / avg_loss
        rsi = 100 - (100 / (1 + rs))
        
        return rsi

    def analyze_market(self, market_data: list) -> Tuple[Optional[str], Dict[str, Any]]:
        """
        Analyze market data and generate trading signal
        
        Args:
            market_data: List of OHLC candles with closing prices
            
        Returns:
            Tuple of (signal, analysis_data) where signal is 'BUY', 'SELL', or None
        """
        if not market_data or len(market_data) < self.rsi_period + 1:
            return None, {"status": "insufficient_data"}
        
        try:
            # Extract closing prices
            closing_prices = [candle.get("close") for candle in market_data]
            
            # Calculate RSI
            rsi = self.calculate_rsi(closing_prices, self.rsi_period)
            
            analysis = {
                "rsi": rsi,
                "current_price": closing_prices[-1],
                "signal": None,
                "open_positions": self.open_positions
            }
            
            if rsi is None:
                return None, analysis
            
            # Generate signals
            signal = None
            
            # Oversold - BUY signal
            if rsi < self.oversold and self.open_positions < self.max_open_positions:
                signal = "BUY"
                self.open_positions += 1
                analysis["reason"] = f"RSI {rsi:.2f} < {self.oversold} (Oversold)"
                logger.info(f"BUY signal generated: RSI = {rsi:.2f}")
            
            # Overbought - SELL signal
            elif rsi > self.overbought and self.open_positions > 0:
                signal = "SELL"
                self.open_positions -= 1
                analysis["reason"] = f"RSI {rsi:.2f} > {self.overbought} (Overbought)"
                logger.info(f"SELL signal generated: RSI = {rsi:.2f}")
            
            analysis["signal"] = signal
            self.last_signal = signal
            
            return signal, analysis
            
        except Exception as e:
            logger.error(f"Error analyzing market: {e}")
            return None, {"error": str(e)}

    def get_entry_price(self, current_price: float) -> float:
        """
        Get entry price for new position
        
        Args:
            current_price: Current market price
            
        Returns:
            Entry price
        """
        return current_price

    def get_stop_loss(self, entry_price: float) -> float:
        """
        Calculate stop-loss level
        
        Args:
            entry_price: Trade entry price
            
        Returns:
            Stop-loss price
        """
        return entry_price - (self.stop_loss_pips * 0.0001)

    def get_take_profit(self, entry_price: float) -> float:
        """
        Calculate take-profit level
        
        Args:
            entry_price: Trade entry price
            
        Returns:
            Take-profit price
        """
        return entry_price + (self.take_profit_pips * 0.0001)

    def reset(self):
        """Reset strategy state"""
        self.open_positions = 0
        self.last_signal = None
