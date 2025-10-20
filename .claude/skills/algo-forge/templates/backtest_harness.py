"""
Backtest Harness

Standard framework for testing trading strategies.
Handles position tracking, P&L calculation, and performance metrics.
"""

import pandas as pd
import numpy as np
from typing import Dict, Any, Optional, List
from datetime import datetime
import json


class BacktestEngine:
    """
    Backtesting engine for trading strategies.

    Features:
    - Position tracking
    - Transaction cost modeling
    - Slippage simulation
    - Performance metrics calculation
    """

    def __init__(
        self,
        initial_capital: float = 100000,
        commission: float = 0.001,  # 0.1% per trade
        slippage: float = 0.0005,   # 0.05% slippage
        position_size: float = 1.0   # Fraction of capital per trade
    ):
        """
        Initialize backtest engine.

        Args:
            initial_capital: Starting capital in dollars
            commission: Commission as fraction of trade value
            slippage: Slippage as fraction of price
            position_size: Fraction of capital to allocate per position
        """
        self.initial_capital = initial_capital
        self.commission = commission
        self.slippage = slippage
        self.position_size = position_size

        # State tracking
        self.trades: List[Dict] = []
        self.equity_curve: pd.Series = None
        self.positions: pd.Series = None
        self.returns: pd.Series = None

    def run(self, data: pd.DataFrame, signals: pd.Series) -> Dict[str, Any]:
        """
        Run backtest on data with given signals.

        Args:
            data: Market data with OHLCV
            signals: Trading signals (1 = long, -1 = short, 0 = flat)

        Returns:
            Dictionary with backtest results
        """
        # Initialize
        capital = self.initial_capital
        position = 0
        entry_price = 0
        equity = []

        for i in range(len(data)):
            date = data.index[i]
            price = data['close'].iloc[i]
            signal = signals.iloc[i]

            # Position change
            if signal != position:
                # Close existing position
                if position != 0:
                    exit_price = price * (1 - self.slippage * np.sign(position))
                    pnl = position * (exit_price - entry_price) * (capital * self.position_size / entry_price)
                    cost = abs(position) * exit_price * (capital * self.position_size / entry_price) * self.commission
                    capital += pnl - cost

                    self.trades.append({
                        'entry_date': entry_date,
                        'exit_date': date,
                        'entry_price': entry_price,
                        'exit_price': exit_price,
                        'position': position,
                        'pnl': pnl,
                        'cost': cost
                    })

                # Open new position
                if signal != 0:
                    entry_price = price * (1 + self.slippage * np.sign(signal))
                    entry_date = date
                    position = signal

            # Track equity
            if position != 0:
                current_price = price
                unrealized_pnl = position * (current_price - entry_price) * (capital * self.position_size / entry_price)
                equity.append(capital + unrealized_pnl)
            else:
                equity.append(capital)

        # Calculate returns
        self.equity_curve = pd.Series(equity, index=data.index)
        self.returns = self.equity_curve.pct_change()

        # Compile results
        results = {
            'initial_capital': self.initial_capital,
            'final_capital': equity[-1],
            'total_return': (equity[-1] - self.initial_capital) / self.initial_capital,
            'total_trades': len(self.trades),
            'winning_trades': len([t for t in self.trades if t['pnl'] > 0]),
            'losing_trades': len([t for t in self.trades if t['pnl'] < 0]),
            'equity_curve': self.equity_curve.tolist(),
            'returns': self.returns.tolist(),
            'trades': self.trades
        }

        return results

    def save_results(self, filepath: str, results: Dict[str, Any]):
        """Save backtest results to JSON file with robust type conversion."""

        def make_serializable(obj):
            """Recursively convert numpy/pandas types to JSON-serializable types."""
            if isinstance(obj, dict):
                return {str(k): make_serializable(v) for k, v in obj.items()}
            elif isinstance(obj, list):
                return [make_serializable(item) for item in obj]
            elif isinstance(obj, (np.integer, np.int64, np.int32)):
                return int(obj)
            elif isinstance(obj, (np.floating, np.float64, np.float32)):
                return float(obj)
            elif isinstance(obj, np.ndarray):
                return obj.tolist()
            elif isinstance(obj, (pd.Timestamp, datetime)):
                return str(obj)
            else:
                return obj

        # Convert trades to serializable format
        trades_serializable = []
        for trade in results['trades']:
            trade_copy = {
                'entry_date': str(trade['entry_date']),
                'exit_date': str(trade['exit_date']),
                'entry_price': float(trade['entry_price']),
                'exit_price': float(trade['exit_price']),
                'position': int(trade['position']),
                'pnl': float(trade['pnl']),
                'cost': float(trade['cost'])
            }
            trades_serializable.append(trade_copy)

        # Convert non-serializable types
        serializable_results = {
            'initial_capital': float(results['initial_capital']),
            'final_capital': float(results['final_capital']),
            'total_return': float(results['total_return']),
            'total_trades': int(results['total_trades']),
            'winning_trades': int(results['winning_trades']),
            'losing_trades': int(results['losing_trades']),
            'win_rate': float(results['winning_trades'] / results['total_trades'] if results['total_trades'] > 0 else 0),
            'equity_curve': [float(x) for x in results['equity_curve']],
            'trades': trades_serializable
        }

        # Add any additional fields using robust conversion
        for key, value in results.items():
            if key not in serializable_results:
                serializable_results[key] = make_serializable(value)

        with open(filepath, 'w') as f:
            json.dump(serializable_results, f, indent=2)


def fetch_data(
    symbol: str,
    start: str,
    end: str,
    interval: str = '1d',
    indicators: Optional[List[str]] = None
) -> pd.DataFrame:
    """
    Fetch market data using the market-data skill.

    This is the RECOMMENDED way to get data for backtesting.

    Args:
        symbol: Ticker symbol (e.g., 'SPY', 'AAPL')
        start: Start date (YYYY-MM-DD)
        end: End date (YYYY-MM-DD)
        interval: Data frequency ('1d', '1h', '5m')
        indicators: List of technical indicators to include

    Returns:
        DataFrame with OHLCV data + indicators

    Example:
        >>> data = fetch_data('SPY', '2020-01-01', '2023-01-01',
        ...                   indicators=['SMA_20', 'RSI', 'BBands'])
    """
    # Import market-data skill
    import sys
    from pathlib import Path
    skills_path = Path(__file__).parent.parent.parent
    if str(skills_path) not in sys.path:
        sys.path.insert(0, str(skills_path))

    from market_data import get_data

    # Fetch data
    df = get_data(
        symbol,
        start=start,
        end=end,
        interval=interval,
        indicators=indicators,
        validate=True
    )

    # Standardize column names to lowercase
    df.columns = [col.lower() if col in ['Open', 'High', 'Low', 'Close', 'Volume'] else col
                  for col in df.columns]

    return df


def load_data(filepath: str, symbol: Optional[str] = None) -> pd.DataFrame:
    """
    Load market data from CSV file.

    NOTE: Consider using fetch_data() instead for automatic caching,
    validation, and indicator calculation.

    Args:
        filepath: Path to CSV file
        symbol: Optional symbol name (for multi-symbol files)

    Returns:
        DataFrame with OHLCV data
    """
    df = pd.read_csv(filepath, parse_dates=True, index_col=0)

    # Standardize column names
    column_mapping = {
        'Open': 'open',
        'High': 'high',
        'Low': 'low',
        'Close': 'close',
        'Volume': 'volume',
        'Adj Close': 'adj_close'
    }
    df.rename(columns=column_mapping, inplace=True)

    # Use adjusted close if available
    if 'adj_close' in df.columns:
        df['close'] = df['adj_close']

    return df


def quick_backtest(strategy, data: pd.DataFrame, **backtest_params) -> Dict[str, Any]:
    """
    Convenience function for quick backtesting.

    Args:
        strategy: Strategy instance (inherits from BaseStrategy)
        data: Market data
        **backtest_params: Parameters for BacktestEngine

    Returns:
        Backtest results dictionary
    """
    # Run strategy
    signals = strategy.run(data)

    # Run backtest
    engine = BacktestEngine(**backtest_params)
    results = engine.run(data, signals)

    # Add strategy info
    results['strategy_name'] = strategy.name
    results['strategy_params'] = strategy.get_parameters()

    return results
