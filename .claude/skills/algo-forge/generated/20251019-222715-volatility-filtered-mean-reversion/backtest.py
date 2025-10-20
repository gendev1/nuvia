"""
Backtest for Volatility-Filtered Mean Reversion Strategy

Includes statistical validation:
1. ADF test to confirm mean reversion exists
2. Half-life calculation to estimate mean reversion speed
3. Regime analysis to verify high volatility = mean reversion behavior

Deliverables:
- Volatility regime classification over time
- Performance in HIGH VOL vs LOW VOL regimes separately
- Comparison: This strategy vs always-trading mean reversion vs buy-and-hold
- Statistical tests for significance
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

from strategy import VolatilityFilteredMeanReversion, calculate_performance_by_regime
from backtest_harness import fetch_data, BacktestEngine

# Statistical testing
try:
    from statsmodels.tsa.stattools import adfuller
    from statsmodels.regression.linear_model import OLS
    import statsmodels.api as sm
    HAS_STATSMODELS = True
except ImportError:
    print("⚠️  statsmodels not available - skipping statistical validation")
    HAS_STATSMODELS = False


def adf_test(series: pd.Series, name: str = "Series") -> Dict[str, Any]:
    """
    Augmented Dickey-Fuller test for stationarity/mean reversion.

    Null hypothesis: Series has a unit root (non-stationary, no mean reversion)
    Alternative: Series is stationary (mean reverting)

    Args:
        series: Time series to test
        name: Name for display

    Returns:
        Dictionary with test results
    """
    if not HAS_STATSMODELS:
        return {'error': 'statsmodels not available'}

    # Remove NaN values
    series_clean = series.dropna()

    if len(series_clean) < 30:
        return {'error': 'Insufficient data for ADF test'}

    # Run ADF test
    result = adfuller(series_clean, autolag='AIC')

    adf_stat = result[0]
    p_value = result[1]
    critical_values = result[4]

    # Interpret results
    is_stationary = p_value < 0.05

    print(f"\n{'='*70}")
    print(f"ADF TEST: {name}")
    print('='*70)
    print(f"ADF Statistic: {adf_stat:.6f}")
    print(f"P-value: {p_value:.6f}")
    print(f"Critical Values:")
    for key, value in critical_values.items():
        print(f"  {key}: {value:.4f}")

    if is_stationary:
        print(f"\n✓ Result: STATIONARY (p={p_value:.6f} < 0.05)")
        print("  → Mean reversion is statistically confirmed")
    else:
        print(f"\n✗ Result: NON-STATIONARY (p={p_value:.6f} >= 0.05)")
        print("  → No evidence of mean reversion")

    return {
        'adf_statistic': float(adf_stat),
        'p_value': float(p_value),
        'critical_values': {k: float(v) for k, v in critical_values.items()},
        'is_stationary': bool(is_stationary)
    }


def calculate_half_life(series: pd.Series) -> float:
    """
    Calculate mean reversion half-life using AR(1) model.

    Half-life is the expected time for series to revert halfway to its mean.
    Shorter half-life = faster mean reversion.

    Args:
        series: Price or spread series

    Returns:
        Half-life in days (periods)
    """
    if not HAS_STATSMODELS:
        return np.inf

    series_clean = series.dropna()

    if len(series_clean) < 30:
        return np.inf

    # Lag the series
    series_lag = np.roll(series_clean, 1)
    series_lag[0] = series_lag[1]

    # Change in series
    series_delta = series_clean - series_lag

    # Regression: delta = lambda * lag + error
    try:
        model = OLS(series_delta[1:], series_lag[1:])
        results = model.fit()
        lambda_param = results.params[0]

        if lambda_param >= 0:
            # No mean reversion
            return np.inf

        # Half-life = -ln(2) / lambda
        half_life = -np.log(2) / lambda_param
        return half_life if half_life > 0 else np.inf

    except:
        return np.inf


def validate_mean_reversion(data: pd.DataFrame) -> Dict[str, Any]:
    """
    Statistical validation of mean reversion properties.

    Tests:
    1. ADF test on returns (should be stationary)
    2. ADF test on price deviations from MA (should be stationary)
    3. Half-life calculation (should be reasonable, e.g., < 90 days)

    Args:
        data: Price data

    Returns:
        Dictionary with validation results
    """
    print(f"\n{'='*70}")
    print("STATISTICAL VALIDATION OF MEAN REVERSION")
    print('='*70)

    validation = {}

    # Test 1: Returns stationarity
    returns = data['close'].pct_change().dropna()
    validation['returns_adf'] = adf_test(returns, "Returns")

    # Test 2: Price deviations from 20-day MA
    ma_20 = data['close'].rolling(window=20).mean()
    deviations = (data['close'] - ma_20).dropna()
    validation['deviation_adf'] = adf_test(deviations, "Price Deviation from 20-day MA")

    # Test 3: Half-life
    print(f"\n{'='*70}")
    print("HALF-LIFE CALCULATION")
    print('='*70)

    half_life = calculate_half_life(deviations)

    if np.isfinite(half_life):
        print(f"Half-life: {half_life:.1f} days")
        if half_life < 30:
            print("✓ Fast mean reversion (<30 days) - excellent for trading")
        elif half_life < 90:
            print("✓ Moderate mean reversion (<90 days) - suitable for trading")
        else:
            print("⚠️  Slow mean reversion (>90 days) - may be challenging")
    else:
        print("✗ Half-life: Infinite (no mean reversion detected)")

    validation['half_life'] = float(half_life) if np.isfinite(half_life) else None

    return validation


def compare_strategies(
    data: pd.DataFrame,
    filtered_signals: pd.Series,
    unfiltered_signals: pd.Series,
    spy_returns: pd.Series,
    initial_capital: float = 100000
) -> Dict[str, Any]:
    """
    Compare three strategies:
    1. Volatility-filtered mean reversion (our strategy)
    2. Always-trading mean reversion (no filtering)
    3. Buy-and-hold SPY

    Args:
        data: Price data
        filtered_signals: Signals with volatility filtering
        unfiltered_signals: Signals without filtering
        spy_returns: SPY returns for benchmark
        initial_capital: Starting capital

    Returns:
        Comparison results
    """
    print(f"\n{'='*70}")
    print("STRATEGY COMPARISON")
    print('='*70)

    returns = data['close'].pct_change()

    # Strategy 1: Volatility-filtered
    filtered_returns = filtered_signals.shift(1) * returns
    filtered_equity = initial_capital * (1 + filtered_returns).cumprod()
    filtered_final = filtered_equity.iloc[-1] if len(filtered_equity) > 0 else initial_capital
    filtered_return = (filtered_final / initial_capital - 1) * 100

    # Strategy 2: Always-trading mean reversion
    unfiltered_returns = unfiltered_signals.shift(1) * returns
    unfiltered_equity = initial_capital * (1 + unfiltered_returns).cumprod()
    unfiltered_final = unfiltered_equity.iloc[-1] if len(unfiltered_equity) > 0 else initial_capital
    unfiltered_return = (unfiltered_final / initial_capital - 1) * 100

    # Strategy 3: Buy-and-hold SPY
    spy_equity = initial_capital * (1 + spy_returns).cumprod()
    spy_final = spy_equity.iloc[-1] if len(spy_equity) > 0 else initial_capital
    spy_return = (spy_final / initial_capital - 1) * 100

    # Calculate Sharpe ratios
    def calc_sharpe(ret_series):
        if len(ret_series) == 0 or ret_series.std() == 0:
            return 0.0
        return (ret_series.mean() / ret_series.std()) * np.sqrt(252)

    filtered_sharpe = calc_sharpe(filtered_returns.dropna())
    unfiltered_sharpe = calc_sharpe(unfiltered_returns.dropna())
    spy_sharpe = calc_sharpe(spy_returns.dropna())

    print(f"\n1. Volatility-Filtered Mean Reversion:")
    print(f"   Return: {filtered_return:+.2f}%")
    print(f"   Sharpe: {filtered_sharpe:.2f}")

    print(f"\n2. Always-Trading Mean Reversion (no filter):")
    print(f"   Return: {unfiltered_return:+.2f}%")
    print(f"   Sharpe: {unfiltered_sharpe:.2f}")

    print(f"\n3. Buy-and-Hold SPY:")
    print(f"   Return: {spy_return:+.2f}%")
    print(f"   Sharpe: {spy_sharpe:.2f}")

    # Calculate improvement from filtering
    improvement = filtered_return - unfiltered_return
    print(f"\n{'='*70}")
    print(f"FILTERING IMPACT:")
    print(f"  Return improvement: {improvement:+.2f}%")
    print(f"  Sharpe improvement: {filtered_sharpe - unfiltered_sharpe:+.2f}")

    if improvement > 0:
        print(f"  ✓ Volatility filtering IMPROVED performance")
    else:
        print(f"  ✗ Volatility filtering HURT performance")

    return {
        'filtered': {
            'final_capital': float(filtered_final),
            'total_return': float(filtered_return),
            'sharpe_ratio': float(filtered_sharpe)
        },
        'unfiltered': {
            'final_capital': float(unfiltered_final),
            'total_return': float(unfiltered_return),
            'sharpe_ratio': float(unfiltered_sharpe)
        },
        'buy_hold': {
            'final_capital': float(spy_final),
            'total_return': float(spy_return),
            'sharpe_ratio': float(spy_sharpe)
        },
        'improvement': {
            'return_diff': float(improvement),
            'sharpe_diff': float(filtered_sharpe - unfiltered_sharpe)
        }
    }


def main():
    """Run backtest with comprehensive analysis."""
    print("="*70)
    print("VOLATILITY-FILTERED MEAN REVERSION BACKTEST")
    print("="*70)
    print()

    # Configuration
    symbol = 'SPY'
    start_date = '2020-01-01'
    end_date = '2024-12-31'
    initial_capital = 100000

    # Fetch data with indicators
    print(f"Fetching {symbol} data from {start_date} to {end_date}...")
    data = fetch_data(
        symbol=symbol,
        start=start_date,
        end=end_date,
        indicators=['BBands', 'RSI']
    )

    print(f"✓ Loaded {len(data)} days of data")

    # Phase 1: Statistical Validation
    validation_results = validate_mean_reversion(data)

    # Phase 2: Generate Signals
    print(f"\n{'='*70}")
    print("GENERATING SIGNALS")
    print('='*70)

    # Filtered strategy (with volatility regime)
    strategy = VolatilityFilteredMeanReversion()
    filtered_signals = strategy.generate_signals(data)

    # Unfiltered strategy (always trading mean reversion)
    unfiltered_strategy = VolatilityFilteredMeanReversion()
    unfiltered_signals = unfiltered_strategy.generate_mean_reversion_signals(data)

    # Get regime stats
    regime_stats = strategy.get_regime_stats()
    print(f"\nVolatility Regime Classification:")
    print(f"  HIGH VOL: {regime_stats['high_vol_days']} days ({regime_stats['high_vol_pct']:.1f}%)")
    print(f"  LOW VOL:  {regime_stats['low_vol_days']} days ({regime_stats['low_vol_pct']:.1f}%)")

    # Phase 3: Run Backtest
    print(f"\n{'='*70}")
    print("RUNNING BACKTEST")
    print('='*70)

    # Run backtest with BacktestEngine
    engine = BacktestEngine(
        initial_capital=initial_capital,
        position_size=1.0,
        commission=0.001
    )

    backtest_results = engine.run(data, filtered_signals)

    # Calculate additional metrics
    if len(engine.returns) > 0:
        returns_clean = engine.returns.dropna()
        if len(returns_clean) > 0 and returns_clean.std() > 0:
            sharpe_ratio = (returns_clean.mean() / returns_clean.std()) * np.sqrt(252)
            backtest_results['sharpe_ratio'] = sharpe_ratio
        else:
            backtest_results['sharpe_ratio'] = 0.0

        # Calculate max drawdown
        equity_series = pd.Series(backtest_results['equity_curve'])
        running_max = equity_series.expanding().max()
        drawdown = (equity_series - running_max) / running_max
        backtest_results['max_drawdown'] = float(drawdown.min())
    else:
        backtest_results['sharpe_ratio'] = 0.0
        backtest_results['max_drawdown'] = 0.0

    print(f"\n✓ Backtest completed")
    print(f"  Final Capital: ${backtest_results['final_capital']:,.2f}")
    print(f"  Total Return: {backtest_results['total_return']*100:+.2f}%")
    print(f"  Sharpe Ratio: {backtest_results.get('sharpe_ratio', 0):.2f}")
    print(f"  Max Drawdown: {backtest_results.get('max_drawdown', 0)*100:.2f}%")
    print(f"  Total Trades: {backtest_results.get('total_trades', 0)}")

    # Phase 4: Compare Strategies
    spy_returns = data['close'].pct_change().fillna(0)
    comparison = compare_strategies(
        data=data,
        filtered_signals=filtered_signals,
        unfiltered_signals=unfiltered_signals,
        spy_returns=spy_returns,
        initial_capital=initial_capital
    )

    # Phase 5: Regime Performance Analysis
    print(f"\n{'='*70}")
    print("PERFORMANCE BY VOLATILITY REGIME")
    print('='*70)

    regime_performance = calculate_performance_by_regime(
        data=data,
        signals=filtered_signals,
        regime=strategy.regime_history,
        initial_capital=initial_capital
    )

    print(f"\nHIGH VOL Regime:")
    print(f"  Days: {regime_performance['high_vol_regime']['num_days']}")
    print(f"  Return: {regime_performance['high_vol_regime']['total_return']:+.2f}%")
    print(f"  Sharpe: {regime_performance['high_vol_regime']['sharpe_ratio']:.2f}")

    print(f"\nLOW VOL Regime:")
    print(f"  Days: {regime_performance['low_vol_regime']['num_days']}")
    print(f"  Return: {regime_performance['low_vol_regime']['total_return']:+.2f}%")
    print(f"  Sharpe: {regime_performance['low_vol_regime']['sharpe_ratio']:.2f}")

    # Save results
    results = {
        'strategy': backtest_results,
        'validation': validation_results,
        'regime_stats': regime_stats,
        'comparison': comparison,
        'regime_performance': regime_performance,
        'metadata': {
            'symbol': symbol,
            'start_date': start_date,
            'end_date': end_date,
            'initial_capital': initial_capital,
            'generated_at': datetime.now().isoformat()
        }
    }

    # Convert to JSON-serializable format
    def make_serializable(obj):
        """Convert numpy/pandas types to JSON-serializable types."""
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
        elif isinstance(obj, pd.Series):
            return obj.tolist()
        else:
            return obj

    serializable_results = make_serializable(results)

    output_file = script_dir / 'results.json'
    with open(output_file, 'w') as f:
        json.dump(serializable_results, f, indent=2)

    print(f"\n{'='*70}")
    print(f"✓ Results saved to: {output_file}")
    print('='*70)

    return results


if __name__ == '__main__':
    main()
