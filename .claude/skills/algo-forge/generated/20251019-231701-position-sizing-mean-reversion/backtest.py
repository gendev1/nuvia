"""
Backtest for Position-Sizing Mean Reversion Strategy

Tests mean reversion with variable position sizing based on volatility.

Date range: 2020-01-01 to latest available (2024-12-31)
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

from strategy import PositionSizingMeanReversion
from backtest_harness import fetch_data

# Statistical validation
try:
    from statsmodels.tsa.stattools import adfuller
    HAS_STATSMODELS = True
except ImportError:
    HAS_STATSMODELS = False


def backtest_with_position_sizing(
    data: pd.DataFrame,
    signals: pd.Series,
    position_sizes: pd.Series,
    initial_capital: float = 100000
):
    """
    Backtest with variable position sizing.

    Args:
        data: Price data
        signals: Trading signals (1 = long, 0 = cash)
        position_sizes: Position sizes (0.0 to 1.0)
        initial_capital: Starting capital

    Returns:
        Dictionary with results
    """
    # Calculate returns
    returns = data['close'].pct_change()

    # Strategy returns = signal * position_size * market returns
    strategy_returns = signals.shift(1) * position_sizes.shift(1) * returns

    # Calculate equity curve
    equity_curve = initial_capital * (1 + strategy_returns).cumprod()

    # Metrics
    total_return = (equity_curve.iloc[-1] / initial_capital - 1) * 100

    # Sharpe ratio
    sharpe = 0.0
    if len(strategy_returns) > 0 and strategy_returns.std() > 0:
        sharpe = (strategy_returns.mean() / strategy_returns.std()) * np.sqrt(252)

    # Max drawdown
    running_max = equity_curve.expanding().max()
    drawdown = (equity_curve - running_max) / running_max
    max_drawdown = drawdown.min() * 100

    # Count trades
    position_changes = signals.diff().abs()
    num_trades = int(position_changes.sum() / 2)

    # Average position size
    actual_positions = signals * position_sizes
    avg_position_size = actual_positions[actual_positions > 0].mean() if (actual_positions > 0).any() else 0

    return {
        'initial_capital': initial_capital,
        'final_capital': float(equity_curve.iloc[-1]),
        'total_return': float(total_return),
        'sharpe_ratio': float(sharpe),
        'max_drawdown': float(max_drawdown),
        'num_trades': num_trades,
        'avg_position_size': float(avg_position_size),
        'equity_curve': equity_curve.tolist(),
        'returns': strategy_returns.tolist()
    }


def main():
    """Run position-sizing mean reversion backtest."""
    print("=" * 70)
    print("POSITION-SIZING MEAN REVERSION BACKTEST")
    print("=" * 70)
    print()
    print("Innovation: Vary position size by volatility")
    print("  - Low vol: 100% position")
    print("  - Medium vol: 75% position")
    print("  - High vol: 50% position")
    print()

    # Configuration
    symbol = 'SPY'
    start_date = '2020-01-01'
    end_date = '2024-12-31'
    initial_capital = 100000

    # Fetch data
    print(f"Fetching {symbol} data from {start_date} to {end_date}...")
    data = fetch_data(symbol, start_date, end_date, indicators=['BBands', 'RSI'])
    print(f"✓ Loaded {len(data)} days\n")

    # Statistical validation
    if HAS_STATSMODELS:
        print("Statistical Validation:")
        returns = data['close'].pct_change().dropna()
        adf_result = adfuller(returns)
        print(f"  ADF p-value: {adf_result[1]:.6f}")
        print(f"  Mean reversion: {'✓ YES' if adf_result[1] < 0.05 else '✗ NO'}\n")

    # Generate signals and position sizes
    print("=" * 70)
    print("GENERATING SIGNALS AND POSITION SIZES")
    print("=" * 70)

    strategy = PositionSizingMeanReversion()
    signals, position_sizes = strategy.run(data)

    # Analyze volatility regimes
    regime_counts = strategy.volatility_regime.value_counts()
    print(f"\nVolatility Regime Distribution:")
    for regime in ['low', 'medium', 'high']:
        if regime in regime_counts:
            count = regime_counts[regime]
            pct = count / len(data) * 100
            print(f"  {regime.capitalize()}: {count} days ({pct:.1f}%)")

    # Analyze signals
    long_count = (signals == 1).sum()
    cash_count = (signals == 0).sum()
    print(f"\nSignal Distribution:")
    print(f"  Long (1): {long_count} ({long_count/len(signals)*100:.1f}%)")
    print(f"  Cash (0): {cash_count} ({cash_count/len(signals)*100:.1f}%)")

    # Average position size when long
    avg_size_when_long = position_sizes[signals == 1].mean()
    print(f"\nAverage position size when long: {avg_size_when_long*100:.1f}%")

    # Run backtest
    print(f"\n{'='*70}")
    print("RUNNING BACKTEST")
    print('='*70)

    results = backtest_with_position_sizing(data, signals, position_sizes, initial_capital)

    print(f"\nPosition-Sizing Strategy:")
    print(f"  Total Return: {results['total_return']:+.2f}%")
    print(f"  Sharpe Ratio: {results['sharpe_ratio']:.2f}")
    print(f"  Max Drawdown: {results['max_drawdown']:.2f}%")
    print(f"  Trades: {results['num_trades']}")
    print(f"  Avg Position Size: {results['avg_position_size']*100:.1f}%")
    print(f"  Final Capital: ${results['final_capital']:,.2f}")

    # Benchmark: Buy-and-hold
    spy_returns = data['close'].pct_change()
    spy_equity = initial_capital * (1 + spy_returns).cumprod()
    spy_total_return = (spy_equity.iloc[-1] / initial_capital - 1) * 100
    spy_sharpe = (spy_returns.mean() / spy_returns.std()) * np.sqrt(252) if spy_returns.std() > 0 else 0
    spy_dd = ((spy_equity - spy_equity.expanding().max()) / spy_equity.expanding().max()).min() * 100

    # Benchmark: Simple MR (100% position when long)
    simple_returns = signals.shift(1) * spy_returns
    simple_equity = initial_capital * (1 + simple_returns).cumprod()
    simple_total_return = (simple_equity.iloc[-1] / initial_capital - 1) * 100
    simple_sharpe = (simple_returns.mean() / simple_returns.std()) * np.sqrt(252) if simple_returns.std() > 0 else 0
    simple_dd = ((simple_equity - simple_equity.expanding().max()) / simple_equity.expanding().max()).min() * 100

    print(f"\n{'='*70}")
    print("COMPARISON")
    print('='*70)

    print(f"\nPosition-Sizing MR:")
    print(f"  Return: {results['total_return']:+.2f}%")
    print(f"  Sharpe: {results['sharpe_ratio']:.2f}")
    print(f"  Max DD: {results['max_drawdown']:.2f}%")

    print(f"\nSimple MR (100% position):")
    print(f"  Return: {simple_total_return:+.2f}%")
    print(f"  Sharpe: {simple_sharpe:.2f}")
    print(f"  Max DD: {simple_dd:.2f}%")

    print(f"\nBuy-and-Hold SPY:")
    print(f"  Return: {spy_total_return:+.2f}%")
    print(f"  Sharpe: {spy_sharpe:.2f}")
    print(f"  Max DD: {spy_dd:.2f}%")

    # Analysis
    print(f"\n{'='*70}")
    print("IMPACT OF POSITION SIZING")
    print('='*70)

    return_diff = results['total_return'] - simple_total_return
    sharpe_diff = results['sharpe_ratio'] - simple_sharpe
    dd_diff = results['max_drawdown'] - simple_dd

    print(f"\nPosition Sizing vs Simple MR:")
    print(f"  Return difference: {return_diff:+.2f}%")
    print(f"  Sharpe difference: {sharpe_diff:+.2f}")
    print(f"  Max DD difference: {dd_diff:+.2f}%")

    if sharpe_diff > 0.05:
        print(f"\n✓ Position sizing IMPROVED risk-adjusted returns")
    elif sharpe_diff < -0.05:
        print(f"\n✗ Position sizing HURT risk-adjusted returns")
    else:
        print(f"\n~ Position sizing had NEUTRAL impact")

    # Promotion evaluation
    print(f"\n{'='*70}")
    print("PROMOTION EVALUATION")
    print('='*70)

    promote = False
    reasons = []

    if results['sharpe_ratio'] > 1.0:
        print(f"✓ Sharpe ratio {results['sharpe_ratio']:.2f} > 1.0")
        reasons.append("Good Sharpe ratio")
    else:
        print(f"✗ Sharpe ratio {results['sharpe_ratio']:.2f} <= 1.0")

    if results['total_return'] > 25:
        print(f"✓ Total return {results['total_return']:.2f}% > 25%")
        reasons.append("Good total return")
    else:
        print(f"✗ Total return {results['total_return']:.2f}% <= 25%")

    if results['sharpe_ratio'] > simple_sharpe:
        print(f"✓ Better Sharpe than simple MR ({results['sharpe_ratio']:.2f} > {simple_sharpe:.2f})")
        reasons.append("Improved risk-adjusted returns")
    else:
        print(f"✗ Worse Sharpe than simple MR ({results['sharpe_ratio']:.2f} <= {simple_sharpe:.2f})")

    promote = (
        results['sharpe_ratio'] > 1.0 and
        results['total_return'] > 25 and
        results['sharpe_ratio'] > simple_sharpe
    )

    if promote:
        print(f"\n🎉 STRATEGY QUALIFIES FOR PROMOTION")
        print(f"   Reasons: {', '.join(reasons)}")
    else:
        print(f"\n❌ Strategy does NOT qualify for promotion")

    # Save results
    output = {
        'strategy': results,
        'benchmarks': {
            'simple_mr': {
                'total_return': float(simple_total_return),
                'sharpe_ratio': float(simple_sharpe),
                'max_drawdown': float(simple_dd)
            },
            'buy_hold': {
                'total_return': float(spy_total_return),
                'sharpe_ratio': float(spy_sharpe),
                'max_drawdown': float(spy_dd)
            }
        },
        'comparison': {
            'vs_simple_mr': {
                'return_diff': float(return_diff),
                'sharpe_diff': float(sharpe_diff),
                'dd_diff': float(dd_diff)
            }
        },
        'regime_distribution': {
            'low_vol_days': int(regime_counts.get('low', 0)),
            'medium_vol_days': int(regime_counts.get('medium', 0)),
            'high_vol_days': int(regime_counts.get('high', 0))
        },
        'promotion': {
            'qualifies': promote,
            'reasons': reasons if promote else []
        },
        'metadata': {
            'symbol': symbol,
            'start_date': start_date,
            'end_date': end_date,
            'initial_capital': initial_capital,
            'generated_at': datetime.now().isoformat()
        }
    }

    with open(script_dir / 'results.json', 'w') as f:
        json.dump(output, f, indent=2)

    print(f"\n✓ Results saved to results.json")

    return output


if __name__ == '__main__':
    main()
