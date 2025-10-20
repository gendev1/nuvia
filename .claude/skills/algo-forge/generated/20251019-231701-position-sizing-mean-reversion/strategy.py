"""
Position-Sizing Mean Reversion Strategy

INNOVATION: Vary position size by volatility instead of filtering trades.

POSITION SIZING:
- Low volatility (HV < 1.0x average): 100% position size
- Medium volatility (1.0x < HV < 1.5x): 75% position size
- High volatility (HV > 1.5x): 50% position size

SIGNALS: Same as Simple MR
- Entry: Price < BB OR RSI < 30
- Exit: Price > BB AND RSI > 70

RATIONALE:
- Always trade when signals occur (no filtering)
- Reduce exposure in risky conditions (high vol)
- Increase exposure in safe conditions (low vol)
- Better than binary on/off filtering
"""

import sys
from pathlib import Path
import pandas as pd
import numpy as np
from typing import Dict, Any, Tuple

templates_path = Path(__file__).parent.parent.parent / 'templates'
sys.path.insert(0, str(templates_path))

from base_strategy import BaseStrategy


class PositionSizingMeanReversion(BaseStrategy):
    """
    Mean reversion with volatility-based position sizing.

    Generates trading signals AND position sizes.
    """

    def __init__(
        self,
        # Signal parameters
        bb_period: int = 20,
        bb_std: float = 2.0,
        rsi_period: int = 14,
        rsi_buy_threshold: int = 30,
        rsi_sell_threshold: int = 70,
        # Position sizing parameters
        hv_period: int = 20,
        hv_ma_period: int = 100,
        low_vol_size: float = 1.0,
        medium_vol_size: float = 0.75,
        high_vol_size: float = 0.5,
        low_med_threshold: float = 1.0,
        med_high_threshold: float = 1.5
    ):
        """
        Args:
            Signal parameters (same as Simple MR)
            Position sizing parameters:
                hv_period: Period for historical volatility
                hv_ma_period: Period for HV moving average
                low_vol_size: Position size in low volatility (100%)
                medium_vol_size: Position size in medium volatility (75%)
                high_vol_size: Position size in high volatility (50%)
                low_med_threshold: HV/HV_MA ratio for low->medium
                med_high_threshold: HV/HV_MA ratio for medium->high
        """
        # Signal parameters
        self.bb_period = bb_period
        self.bb_std = bb_std
        self.rsi_period = rsi_period
        self.rsi_buy_threshold = rsi_buy_threshold
        self.rsi_sell_threshold = rsi_sell_threshold

        # Position sizing parameters
        self.hv_period = hv_period
        self.hv_ma_period = hv_ma_period
        self.low_vol_size = low_vol_size
        self.medium_vol_size = medium_vol_size
        self.high_vol_size = high_vol_size
        self.low_med_threshold = low_med_threshold
        self.med_high_threshold = med_high_threshold

        # State
        self.position_sizes = None
        self.volatility_regime = None

    def calculate_position_sizes(self, data: pd.DataFrame) -> pd.Series:
        """
        Calculate position sizes based on volatility.

        Returns:
            Series with position sizes (0.0 to 1.0)
        """
        # Calculate returns
        returns = data['close'].pct_change()

        # Calculate historical volatility (annualized)
        hv = returns.rolling(window=self.hv_period).std() * np.sqrt(252)

        # Calculate moving average of HV
        hv_ma = hv.rolling(window=self.hv_ma_period).mean()

        # Calculate ratio
        hv_ratio = hv / hv_ma

        # Determine position size based on ratio
        position_sizes = pd.Series(self.low_vol_size, index=data.index)

        # Medium volatility
        medium_mask = (hv_ratio >= self.low_med_threshold) & (hv_ratio < self.med_high_threshold)
        position_sizes[medium_mask] = self.medium_vol_size

        # High volatility
        high_mask = hv_ratio >= self.med_high_threshold
        position_sizes[high_mask] = self.high_vol_size

        # Store for analysis
        self.volatility_regime = pd.Series('low', index=data.index)
        self.volatility_regime[medium_mask] = 'medium'
        self.volatility_regime[high_mask] = 'high'

        return position_sizes

    def generate_signals(self, data: pd.DataFrame) -> pd.Series:
        """
        Generate mean reversion signals.

        Same as Simple MR:
        - Entry: Price < BB OR RSI < 30
        - Exit: Price > BB AND RSI > 70

        Returns:
            Series with signals (1 = long, 0 = cash)
        """
        signals = pd.Series(0, index=data.index)

        # Get Bollinger Bands
        if 'BB_upper' in data.columns and 'BB_lower' in data.columns:
            bb_upper = data['BB_upper']
            bb_lower = data['BB_lower']
        else:
            bb_middle = data['close'].rolling(window=self.bb_period).mean()
            bb_std_calc = data['close'].rolling(window=self.bb_period).std()
            bb_upper = bb_middle + (self.bb_std * bb_std_calc)
            bb_lower = bb_middle - (self.bb_std * bb_std_calc)

        # Get RSI
        if 'RSI' in data.columns:
            rsi = data['RSI']
        else:
            delta = data['close'].diff()
            gain = delta.where(delta > 0, 0).rolling(window=self.rsi_period).mean()
            loss = -delta.where(delta < 0, 0).rolling(window=self.rsi_period).mean()
            rs = gain / loss
            rsi = 100 - (100 / (1 + rs))

        # Entry: Price < BB OR RSI < threshold
        entry_condition = (data['close'] <= bb_lower) | (rsi < self.rsi_buy_threshold)

        # Exit: Price > BB AND RSI > threshold
        exit_condition = (data['close'] >= bb_upper) & (rsi > self.rsi_sell_threshold)

        # Build position signal
        position = 0
        for i in range(len(data)):
            if entry_condition.iloc[i]:
                position = 1
            elif exit_condition.iloc[i]:
                position = 0

            signals.iloc[i] = position

        return signals

    def run(self, data: pd.DataFrame) -> Tuple[pd.Series, pd.Series]:
        """
        Run strategy and return both signals AND position sizes.

        Returns:
            (signals, position_sizes) tuple
        """
        signals = self.generate_signals(data)
        position_sizes = self.calculate_position_sizes(data)

        # Store position sizes for later use
        self.position_sizes = position_sizes

        return signals, position_sizes

    def get_parameters(self) -> Dict[str, Any]:
        """Return strategy parameters."""
        return {
            'bb_period': self.bb_period,
            'bb_std': self.bb_std,
            'rsi_period': self.rsi_period,
            'rsi_buy_threshold': self.rsi_buy_threshold,
            'rsi_sell_threshold': self.rsi_sell_threshold,
            'hv_period': self.hv_period,
            'hv_ma_period': self.hv_ma_period,
            'low_vol_size': self.low_vol_size,
            'medium_vol_size': self.medium_vol_size,
            'high_vol_size': self.high_vol_size
        }


if __name__ == '__main__':
    print("Position-Sizing Mean Reversion Strategy")
    print("=" * 70)
    print()
    print("Innovation: Vary position size by volatility")
    print("  - Low vol: 100% position")
    print("  - Medium vol: 75% position")
    print("  - High vol: 50% position")
    print()
    print("Always trade when signals occur, but adjust exposure based on risk.")
    print()
    print("See backtest.py for implementation.")
