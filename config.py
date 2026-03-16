"""
NQ Futures Strategy Configuration
==================================
"""

# Symbol & Data
SYMBOL = "NQ"
TICKER = "NQ=F"
MULTIPLIER = 20  # NQ multiplier: $20 per point

# Trading Session (EST)
SESSION_START = "09:30"  # Market open
SESSION_END = "12:30"    # Close positions by this time
TIMEZONE = "America/New_York"

# Chart Settings
TIMEFRAME = "5Min"
LOOKBACK_BARS = 20

# Trend Filter
USE_EMA_FILTER = True
EMA_LENGTH = 20

# RSI Settings
RSI_LENGTH = 14
RSI_OVERSOLD = 30
RSI_OVERBOUGHT = 70

# FVG Settings
FVG_LOOKBACK = 2
FVG_TOLERANCE = 0.5

# Liquidity Sweep
SWEEP_LOOKBACK = 20
SWEEP_THRESHOLD = 0.5

# Risk Management
RISK_PERCENT = 0.02       # 2% of account per trade
ATR_LENGTH = 14
ATR_MULTIPLIER = 1.5      # Stop loss = ATR * multiplier
RR_RATIO = 2.0            # Minimum 2:1 risk:reward

# Session High/Low (ORB)
ORB_PERIOD = 30           # Minutes for opening range
