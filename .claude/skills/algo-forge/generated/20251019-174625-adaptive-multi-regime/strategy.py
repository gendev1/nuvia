"""
Adaptive Multi-Regime Trading System

A sophisticated regime-adaptive portfolio strategy that:
1. Detects market regimes (Trending Up, Trending Down, Mean Reverting)
2. Applies regime-specific strategies with dynamic allocation
3. Manages risk across multi-asset portfolio (SPY, QQQ, IWM)
4. Implements comprehensive risk management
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


class RegimeDetector:
    """
    Detects market regimes using trend and volatility indicators.

    Regimes:
    - TRENDING_UP: SMA_50 > SMA_200 and low volatility
    - TRENDING_DOWN: SMA_50 < SMA_200 and low volatility
    - MEAN_REVERTING: High volatility or wide Bollinger Bands

    Implements regime persistence to avoid whipsaws.
    """

    TRENDING_UP = 1
    TRENDING_DOWN = -1
    MEAN_REVERTING = 0

    def __init__(self, persistence_days: int = 5, volatility_threshold: float = 1.5):
        """
        Args:
            persistence_days: Days regime must persist before switching
            volatility_threshold: ATR percentile threshold for mean reversion
        """
        self.persistence_days = persistence_days
        self.volatility_threshold = volatility_threshold
        self.regime_history = []

    def detect_regime(self, data: pd.DataFrame, symbol: str = 'SPY') -> pd.Series:
        """
        Detect market regime for each day.

        Args:
            data: DataFrame with price data and indicators
            symbol: Primary symbol for regime detection (default SPY)

        Returns:
            Series with regime codes for each day
        """
        regimes = pd.Series(self.MEAN_REVERTING, index=data.index)

        # Calculate normalized ATR (ATR / close price)
        atr_normalized = data['ATR'] / data['close']
        atr_percentile = atr_normalized.rolling(50).apply(
            lambda x: pd.Series(x).rank(pct=True).iloc[-1]
        )

        # Calculate Bollinger Band width percentile
        bb_width = (data['BB_upper'] - data['BB_lower']) / data['BB_middle']
        bb_width_percentile = bb_width.rolling(50).apply(
            lambda x: pd.Series(x).rank(pct=True).iloc[-1]
        )

        # Trending Up: Fast MA > Slow MA and low volatility
        trending_up_mask = (
            (data['SMA_50'] > data['SMA_200']) &
            (atr_percentile < 0.7)
        )

        # Trending Down: Fast MA < Slow MA and low volatility
        trending_down_mask = (
            (data['SMA_50'] < data['SMA_200']) &
            (atr_percentile < 0.7)
        )

        # Mean Reverting: High volatility or wide BB
        mean_reverting_mask = (
            (atr_percentile >= 0.7) |
            (bb_width_percentile >= 0.8)
        )

        # Assign regimes
        regimes[trending_up_mask] = self.TRENDING_UP
        regimes[trending_down_mask] = self.TRENDING_DOWN
        regimes[mean_reverting_mask] = self.MEAN_REVERTING

        # Apply persistence filter
        regimes_persistent = self._apply_persistence(regimes)

        return regimes_persistent

    def _apply_persistence(self, regimes: pd.Series) -> pd.Series:
        """
        Apply persistence filter to prevent regime whipsaws.
        Regime must persist for N days before switching.
        """
        persistent_regimes = regimes.copy()
        current_regime = regimes.iloc[0]
        regime_count = 0

        for i in range(len(regimes)):
            if regimes.iloc[i] == current_regime:
                regime_count += 1
            else:
                # New regime detected
                if regime_count >= self.persistence_days:
                    # Switch to new regime
                    current_regime = regimes.iloc[i]
                    regime_count = 1
                else:
                    # Not enough persistence, keep old regime
                    persistent_regimes.iloc[i] = current_regime
                    regime_count += 1

        return persistent_regimes


class AdaptiveMultiRegimeStrategy(BaseStrategy):
    """
    Adaptive portfolio strategy that switches between regime-specific strategies.

    Portfolio: SPY, QQQ, IWM

    Regime Strategies:
    - Trending Up: Momentum (buy price > SMA_20, RSI < 70)
    - Trending Down: Inverse momentum (short price < SMA_20, RSI > 30) or cash
    - Mean Reverting: Bollinger Band mean reversion with RSI confirmation

    Risk Management:
    - Max portfolio drawdown: 20%
    - Per-position stop loss: 5%
    - ATR-based position sizing
    - Weekly rebalancing
    """

    def __init__(
        self,
        symbols: list = ['SPY', 'QQQ', 'IWM'],
        regime_persistence: int = 5,
        max_drawdown: float = 0.20,
        stop_loss: float = 0.05,
        **kwargs
    ):
        super().__init__(
            name="Adaptive_Multi_Regime",
            symbols=symbols,
            regime_persistence=regime_persistence,
            max_drawdown=max_drawdown,
            stop_loss=stop_loss,
            **kwargs
        )
        self.symbols = symbols
        self.regime_detector = RegimeDetector(persistence_days=regime_persistence)
        self.max_drawdown = max_drawdown
        self.stop_loss = stop_loss

        # Regime-specific allocations
        self.allocations = {
            RegimeDetector.TRENDING_UP: {'SPY': 0.40, 'QQQ': 0.40, 'IWM': 0.20},
            RegimeDetector.TRENDING_DOWN: {'SPY': 0.60, 'QQQ': 0.30, 'IWM': 0.10},
            RegimeDetector.MEAN_REVERTING: {'SPY': 0.33, 'QQQ': 0.33, 'IWM': 0.34}
        }

        self.regime_names = {
            RegimeDetector.TRENDING_UP: 'Trending Up',
            RegimeDetector.TRENDING_DOWN: 'Trending Down',
            RegimeDetector.MEAN_REVERTING: 'Mean Reverting'
        }

    def generate_signals(self, data: Dict[str, pd.DataFrame]) -> Dict[str, pd.Series]:
        """
        Generate trading signals for multi-asset portfolio.

        Args:
            data: Dictionary of {symbol: DataFrame} with price and indicators

        Returns:
            Dictionary of {symbol: signals} where signals are -1, 0, 1
        """
        # Detect regime using SPY as primary indicator
        spy_data = data['SPY']
        regimes = self.regime_detector.detect_regime(spy_data, 'SPY')

        # Track regime statistics
        regime_counts = regimes.value_counts()
        print(f"\n{'='*70}")
        print("REGIME ANALYSIS")
        print(f"{'='*70}")
        for regime_code, count in regime_counts.items():
            regime_name = self.regime_names[regime_code]
            pct = (count / len(regimes)) * 100
            print(f"{regime_name}: {count} days ({pct:.1f}%)")

        # Count regime transitions
        regime_changes = (regimes != regimes.shift(1)).sum()
        print(f"Regime transitions: {regime_changes}")
        print(f"{'='*70}\n")

        # Generate signals for each symbol based on regime
        signals = {}

        for symbol in self.symbols:
            symbol_data = data[symbol]
            symbol_signals = pd.Series(0, index=symbol_data.index)

            for i in range(len(symbol_data)):
                current_regime = regimes.iloc[i]
                date = symbol_data.index[i]

                # Get regime-specific signal
                signal = self._get_regime_signal(
                    current_regime,
                    symbol_data.iloc[i],
                    symbol
                )

                symbol_signals.iloc[i] = signal

            signals[symbol] = symbol_signals

        # Store regimes for analysis
        self.regimes = regimes

        return signals

    def _get_regime_signal(
        self,
        regime: int,
        row: pd.Series,
        symbol: str
    ) -> int:
        """
        Get trading signal based on current regime and symbol data.

        Returns:
            1 (long), -1 (short), or 0 (flat)
        """
        price = row['close']

        if regime == RegimeDetector.TRENDING_UP:
            # Momentum strategy: buy when price > SMA_20 and RSI < 70
            if price > row['SMA_20'] and row['RSI'] < 70:
                return 1
            else:
                return 0

        elif regime == RegimeDetector.TRENDING_DOWN:
            # Inverse momentum: short when price < SMA_20 and RSI > 30
            # TODO: Check drawdown in backtest engine, go to cash if > 15%
            if price < row['SMA_20'] and row['RSI'] > 30:
                return -1
            else:
                return 0

        elif regime == RegimeDetector.MEAN_REVERTING:
            # Bollinger Band mean reversion with RSI confirmation
            if price < row['BB_lower'] and row['RSI'] < 30:
                return 1  # Buy at lower band with oversold RSI
            elif price > row['BB_upper'] and row['RSI'] > 70:
                return -1  # Short at upper band with overbought RSI
            else:
                return 0

        return 0

    def get_parameters(self) -> Dict[str, Any]:
        """Return strategy parameters."""
        return {
            'strategy': 'Adaptive_Multi_Regime',
            'symbols': self.symbols,
            'regime_persistence': self.regime_detector.persistence_days,
            'max_drawdown': self.max_drawdown,
            'stop_loss': self.stop_loss,
            'allocations': self.allocations
        }

    def get_regime_stats(self) -> Dict[str, Any]:
        """Get detailed regime statistics."""
        if not hasattr(self, 'regimes'):
            return {}

        stats = {
            'regime_distribution': {},
            'regime_transitions': (self.regimes != self.regimes.shift(1)).sum(),
            'avg_regime_duration': {}
        }

        # Calculate distribution
        regime_counts = self.regimes.value_counts()
        for regime_code, count in regime_counts.items():
            regime_name = self.regime_names[regime_code]
            stats['regime_distribution'][regime_name] = {
                'days': int(count),
                'percentage': float(count / len(self.regimes) * 100)
            }

        # Calculate average duration
        regime_runs = []
        current_regime = self.regimes.iloc[0]
        run_length = 1

        for i in range(1, len(self.regimes)):
            if self.regimes.iloc[i] == current_regime:
                run_length += 1
            else:
                regime_runs.append((current_regime, run_length))
                current_regime = self.regimes.iloc[i]
                run_length = 1
        regime_runs.append((current_regime, run_length))

        # Group by regime type
        for regime_code in [RegimeDetector.TRENDING_UP, RegimeDetector.TRENDING_DOWN, RegimeDetector.MEAN_REVERTING]:
            regime_name = self.regime_names[regime_code]
            durations = [length for regime, length in regime_runs if regime == regime_code]
            if durations:
                stats['avg_regime_duration'][regime_name] = {
                    'mean_days': float(np.mean(durations)),
                    'max_days': int(np.max(durations)),
                    'occurrences': len(durations)
                }

        return stats
