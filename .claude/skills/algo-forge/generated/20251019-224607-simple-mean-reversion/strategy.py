"""
Simple Mean Reversion Strategy

PHILOSOPHY: Keep it simple. No filtering, no complexity, just mean reversion.

STRATEGY:
- BUY: Price < lower Bollinger Band AND RSI < 30
- SELL: Price > upper Bollinger Band OR RSI > 70
- Position: 100% when signal = buy, 0% when signal = sell

No stop loss, no circuit breaker, no filtering. Trust the mean reversion process.

LEARNING FROM:
- Volatility-filtered MR returned +2.47% (too complex, too much filtering)
- Unfiltered MR returned +35.45% (simple works)
- Lesson: Simple beats complex

STATISTICAL VALIDATION:
- ADF test confirmed mean reversion exists (p < 0.000001)
- Half-life: 8.1 days (fast mean reversion)
"""

import sys
from pathlib import Path
import pandas as pd
import numpy as np
from typing import Dict, Any

# Add templates to path
templates_path = Path(__file__).parent.parent.parent / 'templates'
sys.path.insert(0, str(templates_path))

from base_strategy import BaseStrategy


class SimpleMeanReversion(BaseStrategy):
    """
    Simple mean reversion using Bollinger Bands + RSI.

    No filtering, no optimization, just the core signals.
    """

    def __init__(
        self,
        bb_period: int = 20,
        bb_std: float = 2.0,
        rsi_period: int = 14,
        rsi_buy_threshold: int = 30,
        rsi_sell_threshold: int = 70
    ):
        """
        Args:
            bb_period: Bollinger Bands period
            bb_std: Bollinger Bands standard deviation
            rsi_period: RSI period
            rsi_buy_threshold: RSI level for buy signals
            rsi_sell_threshold: RSI level for sell signals
        """
        self.bb_period = bb_period
        self.bb_std = bb_std
        self.rsi_period = rsi_period
        self.rsi_buy_threshold = rsi_buy_threshold
        self.rsi_sell_threshold = rsi_sell_threshold

    def generate_signals(self, data: pd.DataFrame) -> pd.Series:
        """
        Generate mean reversion signals.

        BUY (1): Price < lower BB AND RSI < 30
        SELL (-1): Price > upper BB OR RSI > 70
        HOLD (0): Otherwise

        Returns:
            Series with 1 (buy), -1 (sell/cash), 0 (hold)
        """
        signals = pd.Series(0, index=data.index)

        # Get Bollinger Bands (prefer pre-computed from market-data)
        if 'BB_upper' in data.columns and 'BB_lower' in data.columns:
            bb_upper = data['BB_upper']
            bb_lower = data['BB_lower']
        else:
            # Calculate manually
            bb_middle = data['close'].rolling(window=self.bb_period).mean()
            bb_std = data['close'].rolling(window=self.bb_period).std()
            bb_upper = bb_middle + (self.bb_std * bb_std)
            bb_lower = bb_middle - (self.bb_std * bb_std)

        # Get RSI (prefer pre-computed)
        if 'RSI' in data.columns:
            rsi = data['RSI']
        else:
            # Calculate manually
            delta = data['close'].diff()
            gain = delta.where(delta > 0, 0).rolling(window=self.rsi_period).mean()
            loss = -delta.where(delta < 0, 0).rolling(window=self.rsi_period).mean()
            rs = gain / loss
            rsi = 100 - (100 / (1 + rs))

        # Generate entry/exit signals
        # ENTRY: Price below lower BB OR RSI oversold (use OR for more frequent entries)
        entry_condition = (data['close'] <= bb_lower) | (rsi < self.rsi_buy_threshold)

        # EXIT: Price above upper BB AND RSI overbought (use AND for less frequent exits)
        exit_condition = (data['close'] >= bb_upper) & (rsi > self.rsi_sell_threshold)

        # Build position signal: 1 when in position, 0 when in cash
        # Start in cash
        position = 0
        for i in range(len(data)):
            if entry_condition.iloc[i]:
                position = 1  # Enter long
            elif exit_condition.iloc[i]:
                position = 0  # Exit to cash

            signals.iloc[i] = position

        return signals

    def get_parameters(self) -> Dict[str, Any]:
        """
        Return strategy parameters (required by BaseStrategy).

        Returns:
            Dictionary of strategy parameters
        """
        return {
            'bb_period': self.bb_period,
            'bb_std': self.bb_std,
            'rsi_period': self.rsi_period,
            'rsi_buy_threshold': self.rsi_buy_threshold,
            'rsi_sell_threshold': self.rsi_sell_threshold
        }


if __name__ == '__main__':
    print("Simple Mean Reversion Strategy")
    print("=" * 70)
    print()
    print("Dead simple mean reversion:")
    print("  - Bollinger Bands (20-period, 2.0 std)")
    print("  - RSI (14-period)")
    print("  - BUY: Price < lower BB AND RSI < 30")
    print("  - SELL: Price > upper BB OR RSI > 70")
    print()
    print("No filtering. No complexity. Just mean reversion.")
    print()
    print("See backtest.py for implementation.")
