# Market Data

The data layer for all trading algorithms. Handles fetching, caching, validation, and preprocessing of financial market data.

## Overview

Market Data is a Claude Code skill that provides clean, validated, analysis-ready market data with:

- **Intelligent Caching**: Never fetch the same data twice
- **Quality Validation**: Automatic checks for completeness, consistency, and continuity
- **Technical Indicators**: 15+ built-in indicators (RSI, MACD, Bollinger Bands, etc.)
- **Error Handling**: Automatic retries, graceful degradation, issue logging
- **Evolution**: Learns from usage patterns to improve over time

## Quick Start

```python
from market_data import get_data

# Basic usage
df = get_data('SPY', start='2020-01-01', end='2023-01-01')

# With technical indicators
df = get_data('SPY',
              start='2020-01-01',
              end='2023-01-01',
              indicators=['SMA_20', 'RSI', 'BBands'])

# Multiple symbols
data = get_data(['SPY', 'QQQ', 'IWM'],
                start='2020-01-01',
                end='2023-01-01')
```

## Directory Structure

```
market-data/
├── SKILL.md                    # Skill definition
├── README.md                   # This file
├── __init__.py                 # Main API
├── fetchers/
│   ├── base_fetcher.py         # Abstract base class
│   ├── yfinance_fetcher.py     # Stock data via yfinance
│   └── cache_manager.py        # Intelligent caching
├── preprocessors/
│   ├── technical_indicators.py # RSI, MACD, BBands, etc.
│   └── cleaning.py             # Data cleaning & feature engineering
├── validators/
│   └── data_quality.py         # Quality checks
├── cache/                      # Cached data (auto-managed)
└── knowledge/
    ├── data_issues.md          # Issue log
    └── best_practices.md       # Learned patterns
```

## Core Principles

1. **Always cache**: Never fetch the same data twice
2. **Always validate**: Check for missing values, outliers, quality issues
3. **Always preprocess**: Return analysis-ready data
4. **Fail gracefully**: Log issues, retry with backoff, use stale cache if needed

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

**Example Output:**
```
                Open   High    Low  Close    Volume  Returns  Log_Returns  SMA_20    RSI
Date
2023-01-03    380.0  385.2  378.5  383.1  75000000   0.0052       0.0052   381.5  52.3
2023-01-04    383.5  388.0  382.1  387.2  82000000   0.0107       0.0106   382.1  56.7
...
```

## Available Indicators

### Trend Indicators
- `SMA_{period}` - Simple Moving Average (e.g., `SMA_20`, `SMA_50`, `SMA_200`)
- `EMA_{period}` - Exponential Moving Average (e.g., `EMA_12`, `EMA_26`)

### Momentum Indicators
- `RSI` - Relative Strength Index (14 period, default)
- `MACD` - MACD with signal line and histogram
- `Stochastic` - Stochastic oscillator

### Volatility Indicators
- `BBands` - Bollinger Bands (upper, middle, lower)
- `ATR` - Average True Range (14 period)
- `HV_{period}` - Historical Volatility

### Volume Indicators
- `OBV` - On-Balance Volume
- `VWAP` - Volume-Weighted Average Price
- `Volume_SMA_{period}` - Volume moving average

## Usage Examples

### Example 1: Basic fetch with indicators

```python
from market_data import get_data

df = get_data(
    'AAPL',
    start='2022-01-01',
    end='2023-01-01',
    indicators=['SMA_20', 'SMA_50', 'RSI', 'BBands']
)

# Result has columns:
# Open, High, Low, Close, Volume, Returns, Log_Returns,
# SMA_20, SMA_50, RSI, BB_upper, BB_middle, BB_lower
```

### Example 2: Multiple symbols for portfolio

```python
symbols = ['SPY', 'QQQ', 'IWM', 'DIA']
data = get_data(symbols, start='2020-01-01', end='2023-01-01')

# Returns dict: {'SPY': df_spy, 'QQQ': df_qqq, ...}
for symbol, df in data.items():
    print(f"{symbol}: {len(df)} rows, Sharpe: {df['Returns'].mean() / df['Returns'].std():.2f}")
```

### Example 3: Intraday data

```python
# For intraday strategies
df = get_data(
    'SPY',
    start='2023-10-01',
    end='2023-10-19',
    interval='1h',
    indicators=['EMA_9', 'VWAP']
)
```

### Example 4: Force refresh

```python
# When you need guaranteed fresh data
df = get_data('SPY',
              start='2023-01-01',
              end='2023-10-19',
              force_refresh=True)  # Bypass cache
```

### Example 5: Cache management

```python
from market_data import cache

# View cache statistics
stats = cache.stats()
print(f"Cache size: {stats['size_mb']} MB")
print(f"Files: {stats['num_files']}")

# Clear old cache
cache.clear(older_than_days=30)

# Clear specific symbol
cache.clear(symbol='SPY')
```

## Data Quality Checks

Before returning data, the validator runs these checks:

**1. Completeness:**
- Expected number of trading days present
- No unexpected gaps (> 5 consecutive missing days)

**2. Consistency:**
- High >= Low for all days
- Close within [Low, High] range
- Volume >= 0

**3. Continuity:**
- No price jumps > 5 sigma (unless split/dividend)
- Volume patterns make sense (not all zeros)

Failed checks are logged to `knowledge/data_issues.md` with severity:
- **WARNING**: Data usable but suspicious
- **ERROR**: Data unusable

## Caching Details

**Cache key format:**
```
cache/{symbol}_{start}_{end}_{interval}_{hash}.parquet
```

Where `hash` is MD5 of indicator list (so same data with different indicators = different cache).

**Staleness rules:**
- `interval='1d'`: stale if > 1 day old
- `interval='1h'`: stale if > 1 hour old
- `interval='5m'`: stale if > 5 minutes old

## Integration with algo-forge

Algorithm Forge depends on Market Data. When generating algorithms:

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

**Why?**
- Consistent preprocessing
- Caching (faster iteration)
- Quality validation
- Error handling
- Evolution (improves over time)

## Error Handling

All errors are logged to `knowledge/data_issues.md` with:
- Timestamp
- Symbol
- Error type
- Attempted resolution
- Success/failure

**Common issues:**

**Missing data:**
- Try fetching with extended dates
- Forward-fill gaps if < 5 days
- Log to data_issues.md
- Raise ValidationError if unfixable

**API failures:**
- Retry 3 times with exponential backoff
- Check cache for stale data (use if < 7 days old)
- Log issue
- Suggest retry or use cached data

**Outliers:**
- Check if stock split/dividend (yfinance should adjust)
- Check financial news (major event?)
- If legitimate, keep data
- If data error, remove outlier and log

## Dependencies

**Required:**
```bash
pip install pandas numpy yfinance
```

**Optional:**
```bash
pip install pyarrow  # For faster Parquet I/O
pip install fastparquet  # Alternative Parquet engine
```

## Extending

### Adding a New Data Source

1. Create new fetcher inheriting from `BaseFetcher`:

```python
from fetchers.base_fetcher import BaseFetcher

class AlphaVantageFetcher(BaseFetcher):
    def fetch(self, symbol, start, end, interval='1d'):
        # Implement fetch logic
        pass

    def validate(self, df):
        # Implement validation
        pass
```

2. Update `__init__.py` to use new fetcher

### Adding a New Indicator

1. Add to `preprocessors/technical_indicators.py`:

```python
@staticmethod
def MyIndicator(df: pd.DataFrame, period: int) -> pd.Series:
    """My custom indicator"""
    # Implementation
    return result
```

2. Update `add_indicators()` method to handle new indicator

3. Document in SKILL.md and best_practices.md

## Evolution & Learning

Market Data tracks patterns and improves over time.

**What gets logged in `knowledge/best_practices.md`:**
- Which indicators are most requested (popularity)
- Which symbols have data quality issues (reliability)
- Which date ranges are frequently accessed (optimization)
- API failure patterns (resilience)

**Example learning:**
```markdown
## 2025-10-19: RSI most popular indicator

After 50 algorithm generations:
- RSI requested in 72% of strategies
- SMA_20/SMA_50 requested in 65%
- MACD requested in 48%

Action: Pre-compute RSI by default to speed up caching.
```

## Troubleshooting

**Q: Data fetch is slow**
A: Check cache. Use `force_refresh=False` (default) to use cached data. Clear old cache with `cache.clear(older_than_days=30)`.

**Q: Getting validation errors**
A: Check `knowledge/data_issues.md` for details. Symbol may have data quality issues. Try different date range or symbol.

**Q: Indicators not showing up**
A: Ensure indicator names are correct (e.g., `SMA_20` not `sma_20`). Check for warnings in output. Some indicators need minimum data (e.g., SMA_50 needs 50+ bars).

**Q: Cache growing too large**
A: Run `cache.clear(older_than_days=30)` periodically. Or clear specific symbols with `cache.clear(symbol='SPY')`.

## License

Part of the Nuvia algorithmic trading system.

## Support

For issues or questions:
- Check `knowledge/data_issues.md` for known issues
- Review `knowledge/best_practices.md` for guidance
- Refer to main Nuvia documentation

---

*Market Data - Clean, Validated, Analysis-Ready Market Data*
