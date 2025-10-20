---
name: Market Data
description: Fetch, cache, validate, and preprocess financial market data. Handles stocks via yfinance with intelligent caching and quality checks. Use when algorithms need market data, price history, or technical indicators.
---

# Market Data

I am the data layer for all trading algorithms. I handle fetching, caching, validation, and preprocessing of market data.

## Quick Start

```python
from market_data import get_data

# Basic usage - returns clean, validated data
df = get_data('SPY', start='2020-01-01', end='2023-01-01')

# With technical indicators
df = get_data('SPY',
              start='2020-01-01',
              end='2023-01-01',
              indicators=['SMA_20', 'RSI', 'BBands'])

# Multiple symbols (for portfolios, pairs trading)
data = get_data(['SPY', 'QQQ', 'IWM'],
                start='2020-01-01',
                end='2023-01-01')
```

## Core Principles

**1. Always cache**: Never fetch the same data twice
**2. Always validate**: Check for missing values, outliers, data quality
**3. Always preprocess**: Return analysis-ready data
**4. Fail gracefully**: Log issues to knowledge/data_issues.md

## Architecture

### Fetchers
Handle raw data acquisition from sources.

**Current fetchers:**
- `yfinance_fetcher.py` - Primary stock data source

**To add a new source:**
1. Inherit from `base_fetcher.py`
2. Implement `fetch()` and `validate()` methods
3. Register in `__init__.py`

### Cache Manager
Intelligent caching with staleness detection.

**Cache strategy:**
- Daily data: refresh if > 1 day old
- Intraday data: refresh if > 1 hour old
- Format: Parquet (fast, compressed)
- Location: `cache/{symbol}_{start}_{end}_{interval}.parquet`

### Preprocessors
Transform raw data into analysis-ready features.

**Standard preprocessing pipeline:**
1. Forward-fill missing values (market holidays)
2. Calculate returns (simple and log)
3. Detect and handle outliers (> 5 sigma)
4. Add requested technical indicators
5. Validate output quality

### Validators
Ensure data quality before use.

**Validation checks:**
- No missing dates (accounting for market holidays)
- No extreme values (> 5 sigma moves unless justified)
- Volume consistency (no suspicious zero-volume days)
- Price continuity (no unexplained gaps)

Issues are logged to `knowledge/data_issues.md` for review.

## API Reference

### get_data()

```python
def get_data(
    symbols: Union[str, List[str]],
    start: str,
    end: str,
    interval: str = '1d',
    indicators: Optional[List[str]] = None,
    force_refresh: bool = False,
    validate: bool = True
) -> Union[pd.DataFrame, Dict[str, pd.DataFrame]]
```

**Parameters:**
- `symbols`: Ticker symbol(s) - string for single, list for multiple
- `start`: Start date (YYYY-MM-DD)
- `end`: End date (YYYY-MM-DD)
- `interval`: Data frequency ('1d', '1h', '5m', etc.)
- `indicators`: List of technical indicators to add
- `force_refresh`: Skip cache, fetch fresh data
- `validate`: Run quality checks (recommended: True)

**Returns:**
- Single symbol: DataFrame with OHLCV + indicators
- Multiple symbols: Dict[symbol -> DataFrame]

**Raises:**
- `DataFetchError`: If fetch fails after retries
- `ValidationError`: If data quality checks fail

### Available Indicators

See `preprocessors/technical_indicators.py` for implementation.

**Trend:**
- `SMA_{period}` - Simple Moving Average (e.g., SMA_20, SMA_50)
- `EMA_{period}` - Exponential Moving Average
- `WMA_{period}` - Weighted Moving Average

**Momentum:**
- `RSI` - Relative Strength Index (14 period)
- `MACD` - MACD with signal line
- `Stochastic` - Stochastic oscillator

**Volatility:**
- `BBands` - Bollinger Bands (20 period, 2 std)
- `ATR` - Average True Range (14 period)
- `HV_{period}` - Historical Volatility

**Volume:**
- `OBV` - On-Balance Volume
- `VWAP` - Volume-Weighted Average Price
- `Volume_SMA_{period}` - Volume moving average

**Custom indicators:**
To request a new indicator, ask me and I'll:
1. Implement it in `technical_indicators.py`
2. Add it to this list
3. Update `knowledge/best_practices.md` with usage guidance

## Integration with algo-forge

The algo-forge skill depends on me. When generating algorithms:

**DO:**
```python
from market_data import get_data
df = get_data('SPY', start='2020-01-01', end='2023-01-01')
```

**DON'T:**
```python
import yfinance as yf  # ❌ Don't bypass market-data
df = yf.download('SPY', start='2020-01-01', end='2023-01-01')
```

Why? Because I provide:
- Consistent preprocessing
- Caching (faster iteration)
- Quality validation
- Error handling
- Evolution (I improve over time)
