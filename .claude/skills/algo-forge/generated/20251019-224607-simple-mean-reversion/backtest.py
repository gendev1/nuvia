"""
Backtest for Simple Mean Reversion Strategy

Validates mean reversion exists, then tests the simple BB + RSI strategy.

Expected result: ~35% return (from previous unfiltered test)
Success criteria: Sharpe > 1.0, Return > 25%
"""

import sys
from pathlib import Path
import pandas as pd
import numpy as np
import json
from datetime import datetime
from typing import Dict, Any
import warnings
warnings.filterwarnings('ignore')

# Add paths
script_dir = Path(__file__).parent
templates_path = script_dir.parent.parent / 'templates'
sys.path.insert(0, str(templates_path))

from strategy import SimpleMeanReversion
from backtest_harness import fetch_data, BacktestEngine

# Statistical testing
try:
    from statsmodels.tsa.stattools import adfuller
    from statsmodels.regression.linear_model import OLS
    HAS_STATSMODELS = True
except ImportError:
    print("⚠️  statsmodels not available - skipping statistical validation")
    HAS_STATSMODELS = False


def validate_mean_reversion(data: pd.DataFrame) -> Dict[str, Any]:
    """
    Validate that mean reversion exists before trading.

    Tests:
    1. ADF test on returns (should be stationary)
    2. ADF test on price deviations from MA (should be stationary)
    3. Half-life calculation (should be < 60 days)

    Returns:
        Dictionary with validation results
    """
    if not HAS_STATSMODELS:
        return {'error': 'statsmodels not available'}

    print(f"\n{'='*70}")
    print("STATISTICAL VALIDATION")
    print('='*70)

    validation = {}

    # Test 1: Returns stationarity
    returns = data['close'].pct_change().dropna()
    result_returns = adfuller(returns, autolag='AIC')

    print(f"\nADF Test - Returns:")
    print(f"  Statistic: {result_returns[0]:.6f}")
    print(f"  P-value: {result_returns[1]:.6f}")

    if result_returns[1] < 0.05:
        print(f"  ✓ STATIONARY (mean reversion confirmed)")
    else:
        print(f"  ✗ NON-STATIONARY (no mean reversion)")

    validation['returns_adf'] = {
        'adf_statistic': float(result_returns[0]),
        'p_value': float(result_returns[1]),
        'is_stationary': bool(result_returns[1] < 0.05)
    }

    # Test 2: Price deviations
    ma_20 = data['close'].rolling(window=20).mean()
    deviations = (data['close'] - ma_20).dropna()
    result_dev = adfuller(deviations, autolag='AIC')

    print(f"\nADF Test - Deviations from 20-day MA:")
    print(f"  Statistic: {result_dev[0]:.6f}")
    print(f"  P-value: {result_dev[1]:.6f}")

    if result_dev[1] < 0.05:
        print(f"  ✓ STATIONARY (mean reversion confirmed)")
    else:
        print(f"  ✗ NON-STATIONARY (no mean reversion)")

    validation['deviation_adf'] = {
        'adf_statistic': float(result_dev[0]),
        'p_value': float(result_dev[1]),
        'is_stationary': bool(result_dev[1] < 0.05)
    }

    # Test 3: Half-life
    series_lag = np.roll(deviations, 1)
    series_lag[0] = series_lag[1]
    series_delta = deviations - series_lag

    try:
        model = OLS(series_delta[1:], series_lag[1:])
        results = model.fit()
        lambda_param = results.params[0]

        if lambda_param >= 0:
            half_life = np.inf
        else:
            half_life = -np.log(2) / lambda_param

        print(f"\nHalf-Life:")
        print(f"  {half_life:.1f} days")

        if half_life < 30:
            print(f"  ✓ Fast mean reversion (< 30 days)")
        elif half_life < 60:
            print(f"  ✓ Moderate mean reversion (< 60 days)")
        else:
            print(f"  ⚠️  Slow mean reversion (> 60 days)")

        validation['half_life'] = float(half_life) if np.isfinite(half_life) else None

    except:
        validation['half_life'] = None

    return validation


def main():
    """Run simple mean reversion backtest."""
    print("="*70)
    print("SIMPLE MEAN REVERSION BACKTEST")
    print("="*70)
    print()
    print("Philosophy: Keep it simple. No filtering, just mean reversion.")
    print()

    # Configuration
    symbol = 'SPY'
    start_date = '2020-01-01'
    end_date = '2024-12-31'
    initial_capital = 100000

    # Fetch data
    print(f"Fetching {symbol} data from {start_date} to {end_date}...")
    data = fetch_data(
        symbol=symbol,
        start=start_date,
        end=end_date,
        indicators=['BBands', 'RSI']
    )

    print(f"✓ Loaded {len(data)} days of data\n")

    # Phase 1: Statistical Validation
    validation = validate_mean_reversion(data)

    if not validation.get('returns_adf', {}).get('is_stationary') or \
       not validation.get('deviation_adf', {}).get('is_stationary'):
        print("\n⚠️  WARNING: Mean reversion not confirmed. Proceeding anyway...")

    if validation.get('half_life') and validation['half_life'] > 60:
        print(f"\n⚠️  WARNING: Slow mean reversion (half-life {validation['half_life']:.1f} days)")

    # Phase 2: Generate Signals
    print(f"\n{'='*70}")
    print("GENERATING SIGNALS")
    print('='*70)

    strategy = SimpleMeanReversion()
    signals = strategy.generate_signals(data)

    # Count signals
    buy_signals = (signals == 1).sum()
    sell_signals = (signals == -1).sum()
    hold_signals = (signals == 0).sum()

    print(f"\nSignal Distribution:")
    print(f"  Buy (1):  {buy_signals} ({buy_signals/len(signals)*100:.1f}%)")
    print(f"  Sell (-1): {sell_signals} ({sell_signals/len(signals)*100:.1f}%)")
    print(f"  Hold (0):  {hold_signals} ({hold_signals/len(signals)*100:.1f}%)")

    # Phase 3: Run Backtest
    print(f"\n{'='*70}")
    print("RUNNING BACKTEST")
    print('='*70)

    engine = BacktestEngine(
        initial_capital=initial_capital,
        position_size=1.0,
        commission=0.001
    )

    results = engine.run(data, signals)

    # Calculate metrics
    if len(engine.returns) > 0:
        returns_clean = engine.returns.dropna()
        if len(returns_clean) > 0 and returns_clean.std() > 0:
            sharpe = (returns_clean.mean() / returns_clean.std()) * np.sqrt(252)
            results['sharpe_ratio'] = sharpe
        else:
            results['sharpe_ratio'] = 0.0

        # Max drawdown
        equity_series = pd.Series(results['equity_curve'])
        running_max = equity_series.expanding().max()
        drawdown = (equity_series - running_max) / running_max
        results['max_drawdown'] = float(drawdown.min())
    else:
        results['sharpe_ratio'] = 0.0
        results['max_drawdown'] = 0.0

    print(f"\n✓ Backtest completed")
    print(f"  Final Capital: ${results['final_capital']:,.2f}")
    print(f"  Total Return: {results['total_return']*100:+.2f}%")
    print(f"  Sharpe Ratio: {results['sharpe_ratio']:.2f}")
    print(f"  Max Drawdown: {results['max_drawdown']*100:.2f}%")
    print(f"  Total Trades: {results['total_trades']}")

    # Phase 4: Compare to Buy-and-Hold
    print(f"\n{'='*70}")
    print("COMPARISON TO BUY-AND-HOLD")
    print('='*70)

    spy_returns = data['close'].pct_change().fillna(0)
    spy_equity = initial_capital * (1 + spy_returns).cumprod()
    spy_final = spy_equity.iloc[-1]
    spy_return = (spy_final / initial_capital - 1) * 100

    spy_returns_clean = spy_returns.dropna()
    if len(spy_returns_clean) > 0 and spy_returns_clean.std() > 0:
        spy_sharpe = (spy_returns_clean.mean() / spy_returns_clean.std()) * np.sqrt(252)
    else:
        spy_sharpe = 0.0

    spy_drawdown = (spy_equity - spy_equity.expanding().max()) / spy_equity.expanding().max()
    spy_max_dd = spy_drawdown.min()

    print(f"\nMean Reversion Strategy:")
    print(f"  Return: {results['total_return']*100:+.2f}%")
    print(f"  Sharpe: {results['sharpe_ratio']:.2f}")
    print(f"  Max DD: {results['max_drawdown']*100:.2f}%")

    print(f"\nBuy-and-Hold SPY:")
    print(f"  Return: {spy_return:+.2f}%")
    print(f"  Sharpe: {spy_sharpe:.2f}")
    print(f"  Max DD: {spy_max_dd*100:.2f}%")

    alpha = results['total_return']*100 - spy_return
    print(f"\nAlpha: {alpha:+.2f}%")

    if results['sharpe_ratio'] > spy_sharpe:
        print("✓ Strategy has better risk-adjusted returns")
    else:
        print("✗ Buy-and-hold has better risk-adjusted returns")

    # Phase 5: Promotion Evaluation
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

    if results['total_return']*100 > 25:
        print(f"✓ Total return {results['total_return']*100:.2f}% > 25%")
        reasons.append("Good total return")
    else:
        print(f"✗ Total return {results['total_return']*100:.2f}% <= 25%")

    if results['total_trades'] > 30:
        print(f"✓ Total trades {results['total_trades']} > 30 (statistical significance)")
        reasons.append("Sufficient trades")
    else:
        print(f"✗ Total trades {results['total_trades']} <= 30")

    if results['max_drawdown'] > -0.20:
        print(f"✓ Max drawdown {results['max_drawdown']*100:.2f}% > -20%")
        reasons.append("Acceptable drawdown")
    else:
        print(f"⚠️  Max drawdown {results['max_drawdown']*100:.2f}% <= -20%")

    promote = (
        results['sharpe_ratio'] > 1.0 and
        results['total_return']*100 > 25 and
        results['total_trades'] > 30
    )

    if promote:
        print(f"\n🎉 STRATEGY QUALIFIES FOR PROMOTION")
        print(f"   Reasons: {', '.join(reasons)}")
    else:
        print(f"\n❌ Strategy does NOT qualify for promotion")

    # Save results
    output = {
        'strategy': results,
        'validation': validation,
        'benchmark': {
            'final_capital': float(spy_final),
            'total_return': float(spy_return),
            'sharpe_ratio': float(spy_sharpe),
            'max_drawdown': float(spy_max_dd)
        },
        'comparison': {
            'alpha': float(alpha),
            'outperformed': bool(results['total_return']*100 > spy_return)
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

    # Make JSON serializable
    def make_serializable(obj):
        if isinstance(obj, dict):
            return {str(k): make_serializable(v) for k, v in obj.items()}
        elif isinstance(obj, list):
            return [make_serializable(item) for item in obj]
        elif isinstance(obj, (bool, np.bool_)):
            return bool(obj)
        elif isinstance(obj, (np.integer, np.int64, np.int32)):
            return int(obj)
        elif isinstance(obj, (np.floating, np.float64, np.float32)):
            return float(obj)
        elif isinstance(obj, np.ndarray):
            return obj.tolist()
        elif isinstance(obj, (pd.Timestamp, datetime)):
            return str(obj)
        elif isinstance(obj, pd.Series):
            return obj.tolist()
        else:
            return obj

    output_serializable = make_serializable(output)

    output_file = script_dir / 'results.json'
    with open(output_file, 'w') as f:
        json.dump(output_serializable, f, indent=2)

    print(f"\n{'='*70}")
    print(f"✓ Results saved to: {output_file}")
    print('='*70)

    return output


if __name__ == '__main__':
    main()
