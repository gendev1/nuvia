"""
Example Strategy Using TA-Lib

Demonstrates how to use TA-Lib for fast technical indicator calculations.
TA-Lib is 10-100x faster than pandas and provides 150+ indicators.

Requirements:
    brew install ta-lib  # macOS
    pip install TA-Lib

    Or use pure-Python alternative:
    pip install ta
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
    print("Using TA-Lib (fast C implementation)")
except ImportError:
    import ta
    USING_TALIB = False
    print("TA-Lib not found. Using 'ta' library (pure Python)")
    print("For better performance: brew install ta-lib && pip install TA-Lib")

# Add templates to path
templates_path = Path(__file__).parent.parent / 'templates'
sys.path.insert(0, str(templates_path))

from base_strategy import BaseStrategy


class TALibExampleStrategy(BaseStrategy):
    """
    Example strategy using TA-Lib for fast indicator calculations.

    Strategy:
    - Buy when RSI < 30 and price touches lower Bollinger Band
    - Sell when RSI > 70 and price touches upper Bollinger Band
    - Uses ADX to filter for trending markets

    Demonstrates:
    - Fast RSI calculation
    - Fast Bollinger Bands
    - ADX for trend strength
    - Candlestick pattern recognition
    """

    def __init__(
        self,
        rsi_period: int = 14,
        bb_period: int = 20,
        bb_std: float = 2.0,
        adx_period: int = 14,
        adx_threshold: float = 15,  # Lowered from 20 - most markets have ADX 15-25
        **kwargs
    ):
        super().__init__(
            name="TALib_Example",
            rsi_period=rsi_period,
            bb_period=bb_period,
            bb_std=bb_std,
            adx_period=adx_period,
            adx_threshold=adx_threshold,
            **kwargs
        )
        self.rsi_period = rsi_period
        self.bb_period = bb_period
        self.bb_std = bb_std
        self.adx_period = adx_period
        self.adx_threshold = adx_threshold

    def generate_signals(self, data: pd.DataFrame) -> pd.Series:
        """Generate signals using TA-Lib indicators.

        IMPORTANT: After generating signals, use signal_validation.validate_signals()
        to check for signal imbalance before running full backtest. This catches
        common errors like too few buy signals or extreme AND/OR logic issues.
        """

        # Extract OHLCV data as numpy arrays (required by TA-Lib)
        open_prices = data['open'].values
        high = data['high'].values
        low = data['low'].values
        close = data['close'].values
        volume = data['volume'].values

        if USING_TALIB:
            # Use TA-Lib (fast C implementation)
            rsi = talib.RSI(close, timeperiod=self.rsi_period)
            upper, middle, lower = talib.BBANDS(
                close,
                timeperiod=self.bb_period,
                nbdevup=self.bb_std,
                nbdevdn=self.bb_std,
                matype=0  # SMA
            )
            adx = talib.ADX(high, low, close, timeperiod=self.adx_period)

            # Additional indicators available in TA-Lib
            macd, macd_signal, macd_hist = talib.MACD(close)
            atr = talib.ATR(high, low, close, timeperiod=14)
            obv = talib.OBV(close, volume)

            # Candlestick pattern recognition (100+ patterns!)
            hammer = talib.CDLHAMMER(open_prices, high, low, close)
            doji = talib.CDLDOJI(open_prices, high, low, close)
            engulfing = talib.CDLENGULFING(open_prices, high, low, close)

        else:
            # Fallback to 'ta' library
            from ta.momentum import RSIIndicator
            from ta.volatility import BollingerBands
            from ta.trend import ADXIndicator

            rsi_ind = RSIIndicator(close=pd.Series(close), window=self.rsi_period)
            rsi = rsi_ind.rsi().values

            bb_ind = BollingerBands(close=pd.Series(close), window=self.bb_period, window_dev=self.bb_std)
            upper = bb_ind.bollinger_hband().values
            middle = bb_ind.bollinger_mavg().values
            lower = bb_ind.bollinger_lband().values

            adx_ind = ADXIndicator(high=pd.Series(high), low=pd.Series(low),
                                   close=pd.Series(close), window=self.adx_period)
            adx = adx_ind.adx().values

            # Note: 'ta' library doesn't have candlestick patterns
            hammer = np.zeros(len(close))
            doji = np.zeros(len(close))
            engulfing = np.zeros(len(close))

        # Generate signals
        signals = pd.Series(0, index=data.index)

        # Only trade when there's a trend (ADX > threshold)
        trending_mask = adx > self.adx_threshold

        # Buy signals: Use OR to create more opportunities (less restrictive)
        # Any strong buy signal is enough when combined with trend filter
        buy_mask = (
            (
                (rsi < 30) |           # RSI oversold OR
                (close <= lower)       # Price at lower BB
            ) &
            trending_mask              # AND trending (risk filter)
        )

        # Sell signals: Use AND to be more selective (more restrictive)
        # Require multiple confirmations to exit a good position
        sell_mask = (
            (rsi > 70) &               # RSI overbought AND
            (close >= upper) &         # Price at upper BB AND
            trending_mask              # Trend still strong
        )

        # IMPORTANT: This creates balanced signals (more buys than sells)
        # The opposite (AND for buys, OR for sells) causes extreme imbalance

        # Enhanced signals with candlestick patterns
        # Hammer at support = strong buy signal
        if USING_TALIB:
            buy_mask = buy_mask | ((hammer != 0) & (close <= lower))
            sell_mask = sell_mask | ((engulfing < 0) & (close >= upper))  # Bearish engulfing

        signals[buy_mask] = 1
        signals[sell_mask] = -1

        # Print signal summary
        print(f"\nSignal Summary (TA-Lib Strategy):")
        print(f"  Buy signals: {(signals == 1).sum()}")
        print(f"  Sell signals: {(signals == -1).sum()}")
        print(f"  Flat days: {(signals == 0).sum()}")
        print(f"  Avg ADX: {np.nanmean(adx):.2f} (trending strength)")

        if USING_TALIB:
            print(f"  Hammer patterns detected: {(hammer != 0).sum()}")
            print(f"  Doji patterns detected: {(doji != 0).sum()}")
            print(f"  Engulfing patterns detected: {(engulfing != 0).sum()}")

        return signals

    def get_parameters(self) -> Dict[str, Any]:
        """Return strategy parameters."""
        return {
            'strategy': 'TALib_Example',
            'rsi_period': self.rsi_period,
            'bb_period': self.bb_period,
            'bb_std': self.bb_std,
            'adx_period': self.adx_period,
            'adx_threshold': self.adx_threshold,
            'using_talib': USING_TALIB
        }


# Available TA-Lib Indicator Groups (150+ total)
"""
Overlap Studies:
    BBANDS, DEMA, EMA, HT_TRENDLINE, KAMA, MA, MAMA, MAVP, MIDPOINT, MIDPRICE,
    SAR, SAREXT, SMA, T3, TEMA, TRIMA, WMA

Momentum Indicators:
    ADX, ADXR, APO, AROON, AROONOSC, BOP, CCI, CMO, DX, MACD, MACDEXT, MACDFIX,
    MFI, MINUS_DI, MINUS_DM, MOM, PLUS_DI, PLUS_DM, PPO, ROC, ROCP, ROCR, ROCR100,
    RSI, STOCH, STOCHF, STOCHRSI, TRIX, ULTOSC, WILLR

Volume Indicators:
    AD, ADOSC, OBV

Volatility Indicators:
    ATR, NATR, TRANGE

Price Transform:
    AVGPRICE, MEDPRICE, TYPPRICE, WCLPRICE

Cycle Indicators:
    HT_DCPERIOD, HT_DCPHASE, HT_PHASOR, HT_SINE, HT_TRENDMODE

Pattern Recognition (63 candlestick patterns):
    CDL2CROWS, CDL3BLACKCROWS, CDL3INSIDE, CDL3LINESTRIKE, CDL3OUTSIDE,
    CDL3STARSINSOUTH, CDL3WHITESOLDIERS, CDLABANDONEDBABY, CDLADVANCEBLOCK,
    CDLBELTHOLD, CDLBREAKAWAY, CDLCLOSINGMARUBOZU, CDLCONCEALBABYSWALL,
    CDLCOUNTERATTACK, CDLDARKCLOUDCOVER, CDLDOJI, CDLDOJISTAR, CDLDRAGONFLYDOJI,
    CDLENGULFING, CDLEVENINGDOJISTAR, CDLEVENINGSTAR, CDLGAPSIDESIDEWHITE,
    CDLGRAVESTONEDOJI, CDLHAMMER, CDLHANGINGMAN, CDLHARAMI, CDLHARAMICROSS,
    CDLHIGHWAVE, CDLHIKKAKE, CDLHIKKAKEMOD, CDLHOMINGPIGEON, CDLIDENTICAL3CROWS,
    CDLINNECK, CDLINVERTEDHAMMER, CDLKICKING, CDLKICKINGBYLENGTH, CDLLADDERBOTTOM,
    CDLLONGLEGGEDDOJI, CDLLONGLINE, CDLMARUBOZU, CDLMATCHINGLOW, CDLMATHOLD,
    CDLMORNINGDOJISTAR, CDLMORNINGSTAR, CDLONNECK, CDLPIERCING, CDLRICKSHAWMAN,
    CDLRISEFALL3METHODS, CDLSEPARATINGLINES, CDLSHOOTINGSTAR, CDLSHORTLINE,
    CDLSPINNINGTOP, CDLSTALLEDPATTERN, CDLSTICKSANDWICH, CDLTAKURI, CDLTASUKIGAP,
    CDLTHRUSTING, CDLTRISTAR, CDLUNIQUE3RIVER, CDLUPSIDEGAP2CROWS, CDLXSIDEGAP3METHODS

Statistical Functions:
    BETA, CORREL, LINEARREG, LINEARREG_ANGLE, LINEARREG_INTERCEPT, LINEARREG_SLOPE,
    STDDEV, TSF, VAR

Math Operators:
    ADD, DIV, MAX, MAXINDEX, MIN, MININDEX, MINMAX, MINMAXINDEX, MULT, SUB, SUM

Math Transform:
    ACOS, ASIN, ATAN, CEIL, COS, COSH, EXP, FLOOR, LN, LOG10, SIN, SINH, SQRT,
    TAN, TANH
"""
