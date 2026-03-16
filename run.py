"""
Live Trading Runner
====================
Real-time signal generation and alerting
"""

import time
import pandas as pd
from datetime import datetime, time
from strategy import generate_signals, get_valid_signals
from data import fetch_recent_bars
from config import *


class LiveTrader:
    def __init__(self):
        self.position = 0
        self.last_signal_time = None
        self.last_alert = None
        
    def check_for_signals(self):
        """Check for new trading signals"""
        
        # Get recent data
        print(f"[{datetime.now().strftime('%H:%M:%S')}] Fetching data...")
        df = fetch_recent_bars("NQ", minutes=500, multiplier=5)
        
        if len(df) < 50:
            print("Insufficient data")
            return None
        
        # Generate signals
        df = generate_signals(df)
        
        # Get latest bar
        latest = df.iloc[-1]
        prev = df.iloc[-2]
        
        current_time = df.index[-1]
        
        # Check if we're in session
        time_str = current_time.strftime('%H:%M')
        if not (SESSION_START <= time_str <= SESSION_END):
            print(f"Outside session hours ({time_str})")
            return None
        
        # Check for new long signal
        if latest['long_signal'] and self.last_signal_time != current_time:
            self.last_signal_time = current_time
            return self._format_alert(latest, 'LONG')
        
        # Check for new short signal
        if latest['short_signal'] and self.last_signal_time != current_time:
            self.last_signal_time = current_time
            return self._format_alert(latest, 'SHORT')
        
        print(f"No signal. RSI: {latest['rsi']:.1f}, Price: {latest['close']}")
        return None
    
    def _format_alert(self, row, direction):
        """Format alert message"""
        
        emoji = "🟢" if direction == "LONG" else "🔴"
        
        if direction == "LONG":
            stop = row['long_stop']
            target = row['long_target']
        else:
            stop = row['short_stop']
            target = row['short_target']
        
        risk = abs(row['close'] - stop)
        reward = abs(target - row['close'])
        rr = reward / risk if risk > 0 else 0
        
        message = f"""
{emoji} {direction} SIGNAL - NQ

Entry: {row['close']:.2f}
Stop:  {stop:.2f}
Target: {target:.2f}

Risk: {risk:.2f} pts | Reward: {reward:.2f} pts
R:R = {rr:.1f}:1

RSI: {row['rsi']:.1f} | Trend: {'UP' if row['trend_up'] else 'DOWN'}
Time: {row.name}
"""
        return message.strip()
    
    def run_loop(self, interval=60):
        """Run trading loop"""
        print(f"Starting NQ Live Trader")
        print(f"Session: {SESSION_START} - {SESSION_END} EST")
        print(f"Checking every {interval} seconds...")
        
        while True:
            try:
                signal = self.check_for_signals()
                
                if signal:
                    print("\n" + "="*50)
                    print(signal)
                    print("="*50 + "\n")
                    # TODO: Send SMS/Email alert here
                
                time.sleep(interval)
                
            except KeyboardInterrupt:
                print("\nStopping...")
                break
            except Exception as e:
                print(f"Error: {e}")
                time.sleep(interval)


if __name__ == "__main__":
    trader = LiveTrader()
    trader.run_loop(interval=60)
