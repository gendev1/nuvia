import pandas as pd
import numpy as np
from typing import List, Optional

class TechnicalIndicators:
    """
    Technical indicator calculations.
    All indicators return Series or DataFrame that can be joined to main data.
    """

    @staticmethod
    def SMA(df: pd.DataFrame, period: int, column: str = 'Close') -> pd.Series:
        """Simple Moving Average"""
        return df[column].rolling(window=period).mean()

    @staticmethod
    def EMA(df: pd.DataFrame, period: int, column: str = 'Close') -> pd.Series:
        """Exponential Moving Average"""
        return df[column].ewm(span=period, adjust=False).mean()

    @staticmethod
    def RSI(df: pd.DataFrame, period: int = 14, column: str = 'Close') -> pd.Series:
        """Relative Strength Index"""
        delta = df[column].diff()
        gain = (delta.where(delta > 0, 0)).rolling(window=period).mean()
        loss = (-delta.where(delta < 0, 0)).rolling(window=period).mean()
        rs = gain / loss
        return 100 - (100 / (1 + rs))

    @staticmethod
    def MACD(df: pd.DataFrame, fast: int = 12, slow: int = 26, signal: int = 9) -> pd.DataFrame:
        """MACD with signal line"""
        ema_fast = df['Close'].ewm(span=fast, adjust=False).mean()
        ema_slow = df['Close'].ewm(span=slow, adjust=False).mean()
        macd_line = ema_fast - ema_slow
        signal_line = macd_line.ewm(span=signal, adjust=False).mean()
        histogram = macd_line - signal_line

        return pd.DataFrame({
            'MACD': macd_line,
            'MACD_signal': signal_line,
            'MACD_hist': histogram
        })

    @staticmethod
    def BBands(df: pd.DataFrame, period: int = 20, std: float = 2.0) -> pd.DataFrame:
        """Bollinger Bands"""
        sma = df['Close'].rolling(window=period).mean()
        rolling_std = df['Close'].rolling(window=period).std()

        return pd.DataFrame({
            'BB_upper': sma + (rolling_std * std),
            'BB_middle': sma,
            'BB_lower': sma - (rolling_std * std)
        })

    @staticmethod
    def ATR(df: pd.DataFrame, period: int = 14) -> pd.Series:
        """Average True Range"""
        high_low = df['High'] - df['Low']
        high_close = np.abs(df['High'] - df['Close'].shift())
        low_close = np.abs(df['Low'] - df['Close'].shift())

        true_range = pd.concat([high_low, high_close, low_close], axis=1).max(axis=1)
        return true_range.rolling(window=period).mean()

    @staticmethod
    def OBV(df: pd.DataFrame) -> pd.Series:
        """On-Balance Volume"""
        obv = (np.sign(df['Close'].diff()) * df['Volume']).fillna(0).cumsum()
        return obv

    @staticmethod
    def VWAP(df: pd.DataFrame) -> pd.Series:
        """Volume-Weighted Average Price"""
        typical_price = (df['High'] + df['Low'] + df['Close']) / 3
        return (typical_price * df['Volume']).cumsum() / df['Volume'].cumsum()

    @classmethod
    def add_indicators(cls, df: pd.DataFrame, indicators: List[str]) -> pd.DataFrame:
        """
        Add requested indicators to dataframe.

        Supported formats:
        - 'SMA_20' → 20-period simple moving average
        - 'EMA_50' → 50-period exponential moving average
        - 'RSI' → 14-period RSI (default)
        - 'MACD' → Standard MACD (12, 26, 9)
        - 'BBands' → Bollinger Bands (20, 2.0)
        - 'ATR' → 14-period ATR
        - 'OBV' → On-Balance Volume
        - 'VWAP' → Volume-Weighted Average Price
        """
        df = df.copy()

        for indicator in indicators:
            if indicator.startswith('SMA_'):
                period = int(indicator.split('_')[1])
                df[indicator] = cls.SMA(df, period)

            elif indicator.startswith('EMA_'):
                period = int(indicator.split('_')[1])
                df[indicator] = cls.EMA(df, period)

            elif indicator == 'RSI':
                df['RSI'] = cls.RSI(df)

            elif indicator == 'MACD':
                macd_df = cls.MACD(df)
                df = pd.concat([df, macd_df], axis=1)

            elif indicator == 'BBands':
                bb_df = cls.BBands(df)
                df = pd.concat([df, bb_df], axis=1)

            elif indicator == 'ATR':
                df['ATR'] = cls.ATR(df)

            elif indicator == 'OBV':
                df['OBV'] = cls.OBV(df)

            elif indicator == 'VWAP':
                df['VWAP'] = cls.VWAP(df)

            else:
                print(f"Warning: Unknown indicator '{indicator}' - skipping")

        return df
