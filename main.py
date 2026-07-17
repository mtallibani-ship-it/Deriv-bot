"""Main entry point for Deriv Trading Bot"""

import os
import json
import time
import logging
from dotenv import load_dotenv

from deriv_bot.api.deriv_client import DerivClient
from deriv_bot.strategies.rsi_strategy import RSIStrategy
from deriv_bot.utils.logger import setup_logger

# Load environment variables
load_dotenv()

# Setup logging
logger = setup_logger("DerivBot")


class DerivTradingBot:
    """Main trading bot class"""

    def __init__(self, config_file: str = "config/strategy_config.json"):
        """
        Initialize the trading bot
        
        Args:
            config_file: Path to strategy configuration file
        """
        # Load configuration
        with open(config_file, 'r') as f:
            self.config = json.load(f)
        
        # Initialize API client
        api_token = os.getenv("DERIV_API_TOKEN")
        account_id = os.getenv("DERIV_ACCOUNT_ID")
        
        if not api_token or not account_id:
            raise ValueError("DERIV_API_TOKEN and DERIV_ACCOUNT_ID must be set in .env")
        
        self.client = DerivClient(api_token, account_id)
        
        # Initialize strategy
        strategy_type = self.config.get("strategy", "rsi")
        if strategy_type == "rsi":
            self.strategy = RSIStrategy(self.config)
        else:
            raise ValueError(f"Unknown strategy: {strategy_type}")
        
        self.trading_pair = self.config.get("trading_pair", "frxEURUSD")
        self.candle_size = self.config.get("candle_size", 60)
        
        logger.info("DerivTradingBot initialized successfully")
        logger.info(f"Strategy: {strategy_type}")
        logger.info(f"Trading pair: {self.trading_pair}")

    def run(self, interval: int = 60):
        """
        Run the trading bot main loop
        
        Args:
            interval: Check interval in seconds
        """
        logger.info(f"Starting bot with {interval}s check interval")
        
        try:
            while True:
                # Fetch market data
                market_data = self.client.get_market_data(
                    self.trading_pair,
                    self.candle_size
                )
                
                if not market_data:
                    logger.warning("Failed to fetch market data, retrying...")
                    time.sleep(interval)
                    continue
                
                # Analyze market
                signal, analysis = self.strategy.analyze_market(market_data)
                
                logger.info(f"Analysis: RSI={analysis.get('rsi'):.2f if analysis.get('rsi') else 'N/A'}, "
                           f"Price={analysis.get('current_price'):.5f if analysis.get('current_price') else 'N/A'}, "
                           f"Signal={signal}")
                
                # Execute trades based on signal
                if signal == "BUY":
                    self.execute_buy(market_data[-1].get("close"))
                elif signal == "SELL":
                    self.execute_sell(market_data[-1].get("close"))
                
                # Check account balance
                balance = self.client.get_account_balance()
                if balance:
                    logger.info(f"Account balance: ${balance:.2f}")
                
                # Wait before next check
                time.sleep(interval)
                
        except KeyboardInterrupt:
            logger.info("Bot stopped by user")
        except Exception as e:
            logger.error(f"Bot error: {e}", exc_info=True)

    def execute_buy(self, current_price: float):
        """
        Execute buy trade
        
        Args:
            current_price: Current market price
        """
        try:
            entry_price = self.strategy.get_entry_price(current_price)
            stop_loss = self.strategy.get_stop_loss(entry_price)
            take_profit = self.strategy.get_take_profit(entry_price)
            
            logger.info(f"BUY Order - Entry: {entry_price:.5f}, SL: {stop_loss:.5f}, TP: {take_profit:.5f}")
            
            # Place trade via API
            result = self.client.place_trade(
                self.trading_pair,
                self.config.get("stake_amount", 10),
                "CALL"
            )
            
            if result:
                logger.info(f"Buy trade executed successfully")
            else:
                logger.error("Buy trade execution failed")
                
        except Exception as e:
            logger.error(f"Error executing buy trade: {e}")

    def execute_sell(self, current_price: float):
        """
        Execute sell trade
        
        Args:
            current_price: Current market price
        """
        try:
            logger.info(f"SELL Order - Price: {current_price:.5f}")
            
            # Place sell trade via API
            result = self.client.place_trade(
                self.trading_pair,
                self.config.get("stake_amount", 10),
                "PUT"
            )
            
            if result:
                logger.info(f"Sell trade executed successfully")
            else:
                logger.error("Sell trade execution failed")
                
        except Exception as e:
            logger.error(f"Error executing sell trade: {e}")


if __name__ == "__main__":
    try:
        bot = DerivTradingBot()
        bot.run(interval=60)  # Check every 60 seconds
    except Exception as e:
        logger.error(f"Failed to start bot: {e}", exc_info=True)
