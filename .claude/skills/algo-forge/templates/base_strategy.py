"""
Base Strategy Template

All generated trading strategies should inherit from this ABC.
This ensures consistent interface for backtesting and evaluation.
"""

from abc import ABC, abstractmethod
from typing import Dict, Any, Optional
import pandas as pd
import numpy as np


class BaseStrategy(ABC):
    """
    Abstract base class for all trading strategies.

    Subclasses must implement:
    - generate_signals(): Core logic for trade signals
    - get_parameters(): Return strategy parameters for logging
    """

    def __init__(self, name: str, **params):
        """
        Initialize strategy with name and parameters.

        Args:
            name: Strategy identifier
            **params: Strategy-specific parameters
        """
        self.name = name
        self.params = params
        self.positions = None
        self.signals = None

    @abstractmethod
    def generate_signals(self, data: pd.DataFrame) -> pd.Series:
        """
        Generate trading signals from market data.

        Args:
            data: DataFrame with OHLCV data (columns: open, high, low, close, volume)
                  Index should be datetime

        Returns:
            Series with values:
                1: Long position
                0: No position / flat
                -1: Short position
        """
        pass

    @abstractmethod
    def get_parameters(self) -> Dict[str, Any]:
        """
        Return strategy parameters for logging and evaluation.

        Returns:
            Dictionary of parameter names and values
        """
        pass

    def calculate_positions(self, signals: pd.Series) -> pd.Series:
        """
        Convert signals to positions (handles position entry/exit logic).

        Args:
            signals: Trading signals from generate_signals()

        Returns:
            Series of positions (same format as signals)
        """
        # Default: positions = signals
        # Override this for more complex position management
        return signals

    def validate_data(self, data: pd.DataFrame) -> bool:
        """
        Validate that input data has required columns and format.

        Args:
            data: Market data DataFrame

        Returns:
            True if valid, raises ValueError if not
        """
        required_cols = ['open', 'high', 'low', 'close', 'volume']
        missing = [col for col in required_cols if col not in data.columns]

        if missing:
            raise ValueError(f"Missing required columns: {missing}")

        if not isinstance(data.index, pd.DatetimeIndex):
            raise ValueError("Data index must be DatetimeIndex")

        if data.isnull().any().any():
            raise ValueError("Data contains null values")

        return True

    def run(self, data: pd.DataFrame) -> pd.Series:
        """
        Main entry point: validate data, generate signals, calculate positions.

        Args:
            data: Market data DataFrame

        Returns:
            Series of positions
        """
        self.validate_data(data)
        self.signals = self.generate_signals(data)
        self.positions = self.calculate_positions(self.signals)
        return self.positions

    def __repr__(self) -> str:
        return f"{self.name}({self.params})"


class MeanReversionStrategy(BaseStrategy):
    """
    Example implementation: Simple mean reversion using Bollinger Bands.

    This serves as a template for mean reversion algorithms.

    RECOMMENDED: Fetch data with indicators pre-computed:
        >>> from backtest_harness import fetch_data
        >>> data = fetch_data('SPY', '2020-01-01', '2023-01-01',
        ...                   indicators=['BBands'])
        >>> strategy = MeanReversionStrategy()
        >>> signals = strategy.run(data)
    """

    def __init__(self, period: int = 20, std_dev: float = 2.0, **kwargs):
        super().__init__(name="MeanReversion", period=period, std_dev=std_dev, **kwargs)
        self.period = period
        self.std_dev = std_dev

    def generate_signals(self, data: pd.DataFrame) -> pd.Series:
        """
        Generate signals based on Bollinger Bands.

        If data already has BBands columns (from market-data skill), use those.
        Otherwise, calculate them here.
        """
        close = data['close']

        # Check if Bollinger Bands already computed (from market-data)
        if all(col in data.columns for col in ['BB_upper', 'BB_lower']):
            upper_band = data['BB_upper']
            lower_band = data['BB_lower']
        else:
            # Calculate Bollinger Bands manually
            sma = close.rolling(window=self.period).mean()
            std = close.rolling(window=self.period).std()
            upper_band = sma + (std * self.std_dev)
            lower_band = sma - (std * self.std_dev)

        # Generate signals
        signals = pd.Series(0, index=data.index)
        signals[close < lower_band] = 1   # Buy when below lower band
        signals[close > upper_band] = -1  # Sell when above upper band

        return signals

    def get_parameters(self) -> Dict[str, Any]:
        return {
            'period': self.period,
            'std_dev': self.std_dev
        }


class MomentumStrategy(BaseStrategy):
    """
    Example implementation: Simple momentum using moving average crossover.

    This serves as a template for momentum/trend-following algorithms.

    RECOMMENDED: Fetch data with indicators pre-computed:
        >>> from backtest_harness import fetch_data
        >>> data = fetch_data('SPY', '2020-01-01', '2023-01-01',
        ...                   indicators=['SMA_50', 'SMA_200'])
        >>> strategy = MomentumStrategy()
        >>> signals = strategy.run(data)
    """

    def __init__(self, fast_period: int = 50, slow_period: int = 200, **kwargs):
        super().__init__(name="Momentum", fast_period=fast_period, slow_period=slow_period, **kwargs)
        self.fast_period = fast_period
        self.slow_period = slow_period

    def generate_signals(self, data: pd.DataFrame) -> pd.Series:
        """
        Generate signals based on moving average crossover.

        If data already has SMA columns (from market-data skill), use those.
        Otherwise, calculate them here.
        """
        close = data['close']

        # Check if SMAs already computed (from market-data)
        fast_col = f'SMA_{self.fast_period}'
        slow_col = f'SMA_{self.slow_period}'

        if fast_col in data.columns and slow_col in data.columns:
            fast_ma = data[fast_col]
            slow_ma = data[slow_col]
        else:
            # Calculate moving averages manually
            fast_ma = close.rolling(window=self.fast_period).mean()
            slow_ma = close.rolling(window=self.slow_period).mean()

        # Generate signals
        signals = pd.Series(0, index=data.index)
        signals[fast_ma > slow_ma] = 1   # Long when fast > slow
        signals[fast_ma < slow_ma] = -1  # Short when fast < slow

        return signals

    def get_parameters(self) -> Dict[str, Any]:
        return {
            'fast_period': self.fast_period,
            'slow_period': self.slow_period
        }
