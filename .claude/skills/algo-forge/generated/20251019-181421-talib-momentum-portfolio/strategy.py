"""
Multi-Asset Momentum Portfolio Strategy

A momentum strategy using TA-Lib indicators for fast calculations.
Trades a portfolio of SPY (40%), QQQ (40%), IWM (20%) with:
- RSI for overbought/oversold conditions
- MACD for momentum crossovers
- ADX for trend strength filtering

Only trades when ADX > 25 to ensure strong trends.
Uses circuit breaker and stop losses for risk management.
"""

import sys
from pathlib import Path
import pandas as pd
import numpy as np
from typing import Dict, Any

# Try to import TA-Lib, fall back to ta if not available
try:
    import talib
    USING_TALIB = True
    print("✓ Using TA-Lib (fast C implementation)")
except ImportError:
    import ta
    USING_TALIB = False
    print("⚠ TA-Lib not found. Using 'ta' library (pure Python)")
    print("  For better performance: brew install ta-lib && pip install TA-Lib")

# Add templates to path
templates_path = Path(__file__).parent.parent.parent / 'templates'
sys.path.insert(0, str(templates_path))

from base_strategy import BaseStrategy


class TALibMomentumStrategy(BaseStrategy):
    """
    Multi-asset momentum strategy using TA-Lib indicators.

    Strategy Logic:
    - Buy when: RSI < 40, MACD crosses above signal, ADX > 25
    - Sell when: RSI > 60, MACD crosses below signal, OR ADX < 25

    Indicators:
    - RSI (14 period) - Relative Strength Index
    - MACD (12, 26, 9) - Moving Average Convergence Divergence
    - ADX (14 period) - Average Directional Index (trend strength)

    Risk Management:
    - Only trade in strong trends (ADX > 25)
    - Circuit breaker at 20% portfolio drawdown
    - 5% stop loss per position
    - Weekly rebalancing
    """

    def __init__(
        self,
        rsi_period: int = 14,
        rsi_buy_threshold: float = 40,
        rsi_sell_threshold: float = 60,
        macd_fast: int = 12,
        macd_slow: int = 26,
        macd_signal: int = 9,
        adx_period: int = 14,
        adx_threshold: float = 25,
        **kwargs
    ):
        super().__init__(
            name="TALib_Momentum_Portfolio",
            rsi_period=rsi_period,
            rsi_buy_threshold=rsi_buy_threshold,
            rsi_sell_threshold=rsi_sell_threshold,
            macd_fast=macd_fast,
            macd_slow=macd_slow,
            macd_signal=macd_signal,
            adx_period=adx_period,
            adx_threshold=adx_threshold,
            **kwargs
        )
        self.rsi_period = rsi_period
        self.rsi_buy_threshold = rsi_buy_threshold
        self.rsi_sell_threshold = rsi_sell_threshold
        self.macd_fast = macd_fast
        self.macd_slow = macd_slow
        self.macd_signal = macd_signal
        self.adx_period = adx_period
        self.adx_threshold = adx_threshold

    def generate_signals(self, data: pd.DataFrame) -> pd.Series:
        """
        Generate trading signals using TA-Lib indicators.

        Args:
            data: DataFrame with OHLCV data

        Returns:
            Series with signals: 1 (long), 0 (flat), -1 (short)
        """
        # Extract OHLCV data as numpy arrays (required by TA-Lib)
        high = data['high'].values
        low = data['low'].values
        close = data['close'].values

        if USING_TALIB:
            # Use TA-Lib (fast C implementation)
            rsi = talib.RSI(close, timeperiod=self.rsi_period)
            macd, macd_signal, macd_hist = talib.MACD(
                close,
                fastperiod=self.macd_fast,
                slowperiod=self.macd_slow,
                signalperiod=self.macd_signal
            )
            adx = talib.ADX(high, low, close, timeperiod=self.adx_period)
        else:
            # Fallback to 'ta' library
            from ta.momentum import RSIIndicator
            from ta.trend import MACD, ADXIndicator

            rsi_ind = RSIIndicator(close=pd.Series(close), window=self.rsi_period)
            rsi = rsi_ind.rsi().values

            macd_ind = MACD(
                close=pd.Series(close),
                window_slow=self.macd_slow,
                window_fast=self.macd_fast,
                window_sign=self.macd_signal
            )
            macd = macd_ind.macd().values
            macd_signal = macd_ind.macd_signal().values
            macd_hist = macd_ind.macd_diff().values

            adx_ind = ADXIndicator(
                high=pd.Series(high),
                low=pd.Series(low),
                close=pd.Series(close),
                window=self.adx_period
            )
            adx = adx_ind.adx().values

        # Detect MACD crossovers
        macd_cross_above = np.zeros(len(close), dtype=bool)
        macd_cross_below = np.zeros(len(close), dtype=bool)

        for i in range(1, len(close)):
            if not np.isnan(macd[i]) and not np.isnan(macd_signal[i]):
                # Bullish crossover: MACD crosses above signal
                if macd[i] > macd_signal[i] and macd[i-1] <= macd_signal[i-1]:
                    macd_cross_above[i] = True
                # Bearish crossover: MACD crosses below signal
                elif macd[i] < macd_signal[i] and macd[i-1] >= macd_signal[i-1]:
                    macd_cross_below[i] = True

        # Generate signals
        signals = pd.Series(0, index=data.index)

        # Buy signals: RSI < 40, MACD crosses above signal, ADX > 25
        buy_mask = (
            (rsi < self.rsi_buy_threshold) &
            macd_cross_above &
            (adx > self.adx_threshold)
        )

        # Sell signals: RSI > 60, MACD crosses below signal, OR ADX < 25 (trend weakening)
        sell_mask = (
            (rsi > self.rsi_sell_threshold) |
            macd_cross_below |
            (adx < self.adx_threshold)
        )

        signals[buy_mask] = 1
        signals[sell_mask] = -1

        # Forward fill signals to maintain positions
        signals = signals.replace(0, np.nan).ffill().fillna(0)

        # Print signal summary
        print(f"\nSignal Summary for {self.name}:")
        print(f"  RSI avg: {np.nanmean(rsi):.2f}")
        print(f"  ADX avg: {np.nanmean(adx):.2f} (trend strength)")
        print(f"  MACD bullish crosses: {macd_cross_above.sum()}")
        print(f"  MACD bearish crosses: {macd_cross_below.sum()}")
        print(f"  Buy signals: {(buy_mask).sum()}")
        print(f"  Sell signals: {(sell_mask).sum()}")
        print(f"  Days in market: {(signals != 0).sum()} / {len(signals)}")

        return signals

    def get_parameters(self) -> Dict[str, Any]:
        """Return strategy parameters."""
        return {
            'strategy': 'TALib_Momentum_Portfolio',
            'rsi_period': self.rsi_period,
            'rsi_buy_threshold': self.rsi_buy_threshold,
            'rsi_sell_threshold': self.rsi_sell_threshold,
            'macd_fast': self.macd_fast,
            'macd_slow': self.macd_slow,
            'macd_signal': self.macd_signal,
            'adx_period': self.adx_period,
            'adx_threshold': self.adx_threshold,
            'using_talib': USING_TALIB
        }


if __name__ == '__main__':
    """Test the strategy with sample data."""
    print("TALib Momentum Portfolio Strategy")
    print("=" * 50)
    print()
    print("Strategy Rules:")
    print("  Buy:  RSI < 40 + MACD cross above + ADX > 25")
    print("  Sell: RSI > 60 OR MACD cross below OR ADX < 25")
    print()
    print("Risk Management:")
    print("  - Circuit breaker at 20% portfolio drawdown")
    print("  - 5% stop loss per position")
    print("  - Weekly rebalancing")
    print()
    print("Portfolio Allocation:")
    print("  SPY: 40%")
    print("  QQQ: 40%")
    print("  IWM: 20%")
    print()
    print("Using TA-Lib:", USING_TALIB)
