"""
Backtesting Engine
==================
"""

import pandas as pd
import numpy as np
from datetime import datetime, time
from strategy import generate_signals, get_valid_signals
from config import *

class Backtester:
    def __init__(self, initial_capital=100000):
        self.initial_capital = initial_capital
        self.capital = initial_capital
        self.position = 0
        self.trades = []
        self.equity_curve = []
        
    def run(self, df):
        """Run backtest on dataframe"""
        
        # Generate signals
        df = generate_signals(df)
        df = get_valid_signals(df)
        
        for i, (idx, row) in enumerate(df.iterrows()):
            # Check for long signal
            if row['long_signal'] and self.position == 0:
                self._enter_long(row, idx)
                
            # Check for short signal  
            elif row['short_signal'] and self.position == 0:
                self._enter_short(row, idx)
                
            # Check for exit (end of session or signal reversal)
            elif self.position != 0:
                self._check_exit(row, idx)
        
        # Close any open position at end
        if self.position != 0:
            final_row = df.iloc[-1]
            self._close_position(final_row, df.index[-1], "EOD")
        
        return self.get_results()
    
    def _enter_long(self, row, timestamp):
        """Enter long position"""
        entry_price = row['close']
        stop_loss = row['long_stop']
        target = row['long_target']
        
        # Calculate position size
        risk_amount = self.capital * RISK_PERCENT
        risk_per_share = entry_price - stop_loss
        shares = int(risk_amount / risk_per_share) if risk_per_share > 0 else 0
        
        if shares > 0:
            self.position = shares
            self.entry_price = entry_price
            self.stop_loss = stop_loss
            self.target = target
            self.entry_time = timestamp
            
            self.trades.append({
                'entry_time': timestamp,
                'direction': 'LONG',
                'entry': entry_price,
                'shares': shares,
                'stop': stop_loss,
                'target': target
            })
    
    def _enter_short(self, row, timestamp):
        """Enter short position"""
        entry_price = row['close']
        stop_loss = row['short_stop']
        target = row['short_target']
        
        risk_amount = self.capital * RISK_PERCENT
        risk_per_share = stop_loss - entry_price
        shares = int(risk_amount / risk_per_share) if risk_per_share > 0 else 0
        
        if shares > 0:
            self.position = -shares
            self.entry_price = entry_price
            self.stop_loss = stop_loss
            self.target = target
            self.entry_time = timestamp
            
            self.trades.append({
                'entry_time': timestamp,
                'direction': 'SHORT',
                'entry': entry_price,
                'shares': shares,
                'stop': stop_loss,
                'target': target
            })
    
    def _check_exit(self, row, timestamp):
        """Check if we should exit position"""
        
        # Check stop loss
        if self.position > 0 and row['low'] <= self.stop_loss:
            self._close_position(row, timestamp, 'STOP_LOSS')
            return
            
        if self.position < 0 and row['high'] >= self.stop_loss:
            self._close_position(row, timestamp, 'STOP_LOSS')
            return
        
        # Check target
        if self.position > 0 and row['high'] >= self.target:
            self._close_position(row, timestamp, 'TARGET')
            return
            
        if self.position < 0 and row['low'] <= self.target:
            self._close_position(row, timestamp, 'TARGET')
            return
    
    def _close_position(self, row, timestamp, reason):
        """Close position"""
        
        if self.position > 0:
            pnl = (row['close'] - self.entry_price) * abs(self.position)
        else:
            pnl = (self.entry_price - row['close']) * abs(self.position)
        
        self.capital += pnl
        
        # Update last trade
        if self.trades:
            self.trades[-1].update({
                'exit_time': timestamp,
                'exit': row['close'],
                'pnl': pnl,
                'return': pnl / (self.entry_price * abs(self.position)),
                'exit_reason': reason
            })
        
        self.position = 0
        self.equity_curve.append({'time': timestamp, 'equity': self.capital})
    
    def get_results(self):
        """Get backtest results"""
        
        if not self.trades:
            return {
                'total_trades': 0,
                'win_rate': 0,
                'profit_factor': 0,
                'total_pnl': 0,
                'return_pct': 0
            }
        
        df_trades = pd.DataFrame(self.trades)
        wins = df_trades[df_trades['pnl'] > 0]
        losses = df_trades[df_trades['pnl'] <= 0]
        
        total_pnl = df_trades['pnl'].sum()
        win_rate = len(wins) / len(df_trades) * 100
        
        gross_profit = wins['pnl'].sum() if len(wins) > 0 else 0
        gross_loss = abs(losses['pnl'].sum()) if len(losses) > 0 else 1
        profit_factor = gross_profit / gross_loss
        
        return {
            'total_trades': len(df_trades),
            'winning_trades': len(wins),
            'losing_trades': len(losses),
            'win_rate': win_rate,
            'profit_factor': profit_factor,
            'total_pnl': total_pnl,
            'return_pct': (total_pnl / self.initial_capital) * 100,
            'final_capital': self.capital,
            'avg_win': wins['pnl'].mean() if len(wins) > 0 else 0,
            'avg_loss': losses['pnl'].mean() if len(losses) > 0 else 0,
            'trades': df_trades
        }


def run_backtest(data_file, start_date=None, end_date=None):
    """Run backtest from CSV data"""
    
    # Load data
    from data import load_from_csv
    df = load_from_csv(data_file)
    
    # Filter dates
    if start_date:
        df = df[df.index >= start_date]
    if end_date:
        df = df[df.index <= end_date]
    
    # Run backtest
    bt = Backtester(initial_capital=100000)
    results = bt.run(df)
    
    return results


if __name__ == "__main__":
    import argparse
    
    parser = argparse.ArgumentParser()
    parser.add_argument('--file', default='data/nq_5min.csv')
    parser.add_argument('--start')
    parser.add_argument('--end')
    args = parser.parse_args()
    
    results = run_backtest(args.file, args.start, args.end)
    
    print("\n" + "="*50)
    print("BACKTEST RESULTS")
    print("="*50)
    print(f"Total Trades:     {results['total_trades']}")
    print(f"Win Rate:         {results['win_rate']:.1f}%")
    print(f"Profit Factor:    {results['profit_factor']:.2f}")
    print(f"Total PnL:        ${results['total_pnl']:,.2f}")
    print(f"Return:           {results['return_pct']:.2f}%")
    print(f"Final Capital:    ${results['final_capital']:,.2f}")
    print("="*50)
