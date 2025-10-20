"""
Cointegration Analysis for Pairs Trading

Tests pairs of stocks for cointegration using the Engle-Granger test.
Calculates key metrics: p-value, half-life, hedge ratio.

Statistical arbitrage relies on mean-reverting spreads between cointegrated assets.

IMPORTANT LESSONS FROM REAL TESTING (2025-10-19):

1. **Most pairs DON'T work** - Only 11.8% (2/17) of tested sector pairs were cointegrated
   - AAPL-MSFT: NOT cointegrated (p=0.66)
   - JPM-BAC: NOT cointegrated (p=0.99)
   - Modern markets have arbitraged away obvious relationships

2. **Half-life is CRITICAL** - P-value < 0.05 is necessary but not sufficient
   - V-MA was cointegrated (p=0.0007) but lost money due to 533-day half-life
   - Recommend: Reject pairs with half-life > 180 days
   - Max holding period should be 0.5-1.0 × half-life

3. **Test 100+ pairs** - To find 5-10 suitable pairs, test large universe
   - Don't assume sector similarity = cointegration
   - Focus on commoditized sectors (utilities, ETFs, materials)
   - Avoid differentiated sectors (tech, healthcare, consumer)

4. **Validate regularly** - Cointegration can break down over time
   - Test monthly to detect regime changes
   - Exit immediately if p-value > 0.10 on retest

RECOMMENDED SELECTION CRITERIA:
- P-value < 0.05 (cointegration exists)
- Half-life: 5-90 days (fast mean reversion, not noise)
- Test period: 2-3 years minimum
- Monthly retesting for live trading

See knowledge/failures.md for detailed lessons from testing 20 real pairs.
"""

import pandas as pd
import numpy as np
from typing import Dict, List, Tuple, Any
from statsmodels.tsa.stattools import coint, adfuller
from statsmodels.regression.linear_model import OLS
import warnings
warnings.filterwarnings('ignore')


def test_cointegration(
    price1: pd.Series,
    price2: pd.Series,
    symbol1: str,
    symbol2: str
) -> Dict[str, Any]:
    """
    Test two price series for cointegration using Engle-Granger test.

    Args:
        price1: Price series for first asset
        price2: Price series for second asset
        symbol1: Symbol name for first asset
        symbol2: Symbol name for second asset

    Returns:
        Dictionary with cointegration test results:
        - cointegrated: bool
        - p_value: p-value from Engle-Granger test
        - t_stat: Test statistic
        - hedge_ratio: Optimal hedge ratio (beta from regression)
        - spread: The cointegration spread
        - half_life: Mean reversion half-life in days
        - spread_std: Standard deviation of spread
    """
    # Align series
    aligned = pd.DataFrame({
        symbol1: price1,
        symbol2: price2
    }).dropna()

    if len(aligned) < 30:
        return {
            'cointegrated': False,
            'p_value': 1.0,
            't_stat': 0.0,
            'hedge_ratio': 0.0,
            'half_life': np.inf,
            'spread_mean': 0.0,
            'spread_std': 0.0,
            'error': 'Insufficient data'
        }

    y = aligned[symbol1].values
    x = aligned[symbol2].values

    # Run Engle-Granger cointegration test
    try:
        t_stat, p_value, crit_values = coint(y, x)
    except Exception as e:
        return {
            'cointegrated': False,
            'p_value': 1.0,
            't_stat': 0.0,
            'hedge_ratio': 0.0,
            'half_life': np.inf,
            'spread_mean': 0.0,
            'spread_std': 0.0,
            'error': str(e)
        }

    # Calculate hedge ratio (beta from regression: y = alpha + beta*x)
    model = OLS(y, sm.add_constant(x))
    results = model.fit()
    hedge_ratio = results.params[1]

    # Calculate spread
    spread = y - hedge_ratio * x
    spread_mean = spread.mean()
    spread_std = spread.std()

    # Calculate half-life using AR(1) model
    half_life = calculate_half_life(spread)

    # Determine if cointegrated (p-value < 0.05)
    cointegrated = p_value < 0.05

    return {
        'cointegrated': cointegrated,
        'p_value': float(p_value),
        't_stat': float(t_stat),
        'hedge_ratio': float(hedge_ratio),
        'half_life': float(half_life),
        'spread_mean': float(spread_mean),
        'spread_std': float(spread_std),
        'spread': spread
    }


def calculate_half_life(spread: np.ndarray) -> float:
    """
    Calculate mean reversion half-life using AR(1) model.

    Half-life is the expected time for spread to revert halfway to mean.
    Shorter half-life = faster mean reversion = better for pairs trading.

    Args:
        spread: Spread time series

    Returns:
        Half-life in days (periods)
    """
    # Lag the spread
    spread_lag = np.roll(spread, 1)
    spread_lag[0] = spread_lag[1]  # Handle first element

    # Change in spread
    spread_delta = spread - spread_lag

    # Regression: delta_spread = lambda * spread_lag + error
    # lambda < 0 indicates mean reversion
    try:
        model = OLS(spread_delta[1:], spread_lag[1:])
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


def test_all_pairs(
    data: Dict[str, pd.DataFrame],
    pairs: List[Tuple[str, str]]
) -> pd.DataFrame:
    """
    Test all pairs for cointegration and rank by p-value.

    Args:
        data: Dictionary of {symbol: DataFrame with 'close' column}
        pairs: List of (symbol1, symbol2) tuples to test

    Returns:
        DataFrame with cointegration test results, sorted by p-value
    """
    results = []

    print(f"\n{'='*70}")
    print(f"TESTING {len(pairs)} PAIRS FOR COINTEGRATION")
    print('='*70)

    for i, (sym1, sym2) in enumerate(pairs, 1):
        print(f"\n[{i}/{len(pairs)}] Testing {sym1}-{sym2}...", end=' ')

        if sym1 not in data or sym2 not in data:
            print(f"❌ Missing data")
            continue

        price1 = data[sym1]['close']
        price2 = data[sym2]['close']

        result = test_cointegration(price1, price2, sym1, sym2)

        result['pair'] = f"{sym1}-{sym2}"
        result['symbol1'] = sym1
        result['symbol2'] = sym2

        # Don't include spread in DataFrame (too large)
        spread = result.pop('spread', None)

        results.append(result)

        # Print result
        if result['cointegrated']:
            print(f"✓ Cointegrated (p={result['p_value']:.4f}, half-life={result['half_life']:.1f}d)")
        else:
            print(f"✗ Not cointegrated (p={result['p_value']:.4f})")

    # Create DataFrame and sort by p-value
    df = pd.DataFrame(results)
    df = df.sort_values('p_value')

    return df


def select_top_pairs(
    cointegration_results: pd.DataFrame,
    n_pairs: int = 5,
    max_p_value: float = 0.05,
    max_half_life: float = 60
) -> pd.DataFrame:
    """
    Select top N cointegrated pairs based on p-value and half-life.

    Args:
        cointegration_results: DataFrame from test_all_pairs()
        n_pairs: Number of pairs to select
        max_p_value: Maximum acceptable p-value (default 0.05)
        max_half_life: Maximum acceptable half-life in days (default 60)

    Returns:
        DataFrame with selected pairs
    """
    # Filter by criteria
    valid = cointegration_results[
        (cointegration_results['cointegrated'] == True) &
        (cointegration_results['p_value'] <= max_p_value) &
        (cointegration_results['half_life'] <= max_half_life)
    ]

    # Select top N by p-value
    selected = valid.head(n_pairs)

    print(f"\n{'='*70}")
    print(f"SELECTED TOP {len(selected)} PAIRS")
    print('='*70)

    if len(selected) == 0:
        print("⚠️  No pairs meet cointegration criteria!")
        return selected

    for i, row in selected.iterrows():
        print(f"\n{row['pair']}:")
        print(f"  P-value: {row['p_value']:.6f}")
        print(f"  Half-life: {row['half_life']:.1f} days")
        print(f"  Hedge ratio: {row['hedge_ratio']:.4f}")
        print(f"  Spread σ: {row['spread_std']:.4f}")

    return selected


# Import statsmodels add_constant
import statsmodels.api as sm


def calculate_spread_zscore(
    price1: pd.Series,
    price2: pd.Series,
    hedge_ratio: float,
    window: int = 20
) -> pd.Series:
    """
    Calculate rolling z-score of the spread.

    Args:
        price1: Price series for asset 1
        price2: Price series for asset 2
        hedge_ratio: Hedge ratio from cointegration test
        window: Rolling window for z-score calculation

    Returns:
        Series of z-scores
    """
    # Calculate spread
    spread = price1 - hedge_ratio * price2

    # Calculate rolling z-score
    spread_mean = spread.rolling(window=window).mean()
    spread_std = spread.rolling(window=window).std()

    zscore = (spread - spread_mean) / spread_std

    return zscore


def print_cointegration_summary(results: pd.DataFrame):
    """Print summary statistics of cointegration tests."""
    print(f"\n{'='*70}")
    print("COINTEGRATION SUMMARY")
    print('='*70)

    total = len(results)
    cointegrated = results['cointegrated'].sum()
    not_cointegrated = total - cointegrated

    print(f"\nTotal pairs tested: {total}")
    print(f"Cointegrated pairs: {cointegrated} ({cointegrated/total*100:.1f}%)")
    print(f"Not cointegrated: {not_cointegrated} ({not_cointegrated/total*100:.1f}%)")

    if cointegrated > 0:
        coint_pairs = results[results['cointegrated']]
        print(f"\nCointegrated Pairs Statistics:")
        print(f"  Avg p-value: {coint_pairs['p_value'].mean():.4f}")
        print(f"  Min p-value: {coint_pairs['p_value'].min():.4f}")
        print(f"  Avg half-life: {coint_pairs['half_life'].mean():.1f} days")
        print(f"  Min half-life: {coint_pairs['half_life'].min():.1f} days")
        print(f"  Max half-life: {coint_pairs['half_life'].max():.1f} days")

    print(f"\nTop 5 Pairs by P-Value:")
    print(results.head(5)[['pair', 'cointegrated', 'p_value', 'half_life']].to_string(index=False))


if __name__ == '__main__':
    """Example usage of cointegration analysis."""
    print("Cointegration Analysis Module")
    print("=" * 70)
    print()
    print("This module provides cointegration testing for pairs trading:")
    print("  - Engle-Granger cointegration test")
    print("  - Half-life calculation (Ornstein-Uhlenbeck process)")
    print("  - Hedge ratio estimation")
    print("  - Z-score calculation for trading signals")
    print()
    print("See generated pairs trading strategies for usage examples.")
