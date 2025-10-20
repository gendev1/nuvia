# Data Best Practices

Learned patterns and recommendations for data handling.

## Indicator Popularity

(Updated by synthesis script and usage patterns)

**Most Requested Indicators:**
- RSI - Relative Strength Index (momentum)
- SMA_20, SMA_50 - Moving averages (trend)
- BBands - Bollinger Bands (volatility)
- MACD - Moving Average Convergence Divergence (momentum)

## Symbols with Data Quality

**Reliable Symbols:**
- Major indices (SPY, QQQ, DIA, IWM)
- Large cap stocks (AAPL, MSFT, GOOGL, etc.)
- Major ETFs
- High volume stocks

**Potentially Problematic:**
- Low volume stocks: May have irregular data
- Recent IPOs: Limited history
- Delisted stocks: Incomplete data
- Penny stocks: Data quality varies

## Common Patterns

### Date Range Selection
- **For daily strategies:** Use at least 2 years of history
- **For intraday:** Use at least 1 month
- **Always include pre-period** for indicator warmup (e.g., 50 days for SMA_50)

### Indicator Combinations

**Trend + Momentum:**
- SMA + RSI (identify trending markets with overbought/oversold)
- EMA crossovers + Volume (confirm trend strength)

**Volatility Breakout:**
- BBands + ATR (identify breakout candidates)
- BBands + Volume (confirm volume expansion)

**Volume Confirmation:**
- Price indicators + OBV (confirm price moves with volume)
- VWAP + Volume (intraday volume-weighted levels)

### Data Frequency

**Daily (1d):**
- Best for: Swing trading, position trading
- Warmup period: 200+ bars for meaningful indicators
- Cache duration: 1 day

**Hourly (1h):**
- Best for: Day trading, short-term strategies
- Warmup period: 50+ bars
- Cache duration: 1 hour

**Minute (5m, 15m):**
- Best for: Scalping, very short-term
- Warmup period: 100+ bars (days of data)
- Cache duration: Equal to interval

## Error Handling

### Missing Data
- **Market holidays:** Forward-fill up to 5 days
- **Data gaps > 5 days:** Log warning, investigate
- **Incomplete recent data:** Retry fetch after delay

### API Failures
- **Retry strategy:** 3 attempts with exponential backoff
- **Use cache:** If data < 7 days old, acceptable for backtesting
- **Alternative sources:** Consider implementing backup fetchers

### Outliers
- **> 5 sigma moves:** Review but don't auto-remove
- **Check for:** Stock splits, dividends, corporate actions
- **Legitimate events:** Keep data, add annotation
- **Data errors:** Remove and log

## Performance Tips

### Caching
- **Always use cache** for repeated backtests
- **Clear old cache** periodically (> 30 days)
- **Symbol-specific clear** when updating single symbol

### Batch Fetching
- **Multiple symbols:** Use get_data(['A', 'B', 'C']) instead of individual calls
- **yfinance optimization:** Batch download is faster
- **Trade-off:** All-or-nothing on errors

### Indicator Computation
- **Pre-compute common indicators:** RSI, SMA_20, SMA_50
- **Lazy computation:** Only compute requested indicators
- **Reuse DataFrames:** Don't fetch same data multiple times

---

(This file will be updated based on actual usage patterns and learnings)
