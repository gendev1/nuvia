# Strategy Development Best Practices

Quick reference guide for developing trading algorithms in algo-forge.

**Last Updated:** 2025-10-19

---

## ⚡ Quick Checklist

Before running a full backtest, ALWAYS:

1. ✅ Print signal counts (buy, sell, flat)
2. ✅ Validate signal balance (use `signal_validation.py`)
3. ✅ Check indicator distributions and thresholds
4. ✅ Verify logic: OR for buys, AND for sells
5. ✅ Test on small date range first (1-2 months)
6. ✅ Compare to buy-and-hold benchmark

---

## 🚨 Common Pitfalls (AVOID THESE!)

### 1. Signal Imbalance - The #1 Killer

**❌ WRONG:**
```python
# AND for buys, OR for sells = DISASTER
buy_mask = (rsi < 40) & (macd_cross_above) & (adx > 25)  # Too restrictive
sell_mask = (rsi > 60) | (macd_cross_below) | (adx < 25)  # Too permissive
# Result: 1 buy, 1000+ sells → total failure
```

**✅ RIGHT:**
```python
# OR for buys, AND for sells = BALANCED
buy_mask = ((rsi < 40) | (macd_cross_above)) & (adx > 25)  # More opportunities
sell_mask = (rsi > 60) & (macd_cross_below) & (adx < 25)   # Selective exits
# Result: Balanced signal generation
```

**Why?** AND requires ALL conditions (rare), OR requires ANY condition (common). Use OR where you want more signals.

### 2. Indicator Thresholds Without Validation

**❌ WRONG:**
```python
# Setting ADX > 25 without checking data
adx_threshold = 25  # Sounds reasonable...
# But if average ADX is 23, this filters out 80% of days!
```

**✅ RIGHT:**
```python
# Validate threshold first
from signal_validation import validate_indicator_thresholds

validate_indicator_thresholds(data, 'ADX', 25, 'above', min_occurrence_rate=0.1)
# If validation fails, adjust threshold to match market conditions
adx_threshold = 15  # More realistic for most markets
```

### 3. Forward-Fill on Imbalanced Signals

**❌ WRONG:**
```python
signals[buy_mask] = 1
signals[sell_mask] = -1
signals = signals.replace(0, np.nan).ffill().fillna(0)
# If sells dominate, strategy stays short forever
```

**✅ RIGHT:**
```python
# Option 1: Fix the imbalance first (preferred)
# Use OR for buys, AND for sells

# Option 2: Use explicit state machine
position = 0
for i in range(len(data)):
    if buy_mask[i]:
        position = 1
    elif sell_mask[i]:
        position = 0  # Exit only
    signals[i] = position
```

### 4. Skipping Signal Validation

**❌ WRONG:**
```python
signals = strategy.generate_signals(data)
results = backtest_engine.run(data, signals)  # Waste hours on broken strategy
```

**✅ RIGHT:**
```python
from signal_validation import validate_signals

signals = strategy.generate_signals(data)
validate_signals(signals, data)  # Catch errors in seconds
results = backtest_engine.run(data, signals)
```

### 5. Shorting Bull Markets

**❌ WRONG:**
```python
# Strategy generates sell signals (-1) during 2020-2024 bull run
# Shorting a rising market = guaranteed losses
```

**✅ RIGHT:**
```python
# Option 1: Long-only strategy
signals[sell_mask] = 0  # Flat, not short

# Option 2: Market regime detection
if market_regime == 'bull':
    signals[signals == -1] = 0  # No shorts in bull markets

# Option 3: Market-neutral pairs trading
# Short one asset, long another (not covered here)
```

---

## ✅ Best Practices

### Signal Generation

1. **Use Template Inheritance**
   ```python
   from base_strategy import BaseStrategy

   class MyStrategy(BaseStrategy):
       def generate_signals(self, data):
           # Your logic here
           return signals
   ```

2. **Print Signal Summary**
   ```python
   def generate_signals(self, data):
       # ... generate signals ...

       print(f"\nSignal Summary:")
       print(f"  Buy:  {(signals == 1).sum()}")
       print(f"  Sell: {(signals == -1).sum()}")
       print(f"  Flat: {(signals == 0).sum()}")

       return signals
   ```

3. **Validate Before Backtest**
   ```python
   from signal_validation import validate_signals

   signals = strategy.generate_signals(data)
   validation = validate_signals(signals, data, min_signal_rate=0.01)

   if validation['valid']:
       results = backtest_engine.run(data, signals)
   ```

### Indicator Usage

1. **Check Distributions First**
   ```python
   import matplotlib.pyplot as plt

   # Plot histogram to understand indicator values
   plt.hist(data['ADX'], bins=50)
   plt.axvline(25, color='r', label='Threshold')
   plt.show()

   # Check percentiles
   print(f"ADX 25th percentile: {data['ADX'].quantile(0.25)}")
   print(f"ADX median: {data['ADX'].median()}")
   print(f"ADX 75th percentile: {data['ADX'].quantile(0.75)}")
   ```

2. **Use TA-Lib with Fallback**
   ```python
   try:
       import talib
       rsi = talib.RSI(close, timeperiod=14)
   except ImportError:
       from ta.momentum import RSIIndicator
       rsi = RSIIndicator(close=pd.Series(close), window=14).rsi().values
   ```

3. **Validate Thresholds**
   ```python
   from signal_validation import validate_indicator_thresholds

   # Check if ADX > 25 occurs often enough
   validate_indicator_thresholds(
       data, 'ADX', 25, 'above',
       min_occurrence_rate=0.1  # Want at least 10% of days
   )
   ```

### Backtesting

1. **Start Small**
   ```python
   # Test on 1-2 months first
   data_small = data['2020-01-01':'2020-02-28']
   signals_small = strategy.generate_signals(data_small)
   validate_signals(signals_small, data_small)

   # If validation passes, run full backtest
   ```

2. **Use Circuit Breaker**
   ```python
   from portfolio_backtest import PortfolioBacktestEngine

   engine = PortfolioBacktestEngine(
       max_portfolio_drawdown=0.20,  # 20% circuit breaker
       recovery_period_days=20       # Resume after 20 days
   )
   ```

3. **Compare to Benchmark**
   ```python
   # Always compare to buy-and-hold
   spy_return = (spy_data['close'].iloc[-1] / spy_data['close'].iloc[0]) - 1
   strategy_return = results['total_return']

   print(f"Strategy: {strategy_return*100:.2f}%")
   print(f"SPY:      {spy_return*100:.2f}%")
   print(f"Alpha:    {(strategy_return - spy_return)*100:+.2f}%")
   ```

### Risk Management

1. **Always Use Stop Losses**
   ```python
   engine = PortfolioBacktestEngine(
       stop_loss_pct=0.05  # 5% stop loss per position
   )
   ```

2. **Limit Position Sizes**
   ```python
   # Never allocate >40% to single asset
   allocations = {
       'SPY': 0.35,
       'QQQ': 0.35,
       'IWM': 0.30
   }
   ```

3. **Test in Different Market Regimes**
   ```python
   # Test in bull, bear, and sideways markets
   bull_period = data['2020-01-01':'2021-12-31']
   bear_period = data['2022-01-01':'2022-12-31']
   # Strategy should work in multiple regimes
   ```

---

## 📊 Signal Balance Guidelines

### Acceptable Signal Rates

| Signal Type | Min Rate | Max Rate | Typical |
|-------------|----------|----------|---------|
| Buy signals | 1% | 50% | 5-20% |
| Sell signals | 1% | 50% | 5-20% |
| Flat days | 0% | 98% | 60-90% |

### Imbalance Ratios

| Ratio | Status | Action |
|-------|--------|--------|
| 1:1 to 3:1 | ✅ Balanced | Good to go |
| 3:1 to 10:1 | ⚠️ Imbalanced | Review logic |
| 10:1 to 100:1 | ❌ Severe | Fix immediately |
| > 100:1 | 💀 Critical | Strategy is broken |

---

## 🔧 Debugging Workflow

When a strategy fails:

1. **Check signal counts** - Are they balanced?
2. **Check indicator values** - Are they in expected range?
3. **Check threshold occurrences** - Do they trigger often enough?
4. **Check AND/OR logic** - Is it backwards?
5. **Check for shorts in bull market** - Remove or add regime detection
6. **Check forward-fill** - Is it maintaining bad positions?

---

## 📚 Template Usage

### Recommended Stack

```python
# Strategy
from base_strategy import BaseStrategy

# Backtest
from portfolio_backtest import PortfolioBacktestEngine, save_portfolio_results

# Data
from backtest_harness import fetch_data

# Validation
from signal_validation import validate_signals, validate_indicator_thresholds

# Indicators (with fallback)
try:
    import talib
except ImportError:
    import ta
```

### Minimal Working Example

```python
from base_strategy import BaseStrategy
from signal_validation import validate_signals
from backtest_harness import fetch_data, quick_backtest

class SimpleStrategy(BaseStrategy):
    def generate_signals(self, data):
        rsi = calculate_rsi(data)

        signals = pd.Series(0, index=data.index)
        signals[rsi < 30] = 1   # Buy oversold
        signals[rsi > 70] = 0   # Exit overbought

        return signals

    def get_parameters(self):
        return {'strategy': 'Simple RSI'}

# Fetch data
data = fetch_data('SPY', '2020-01-01', '2024-12-31')

# Create strategy and generate signals
strategy = SimpleStrategy()
signals = strategy.generate_signals(data)

# VALIDATE FIRST!
validate_signals(signals, data)

# Run backtest
results = quick_backtest(strategy, data)
print(f"Return: {results['total_return']*100:.2f}%")
```

---

## 💡 Key Insights from Failed Strategies

1. **Complexity ≠ Performance** - Simple mean reversion beat complex regime switching
2. **Signal balance matters more than indicator choice** - Great indicators with AND/OR backwards = disaster
3. **Circuit breaker is last defense, not first** - Fix strategy logic, don't rely on risk controls
4. **Validate early and often** - 5 seconds of validation saves hours of wasted backtesting
5. **When in doubt, long-only** - Shorting requires special handling and market awareness

---

## 📖 Further Reading

- `knowledge/failures.md` - Learn from past mistakes
- `knowledge/lessons.md` - Patterns that actually work
- `templates/signal_validation.py` - Signal validation utilities
- `templates/example_talib_strategy.py` - Working example with correct signal logic

---

**Remember:** A strategy that generates 1 buy signal in 5 years is broken by design. Validate early, iterate fast, and always compare to buy-and-hold!

---

## 🔗 Pairs Trading Specific Guidance

### Testing for Cointegration

**Critical Reality Check** (from testing 20 real pairs):
- Only 11.8% (2/17) of sector pairs were cointegrated
- AAPL-MSFT: NOT cointegrated (p=0.66)
- JPM-BAC: NOT cointegrated (p=0.99)
- Market efficiency has arbitraged away obvious relationships

**Use the cointegration testing template:**

```python
from cointegration_testing import test_cointegration, select_top_pairs

# Test a pair
result = test_cointegration(
    price1=data['V']['close'],
    price2=data['MA']['close'],
    symbol1='V',
    symbol2='MA'
)

print(f"Cointegrated: {result['cointegrated']}")
print(f"P-value: {result['p_value']:.4f}")
print(f"Half-life: {result['half_life']:.1f} days")
```

### Selection Criteria (STRICT!)

| Criterion | Value | Why |
|-----------|-------|-----|
| P-value | < 0.05 | Statistical significance |
| Half-life | 5-90 days | Fast mean reversion |
| Half-life | NOT > 180 days | Too slow for trading |
| Test period | 2-3 years | Sufficient data |
| Pairs tested | 100+ | Most will fail |

**Real Example:**
- V-MA: p=0.0007 (excellent), half-life=533 days (**failed** - too slow)
- MPC-PSX: p=0.003 (good), half-life=417 days (**failed** - too slow)
- Both pairs LOST MONEY despite cointegration!

### Half-Life Formula

```python
def calculate_required_holding_period(half_life_days):
    """
    Calculate minimum holding period for profitable pairs trading.

    Rule of thumb: max_hold = 0.5 to 1.0 × half-life
    """
    min_hold = half_life_days * 0.5
    recommended_hold = half_life_days * 0.75

    return min_hold, recommended_hold

# Example:
half_life = 60  # days
min_hold, rec_hold = calculate_required_holding_period(half_life)
print(f"Min holding period: {min_hold} days")
print(f"Recommended: {rec_hold} days")
```

### Sector Performance (Tested 2020-2024)

| Sector | Cointegration Rate | Best For |
|--------|-------------------|----------|
| **Finance** | 33% (1/3) | Payment networks (V-MA) |
| **Energy** | 33% (1/3) | Refiners (MPC-PSX) |
| **Consumer** | 0% (0/4) | ❌ Avoid - too differentiated |
| **Technology** | 0% (0/4) | ❌ Avoid - high idiosyncratic risk |
| **Healthcare** | 0% (0/3) | ❌ Avoid - uncorrelated pipelines |

**Recommendation:** Focus on commoditized sectors
- Utilities (similar business models)
- Materials (commodity producers)
- ETFs (sector funds, index funds)
- Avoid: Tech, healthcare, consumer (high differentiation)

### Common Mistakes

**1. Assuming Similar = Cointegrated**
```python
# ❌ WRONG: Just because they're both banks doesn't mean cointegrated
pairs = [('JPM', 'BAC'), ('GS', 'MS')]
# Reality: p=0.99 and p=0.39 - NOT cointegrated!

# ✅ RIGHT: Test rigorously, accept most will fail
pairs_to_test = 100  # Large universe
results = test_all_pairs(data, pairs_to_test)
selected = results[results['p_value'] < 0.05]  # Maybe find 5-10
```

**2. Ignoring Half-Life**
```python
# ❌ WRONG: Selecting by p-value only
selected = results[results['p_value'] < 0.05]

# ✅ RIGHT: Filter by half-life too
selected = results[
    (results['p_value'] < 0.05) &
    (results['half_life'] >= 5) &
    (results['half_life'] <= 90)
]
```

**3. Static Pair Selection**
```python
# ❌ WRONG: Test once, trade forever
pairs = test_pairs_once()

# ✅ RIGHT: Retest monthly
def retest_pairs_monthly(pairs, data):
    """Cointegration can break down - test regularly."""
    current_results = test_all_pairs(data, pairs)

    # Exit pairs that lost cointegration
    for pair in pairs:
        if current_results[pair]['p_value'] > 0.10:
            exit_pair(pair, reason='lost_cointegration')
```

### Realistic Expectations

**From real testing:**
- Test 100 pairs → Find 5-10 suitable ones (5-10% success rate)
- V-MA: 57% win rate but lost -$5K (half-life too long)
- MPC-PSX: 56% win rate but lost -$7.5K (half-life too long)

**What this means:**
- Win rate > 50% is NOT enough
- Need win rate > 55% AND fast half-life (< 90 days)
- Circuit breaker is essential (pairs can diverge temporarily)

**Better alternatives:**
- ETF pairs (SPY-IVV, VOO-SPY) - more stable
- International pairs (same company, different exchange)
- Commodity ratio trades (GLD-SLV gold-silver ratio)

### Template Usage

```python
# Complete pairs trading workflow
from cointegration_testing import test_all_pairs, select_top_pairs
from backtest_harness import fetch_data

# 1. Define large universe
pairs = [
    ('V', 'MA'), ('JPM', 'BAC'), ('XOM', 'CVX'),
    # ... 97 more pairs ...
]

# 2. Fetch data
data = {symbol: fetch_data(symbol, '2020-01-01', '2024-12-31')
        for symbol in set(sum(pairs, ()))}

# 3. Test all pairs
results = test_all_pairs(data, pairs)

# 4. Select with strict criteria
selected = select_top_pairs(
    results,
    n_pairs=10,
    max_p_value=0.05,
    max_half_life=90  # Critical!
)

# 5. Only trade if found enough pairs
if len(selected) < 5:
    print("❌ Insufficient pairs found, DO NOT TRADE")
else:
    print(f"✓ Found {len(selected)} suitable pairs")
    # Proceed with backtest
```

### Key Insight

**Market efficiency has increased.** The "textbook" pairs (AAPL-MSFT, KO-PEP, JPM-BAC) don't work in modern markets. Successful pairs trading now requires:
1. Testing 100+ pairs to find a few
2. Strict half-life requirements (< 90 days)
3. Focus on commoditized sectors
4. Monthly retesting
5. Realistic expectations (most pairs fail)

See `templates/cointegration_testing.py` for implementation and `knowledge/failures.md` for detailed lessons from testing 20 real pairs.
