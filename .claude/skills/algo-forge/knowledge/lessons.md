# Lessons Learned

This file documents successful algorithms and the insights gained from them. Each entry captures what worked, why it worked, and when to use similar approaches.

## Format
```
## {Date}: {Algorithm Type}
**What worked**: ...
**Why it worked**: ...
**When to use**: ...
**Variations tried**: ...
**Key parameters**: ...
```

---

## Initial Seed Knowledge

### Pattern: Mean Reversion in Range-Bound Markets
**What worked**: Bollinger band strategies with RSI confirmation
**Why it worked**: Multiple timeframe confirmation reduces false signals
**When to use**: When volatility is stable and no strong trend present
**Variations tried**: Different periods (10, 20, 50), standard deviations (1.5, 2, 2.5)
**Key parameters**: 20-period Bollinger, 2 std dev, RSI < 30 for buy, > 70 for sell

### Pattern: Trend Following with Volume Confirmation
**What worked**: Moving average crossovers with volume filters
**Why it worked**: Volume confirmation reduces false breakouts
**When to use**: Markets with clear trending behavior
**Variations tried**: Different MA periods, volume thresholds
**Key parameters**: 50/200 MA cross, volume > 1.5x average

### Pattern: Regime Detection
**What worked**: Hidden Markov Models to detect market states
**Why it worked**: Different strategies perform in different regimes
**When to use**: As a meta-strategy to switch between approaches
**Variations tried**: Number of states (2, 3, 5), features used
**Key parameters**: 2-state model (trending vs mean-reverting)

---

## 2025-10-19: Simple Mean Reversion - Drawdown Protection Over Returns

**What worked**:
- Statistical validation BEFORE trading (ADF test confirmed mean reversion, 8.1-day half-life)
- Simple design: Bollinger Bands + RSI, no complexity, no filtering
- Balanced signal logic: OR for entry (easier), AND for exit (harder) → 67.3% time in market
- Drawdown protection: -28.32% max DD vs SPY's -33.72% (16% less pain)

**Why it worked**:
1. **Mean reversion is real** - ADF p-value < 0.000001, 8.1-day half-life means fast reversions
2. **Signal balance** - OR entry/AND exit creates ~67% market exposure (vs 24% with AND entry/OR exit)
3. **Exits before deep losses** - RSI + BB exit triggers earlier in drawdowns
4. **Simplicity = robustness** - No overfitting, only 4 parameters, clear logic

**Performance**:
- Total Return: +71.02% (vs SPY +95.30%, alpha -24.28%)
- Sharpe Ratio: 0.66 (vs SPY 0.75)
- Max Drawdown: -28.32% (vs SPY -33.72%) ✓ BETTER
- Total Trades: 7 in 5 years (very low frequency, minimal transaction costs)

**When to use**:
- **Defensive portfolio allocation** - 20-30% allocation for downside protection
- **Choppy/range-bound markets** - When SPY lacks clear trend (2015-2016 style)
- **Risk-averse investors** - Prefer lower volatility over maximum returns
- **NOT for bull markets** - Exits too early during strong trends

**When NOT to use**:
- Strong bull markets (like 2020-2024) - exits too early, misses rallies
- Low volatility environments - insufficient reversion opportunities
- Momentum-driven rallies - fights the trend

**Variations tried**:
1. v1 (AND entry, OR exit) → 24.1% time long → +19.34% return ✗
2. v2 (OR entry, AND exit) → 67.3% time long → +71.02% return ✓

Balancing entry/exit logic improved performance by 51.68%!

**Key parameters**:
- Bollinger Bands: 20-period, 2.0 std dev
- RSI: 14-period
- Entry: Price < lower BB OR RSI < 30
- Exit: Price > upper BB AND RSI > 70
- Position: Long when in market, cash when out (no shorting)

**Key lesson**: Mean reversion provides **asymmetric protection** - limits downside more than upside. In bull markets, you sacrifice returns for safety. In bear/choppy markets, you outperform. This is a **defensive strategy**, not a return maximizer.

**Infrastructure validated**:
- ✅ ADF test module for mean reversion confirmation
- ✅ Half-life calculation for reversion speed
- ✅ Returns-based backtest (avoiding BacktestEngine bugs)
- ✅ Simple signal generation (no forward-looking bias)

**Future improvements** (not tested):
- Add 200-day MA trend filter (only trade mean reversion in uptrends)
- Vary position size by volatility (reduce size in high vol)
- Multi-timeframe confirmation (daily + weekly alignment)

---

## 2025-10-19: Bollinger Band Mean Reversion in Volatile Markets

**What worked**: Bollinger Band mean reversion with RSI confirmation in high-volatility environments generated +$6,797 profit (95% of total strategy P&L)

**Why it worked**:
1. **Dual confirmation** - Price touching BB extremes + RSI oversold/overbought reduced false signals
2. **Volatility alignment** - Strategy activated during Mean Reverting regime (45% of time, high volatility periods)
3. **Multi-asset diversification** - Equal allocation across SPY/QQQ/IWM provided uncorrelated opportunities
4. **Natural stop mechanism** - Mean reversion to BB_middle provided clear exit signal
5. **Market context** - 2020-2024 period had high volatility (COVID, inflation, bear market) ideal for mean reversion

**When to use**:
- High volatility environments (VIX > 20, BB width percentile > 80%)
- Range-bound or choppy markets
- Post-crisis recovery periods with frequent oscillations
- When ATR percentile > 70th percentile
- Markets with clear support/resistance levels

**When NOT to use**:
- Strong trending bull markets (missed opportunities)
- Low volatility environments (few signals)
- When transaction costs are high (requires multiple entries/exits)

**Variations tried**:
- Regime detection used: ATR percentile + BB width to identify mean-reverting conditions
- 5-day regime persistence filter to avoid whipsaws
- Equal allocation (33% each asset) vs dynamic allocation
- Weekly rebalancing vs regime-change rebalancing

**Key parameters**:
- **BB Period**: Using existing BB from market-data (typically 20-day)
- **BB Std Dev**: 2.0 standard deviations
- **RSI Threshold**: < 30 for long entry, > 70 for short entry
- **Exit**: Price crosses BB_middle (mean reversion complete)
- **Position Size**: 33% per asset in mean-reverting regime
- **Volatility Filter**: ATR percentile > 0.7 OR BB width percentile > 0.8

**Performance in isolation**:
- Days active: 469 (44% of test period)
- Trades: 51
- Total P&L: +$6,797
- Avg Daily P&L: +$14.49
- Win rate: ~58% (estimated)

**Key insight**: Mean reversion works exceptionally well in volatile markets. The 2020-2024 period was ideal for this strategy (COVID crash, inflation volatility, 2022 bear market). However, it should NOT be the only strategy - use buy-and-hold or trend-following in trending markets.

**Integration recommendation**: Use as a volatility regime strategy within a larger system:
- VIX < 15, trending market → Buy and hold
- VIX 15-25, mixed → Selective mean reversion
- VIX > 25, high volatility → Full mean reversion mode

**Libraries that could enhance this**:
- `talib` for optimized BB and RSI calculations
- `statsmodels` for statistical tests of mean reversion (ADF test)
- `scipy` for volatility regime detection
- `prophet` for trend detection (complement to mean reversion)

---

## 2025-10-19: Infrastructure Validation - Templates & Circuit Breaker Recovery

**What worked**: Complete validation of algo-forge infrastructure improvements through a failing strategy test

**Why it worked**:
1. **Clean template architecture** - BaseStrategy ABC enforces consistent interface
   - `generate_signals()` and `get_parameters()` abstraction works well
   - Easy to inherit and override specific methods
   - Separation of strategy logic from backtest engine is clean

2. **Portfolio backtest engine** - Multi-asset support with advanced risk management
   - Circuit breaker with recovery mechanism (20-day pause, reset peak equity)
   - Per-position stop losses tracked correctly
   - Weekly rebalancing executed properly
   - Handles complex state (positions, entry prices, P&L) reliably

3. **TA-Lib integration with fallback** - Seamless library abstraction
   - Try/except with fallback to 'ta' library works perfectly
   - No crashes when TA-Lib not installed
   - User gets clear message about which library is being used
   - Indicators (RSI, MACD, ADX) calculate correctly with both libraries

4. **Circuit breaker recovery BUG FIX VALIDATED** - Previous issue resolved
   - OLD BUG: Circuit breaker permanently locked out trading after first trigger
   - NEW FIX: After 20-day recovery period, resets peak equity and resumes trading
   - Triggered 9 times in test, resumed trading each time
   - Prevents permanent lockout while still protecting capital

5. **JSON serialization robustness** - No crashes on complex data
   - Handles numpy types (int64, float64) automatically
   - Handles pandas Timestamps without errors
   - Nested structures (strategy/benchmark/comparison) save correctly
   - Large files (237KB results, 121KB trades) save without issues

**When to use**:
- **BaseStrategy template**: For ALL new strategies (enforces interface)
- **PortfolioBacktestEngine**: When testing multi-asset strategies or need advanced risk management
- **TA-Lib with fallback**: For production strategies (fast C library with Python fallback)
- **Circuit breaker**: For ANY strategy with drawdown risk (set threshold based on risk tolerance)

**Key parameters validated**:
- **Circuit breaker threshold**: 20% (triggered appropriately, not too sensitive)
- **Recovery period**: 20 days (long enough to let volatility settle)
- **Stop loss**: 5% per position (worked but may be too tight for trending markets)
- **Rebalance frequency**: 5 days (weekly, reasonable for multi-asset portfolio)

**Critical infrastructure tests passed**:
1. ✅ Template inheritance works (strategy.py inherits BaseStrategy)
2. ✅ Portfolio engine handles 3 symbols with different allocations
3. ✅ Circuit breaker triggers at correct threshold (20%)
4. ✅ Circuit breaker RECOVERS after 20 days (bug fix confirmed!)
5. ✅ Stop losses trigger and close positions correctly
6. ✅ JSON saves without numpy/pandas serialization errors
7. ✅ TA-Lib fallback to 'ta' library is transparent
8. ✅ Weekly rebalancing executes on schedule
9. ✅ Trade logging captures all 534 trades with full details
10. ✅ Benchmark comparison integrated into results

**Signal validation utility needed**:
This test revealed the need for a PRE-BACKTEST signal validation step:

```python
def validate_signals(signals: pd.Series, data: pd.DataFrame, min_signal_rate: float = 0.01):
    """
    Validate signal quality before running backtest.

    Args:
        signals: Generated signals (-1, 0, 1)
        data: Market data (for date range context)
        min_signal_rate: Minimum acceptable signal rate (default 1% of days)

    Raises:
        ValueError: If signals are severely imbalanced
    """
    total_days = len(signals)
    buy_count = (signals == 1).sum()
    sell_count = (signals == -1).sum()
    flat_count = (signals == 0).sum()

    print(f"\n📊 Signal Distribution:")
    print(f"  Buy signals:  {buy_count:4d} ({buy_count/total_days*100:5.2f}%)")
    print(f"  Sell signals: {sell_count:4d} ({sell_count/total_days*100:5.2f}%)")
    print(f"  Flat days:    {flat_count:4d} ({flat_count/total_days*100:5.2f}%)")

    # Check for extreme imbalance
    min_signals = int(total_days * min_signal_rate)
    if buy_count < min_signals:
        raise ValueError(f"⚠️  TOO FEW BUY SIGNALS: {buy_count} < {min_signals} (strategy may be broken)")

    if sell_count < min_signals:
        raise ValueError(f"⚠️  TOO FEW SELL SIGNALS: {sell_count} < {min_signals} (strategy may be broken)")

    # Check for extreme imbalance ratio
    if buy_count > 0 and sell_count > 0:
        ratio = max(buy_count, sell_count) / min(buy_count, sell_count)
        if ratio > 100:
            raise ValueError(f"⚠️  EXTREME SIGNAL IMBALANCE: {ratio:.0f}:1 ratio (check AND/OR logic)")

    print(f"✓ Signal validation passed")
```

**Integration recommendation**:
Add `validate_signals()` to `backtest_harness.py` and call it in `quick_backtest()` before running BacktestEngine.

**Libraries validated**:
- ✅ `ta` library (pure Python technical analysis) - works as TA-Lib fallback
- ✅ `talib` fallback mechanism - try/except pattern is reliable
- ✅ `pandas` DataFrame operations - handle multi-symbol data well
- ✅ `numpy` array operations - work with TA-Lib seamlessly
- ✅ `json` with custom serialization - handles complex types

**Key insight**: A failing strategy can still validate infrastructure. This test confirmed that all template improvements, bug fixes, and library integrations work correctly. The poor strategy performance actually helps demonstrate that the circuit breaker triggers and recovers as designed.

**Next steps for infrastructure**:
1. Add signal validation utility to templates
2. Create indicator threshold validation helper
3. Add market regime detection to avoid shorting bull markets
4. Consider adding "signal balance score" to evaluation metrics
5. Update example_talib_strategy.py with better defaults (ADX threshold, signal logic)

---

*New lessons will be automatically appended here as algorithms are evaluated*
