# Algorithm Patterns Catalog

This file contains proven algorithm patterns that can be used as templates for new strategy generation.

## Time Series Patterns

### ARIMA (AutoRegressive Integrated Moving Average)
- **Use case**: Forecasting future values based on past patterns
- **Parameters**: p (lag order), d (degree of differencing), q (order of moving average)
- **Best for**: Stationary time series with clear autocorrelation
- **Limitations**: Assumes linear relationships, struggles with regime changes

### Prophet
- **Use case**: Time series with strong seasonal effects
- **Parameters**: Seasonality (daily, weekly, yearly), holidays
- **Best for**: Data with multiple seasonalities and missing values
- **Limitations**: Requires sufficient historical data

### LSTM (Long Short-Term Memory)
- **Use case**: Complex temporal dependencies
- **Parameters**: Hidden units, sequence length, dropout rate
- **Best for**: Non-linear patterns, multiple input features
- **Limitations**: Requires large datasets, prone to overfitting

## Mean Reversion Patterns

### Bollinger Bands
- **Use case**: Identify overbought/oversold conditions
- **Parameters**: Period (typically 20), standard deviations (typically 2)
- **Signals**: Buy at lower band, sell at upper band
- **Best for**: Range-bound markets
- **Limitations**: Fails in strong trends

### RSI (Relative Strength Index)
- **Use case**: Momentum oscillator for overbought/oversold
- **Parameters**: Period (typically 14)
- **Signals**: Buy < 30, sell > 70
- **Best for**: Mean-reverting instruments
- **Limitations**: Can stay overbought/oversold for extended periods

### Pairs Trading
- **Use case**: Trading spread between correlated assets
- **Parameters**: Cointegration threshold, z-score entry/exit
- **Best for**: Highly correlated pairs with stable relationships
- **Limitations**: Correlation can break down

## Momentum Patterns

### Trend Following
- **Use case**: Capture sustained directional moves
- **Parameters**: Moving average periods, breakout thresholds
- **Signals**: Buy on uptrend confirmation, sell on downtrend
- **Best for**: Trending markets
- **Limitations**: Whipsaws in choppy markets

### Breakout Detection
- **Use case**: Entry on price breaking support/resistance
- **Parameters**: Lookback period, volume confirmation
- **Best for**: Range-bound markets transitioning to trends
- **Limitations**: False breakouts are common

### MACD (Moving Average Convergence Divergence)
- **Use case**: Trend and momentum identification
- **Parameters**: Fast (12), slow (26), signal (9) periods
- **Signals**: Crossovers and divergences
- **Best for**: Medium-term trends
- **Limitations**: Lagging indicator

## Machine Learning Patterns

### Feature Engineering
- **Price features**: Returns, volatility, volume
- **Technical features**: RSI, MACD, Bollinger bands
- **Time features**: Day of week, month, time of day
- **Sentiment features**: News sentiment, social media
- **Best practices**: Normalize features, avoid look-ahead bias

### Model Selection
- **Random Forest**: Good baseline, handles non-linearity
- **XGBoost**: Better performance, needs tuning
- **Neural Networks**: Best for complex patterns, needs large data
- **Ensemble**: Combine multiple models for robustness

## Risk Management Patterns

### Position Sizing
- **Fixed fractional**: Risk fixed % of capital per trade
- **Kelly criterion**: Optimal position size based on edge
- **Volatility-based**: Scale position by inverse volatility
- **Best practices**: Never risk more than 2% per trade

### Stop Losses
- **Fixed percentage**: Exit if loss exceeds X%
- **ATR-based**: Use Average True Range for dynamic stops
- **Time-based**: Exit if no favorable move within timeframe
- **Best practices**: Always use stops, avoid moving them wider

### Hedging
- **Delta hedging**: Offset directional exposure
- **Pair hedging**: Long/short correlated assets
- **Options**: Use puts/calls for tail risk protection
- **Best practices**: Hedge reduces returns but also risk

### Circuit Breakers (Added 2025-10-19)
- **Use case**: Prevent catastrophic losses during extreme drawdowns
- **Parameters**: Max portfolio drawdown threshold (e.g., 20%), recovery period (e.g., 20 days)
- **Mechanism**: Close all positions when drawdown exceeds threshold, pause trading during recovery
- **Best practices**:
  - Set threshold below catastrophic level but above normal volatility (15-20%)
  - Include recovery period to reset peak equity and allow market stabilization
  - Don't set threshold too tight (will trigger too often)
- **Evidence**: Prevented complete disaster in 2022 bear market (stopped at -20.15% vs potential -40%+)

## Regime Detection Patterns (Added 2025-10-19)

### Volatility-Based Regime Detection
- **Use case**: Identify when to use mean reversion vs trend-following strategies
- **Parameters**: ATR percentile threshold, BB width percentile, persistence days
- **Implementation**:
  - **High Volatility (Mean Reverting)**: ATR percentile > 70% OR BB width percentile > 80%
  - **Low Volatility (Trending)**: ATR percentile < 70% AND BB width percentile < 80%
  - **Persistence Filter**: Require regime to persist N days (e.g., 5) before switching
- **Best practices**:
  - Use rolling percentiles (e.g., 50-day lookback) to adapt to changing volatility
  - Combine multiple volatility measures for robustness
  - Persistence filter prevents whipsaws but adds lag
- **Limitations**: May misclassify regime during transitions

### Trend-Based Regime Detection
- **Use case**: Identify trending up, trending down, or sideways markets
- **Parameters**: Fast SMA period (e.g., 50), slow SMA period (e.g., 200)
- **Signals**:
  - **Trending Up**: SMA_50 > SMA_200
  - **Trending Down**: SMA_50 < SMA_200
  - **Combine with volatility**: Low ATR = trending, high ATR = mean reverting
- **Best practices**: Validate with price action, not just indicators
- **Limitations**: Lagging (by design), misses early trend changes

### Multi-Regime Strategy Composition
- **Use case**: Apply different strategies based on detected regime
- **Pattern**: IF regime == X THEN use strategy_X ELSE use strategy_Y
- **Example**:
  - Trending Up regime → Momentum strategy
  - Trending Down regime → Inverse momentum or cash
  - Mean Reverting regime → Bollinger Band mean reversion
- **Best practices**:
  - Ensure each regime strategy is profitable in isolation
  - Don't use too many regimes (2-3 is optimal)
  - Backtest each regime independently before combining
- **Critical lesson**: If any regime strategy loses money, the entire system suffers
- **Evidence**: Multi-regime system with 1 losing component (Trending Up: -$1,168) destroyed overall performance

## Advanced Library Patterns (Added 2025-10-19)

### TA-Lib for Technical Indicators
- **Use case**: Fast, optimized technical indicator calculations
- **Advantages**: Industry-standard, battle-tested, optimized C implementation
- **Setup**: `brew install ta-lib` then `pip install TA-Lib`
- **Common functions**:
  - `talib.SMA()` - Simple Moving Average
  - `talib.RSI()` - Relative Strength Index
  - `talib.BBANDS()` - Bollinger Bands
  - `talib.ATR()` - Average True Range
  - `talib.MACD()` - Moving Average Convergence Divergence
- **Best for**: Production-grade strategies requiring performance

### Statsmodels for Statistical Analysis
- **Use case**: Statistical tests and time series models
- **Common applications**:
  - **ADF Test**: Test for mean reversion (Augmented Dickey-Fuller)
  - **ARIMA**: Time series forecasting
  - **GARCH**: Volatility modeling
  - **Cointegration**: Pairs trading validation
- **Example**: Test if a strategy truly has mean reversion vs random walk
- **Best for**: Validating statistical assumptions of strategies

### Prophet for Trend Forecasting
- **Use case**: Complement mean reversion with trend detection
- **Advantages**: Handles seasonality, missing data, outliers
- **Pattern**: Use Prophet to detect long-term trend, mean revert around it
- **Best for**: Strategies that need trend baseline + short-term mean reversion
