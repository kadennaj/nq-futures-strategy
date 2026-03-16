"""
Data Collection Module
=====================
Fetches NQ futures data from Polygon.io
"""

import os
import pandas as pd
from datetime import datetime, timedelta
from polygon import RESTClient

# Get API key from environment
POLYGON_KEY = os.environ.get("POLYGON_API_KEY")


def get_client():
    """Initialize Polygon client"""
    if not POLYGON_KEY:
        raise ValueError("Set POLYGON_API_KEY environment variable")
    return RESTClient(POLYGON_KEY)


def fetch_ohlcv(ticker, from_date, to_date, multiplier=1, timespan="minute"):
    """
    Fetch OHLCV data from Polygon
    
    Args:
        ticker: Symbol (e.g., "NQ", "SPY")
        from_date: Start date (YYYY-MM-DD)
        to_date: End date (YYYY-MM-DD)
        multiplier: Timeframe multiplier (e.g., 5 for 5-min)
        timespan: "minute", "hour", "day"
    
    Returns:
        DataFrame with OHLCV data
    """
    client = get_client()
    
    # Format dates
    from_str = f"{from_date}"
    to_str = f"{to_date}"
    
    # Fetch data
    agg_resp = client.get_aggs(
        ticker=ticker,
        multiplier=multiplier,
        timespan=timespan,
        from_=from_str,
        to=to_str,
        limit=50000
    )
    
    # Convert to DataFrame
    data = []
    for bar in agg_resp:
        data.append({
            'time': bar.timestamp,
            'open': bar.open,
            'high': bar.high,
            'low': bar.low,
            'close': bar.close,
            'volume': bar.volume
        })
    
    df = pd.DataFrame(data)
    
    # Convert timestamp
    df['time'] = pd.to_datetime(df['time'], unit='ms')
    df.set_index('time', inplace=True)
    
    return df


def fetch_recent_bars(ticker, minutes=500, multiplier=5, timespan="minute"):
    """
    Fetch the most recent N bars
    """
    client = get_client()
    
    # Get current timestamp and go back
    to_date = datetime.now()
    from_date = to_date - timedelta(minutes=minutes * multiplier)
    
    return fetch_ohlcv(ticker, from_date.strftime('%Y-%m-%d'), 
                       to_date.strftime('%Y-%m-%d'), multiplier, timespan)


def load_from_csv(filepath):
    """Load data from CSV file"""
    df = pd.read_csv(filepath, parse_dates=['time'])
    df.set_index('time', inplace=True)
    return df


def save_to_csv(df, filepath):
    """Save DataFrame to CSV"""
    df.to_csv(filepath)


if __name__ == "__main__":
    # Example usage
    print("Fetching NQ data...")
    df = fetch_recent_bars("NQ", minutes=1000, multiplier=5)
    print(f"Got {len(df)} bars")
    print(df.tail())
