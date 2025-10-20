# Advanced Library Usage Guide for Algo-Forge

This guide shows how to integrate professional trading libraries into your algo-forge strategies.

## Installation

```bash
# Install algo-forge requirements
cd /Users/eswar/Desktop/nuvia/.claude/skills/algo-forge
pip install -r requirements.txt

# For TA-Lib (requires system library first)
# macOS:
brew install ta-lib
pip install TA-Lib

# Linux:
# wget http://prdownloads.sourceforge.net/ta-lib/ta-lib-0.4.0-src.tar.gz
# tar -xzf ta-lib-0.4.0-src.tar.gz && cd ta-lib/
# ./configure --prefix=/usr && make && sudo make install
# pip install TA-Lib
```

---

## 1. TA-Lib - Technical Analysis Library

### Why Use TA-Lib?
- **10-100x faster** than pandas calculations
- Industry-standard implementations
- 150+ technical indicators
- Battle-tested in production

### Example: Using TA-Lib in Strategy

```python
import talib
import numpy as np
from base_strategy import BaseStrategy

class TALibStrategy(BaseStrategy):
    """Strategy using TA-Lib for optimized indicators."""

    def generate_signals(self, data: pd.DataFrame) -> pd.Series:
        close = data['close'].values
        high = data['high'].values
        low = data['low'].values
        volume = data['volume'].values

        # Fast RSI calculation
        rsi = talib.RSI(close, timeperiod=14)

        # Fast Bollinger Bands
        upper, middle, lower = talib.BBANDS(
            close,
            timeperiod=20,
            nbdevup=2,
            nbdevdn=2,
            matype=0  # SMA
        )

        # Advanced indicators not in pandas
        adx = talib.ADX(high, low, close, timeperiod=14)  # Trend strength
        atr = talib.ATR(high, low, close, timeperiod=14)  # Volatility
        obv = talib.OBV(close, volume)  # Volume indicator

        # Pattern recognition
        hammer = talib.CDLHAMMER(data['open'], high, low, close)
        doji = talib.CDLDOJI(data['open'], high, low, close)

        # Generate signals
        signals = pd.Series(0, index=data.index)
        signals[(close < lower) & (rsi < 30)] = 1  # Buy
        signals[(close > upper) & (rsi > 70)] = -1  # Sell

        return signals
```

### Available Indicator Groups

**Overlap Studies**: SMA, EMA, WMA, BBANDS, SAR
**Momentum**: RSI, MACD, STOCH, ADX, CCI, MOM
**Volume**: OBV, AD, ADOSC
**Volatility**: ATR, NATR, TRANGE
**Pattern Recognition**: 60+ candlestick patterns
**Statistical**: BETA, CORREL, STDDEV, VAR

---

## 2. Statsmodels - Statistical Analysis

### Why Use Statsmodels?
- Test statistical assumptions
- Validate mean reversion
- Time series forecasting (ARIMA, SARIMAX)
- Cointegration tests for pairs trading

### Example: Test Mean Reversion

```python
from statsmodels.tsa.stattools import adfuller
from statsmodels.tsa.arima.model import ARIMA
import pandas as pd

class StatisticallyValidatedStrategy(BaseStrategy):
    """Strategy that validates mean reversion statistically."""

    def __init__(self, **kwargs):
        super().__init__(name="Statistical_MeanReversion", **kwargs)
        self.is_mean_reverting = False

    def validate_mean_reversion(self, prices: pd.Series) -> bool:
        """
        Use Augmented Dickey-Fuller test to check if prices mean revert.

        Returns:
            True if stationary (mean reverting), False otherwise
        """
        # ADF test: null hypothesis = non-stationary (random walk)
        result = adfuller(prices.dropna())
        adf_stat = result[0]
        p_value = result[1]

        # If p-value < 0.05, reject null, prices are stationary
        is_stationary = p_value < 0.05

        print(f"ADF Test: statistic={adf_stat:.4f}, p-value={p_value:.4f}")
        print(f"Mean reversion: {is_stationary}")

        return is_stationary

    def generate_signals(self, data: pd.DataFrame) -> pd.Series:
        # First, validate that mean reversion strategy makes sense
        self.is_mean_reverting = self.validate_mean_reversion(data['close'])

        if not self.is_mean_reverting:
            print("⚠️  WARNING: Prices not mean-reverting! Use trend strategy instead.")
            # Return empty signals or switch to trend-following
            return pd.Series(0, index=data.index)

        # Proceed with mean reversion strategy
        # ... (your BB/RSI logic here)
```

### Example: ARIMA Forecasting

```python
from statsmodels.tsa.arima.model import ARIMA

def forecast_next_return(prices: pd.Series, order=(5,1,0)):
    """
    Use ARIMA to forecast next period return.

    Args:
        prices: Historical price series
        order: (p, d, q) - AR order, differencing, MA order

    Returns:
        Forecasted next return
    """
    returns = prices.pct_change().dropna()

    # Fit ARIMA model
    model = ARIMA(returns, order=order)
    fitted = model.fit()

    # Forecast next period
    forecast = fitted.forecast(steps=1)

    return forecast[0]
```

### Example: Pairs Trading Cointegration

```python
from statsmodels.tsa.stattools import coint

def test_cointegration(prices1: pd.Series, prices2: pd.Series):
    """
    Test if two price series are cointegrated (suitable for pairs trading).

    Returns:
        (is_cointegrated, p_value, spread)
    """
    score, p_value, _ = coint(prices1, prices2)

    is_cointegrated = p_value < 0.05

    # Calculate spread
    spread = prices1 - prices2

    return is_cointegrated, p_value, spread
```

---

## 3. Prophet - Time Series Forecasting

### Why Use Prophet?
- Handles missing data and outliers
- Captures seasonality automatically
- Can detect trend changes
- Good for longer-term forecasting

### Example: Trend + Mean Reversion Hybrid

```python
from prophet import Prophet
import pandas as pd

class ProphetHybridStrategy(BaseStrategy):
    """Use Prophet for trend, mean revert around predicted trend."""

    def __init__(self, **kwargs):
        super().__init__(name="Prophet_Hybrid", **kwargs)

    def forecast_trend(self, data: pd.DataFrame, periods=5):
        """
        Use Prophet to forecast trend for next N periods.

        Returns:
            DataFrame with forecasted trend
        """
        # Prophet requires 'ds' (date) and 'y' (value) columns
        df_prophet = pd.DataFrame({
            'ds': data.index,
            'y': data['close']
        })

        # Fit model
        model = Prophet(
            daily_seasonality=False,
            weekly_seasonality=True,
            yearly_seasonality=False,
            changepoint_prior_scale=0.05  # Flexibility of trend
        )
        model.fit(df_prophet)

        # Make forecast
        future = model.make_future_dataframe(periods=periods)
        forecast = model.predict(future)

        return forecast[['ds', 'yhat', 'yhat_lower', 'yhat_upper']]

    def generate_signals(self, data: pd.DataFrame) -> pd.Series:
        # Get trend forecast
        forecast = self.forecast_trend(data)
        current_trend = forecast['yhat'].iloc[-len(data):]

        # Calculate deviation from trend
        deviation = data['close'] - current_trend.values
        deviation_std = deviation.std()

        # Mean revert around predicted trend
        signals = pd.Series(0, index=data.index)
        signals[deviation < -2 * deviation_std] = 1   # Buy when below trend
        signals[deviation > 2 * deviation_std] = -1   # Sell when above trend

        return signals
```

---

## 4. SciPy - Scientific Computing

### Example: Advanced Regime Detection with Statistical Tests

```python
from scipy import stats
from scipy.signal import find_peaks

class AdvancedRegimeDetector:
    """Use statistical methods for robust regime detection."""

    def detect_volatility_regimes(self, returns: pd.Series, n_regimes=2):
        """
        Use Gaussian Mixture Model to detect volatility regimes.
        """
        from sklearn.mixture import GaussianMixture

        # Calculate rolling volatility
        volatility = returns.rolling(20).std()

        # Fit GMM
        gmm = GaussianMixture(n_components=n_regimes)
        regimes = gmm.fit_predict(volatility.values.reshape(-1, 1))

        return pd.Series(regimes, index=returns.index)

    def detect_trend_changes(self, prices: pd.Series, prominence=0.02):
        """
        Detect significant peaks and troughs (trend changes).
        """
        # Find peaks (resistance levels)
        peaks, _ = find_peaks(prices, prominence=prominence * prices.mean())

        # Find troughs (support levels)
        troughs, _ = find_peaks(-prices, prominence=prominence * prices.mean())

        return peaks, troughs
```

---

## 5. XGBoost - Machine Learning

### Example: ML-Enhanced Signal Generation

```python
import xgboost as xgb
from sklearn.model_selection import train_test_split

class MLEnhancedStrategy(BaseStrategy):
    """Use XGBoost to predict profitable entry points."""

    def __init__(self, **kwargs):
        super().__init__(name="ML_Enhanced", **kwargs)
        self.model = None

    def create_features(self, data: pd.DataFrame):
        """Engineer features for ML model."""
        features = pd.DataFrame(index=data.index)

        # Price features
        features['returns'] = data['close'].pct_change()
        features['volatility'] = features['returns'].rolling(20).std()

        # Technical indicators
        features['rsi'] = talib.RSI(data['close'].values)
        features['macd'], features['signal'], _ = talib.MACD(data['close'].values)

        # Volume features
        features['volume_ratio'] = data['volume'] / data['volume'].rolling(20).mean()

        # Label: 1 if profitable to buy, 0 otherwise
        future_return = data['close'].shift(-5) / data['close'] - 1
        features['target'] = (future_return > 0.02).astype(int)

        return features.dropna()

    def train_model(self, data: pd.DataFrame):
        """Train XGBoost model."""
        features = self.create_features(data)

        X = features.drop('target', axis=1)
        y = features['target']

        X_train, X_val, y_train, y_val = train_test_split(
            X, y, test_size=0.2, shuffle=False
        )

        self.model = xgb.XGBClassifier(
            max_depth=5,
            learning_rate=0.1,
            n_estimators=100
        )
        self.model.fit(X_train, y_train)

        score = self.model.score(X_val, y_val)
        print(f"Model accuracy: {score:.2%}")

    def generate_signals(self, data: pd.DataFrame) -> pd.Series:
        if self.model is None:
            self.train_model(data)

        features = self.create_features(data)
        X = features.drop('target', axis=1)

        # Predict
        predictions = self.model.predict_proba(X)[:, 1]  # Probability of profit

        # Generate signals based on confidence
        signals = pd.Series(0, index=data.index)
        signals[predictions > 0.7] = 1   # High confidence buy
        signals[predictions < 0.3] = -1  # High confidence sell

        return signals
```

---

## Best Practices

### 1. Always Install Requirements First
```bash
pip install -r .claude/skills/algo-forge/requirements.txt
```

### 2. Validate Statistical Assumptions
- Use ADF test before mean reversion strategies
- Use cointegration test before pairs trading
- Check for stationarity in time series

### 3. Combine Multiple Libraries
```python
# Example: TA-Lib for indicators + Statsmodels for validation
def robust_strategy(data):
    # Fast indicator calculation with TA-Lib
    rsi = talib.RSI(data['close'].values)

    # Statistical validation with statsmodels
    is_mean_reverting = adfuller(data['close'])[1] < 0.05

    # Forecasting with Prophet
    forecast = prophet_model.predict(future)

    # ML prediction with XGBoost
    ml_signal = xgb_model.predict(features)

    # Combine all signals
    final_signal = combine_signals(rsi, is_mean_reverting, forecast, ml_signal)
    return final_signal
```

### 4. Document Which Library You Use
Add to strategy metadata:
```json
{
  "libraries_used": ["talib", "statsmodels", "prophet"],
  "validation": "ADF test confirmed mean reversion (p=0.023)"
}
```

---

## Quick Reference

| Task | Library | Function |
|------|---------|----------|
| Fast RSI | TA-Lib | `talib.RSI(close, 14)` |
| Test mean reversion | statsmodels | `adfuller(prices)` |
| Forecast trend | Prophet | `Prophet().fit().predict()` |
| Cointegration | statsmodels | `coint(s1, s2)` |
| ML prediction | XGBoost | `XGBClassifier().fit().predict()` |
| Volatility regime | scipy | `GaussianMixture()` |
| Pattern recognition | TA-Lib | `talib.CDLHAMMER()` |

---

*Last updated: 2025-10-19*
*For examples, see: `.claude/skills/algo-forge/examples/`*
