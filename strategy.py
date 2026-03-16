"""
NQ Futures Strategy - Core Signal Logic
=========================================
Combines: ORB + Trend Filter + RSI + FVG + Liquidity Sweep
"""

import pandas as pd
import numpy as np
from config import *


def calculate_ema(close, length):
    """Calculate Exponential Moving Average"""
    return close.ewm(span=length, adjust=False).mean()


def calculate_rsi(close, length=14):
    """Calculate Relative Strength Index"""
    delta = close.diff()
    gain = (delta.where(delta > 0, 0)).rolling(window=length).mean()
    loss = (-delta.where(delta < 0, 0)).rolling(window=length).mean()
    rs = gain / loss
    return 100 - (100 / (1 + rs))


def calculate_atr(high, low, close, length=14):
    """Calculate Average True Range"""
    tr1 = high - low
    tr2 = abs(high - close.shift(1))
    tr3 = abs(low - close.shift(1))
    tr = pd.concat([tr1, tr2, tr3], axis=1).max(axis=1)
    return tr.rolling(window=length).mean()


def detect_fvg(high, low, close, tolerance=0.5):
    """
    Detect Fair Value Gaps (FVG)
    
    Bullish FVG: Low[i-1] > High[i-2]
    Bearish FVG: High[i-1] < Low[i-2]
    """
    fvg_long = (low.shift(1) > high.shift(2) + tolerance)
    fvg_short = (high.shift(1) < low.shift(2) - tolerance)
    return fvg_long, fvg_short


def detect_liquidity_sweep(close, high, low, lookback=20, threshold=0.5):
    """
    Detect liquidity sweeps (stop runs)
    
    Long sweep: Price breaks above recent high, then reverses
    Short sweep: Price breaks below recent low, then reverses
    """
    highest_high = high.rolling(window=lookback).max()
    lowest_low = low.rolling(window=lookback).min()
    
    # Sweep occurs when price breaks high/low then closes back
    sweep_long = (close > highest_high + threshold) & (close.shift(1) < highest_high)
    sweep_short = (close < lowest_low - threshold) & (close.shift(1) > lowest_low)
    
    return sweep_long, sweep_short, highest_high, lowest_low


def detect_orb(df, period=30):
    """
    Opening Range Breakout
    Returns: orb_high, orb_low for the period
    """
    return df['high'].iloc[:period].max(), df['low'].iloc[:period].min()


def generate_signals(df):
    """
    Generate trading signals based on strategy rules
    
    Returns: DataFrame with signals and metadata
    """
    df = df.copy()
    
    # Calculate indicators
    df['ema'] = calculate_ema(df['close'], EMA_LENGTH)
    df['rsi'] = calculate_rsi(df['close'], RSI_LENGTH)
    df['atr'] = calculate_atr(df['high'], df['low'], df['close'], ATR_LENGTH)
    
    # Detect patterns
    df['fvg_long'], df['fvg_short'] = detect_fvg(df['high'], df['low'], df['close'], FVG_TOLERANCE)
    df['sweep_long'], df['sweep_short'], df['swing_high'], df['swing_low'] = \
        detect_liquidity_sweep(df['close'], df['high'], df['low'], SWEEP_LOOKBACK, SWEEP_THRESHOLD)
    
    # Trend direction
    df['trend_up'] = df['close'] > df['ema']
    df['trend_down'] = df['close'] < df['ema']
    
    # Entry conditions
    df['long_signal'] = (
        df['sweep_long'].shift(1) &  # Liquidity swept
        df['fvg_long'] &             # FVG formed
        df['rsi'] < RSI_OVERSOLD &   # RSI confirms
        df['trend_up']                # EMA filter
    )
    
    df['short_signal'] = (
        df['sweep_short'].shift(1) &
        df['fvg_short'] &
        df['rsi'] > RSI_OVERBOUGHT &
        df['trend_down']
    )
    
    # Calculate stops and targets
    df['long_stop'] = df['close'] - (df['atr'] * ATR_MULTIPLIER)
    df['long_target'] = df['close'] + (df['atr'] * ATR_MULTIPLIER * RR_RATIO)
    
    df['short_stop'] = df['close'] + (df['atr'] * ATR_MULTIPLIER)
    df['short_target'] = df['close'] - (df['atr'] * ATR_MULTIPLIER * RR_RATIO)
    
    return df


def get_valid_signals(df):
    """
    Filter signals to only within trading session
    """
    df = df.copy()
    df['time'] = pd.to_datetime(df['time'])
    
    # Filter to session hours
    session_mask = (df['time'].dt.strftime('%H:%M') >= SESSION_START) & \
                  (df['time'].dt.strftime('%H:%M') <= SESSION_END)
    
    # Only weekday
    weekday_mask = df['time'].dt.dayofweek < 5
    
    df = df[session_mask & weekday_mask].copy()
    return df
