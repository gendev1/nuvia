"""
Simple returns-based backtest (avoiding BacktestEngine bug)
"""

import sys
from pathlib import Path
import pandas as pd
import numpy as np
import json
from datetime import datetime

script_dir = Path(__file__).parent
templates_path = script_dir.parent.parent / 'templates'
sys.path.insert(0, str(templates_path))

from strategy import SimpleMeanReversion
from backtest_harness import fetch_data

# Validation
try:
    from statsmodels.tsa.stattools import adfuller
    from statsmodels.regression.linear_model import OLS
    HAS_STATSMODELS = True
except ImportError:
    HAS_STATSMODELS = False


def simple_backtest(data: pd.DataFrame, signals: pd.Series, initial_capital: float = 100000):
    """
    Simple returns-based backtest.

    Args:
        data: Price data
        signals: Trading signals (1 = long, 0 = cash)
        initial_capital: Starting capital

    Returns:
        Dictionary with results
    """
    # Calculate returns
    returns = data['close'].pct_change()

    # Strategy returns = signal * market returns
    # When signal = 1 (long), we get full market returns
    # When signal = 0 (cash), we get 0 returns
    strategy_returns = signals.shift(1) * returns  # Shift to avoid look-ahead

    # Calculate equity curve
    equity_curve = initial_capital * (1 + strategy_returns).cumprod()

    # Calculate metrics
    total_return = (equity_curve.iloc[-1] / initial_capital - 1) * 100

    # Sharpe ratio
    sharpe = 0.0
    if len(strategy_returns) > 0 and strategy_returns.std() > 0:
        sharpe = (strategy_returns.mean() / strategy_returns.std()) * np.sqrt(252)

    # Max drawdown
    running_max = equity_curve.expanding().max()
    drawdown = (equity_curve - running_max) / running_max
    max_drawdown = drawdown.min() * 100

    # Count trades (position changes)
    position_changes = signals.diff().abs()
    num_trades = int(position_changes.sum() / 2)  # Divide by 2 because each trade has entry and exit

    return {
        'initial_capital': initial_capital,
        'final_capital': float(equity_curve.iloc[-1]),
        'total_return': float(total_return),
        'sharpe_ratio': float(sharpe),
        'max_drawdown': float(max_drawdown),
        'num_trades': num_trades,
        'equity_curve': equity_curve.tolist(),
        'returns': strategy_returns.tolist()
    }


# Run backtest
print("=" * 70)
print("SIMPLE MEAN REVERSION - CLEAN BACKTEST")
print("=" * 70)

# Fetch data
data = fetch_data('SPY', '2020-01-01', '2024-12-31', indicators=['BBands', 'RSI'])
print(f"✓ Loaded {len(data)} days\n")

# Validate
if HAS_STATSMODELS:
    print("Statistical Validation:")
    returns = data['close'].pct_change().dropna()
    adf_result = adfuller(returns)
    print(f"  ADF p-value: {adf_result[1]:.6f}")
    print(f"  Mean reversion: {'✓ YES' if adf_result[1] < 0.05 else '✗ NO'}\n")

# Generate signals
strategy = SimpleMeanReversion()
signals = strategy.generate_signals(data)

print(f"Signal Distribution:")
print(f"  Long (1): {(signals == 1).sum()} ({(signals == 1).sum()/len(signals)*100:.1f}%)")
print(f"  Cash (0): {(signals == 0).sum()} ({(signals == 0).sum()/len(signals)*100:.1f}%)\n")

# Backtest
results = simple_backtest(data, signals)

print("=" * 70)
print("STRATEGY RESULTS")
print("=" * 70)
print(f"Total Return: {results['total_return']:+.2f}%")
print(f"Sharpe Ratio: {results['sharpe_ratio']:.2f}")
print(f"Max Drawdown: {results['max_drawdown']:.2f}%")
print(f"Trades: {results['num_trades']}")
print(f"Final Capital: ${results['final_capital']:,.2f}\n")

# Benchmark
spy_returns = data['close'].pct_change()
spy_equity = 100000 * (1 + spy_returns).cumprod()
spy_total_return = (spy_equity.iloc[-1] / 100000 - 1) * 100
spy_sharpe = (spy_returns.mean() / spy_returns.std()) * np.sqrt(252) if spy_returns.std() > 0 else 0
spy_dd = ((spy_equity - spy_equity.expanding().max()) / spy_equity.expanding().max()).min() * 100

print("=" * 70)
print("BUY-AND-HOLD BENCHMARK")
print("=" * 70)
print(f"Total Return: {spy_total_return:+.2f}%")
print(f"Sharpe Ratio: {spy_sharpe:.2f}")
print(f"Max Drawdown: {spy_dd:.2f}%\n")

# Comparison
alpha = results['total_return'] - spy_total_return
print("=" * 70)
print("COMPARISON")
print("=" * 70)
print(f"Alpha: {alpha:+.2f}%")
print(f"Sharpe improvement: {results['sharpe_ratio'] - spy_sharpe:+.2f}")

if results['sharpe_ratio'] > 1.0 and results['total_return'] > 25:
    print(f"\n🎉 PROMOTION CANDIDATE")
    print(f"   Sharpe {results['sharpe_ratio']:.2f} > 1.0 ✓")
    print(f"   Return {results['total_return']:.2f}% > 25% ✓")
elif results['total_return'] > spy_total_return:
    print(f"\n✓ Outperformed benchmark")
else:
    print(f"\n✗ Underperformed benchmark")

# Save
output = {
    'strategy': results,
    'benchmark': {
        'total_return': float(spy_total_return),
        'sharpe_ratio': float(spy_sharpe),
        'max_drawdown': float(spy_dd)
    },
    'comparison': {
        'alpha': float(alpha)
    }
}

with open(script_dir / 'clean_results.json', 'w') as f:
    json.dump(output, f, indent=2)

print(f"\n✓ Results saved to clean_results.json")
