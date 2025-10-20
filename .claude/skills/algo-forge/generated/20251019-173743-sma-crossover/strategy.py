"""
SMA Crossover Strategy for SPY

Classic momentum strategy using Simple Moving Average crossover.
- Fast SMA (50-day) and Slow SMA (200-day)
- Long when fast crosses above slow (golden cross)
- Short when fast crosses below slow (death cross)
"""

import sys
from pathlib import Path

# Add templates to path
templates_path = Path(__file__).parent.parent.parent / 'templates'
sys.path.insert(0, str(templates_path))

from base_strategy import BaseStrategy
import pandas as pd
import numpy as np
from typing import Dict, Any


class SMACrossoverStrategy(BaseStrategy):
    """
    Simple Moving Average Crossover Strategy.

    Strategy Logic:
    - Buy signal (1): Fast SMA crosses above Slow SMA
    - Sell signal (-1): Fast SMA crosses below Slow SMA
    - Hold (0): No crossover

    Parameters:
    - fast_period: Period for fast moving average (default: 50)
    - slow_period: Period for slow moving average (default: 200)
    """

    def __init__(self, fast_period: int = 50, slow_period: int = 200, **kwargs):
        super().__init__(
            name="SMA_Crossover",
            fast_period=fast_period,
            slow_period=slow_period,
            **kwargs
        )
        self.fast_period = fast_period
        self.slow_period = slow_period

    def generate_signals(self, data: pd.DataFrame) -> pd.Series:
        """
        Generate trading signals based on SMA crossover.

        Uses pre-computed SMAs from market-data skill if available,
        otherwise calculates them.
        """
        close = data['close']

        # Check if SMAs already computed (from market-data skill)
        fast_col = f'SMA_{self.fast_period}'
        slow_col = f'SMA_{self.slow_period}'

        if fast_col in data.columns and slow_col in data.columns:
            print(f"Using pre-computed {fast_col} and {slow_col}")
            fast_ma = data[fast_col]
            slow_ma = data[slow_col]
        else:
            print(f"Calculating {fast_col} and {slow_col}")
            fast_ma = close.rolling(window=self.fast_period).mean()
            slow_ma = close.rolling(window=self.slow_period).mean()

        # Generate signals based on crossover
        signals = pd.Series(0, index=data.index)

        # Long when fast > slow
        signals[fast_ma > slow_ma] = 1

        # Short when fast < slow
        signals[fast_ma < slow_ma] = -1

        # Track crossovers for analysis
        crossovers = (fast_ma > slow_ma).astype(int).diff()
        golden_crosses = (crossovers == 1).sum()  # Fast crosses above slow
        death_crosses = (crossovers == -1).sum()  # Fast crosses below slow

        print(f"\nSignal Summary:")
        print(f"  Golden Crosses (bullish): {golden_crosses}")
        print(f"  Death Crosses (bearish): {death_crosses}")
        print(f"  Long days: {(signals == 1).sum()}")
        print(f"  Short days: {(signals == -1).sum()}")
        print(f"  Flat days: {(signals == 0).sum()}")

        return signals

    def get_parameters(self) -> Dict[str, Any]:
        """Return strategy parameters."""
        return {
            'strategy': 'SMA_Crossover',
            'fast_period': self.fast_period,
            'slow_period': self.slow_period
        }


if __name__ == '__main__':
    # Quick test
    from backtest_harness import fetch_data

    print("Testing SMA Crossover Strategy on SPY...")

    # Fetch data with SMAs
    data = fetch_data(
        'SPY',
        '2020-01-01',
        '2023-12-31',
        indicators=['SMA_50', 'SMA_200']
    )

    # Create strategy
    strategy = SMACrossoverStrategy(fast_period=50, slow_period=200)

    # Generate signals
    signals = strategy.run(data)

    print(f"\nStrategy: {strategy}")
    print(f"Data shape: {data.shape}")
    print(f"Signals shape: {signals.shape}")
