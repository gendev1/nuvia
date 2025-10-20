"""
Backtest runner for SMA Crossover Strategy on SPY (2020-2023)
"""

import sys
from pathlib import Path
import json

# Add paths
current_dir = Path(__file__).parent
templates_path = current_dir.parent.parent / 'templates'
sys.path.insert(0, str(templates_path))
sys.path.insert(0, str(current_dir))

from backtest_harness import fetch_data, BacktestEngine
from strategy import SMACrossoverStrategy


def run_backtest():
    """Run the SMA crossover backtest on SPY data."""

    print("=" * 70)
    print("SMA CROSSOVER STRATEGY BACKTEST")
    print("Symbol: SPY")
    print("Period: 2020-01-01 to 2023-12-31")
    print("=" * 70)

    # Fetch data with SMA indicators
    print("\nFetching SPY data with SMA indicators...")
    data = fetch_data(
        'SPY',
        '2020-01-01',
        '2023-12-31',
        indicators=['SMA_50', 'SMA_200']
    )

    print(f"Data loaded: {len(data)} trading days")
    print(f"Date range: {data.index[0]} to {data.index[-1]}")

    # Drop null values (from SMA calculations at the start)
    data_clean = data.dropna()
    print(f"After dropping nulls: {len(data_clean)} trading days")
    data = data_clean

    # Create strategy
    print("\nInitializing SMA Crossover Strategy...")
    strategy = SMACrossoverStrategy(fast_period=50, slow_period=200)

    # Generate signals
    print("\nGenerating trading signals...")
    signals = strategy.run(data)

    # Run backtest
    print("\nRunning backtest...")
    engine = BacktestEngine(
        initial_capital=100000,
        commission=0.001,  # 0.1% commission
        slippage=0.0005,   # 0.05% slippage
        position_size=0.95  # Use 95% of capital
    )

    results = engine.run(data, signals)

    # Add strategy metadata
    results['strategy_name'] = strategy.name
    results['strategy_params'] = strategy.get_parameters()

    # Calculate additional metrics
    if results['total_trades'] > 0:
        results['win_rate'] = results['winning_trades'] / results['total_trades']
        results['avg_win'] = sum([t['pnl'] for t in results['trades'] if t['pnl'] > 0]) / max(results['winning_trades'], 1)
        results['avg_loss'] = sum([t['pnl'] for t in results['trades'] if t['pnl'] < 0]) / max(results['losing_trades'], 1)

        # Calculate Sharpe ratio
        returns_series = engine.returns.dropna()
        if len(returns_series) > 0 and returns_series.std() > 0:
            results['sharpe_ratio'] = (returns_series.mean() / returns_series.std()) * (252 ** 0.5)
        else:
            results['sharpe_ratio'] = 0

        # Calculate max drawdown
        equity_curve = engine.equity_curve
        running_max = equity_curve.expanding().max()
        drawdown = (equity_curve - running_max) / running_max
        results['max_drawdown'] = drawdown.min()

    else:
        results['win_rate'] = 0
        results['avg_win'] = 0
        results['avg_loss'] = 0
        results['sharpe_ratio'] = 0
        results['max_drawdown'] = 0

    # Print results summary
    print("\n" + "=" * 70)
    print("BACKTEST RESULTS")
    print("=" * 70)
    print(f"Initial Capital:    ${results['initial_capital']:,.2f}")
    print(f"Final Capital:      ${results['final_capital']:,.2f}")
    print(f"Total Return:       {results['total_return']*100:.2f}%")
    print(f"Sharpe Ratio:       {results['sharpe_ratio']:.2f}")
    print(f"Max Drawdown:       {results['max_drawdown']*100:.2f}%")
    print()
    print(f"Total Trades:       {results['total_trades']}")
    print(f"Winning Trades:     {results['winning_trades']}")
    print(f"Losing Trades:      {results['losing_trades']}")
    print(f"Win Rate:           {results['win_rate']*100:.2f}%")
    if results['winning_trades'] > 0:
        print(f"Avg Win:            ${results['avg_win']:,.2f}")
    if results['losing_trades'] > 0:
        print(f"Avg Loss:           ${results['avg_loss']:,.2f}")
    print("=" * 70)

    # Save results
    results_file = current_dir / 'results.json'
    engine.save_results(str(results_file), results)
    print(f"\nResults saved to: {results_file}")

    # Save detailed trades with full conversion
    trades_file = current_dir / 'trades.json'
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

    with open(trades_file, 'w') as f:
        json.dump(trades_serializable, f, indent=2)
    print(f"Trade details saved to: {trades_file}")

    return results


if __name__ == '__main__':
    results = run_backtest()
