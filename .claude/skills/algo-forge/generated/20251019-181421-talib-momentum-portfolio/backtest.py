"""
Backtest: Multi-Asset Momentum Portfolio Strategy

Tests the TA-Lib momentum strategy on a portfolio of:
- SPY (S&P 500) - 40% allocation
- QQQ (Nasdaq 100) - 40% allocation
- IWM (Russell 2000) - 20% allocation

Uses portfolio backtest engine with:
- Circuit breaker at 20% drawdown with 20-day recovery
- 5% stop loss per position
- Weekly rebalancing (every 5 days)

Test period: 2020-01-01 to 2024-12-31
Compares to buy-and-hold SPY benchmark.
"""

import sys
from pathlib import Path
import pandas as pd
import numpy as np
import json
from datetime import datetime

# Add templates to path
templates_path = Path(__file__).parent.parent.parent / 'templates'
sys.path.insert(0, str(templates_path))

# Import strategy and backtest engine
from strategy import TALibMomentumStrategy
from portfolio_backtest import PortfolioBacktestEngine, save_portfolio_results
from backtest_harness import fetch_data


def run_backtest():
    """Run the multi-asset momentum portfolio backtest."""

    print("\n" + "=" * 70)
    print("MULTI-ASSET MOMENTUM PORTFOLIO BACKTEST")
    print("=" * 70)

    # Configuration
    symbols = ['SPY', 'QQQ', 'IWM']
    allocations = {
        'SPY': 0.40,  # 40% allocation
        'QQQ': 0.40,  # 40% allocation
        'IWM': 0.20   # 20% allocation
    }
    start_date = '2020-01-01'
    end_date = '2024-12-31'
    initial_capital = 100000

    print(f"\nPortfolio Allocation:")
    for symbol, alloc in allocations.items():
        print(f"  {symbol}: {alloc*100:.0f}%")
    print(f"\nTest Period: {start_date} to {end_date}")
    print(f"Initial Capital: ${initial_capital:,.0f}")

    # Fetch data for all symbols using market-data skill
    print(f"\n{'='*70}")
    print("FETCHING MARKET DATA")
    print('='*70)

    data = {}
    for symbol in symbols:
        print(f"\nFetching {symbol}...")
        try:
            df = fetch_data(
                symbol,
                start=start_date,
                end=end_date,
                interval='1d'
            )
            data[symbol] = df
            print(f"  ✓ Loaded {len(df)} days of data")
        except Exception as e:
            print(f"  ✗ Error fetching {symbol}: {e}")
            return None

    # Verify all data has the same date range
    common_dates = data['SPY'].index
    for symbol in symbols:
        if not data[symbol].index.equals(common_dates):
            print(f"\n⚠ Warning: {symbol} has different dates, aligning...")
            # Align all dataframes to common dates
            common_dates = data['SPY'].index.intersection(data['QQQ'].index).intersection(data['IWM'].index)
            for sym in symbols:
                data[sym] = data[sym].loc[common_dates]

    print(f"\n✓ All data aligned to {len(common_dates)} common trading days")

    # Generate signals for each symbol
    print(f"\n{'='*70}")
    print("GENERATING SIGNALS")
    print('='*70)

    strategy = TALibMomentumStrategy(
        rsi_period=14,
        rsi_buy_threshold=40,
        rsi_sell_threshold=60,
        macd_fast=12,
        macd_slow=26,
        macd_signal=9,
        adx_period=14,
        adx_threshold=25
    )

    signals = {}
    for symbol in symbols:
        print(f"\n{symbol}:")
        print("-" * 40)
        signals[symbol] = strategy.generate_signals(data[symbol])

    # Run portfolio backtest
    print(f"\n{'='*70}")
    print("RUNNING PORTFOLIO BACKTEST")
    print('='*70)

    engine = PortfolioBacktestEngine(
        initial_capital=initial_capital,
        commission=0.001,  # 0.1% commission
        slippage=0.0005,   # 0.05% slippage
        max_portfolio_drawdown=0.20,  # 20% circuit breaker
        stop_loss_pct=0.05,  # 5% stop loss per position
        rebalance_days=5,  # Weekly rebalancing
        recovery_period_days=20  # 20-day recovery after circuit breaker
    )

    results = engine.run(
        data=data,
        signals=signals,
        allocations=allocations
    )

    # Calculate buy-and-hold SPY benchmark
    print(f"\n{'='*70}")
    print("BENCHMARK: BUY-AND-HOLD SPY")
    print('='*70)

    spy_data = data['SPY']
    spy_start_price = spy_data['close'].iloc[0]
    spy_end_price = spy_data['close'].iloc[-1]
    spy_return = (spy_end_price - spy_start_price) / spy_start_price
    spy_equity_curve = (spy_data['close'] / spy_start_price) * initial_capital

    # Calculate SPY metrics
    spy_returns = spy_equity_curve.pct_change().dropna()
    spy_sharpe = (spy_returns.mean() / spy_returns.std()) * (252 ** 0.5) if spy_returns.std() > 0 else 0

    spy_running_max = spy_equity_curve.expanding().max()
    spy_drawdown = (spy_equity_curve - spy_running_max) / spy_running_max
    spy_max_drawdown = spy_drawdown.min()

    benchmark_results = {
        'symbol': 'SPY',
        'total_return': spy_return,
        'final_capital': float(spy_equity_curve.iloc[-1]),
        'sharpe_ratio': spy_sharpe,
        'max_drawdown': spy_max_drawdown,
        'equity_curve': spy_equity_curve.tolist()
    }

    print(f"\nSPY Buy-and-Hold:")
    print(f"  Total Return: {spy_return*100:.2f}%")
    print(f"  Final Capital: ${spy_equity_curve.iloc[-1]:,.2f}")
    print(f"  Sharpe Ratio: {spy_sharpe:.2f}")
    print(f"  Max Drawdown: {spy_max_drawdown*100:.2f}%")

    # Print results
    print(f"\n{'='*70}")
    print("STRATEGY RESULTS")
    print('='*70)

    print(f"\nPerformance:")
    print(f"  Initial Capital: ${results['initial_capital']:,.2f}")
    print(f"  Final Capital: ${results['final_capital']:,.2f}")
    print(f"  Total Return: {results['total_return']*100:.2f}%")
    print(f"  Sharpe Ratio: {results['sharpe_ratio']:.2f}")
    print(f"  Sortino Ratio: {results['sortino_ratio']:.2f}")
    print(f"  Max Drawdown: {results['max_drawdown']*100:.2f}%")

    print(f"\nTrading Activity:")
    print(f"  Total Trades: {results['total_trades']}")
    print(f"  Winning Trades: {results['winning_trades']}")
    print(f"  Losing Trades: {results['losing_trades']}")
    if results['total_trades'] > 0:
        win_rate = results['winning_trades'] / results['total_trades']
        print(f"  Win Rate: {win_rate*100:.2f}%")

    print(f"\nRisk Management:")
    print(f"  Circuit Breakers Triggered: {results['circuit_breaker_count']}")
    if results['circuit_breaker_events']:
        print(f"  Circuit Breaker Events:")
        for event in results['circuit_breaker_events']:
            print(f"    - {event['date']}: {event['drawdown']*100:.2f}% drawdown")

    # Strategy vs Benchmark
    print(f"\n{'='*70}")
    print("STRATEGY vs BENCHMARK")
    print('='*70)

    outperformance = results['total_return'] - spy_return
    print(f"\nStrategy Return: {results['total_return']*100:.2f}%")
    print(f"SPY Return: {spy_return*100:.2f}%")
    print(f"Outperformance: {outperformance*100:+.2f}%")
    print(f"\nStrategy Sharpe: {results['sharpe_ratio']:.2f}")
    print(f"SPY Sharpe: {spy_sharpe:.2f}")
    print(f"\nStrategy Max DD: {results['max_drawdown']*100:.2f}%")
    print(f"SPY Max DD: {spy_max_drawdown*100:.2f}%")

    # Save results
    output_dir = Path(__file__).parent

    # Save main results
    results_with_benchmark = {
        'strategy': results,
        'benchmark': benchmark_results,
        'comparison': {
            'outperformance': float(outperformance),
            'sharpe_difference': float(results['sharpe_ratio'] - spy_sharpe),
            'max_dd_difference': float(results['max_drawdown'] - spy_max_drawdown)
        },
        'metadata': {
            'symbols': symbols,
            'allocations': allocations,
            'start_date': start_date,
            'end_date': end_date,
            'initial_capital': initial_capital
        }
    }

    results_file = output_dir / 'results.json'
    save_portfolio_results(str(results_file), results_with_benchmark)
    print(f"\n✓ Results saved to: {results_file}")

    # Save trades
    trades_file = output_dir / 'trades.json'
    with open(trades_file, 'w') as f:
        json.dump(results['trades'], f, indent=2)
    print(f"✓ Trades saved to: {trades_file}")

    # Save metadata
    metadata = {
        'strategy_name': 'TALib Momentum Portfolio',
        'description': 'Multi-asset momentum strategy using TA-Lib indicators',
        'symbols': symbols,
        'allocations': allocations,
        'start_date': start_date,
        'end_date': end_date,
        'initial_capital': initial_capital,
        'parameters': strategy.get_parameters(),
        'risk_management': {
            'max_portfolio_drawdown': 0.20,
            'stop_loss_pct': 0.05,
            'rebalance_days': 5,
            'recovery_period_days': 20
        },
        'generated_at': datetime.now().isoformat()
    }

    metadata_file = output_dir / 'metadata.json'
    with open(metadata_file, 'w') as f:
        json.dump(metadata, f, indent=2)
    print(f"✓ Metadata saved to: {metadata_file}")

    print(f"\n{'='*70}")
    print("BACKTEST COMPLETE")
    print('='*70)

    return results


if __name__ == '__main__':
    run_backtest()
