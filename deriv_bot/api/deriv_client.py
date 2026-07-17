"""Deriv API Client for market data and trade execution"""

import json
import requests
from typing import Dict, Any, Optional
import logging

logger = logging.getLogger(__name__)


class DerivClient:
    """Client for interacting with Deriv API"""

    def __init__(self, api_token: str, account_id: str):
        """
        Initialize Deriv API client
        
        Args:
            api_token: Deriv API authentication token
            account_id: Trading account ID
        """
        self.api_token = api_token
        self.account_id = account_id
        self.base_url = "https://api.deriv.com/api/v3"
        self.session = requests.Session()
        self.session.headers.update({
            "Content-Type": "application/json"
        })

    def get_market_data(self, symbol: str, granularity: int = 60) -> Optional[Dict[str, Any]]:
        """
        Fetch OHLC market data for a symbol
        
        Args:
            symbol: Trading symbol (e.g., 'frxEURUSD')
            granularity: Candle size in seconds (60, 300, 900, 3600, 86400)
            
        Returns:
            Market data dictionary or None on error
        """
        try:
            payload = {
                "ticks_history": symbol,
                "adjust_start_time": 1,
                "count": 100,
                "end": "latest",
                "start": 1,
                "style": "candles",
                "granularity": granularity
            }
            
            response = self.session.post(
                self.base_url,
                json=payload,
                timeout=10
            )
            response.raise_for_status()
            data = response.json()
            
            if data.get("error"):
                logger.error(f"Deriv API error: {data['error']}")
                return None
                
            return data.get("candles", [])
            
        except Exception as e:
            logger.error(f"Failed to fetch market data: {e}")
            return None

    def get_tick(self, symbol: str) -> Optional[float]:
        """
        Get current tick price for a symbol
        
        Args:
            symbol: Trading symbol
            
        Returns:
            Current price or None on error
        """
        try:
            payload = {"ticks": symbol}
            response = self.session.post(
                self.base_url,
                json=payload,
                timeout=10
            )
            response.raise_for_status()
            data = response.json()
            
            if data.get("error"):
                logger.error(f"Deriv API error: {data['error']}")
                return None
                
            return data.get("tick", {}).get("quote")
            
        except Exception as e:
            logger.error(f"Failed to fetch tick: {e}")
            return None

    def place_trade(self, symbol: str, amount: float, 
                   contract_type: str = "CALL") -> Optional[Dict[str, Any]]:
        """
        Place a trade on Deriv
        
        Args:
            symbol: Trading symbol
            amount: Trade amount in account currency
            contract_type: 'CALL' or 'PUT'
            
        Returns:
            Trade execution response or None on error
        """
        try:
            payload = {
                "buy": 1,
                "subscribe": 1,
                "contract_type": contract_type,
                "currency": "USD",
                "symbol": symbol,
                "amount": amount,
                "duration": 5,
                "duration_unit": "m"
            }
            
            response = self.session.post(
                self.base_url,
                json=payload,
                timeout=10
            )
            response.raise_for_status()
            data = response.json()
            
            if data.get("error"):
                logger.error(f"Trade placement error: {data['error']}")
                return None
                
            logger.info(f"Trade placed successfully: {data}")
            return data
            
        except Exception as e:
            logger.error(f"Failed to place trade: {e}")
            return None

    def get_account_balance(self) -> Optional[float]:
        """
        Get current account balance
        
        Returns:
            Account balance or None on error
        """
        try:
            payload = {"balance": 1}
            response = self.session.post(
                self.base_url,
                json=payload,
                timeout=10
            )
            response.raise_for_status()
            data = response.json()
            
            if data.get("error"):
                logger.error(f"Deriv API error: {data['error']}")
                return None
                
            return data.get("balance", {}).get("balance")
            
        except Exception as e:
            logger.error(f"Failed to fetch account balance: {e}")
            return None
