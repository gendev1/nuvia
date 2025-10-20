"""
Example Strategy with Statistical Validation

Demonstrates how to use statsmodels to validate strategy assumptions BEFORE trading.

Key concept: Don't just apply mean reversion blindly - TEST if the asset actually
mean reverts using statistical tests!

Requirements:
    pip install statsmodels
"""

import sys
from pathlib import Path
import pandas as pd
import numpy as np
from typing import Dict, Any
from statsmodels.tsa.stattools import adfuller, acf
from statsmodels.stats.diagnostic import acorr_ljungbox

# Add templates to path
templates_path = Path(__file__).parent.parent / 'templates'
sys.path.insert(0, str(templates_path))

from base_strategy import BaseStrategy


class StatisticallyValidatedStrategy(BaseStrategy):
    """
    Mean reversion strategy that VALIDATES statistical assumptions first.

    Key Learnings (from multi-regime strategy):
    - Mean reversion worked brilliantly (+$6,797) when conditions were right
    - But using it blindly in trending markets would have been disastrous
    - Solution: Test for mean reversion statistically BEFORE applying strategy

    Tests Performed:
    1. ADF Test (Augmented Dickey-Fuller) - Tests for stationarity/mean reversion
    2. ACF (Autocorrelation Function) - Tests for serial correlation
    3. Ljung-Box Test - Tests for randomness vs predictability

    Strategy:
    - If tests confirm mean reversion: Use BB + RSI strategy
    - If tests reject mean reversion: Use trend-following or stay flat
    """

    def __init__(
        self,
        lookback_period: int = 252,  # Days to test for mean reversion
        adf_pvalue_threshold: float = 0.05,
        min_autocorr: float = 0.3,
        **kwargs
    ):
        super().__init__(
            name="Statistical_MeanReversion",
            lookback_period=lookback_period,
            adf_pvalue_threshold=adf_pvalue_threshold,
            min_autocorr=min_autocorr,
            **kwargs
        )
        self.lookback_period = lookback_period
        self.adf_threshold = adf_pvalue_threshold
        self.min_autocorr = min_autocorr
        self.is_mean_reverting = False
        self.validation_results = {}

    def validate_mean_reversion(self, prices: pd.Series) -> bool:
        """
        Statistically validate if prices exhibit mean reversion.

        Uses multiple tests:
        1. ADF Test - Are prices stationary?
        2. Autocorrelation - Do prices mean revert to a value?
        3. Ljung-Box - Is there predictability?

        Returns:
            True if mean reversion is statistically validated, False otherwise
        """
        print("\n" + "=" * 70)
        print("STATISTICAL VALIDATION OF MEAN REVERSION")
        print("=" * 70)

        # Test 1: Augmented Dickey-Fuller (ADF) Test
        # Null hypothesis: Prices have a unit root (non-stationary, random walk)
        # If p-value < 0.05: Reject null = Stationary = Mean reverting!
        adf_result = adfuller(prices.dropna())
        adf_statistic = adf_result[0]
        adf_pvalue = adf_result[1]
        adf_critical = adf_result[4]

        print(f"\n1. ADF Test (Stationarity Test):")
        print(f"   ADF Statistic: {adf_statistic:.4f}")
        print(f"   P-value: {adf_pvalue:.4f}")
        print(f"   Critical values: {adf_critical}")

        is_stationary = adf_pvalue < self.adf_threshold

        if is_stationary:
            print(f"   ✅ PASS: Prices are stationary (p-value {adf_pvalue:.4f} < {self.adf_threshold})")
            print(f"   → Mean reversion is statistically valid")
        else:
            print(f"   ❌ FAIL: Prices appear to be random walk (p-value {adf_pvalue:.4f} >= {self.adf_threshold})")
            print(f"   → Mean reversion strategy NOT recommended")

        # Test 2: Autocorrelation Function (ACF)
        # Check if prices revert to mean (negative autocorrelation at lag 1)
        returns = prices.pct_change().dropna()
        acf_values = acf(returns, nlags=10, fft=False)

        print(f"\n2. Autocorrelation Analysis:")
        print(f"   ACF at lag 1: {acf_values[1]:.4f}")
        print(f"   ACF at lag 5: {acf_values[5]:.4f}")

        has_mean_reversion = acf_values[1] < -self.min_autocorr

        if has_mean_reversion:
            print(f"   ✅ PASS: Negative autocorrelation detected")
            print(f"   → Prices tend to reverse direction")
        else:
            print(f"   ⚠️  WARNING: Weak or no mean reversion signal")

        # Test 3: Ljung-Box Test
        # Tests if returns are independently distributed (random) or have structure
        lb_result = acorr_ljungbox(returns, lags=[10], return_df=True)
        lb_pvalue = lb_result['lb_pvalue'].iloc[0]

        print(f"\n3. Ljung-Box Test (Predictability):")
        print(f"   P-value: {lb_pvalue:.4f}")

        is_predictable = lb_pvalue < 0.05

        if is_predictable:
            print(f"   ✅ PASS: Returns show non-random structure (p < 0.05)")
            print(f"   → Strategy may have predictive power")
        else:
            print(f"   ❌ FAIL: Returns appear random (p >= 0.05)")
            print(f"   → Strategy unlikely to be profitable")

        # Overall decision
        print(f"\n" + "=" * 70)
        mean_reversion_validated = is_stationary and has_mean_reversion and is_predictable

        if mean_reversion_validated:
            print("✅ FINAL VERDICT: Mean reversion VALIDATED")
            print("   → Safe to use BB + RSI mean reversion strategy")
        else:
            print("❌ FINAL VERDICT: Mean reversion NOT validated")
            print("   → Recommend: Use trend-following or stay in cash")

        print("=" * 70 + "\n")

        # Store results
        self.validation_results = {
            'adf_statistic': float(adf_statistic),
            'adf_pvalue': float(adf_pvalue),
            'is_stationary': bool(is_stationary),
            'acf_lag1': float(acf_values[1]),
            'has_mean_reversion': bool(has_mean_reversion),
            'ljungbox_pvalue': float(lb_pvalue),
            'is_predictable': bool(is_predictable),
            'validated': bool(mean_reversion_validated)
        }

        return mean_reversion_validated

    def generate_signals(self, data: pd.DataFrame) -> pd.Series:
        """
        Generate signals ONLY if statistical validation passes.
        """
        # Validate mean reversion on recent data
        recent_prices = data['close'].iloc[-self.lookback_period:]
        self.is_mean_reverting = self.validate_mean_reversion(recent_prices)

        signals = pd.Series(0, index=data.index)

        if not self.is_mean_reverting:
            print("\n⚠️  WARNING: Statistical validation failed!")
            print("   Not generating mean reversion signals.")
            print("   Consider using a trend-following strategy instead.")
            print("   Or increase lookback period for more data.\n")
            return signals

        # Validation passed - safe to use mean reversion strategy
        print("\n✅ Proceeding with mean reversion strategy (validated)")

        # Use Bollinger Bands + RSI (proven profitable in multi-regime backtest)
        if 'BB_lower' in data.columns and 'BB_upper' in data.columns:
            bb_lower = data['BB_lower']
            bb_upper = data['BB_upper']
            rsi = data['RSI']

            # Buy at lower band with oversold RSI
            buy_mask = (data['close'] < bb_lower) & (rsi < 30)

            # Sell at upper band with overbought RSI
            sell_mask = (data['close'] > bb_upper) & (rsi > 70)

            signals[buy_mask] = 1
            signals[sell_mask] = -1

            print(f"Generated {(signals != 0).sum()} mean reversion signals")
        else:
            print("⚠️  ERROR: BB_lower, BB_upper, or RSI not in data")
            print("   Make sure to fetch data with indicators=['BBands', 'RSI']")

        return signals

    def get_parameters(self) -> Dict[str, Any]:
        """Return strategy parameters and validation results."""
        params = {
            'strategy': 'Statistical_MeanReversion',
            'lookback_period': self.lookback_period,
            'adf_threshold': self.adf_threshold,
            'min_autocorr': self.min_autocorr,
            'is_mean_reverting': self.is_mean_reverting
        }

        # Include validation results if available
        if self.validation_results:
            params['validation'] = self.validation_results

        return params


"""
IMPORTANT NOTES:

1. ADF Test Interpretation:
   - P-value < 0.05 → Stationary (mean-reverting) → Use mean reversion
   - P-value >= 0.05 → Random walk (trending) → Use trend-following

2. When to Re-validate:
   - Market regimes change over time
   - Re-run validation periodically (e.g., monthly)
   - Or use rolling validation window

3. Lessons from Multi-Regime Strategy:
   - Mean reversion worked when volatility was high (2020-2024)
   - ADF test would have confirmed this
   - In strong trends (low volatility), ADF test would have warned us!

4. Combining with Other Strategies:
   - If ADF test passes → Use mean reversion
   - If ADF test fails → Use trend-following
   - This is smarter than blind regime detection!

5. Other Statistical Tests to Consider:
   - Hurst exponent (< 0.5 = mean reverting, > 0.5 = trending)
   - Variance ratio test
   - KPSS test (complement to ADF)
   - Cointegration test (for pairs trading)
"""
