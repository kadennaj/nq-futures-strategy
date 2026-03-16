# NQ Futures Intraday Strategy

Quantitative trading strategy for NQ (Nasdaq 100) futures.

**Session:** 9:30 AM - 12:30 PM EST (NY session only)  
**Timeframe:** 5-minute charts  
**Risk:** 1-2% per trade

## Strategy Components

| Component | Logic |
|-----------|-------|
| **Trend Filter** | EMA 20 direction on 5-min chart |
| **Entry Setup** | FVG (Fair Value Gap) after liquidity sweep |
| **Confirmation** | RSI < 30 (long) or > 70 (short) |
| **Stop Loss** | 1.5x ATR from entry |
| **Target** | 2:1 risk:reward minimum |

## Files

| File | Description |
|------|-------------|
| `config.py` | Strategy parameters |
| `strategy.py` | Core signal logic |
| `data.py` | Data collection (Polygon.io) |
| `backtest.py` | Backtesting engine |
| `run.py` | Live execution |

## Setup

```bash
pip install pandas numpy polygon-api-client
```

## Configuration

Edit `config.py` to adjust:
- `SYMBOL = "NQ"`
- `SESSION_START = "09:30"`
- `SESSION_END = "12:30"`
- `RISK_PERCENT = 0.02`
- `ATR_MULTIPLIER = 1.5`
- `RR_RATIO = 2.0`

## Usage

```bash
# Run backtest
python backtest.py --start 2024-01-01 --end 2025-12-31

# Live mode
python run.py
```

## Disclaimer

This is for educational purposes. Not financial advice.
