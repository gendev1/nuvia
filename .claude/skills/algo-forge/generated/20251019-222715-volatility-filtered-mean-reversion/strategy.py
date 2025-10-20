"""
Volatility-Filtered Mean Reversion Strategy

CORE INSIGHT:
Mean reversion works best in HIGH volatility environments. This strategy only
trades mean reversion signals when volatility is elevated, staying in cash
during low volatility trending periods.

STRATEGY LOGIC:
1. Volatility Regime Detection:
   - Calculate 20-day historical volatility (HV)
   - Calculate 100-day moving average of HV
   - HIGH VOL: Current HV > 1.5x the 100-day average
   - LOW VOL: Current HV < 1.5x the 100-day average

2. Mean Reversion Signals (only in HIGH VOL regime):
   - BUY: Price touches lower Bollinger Band AND RSI < 30
   - SELL: Price touches upper Bollinger Band OR RSI > 70

3. Position Management:
   - HIGH VOL regime: Trade normally with signals
   - LOW VOL regime: Exit all positions, stay in cash
   - Position size: 100% of capital (single asset)
   - Stop loss: 7% (wider to avoid premature exits)

LEARNING FROM:
- Adaptive Multi-Regime: Mean reversion was profitable (+$6,797)
- Adaptive Multi-Regime: Trending strategies failed
- Hypothesis: Filter for favorable regimes instead of trading all regimes
"""

import sys
from pathlib import Path
import pandas as pd
import numpy as np
from typing import Dict, Any, Tuple

# Add templates to path
templates_path = Path(__file__).parent.parent.parent / 'templates'
sys.path.insert(0, str(templates_path))

from base_strategy import BaseStrategy


class VolatilityFilteredMeanReversion(BaseStrategy):
    """
    Mean reversion strategy with volatility regime filtering.

    Only trades when volatility is elevated (high mean reversion potential).
    Stays in cash during low volatility periods.
    """

    def __init__(
        self,
        hv_period: int = 20,
        hv_ma_period: int = 100,
        high_vol_multiplier: float = 1.5,
        bb_period: int = 20,
        bb_std: float = 2.0,
        rsi_period: int = 14,
        rsi_buy_threshold: int = 30,
        rsi_sell_threshold: int = 70,
        stop_loss_pct: float = 0.07
    ):
        """
        Args:
            hv_period: Period for historical volatility calculation
            hv_ma_period: Period for moving average of HV
            high_vol_multiplier: Multiplier to define high volatility regime
            bb_period: Bollinger Bands period
            bb_std: Bollinger Bands standard deviation
            rsi_period: RSI period
            rsi_buy_threshold: RSI level for buy signals
            rsi_sell_threshold: RSI level for sell signals
            stop_loss_pct: Stop loss percentage
        """
        self.hv_period = hv_period
        self.hv_ma_period = hv_ma_period
        self.high_vol_multiplier = high_vol_multiplier
        self.bb_period = bb_period
        self.bb_std = bb_std
        self.rsi_period = rsi_period
        self.rsi_buy_threshold = rsi_buy_threshold
        self.rsi_sell_threshold = rsi_sell_threshold
        self.stop_loss_pct = stop_loss_pct

        # State tracking
        self.volatility_regime = None
        self.regime_history = []

    def calculate_historical_volatility(self, returns: pd.Series, period: int) -> pd.Series:
        """
        Calculate rolling historical volatility (annualized).

        HV = std(returns) * sqrt(252)
        """
        rolling_std = returns.rolling(window=period).std()
        annualized_vol = rolling_std * np.sqrt(252)
        return annualized_vol

    def detect_volatility_regime(self, data: pd.DataFrame) -> pd.Series:
        """
        Detect volatility regime: HIGH (1) or LOW (0).

        HIGH VOL: Current HV > 1.5x the 100-day average
        LOW VOL: Otherwise

        Returns:
            Series with 1 = HIGH VOL, 0 = LOW VOL
        """
        # Calculate returns
        returns = data['close'].pct_change()

        # Calculate historical volatility
        hv = self.calculate_historical_volatility(returns, self.hv_period)

        # Calculate moving average of HV
        hv_ma = hv.rolling(window=self.hv_ma_period).mean()

        # Define regime
        regime = pd.Series(0, index=data.index)
        regime[hv > (self.high_vol_multiplier * hv_ma)] = 1

        # Store for analysis
        self.hv = hv
        self.hv_ma = hv_ma

        return regime

    def generate_mean_reversion_signals(self, data: pd.DataFrame) -> pd.Series:
        """
        Generate mean reversion signals using Bollinger Bands and RSI.

        BUY (1): Price touches lower BB AND RSI < 30
        SELL (-1): Price touches upper BB OR RSI > 70
        HOLD (0): Otherwise
        """
        signals = pd.Series(0, index=data.index)

        # Check if indicators are pre-computed by market-data skill
        if 'BB_upper' in data.columns and 'BB_lower' in data.columns and 'BB_middle' in data.columns:
            bb_upper = data['BB_upper']
            bb_lower = data['BB_lower']
        else:
            # Calculate Bollinger Bands manually
            bb_middle = data['close'].rolling(window=self.bb_period).mean()
            bb_std = data['close'].rolling(window=self.bb_period).std()
            bb_upper = bb_middle + (self.bb_std * bb_std)
            bb_lower = bb_middle - (self.bb_std * bb_std)

        if 'RSI' in data.columns:
            rsi = data['RSI']
        else:
            # Calculate RSI manually
            delta = data['close'].diff()
            gain = delta.where(delta > 0, 0).rolling(window=self.rsi_period).mean()
            loss = -delta.where(delta < 0, 0).rolling(window=self.rsi_period).mean()
            rs = gain / loss
            rsi = 100 - (100 / (1 + rs))

        # Generate signals
        # BUY: Price touches or crosses below lower BB AND RSI < 30
        buy_condition = (data['close'] <= bb_lower) & (rsi < self.rsi_buy_threshold)

        # SELL: Price touches or crosses above upper BB OR RSI > 70
        sell_condition = (data['close'] >= bb_upper) | (rsi > self.rsi_sell_threshold)

        signals[buy_condition] = 1
        signals[sell_condition] = -1

        return signals

    def generate_signals(self, data: pd.DataFrame) -> pd.Series:
        """
        Generate final trading signals with volatility filtering.

        Returns:
            Series with 1 (buy), -1 (sell), 0 (hold/cash)
        """
        # Detect volatility regime
        volatility_regime = self.detect_volatility_regime(data)

        # Generate mean reversion signals
        mean_reversion_signals = self.generate_mean_reversion_signals(data)

        # Final signals: Only trade mean reversion in HIGH VOL regime
        final_signals = pd.Series(0, index=data.index)

        # In HIGH VOL regime: Use mean reversion signals
        high_vol_mask = volatility_regime == 1
        final_signals[high_vol_mask] = mean_reversion_signals[high_vol_mask]

        # In LOW VOL regime: Stay in cash (signal = 0)
        # This is already the default, so no action needed

        # Store regime history for analysis
        self.regime_history = volatility_regime

        return final_signals

    def get_regime_stats(self) -> Dict[str, Any]:
        """
        Get statistics about volatility regimes.

        Returns:
            Dictionary with regime statistics
        """
        if self.regime_history is None or len(self.regime_history) == 0:
            return {}

        regime_series = pd.Series(self.regime_history)
        total_days = len(regime_series)
        high_vol_days = (regime_series == 1).sum()
        low_vol_days = (regime_series == 0).sum()

        return {
            'total_days': int(total_days),
            'high_vol_days': int(high_vol_days),
            'low_vol_days': int(low_vol_days),
            'high_vol_pct': float(high_vol_days / total_days * 100) if total_days > 0 else 0,
            'low_vol_pct': float(low_vol_days / total_days * 100) if total_days > 0 else 0
        }

    def get_parameters(self) -> Dict[str, Any]:
        """
        Return strategy parameters (required by BaseStrategy).

        Returns:
            Dictionary of strategy parameters
        """
        return {
            'hv_period': self.hv_period,
            'hv_ma_period': self.hv_ma_period,
            'high_vol_multiplier': self.high_vol_multiplier,
            'bb_period': self.bb_period,
            'bb_std': self.bb_std,
            'rsi_period': self.rsi_period,
            'rsi_buy_threshold': self.rsi_buy_threshold,
            'rsi_sell_threshold': self.rsi_sell_threshold,
            'stop_loss_pct': self.stop_loss_pct
        }


def calculate_performance_by_regime(
    data: pd.DataFrame,
    signals: pd.Series,
    regime: pd.Series,
    initial_capital: float = 100000
) -> Dict[str, Any]:
    """
    Calculate strategy performance separately for HIGH VOL and LOW VOL regimes.

    Args:
        data: Price data
        signals: Trading signals
        regime: Volatility regime (1=HIGH, 0=LOW)
        initial_capital: Starting capital

    Returns:
        Dictionary with regime-specific performance metrics
    """
    returns = data['close'].pct_change()

    # Calculate strategy returns
    strategy_returns = signals.shift(1) * returns

    # Split by regime
    high_vol_returns = strategy_returns[regime == 1]
    low_vol_returns = strategy_returns[regime == 0]

    # Calculate metrics for each regime
    def calc_metrics(ret_series):
        if len(ret_series) == 0 or ret_series.std() == 0:
            return {
                'total_return': 0.0,
                'sharpe_ratio': 0.0,
                'avg_daily_return': 0.0,
                'volatility': 0.0,
                'num_days': 0
            }

        total_return = (1 + ret_series).prod() - 1
        sharpe = (ret_series.mean() / ret_series.std()) * np.sqrt(252) if ret_series.std() > 0 else 0

        return {
            'total_return': float(total_return * 100),
            'sharpe_ratio': float(sharpe),
            'avg_daily_return': float(ret_series.mean() * 100),
            'volatility': float(ret_series.std() * np.sqrt(252) * 100),
            'num_days': int(len(ret_series))
        }

    return {
        'high_vol_regime': calc_metrics(high_vol_returns),
        'low_vol_regime': calc_metrics(low_vol_returns)
    }


if __name__ == '__main__':
    print("Volatility-Filtered Mean Reversion Strategy")
    print("=" * 70)
    print()
    print("This strategy trades mean reversion only during high volatility regimes:")
    print("  - Volatility regime detection (20-day HV vs 100-day average)")
    print("  - Mean reversion signals: Bollinger Bands + RSI")
    print("  - HIGH VOL: Trade normally")
    print("  - LOW VOL: Stay in cash")
    print()
    print("See backtest.py for full implementation.")
