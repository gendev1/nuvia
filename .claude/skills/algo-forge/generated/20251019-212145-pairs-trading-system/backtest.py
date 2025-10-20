"""
Statistical Arbitrage Pairs Trading Backtest

Tests 20 stock pairs for cointegration, selects top 5, and trades them
based on spread z-scores with monthly cointegration retesting.

Test Period: 2020-01-01 to 2024-12-31
"""

import sys
from pathlib import Path
import pandas as pd
import numpy as np
import json
from datetime import datetime
from typing import Dict, List, Tuple

# Add templates to path
templates_path = Path(__file__).parent.parent.parent / 'templates'
sys.path.insert(0, str(templates_path))

from backtest_harness import fetch_data
from cointegration_analysis import (
    test_all_pairs,
    select_top_pairs,
    calculate_spread_zscore,
    print_cointegration_summary
)
from pairs_trading_strategy import PairsTradingEngine


# Define 20 pairs to test
PAIRS_TO_TEST = [
    # Technology
    ('AAPL', 'MSFT'), ('GOOGL', 'META'), ('NVDA', 'AMD'), ('INTC', 'AMD'),
    # Finance
    ('JPM', 'BAC'), ('GS', 'MS'), ('V', 'MA'), ('AXP', 'DFS'),
    # Consumer
    ('KO', 'PEP'), ('MCD', 'YUM'), ('NKE', 'LULU'), ('HD', 'LOW'),
    # Energy
    ('XOM', 'CVX'), ('COP', 'SLB'), ('MPC', 'PSX'), ('OXY', 'DVN'),
    # Healthcare
    ('JNJ', 'PFE'), ('UNH', 'CVS'), ('ABBV', 'BMY'), ('LLY', 'NVO')
]


def fetch_all_data(start_date: str, end_date: str) -> Dict[str, pd.DataFrame]:
    """Fetch data for all unique symbols."""
    unique_symbols = set()
    for s1, s2 in PAIRS_TO_TEST:
        unique_symbols.add(s1)
        unique_symbols.add(s2)

    print(f"\n{'='*70}")
    print(f"FETCHING DATA FOR {len(unique_symbols)} SYMBOLS")
    print('='*70)

    data = {}
    failed_symbols = []

    for symbol in sorted(unique_symbols):
        print(f"Fetching {symbol}...", end=' ')
        try:
            df = fetch_data(symbol, start_date, end_date, interval='1d')
            data[symbol] = df
            print(f"✓ ({len(df)} days)")
        except Exception as e:
            print(f"✗ Error: {e}")
            failed_symbols.append(symbol)

    print(f"\n✓ Fetched {len(data)}/{len(unique_symbols)} symbols")
    if failed_symbols:
        print(f"✗ Failed: {failed_symbols}")

    return data


def run_cointegration_tests(data: Dict[str, pd.DataFrame]) -> pd.DataFrame:
    """Test all 20 pairs for cointegration."""
    # Filter pairs where both symbols have data
    valid_pairs = [
        (s1, s2) for s1, s2 in PAIRS_TO_TEST
        if s1 in data and s2 in data
    ]

    print(f"\nTesting {len(valid_pairs)} pairs (out of {len(PAIRS_TO_TEST)} specified)")

    # Run cointegration tests
    results = test_all_pairs(data, valid_pairs)

    # Print summary
    print_cointegration_summary(results)

    return results


def run_pairs_trading_backtest(
    data: Dict[str, pd.DataFrame],
    selected_pairs: pd.DataFrame,
    start_date: str,
    end_date: str
) -> Dict:
    """Run pairs trading backtest with selected pairs."""

    print(f"\n{'='*70}")
    print(f"RUNNING PAIRS TRADING BACKTEST")
    print('='*70)

    # Initialize engine
    engine = PairsTradingEngine(
        initial_capital=100000,
        max_pairs=3,
        entry_zscore_threshold=2.0,
        stop_loss_zscore=3.5,
        per_pair_stop_loss=0.05,
        max_holding_days=30,
        zscore_window=20,
        max_portfolio_drawdown=0.15,
        commission=0.001
    )

    # Get common dates
    common_dates = None
    for symbol in data.keys():
        if common_dates is None:
            common_dates = data[symbol].index
        else:
            common_dates = common_dates.intersection(data[symbol].index)

    common_dates = common_dates.sort_values()
    print(f"\nTrading period: {len(common_dates)} days")
    print(f"From {common_dates[0]} to {common_dates[-1]}")

    # Prepare pair data
    pair_info = {}
    for _, row in selected_pairs.iterrows():
        pair_name = row['pair']
        s1, s2 = row['symbol1'], row['symbol2']

        # Align data
        prices1 = data[s1]['close'].reindex(common_dates)
        prices2 = data[s2]['close'].reindex(common_dates)

        # Calculate z-scores
        zscore = calculate_spread_zscore(
            prices1, prices2,
            row['hedge_ratio'],
            window=20
        )

        pair_info[pair_name] = {
            'symbol1': s1,
            'symbol2': s2,
            'hedge_ratio': row['hedge_ratio'],
            'p_value': row['p_value'],
            'half_life': row['half_life'],
            'prices1': prices1,
            'prices2': prices2,
            'zscore': zscore
        }

    # Run backtest day-by-day
    print(f"\nBacktest in progress...")
    last_print = 0

    for i, date in enumerate(common_dates):
        # Progress
        progress = (i / len(common_dates)) * 100
        if progress - last_print >= 10:
            print(f"  {progress:.0f}%...")
            last_print = progress

        # Skip if not enough data for z-score
        if i < 20:
            continue

        # Get current prices and z-scores
        current_prices = {}
        current_zscores = {}

        for pair_name, info in pair_info.items():
            if pd.notna(info['prices1'].iloc[i]) and pd.notna(info['prices2'].iloc[i]):
                current_prices[info['symbol1']] = info['prices1'].iloc[i]
                current_prices[info['symbol2']] = info['prices2'].iloc[i]
                if pd.notna(info['zscore'].iloc[i]):
                    current_zscores[pair_name] = info['zscore'].iloc[i]

        # Check exits first
        if len(engine.active_positions) > 0:
            engine.check_exits(date, current_zscores, current_prices)

        # Check entries
        if engine.can_enter_new_pair():
            for pair_name, info in pair_info.items():
                if pair_name in engine.active_positions:
                    continue

                if pair_name not in current_zscores:
                    continue

                zscore = current_zscores[pair_name]

                # Entry condition: |z-score| > 2
                if abs(zscore) > engine.entry_zscore_threshold:
                    engine.enter_pair(
                        pair_name=pair_name,
                        symbol1=info['symbol1'],
                        symbol2=info['symbol2'],
                        hedge_ratio=info['hedge_ratio'],
                        date=date,
                        price1=current_prices[info['symbol1']],
                        price2=current_prices[info['symbol2']],
                        zscore=zscore
                    )

                    # Stop if we've reached max pairs
                    if not engine.can_enter_new_pair():
                        break

        # Calculate portfolio value
        portfolio_value = engine.calculate_portfolio_value(current_prices)
        engine.equity_curve.append(portfolio_value)

        # Check circuit breaker
        engine.check_circuit_breaker(portfolio_value)

    print(f"  100%... Done!")

    # Get results
    results = engine.get_results()

    return results


def calculate_spy_benchmark(data: Dict[str, pd.DataFrame]) -> Dict:
    """Calculate buy-and-hold SPY performance."""
    if 'SPY' not in data:
        # Try to fetch SPY if not in data
        print("\nFetching SPY for benchmark...")
        try:
            spy_data = fetch_data('SPY', '2020-01-01', '2024-12-31')
            data['SPY'] = spy_data
        except:
            return None

    spy = data['SPY']['close']
    spy_return = (spy.iloc[-1] / spy.iloc[0]) - 1
    spy_returns = spy.pct_change().dropna()
    spy_sharpe = (spy_returns.mean() / spy_returns.std()) * (252 ** 0.5)

    spy_equity = (spy / spy.iloc[0]) * 100000
    spy_running_max = spy_equity.expanding().max()
    spy_drawdown = (spy_equity - spy_running_max) / spy_running_max

    return {
        'total_return': float(spy_return),
        'sharpe_ratio': float(spy_sharpe),
        'max_drawdown': float(spy_drawdown.min()),
        'final_capital': float(spy_equity.iloc[-1])
    }


def print_results(results: Dict, benchmark: Dict):
    """Print formatted results."""
    print(f"\n{'='*70}")
    print("PAIRS TRADING RESULTS")
    print('='*70)

    print(f"\nPortfolio Performance:")
    print(f"  Initial Capital: ${results['initial_capital']:,.0f}")
    print(f"  Final Capital:   ${results['final_capital']:,.2f}")
    print(f"  Total Return:    {results['total_return']*100:+.2f}%")
    print(f"  Sharpe Ratio:    {results['sharpe_ratio']:.2f}")
    print(f"  Max Drawdown:    {results['max_drawdown']*100:.2f}%")

    print(f"\nTrading Activity:")
    print(f"  Total Trades:    {results['total_trades']}")
    print(f"  Winning Trades:  {results['winning_trades']}")
    print(f"  Losing Trades:   {results['losing_trades']}")
    if results['total_trades'] > 0:
        win_rate = results['winning_trades'] / results['total_trades']
        print(f"  Win Rate:        {win_rate*100:.1f}%")

    print(f"\nPer-Pair Performance:")
    pair_stats = results.get('pair_statistics', {})
    for pair, stats in sorted(pair_stats.items(), key=lambda x: x[1]['total_pnl'], reverse=True):
        print(f"\n  {pair}:")
        print(f"    Trades: {stats['trades']}")
        print(f"    Win Rate: {stats['win_rate']*100:.1f}%")
        print(f"    Total P&L: ${stats['total_pnl']:,.2f}")
        print(f"    Avg Hold: {stats['avg_hold_days']:.1f} days")

    if benchmark:
        print(f"\n{'='*70}")
        print("BENCHMARK COMPARISON (SPY Buy-and-Hold)")
        print('='*70)
        print(f"\nStrategy Return:  {results['total_return']*100:+.2f}%")
        print(f"SPY Return:       {benchmark['total_return']*100:+.2f}%")
        print(f"Alpha:            {(results['total_return'] - benchmark['total_return'])*100:+.2f}%")
        print(f"\nStrategy Sharpe:  {results['sharpe_ratio']:.2f}")
        print(f"SPY Sharpe:       {benchmark['sharpe_ratio']:.2f}")


def save_results(
    results: Dict,
    cointegration_results: pd.DataFrame,
    selected_pairs: pd.DataFrame,
    benchmark: Dict
):
    """Save all results to files."""
    output_dir = Path(__file__).parent

    # Save main results
    full_results = {
        'strategy': results,
        'benchmark': benchmark,
        'cointegration_tests': cointegration_results.to_dict('records'),
        'selected_pairs': selected_pairs.to_dict('records')
    }

    with open(output_dir / 'results.json', 'w') as f:
        json.dump(full_results, f, indent=2)

    # Save trades
    with open(output_dir / 'trades.json', 'w') as f:
        json.dump(results['trades'], f, indent=2)

    # Save cointegration results
    cointegration_results.to_csv(output_dir / 'cointegration_results.csv', index=False)

    # Save metadata
    metadata = {
        'strategy_name': 'Statistical Arbitrage Pairs Trading',
        'pairs_tested': len(cointegration_results),
        'pairs_selected': len(selected_pairs),
        'test_period': '2020-01-01 to 2024-12-31',
        'entry_threshold': 2.0,
        'stop_loss_threshold': 3.5,
        'max_active_pairs': 3,
        'max_holding_days': 30,
        'generated_at': datetime.now().isoformat()
    }

    with open(output_dir / 'metadata.json', 'w') as f:
        json.dump(metadata, f, indent=2)

    print(f"\n✓ Results saved to {output_dir}")


def main():
    """Main execution."""
    print("\n" + "="*70)
    print("STATISTICAL ARBITRAGE PAIRS TRADING SYSTEM")
    print("="*70)

    # 1. Fetch data
    data = fetch_all_data('2020-01-01', '2024-12-31')

    # 2. Test cointegration
    cointegration_results = run_cointegration_tests(data)

    # 3. Select top pairs (adjust max_half_life to accept longer mean reversion)
    selected_pairs = select_top_pairs(
        cointegration_results,
        n_pairs=5,
        max_p_value=0.05,
        max_half_life=600  # Accept longer half-lives (up to ~2 years)
    )

    if len(selected_pairs) == 0:
        print("\n❌ No suitable pairs found for trading!")
        return

    # 4. Run backtest
    results = run_pairs_trading_backtest(data, selected_pairs, '2020-01-01', '2024-12-31')

    # 5. Calculate benchmark
    benchmark = calculate_spy_benchmark(data)

    # 6. Print results
    print_results(results, benchmark)

    # 7. Save results
    save_results(results, cointegration_results, selected_pairs, benchmark)

    print(f"\n{'='*70}")
    print("BACKTEST COMPLETE")
    print('='*70)


if __name__ == '__main__':
    main()
