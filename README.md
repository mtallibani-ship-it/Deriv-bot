# Deriv Trading Bot

A Python-based automated trading bot for the Deriv platform that executes trading strategies based on technical analysis.

## Features

- **Market Data Integration:** Real-time price data from Deriv API
- **Technical Analysis:** RSI (Relative Strength Index) strategy implementation
- **Automated Trading:** Auto-execute buy/sell signals
- **Risk Management:** Configurable stop-loss and take-profit levels
- **Backtesting:** Test strategies on historical data
- **Logging & Monitoring:** Track all trades and performance metrics

## Architecture

```
deriv_bot/
├── api/               # Deriv API integration
├── strategies/        # Trading strategy implementations
├── utils/             # Helper utilities
├── config/            # Configuration files
├── logs/              # Bot logs and trade history
└── main.py            # Entry point
```

## Quick Start

### Prerequisites

- Python 3.8+
- Deriv account (demo or live)
- Deriv API token

### Installation

```bash
git clone https://github.com/mtallibani-ship-it/Deriv-bot.git
cd Deriv-bot
pip install -r requirements.txt
```

### Configuration

1. Create a `.env` file in the root directory:

```env
DERIV_API_TOKEN=your_api_token_here
DERIV_ACCOUNT_ID=your_account_id
TRADING_PAIR=frxEURUSD
RISK_PERCENTAGE=2
STOP_LOSS_PIPS=50
TAKE_PROFIT_PIPS=100
```

2. Configure strategy parameters in `config/strategy_config.json`

### Running the Bot

```bash
python main.py
```

## Strategy: RSI (Relative Strength Index)

The default strategy uses RSI to identify overbought/oversold conditions:

- **Buy Signal:** RSI < 30 (oversold)
- **Sell Signal:** RSI > 70 (overbought)
- **Take Profit:** Configurable pips above entry
- **Stop Loss:** Configurable pips below entry

## API Documentation

For Deriv API documentation, visit: https://api.deriv.com/docs

## Risk Disclaimer

⚠️ **This bot is for educational purposes only.** Trading carries risk of loss. Always backtest strategies and use demo accounts first before trading with real money.

## Future Enhancements

- [ ] Multiple strategy implementations (MACD, Bollinger Bands, etc.)
- [ ] Advanced backtesting with walk-forward analysis
- [ ] Machine learning-based strategy optimization
- [ ] Web dashboard for monitoring
- [ ] Telegram/Discord alerts

## License

MIT License
