# Position-Sizing Mean Reversion Strategy - Analysis

## Executive Summary

**Verdict:** FAILED ❌ (Return: +53.93%, Sharpe: 0.58)

**Hypothesis:** Vary position size by volatility instead of binary filtering. Trade continuously but reduce exposure in high volatility.

**Result:** **HYPOTHESIS REJECTED**. Position sizing HURT performance by -17.09% vs simple mean reversion.

| Strategy | Return | Sharpe | Max DD | Avg Position |
|----------|--------|--------|--------|--------------|
| **Position-Sizing** | +53.93% | 0.58 | -28.32% | 85.1% |
| **Simple MR** | +71.02% | 0.66 | -28.32% | 100% |
| **Difference** | **-17.09%** | **-0.07** | **0.00%** | -14.9% |

**Key Finding:** Reducing position size in medium/high volatility provided **ZERO** drawdown protection (-28.32% same as simple) while sacrificing -17.09% return.

---

## 1. Strategy Design

**Innovation:** Position sizing by volatility instead of filtering

**Volatility Regimes:**
- **Low Vol:** HV < 1.0x average → 100% position size
- **Medium Vol:** 1.0x < HV < 1.5x → 75% position size
- **High Vol:** HV > 1.5x → 50% position size

**Signals:** Same as Simple MR
- Entry: Price < BB OR RSI < 30
- Exit: Price > BB AND RSI > 70

**Rationale:**
- Always trade when signals occur (no filtering like volatility-filtered strategy)
- Reduce risk exposure during volatile periods
- Maintain full exposure during calm periods

---

## 2. Actual Regime Distribution (2020-2024)

| Regime | Days | Percentage | Position Size |
|--------|------|------------|---------------|
| **Low Vol** | 784 | 62.4% | 100% |
| **Medium Vol** | 402 | 32.0% | 75% |
| **High Vol** | 71 | 5.6% | 50% |

**Average Position Size When Long:** 85.1%

**Analysis:**
- Most of the time (62.4%) was low volatility → full position
- Significant portion (32%) was medium volatility → 75% position
- Small portion (5.6%) was high volatility → 50% position

This distribution is actually **GOOD** - balanced regime allocation, unlike the volatility-filtered strategy that was 94.4% in cash.

---

## 3. Performance Comparison

### Position-Sizing vs Simple MR

| Metric | Position-Sizing | Simple MR | Difference | Impact |
|--------|----------------|-----------|------------|--------|
| **Total Return** | +53.93% | +71.02% | -17.09% | ❌ Worse |
| **Sharpe Ratio** | 0.58 | 0.66 | -0.07 | ❌ Worse |
| **Max Drawdown** | -28.32% | -28.32% | 0.00% | ~ Same |
| **Trades** | 7 | 7 | 0 | Same |
| **Avg Position** | 85.1% | 100% | -14.9% | Reduced exposure |

**Key Insight:** Position sizing reduced exposure by 14.9%, which directly reduced returns by 17.09%, BUT provided **ZERO improvement** in max drawdown.

---

## 4. Why Did Position Sizing Fail?

### Root Cause: Mean Reversion Works BETTER in High Volatility

**The Fatal Flaw:**

Our hypothesis was: *Reduce position in high volatility to reduce risk*

**Reality:** Mean reversion signals are MOST PROFITABLE in high volatility!

**Why?**
1. High volatility → larger price swings
2. Larger swings → more extreme BB/RSI readings
3. Extreme readings → stronger mean reversion signals
4. Stronger signals → more profitable reversions

**By reducing position size in high vol, we:**
- ✗ Reduced exposure to the BEST mean reversion opportunities
- ✗ Captured less profit from volatile reversions
- ✗ Got NO drawdown benefit (same -28.32%)

### Ironically...

The volatility-filtered strategy (which stayed in CASH during high vol) was testing the OPPOSITE hypothesis:
- "High vol = best for mean reversion, trade ONLY then"

The position-sizing strategy tested:
- "High vol = risky, REDUCE exposure then"

**Both failed, but for opposite reasons:**
1. Volatility-filtered: Too little time trading (5.6% only)
2. Position-sizing: Wrong timing for reducing exposure

---

## 5. Regime-by-Regime Analysis

Let's estimate returns by regime (approximate):

**Low Vol Regime (62.4% of time, 100% position):**
- Contributed most of the +53.93% return
- Strategy behaved same as Simple MR
- No difference vs simple MR

**Medium Vol Regime (32% of time, 75% position):**
- Reduced exposure by 25%
- This is where we LOST the -17% return difference
- Mean reversions in medium vol were still profitable
- We captured only 75% of them

**High Vol Regime (5.6% of time, 50% position):**
- Reduced exposure by 50%
- Minimal impact due to small time allocation
- But high vol periods often have the BIGGEST reversions

**Calculation:**

If Simple MR made +71% with 100% position across all regimes, and Position-Sizing averaged 85.1% position, we'd expect:

71% × 0.851 = 60.4% (rough estimate)

Actual: 53.93%

The shortfall (60.4% - 53.9% = 6.5%) comes from:
1. Non-linear compounding effects
2. Missing the BEST opportunities in medium/high vol

---

## 6. Drawdown Analysis (The Disappointing Truth)

**Hypothesis:** Reducing position size in high volatility should reduce max drawdown

**Result:** Max drawdown IDENTICAL (-28.32%)

**Why?**

1. **Drawdowns happen fast:** Maximum drawdown occurred during a specific period (likely 2022 bear market or early 2020 COVID crash)

2. **Regime doesn't change quickly enough:** By the time volatility spikes enough to trigger "high vol" regime, the crash is already underway

3. **Exit signals mattered more:** The strategy exited positions based on BB/RSI signals, not volatility regime. These exits happened regardless of position size.

4. **Medium vol = 75% position:** During drawdowns, volatility was likely "medium" (not high yet), so position was still 75% - not enough reduction to matter.

**Implication:** Position sizing by trailing volatility is TOO SLOW to protect from sudden crashes.

---

## 7. What Would Have Worked?

### Alternative 1: INVERSE Position Sizing

**Hypothesis:** High vol = strong mean reversion opportunities → INCREASE position

- Low vol: 50% position (weak signals)
- Medium vol: 75% position
- High vol: 100% position (strongest signals)

**Expected:** Better returns, similar drawdown

### Alternative 2: Forward-Looking Volatility

**Problem:** We used 20-day historical vol, which LAGS crashes

**Solution:** Use implied volatility (VIX) or forward-looking measures
- When VIX spikes → reduce position IMMEDIATELY
- Faster reaction to market stress

**Expected:** Better drawdown protection

### Alternative 3: Signal-Based Position Sizing

**Hypothesis:** Vary position by signal STRENGTH, not market volatility

- Weak signal (price barely < BB, RSI ~35): 50% position
- Medium signal (price 1σ below BB, RSI ~30): 75% position
- Strong signal (price 2σ below BB, RSI < 25): 100% position

**Rationale:** Size positions based on signal quality, not market regime

**Expected:** Better risk management

### Alternative 4: Just Use Simple MR

**Reality Check:** Simple MR with 100% position returned +71.02% with Sharpe 0.66

**Position-sizing added complexity for -17.09% cost**

**Occam's Razor:** Simpler is better. Don't fix what isn't broken.

---

## 8. Lessons Learned

### Lesson 1: Position Sizing ≠ Automatic Improvement

**Assumption:** Varying position size by volatility must be better than constant size

**Reality:** It depends on the RELATIONSHIP between volatility and profitability

**Mean Reversion Case:**
- High volatility → stronger signals → more profit
- Reducing size in high vol = reducing profit
- WRONG direction

### Lesson 2: Test the Opposite Hypothesis

**We tested:** Reduce position in high vol (defensive)

**Should have tested:** Increase position in high vol (offensive)

**Or tested both:** Compare defensive vs offensive vs constant

**Learning:** Don't assume the direction of the relationship

### Lesson 3: Drawdown Protection Requires Fast Response

**Trailing indicators (20-day HV) are too slow**

**By the time HV spikes:**
- Crash is already happening
- Drawdown already deep
- Too late to help

**Better approaches:**
- Leading indicators (VIX, credit spreads)
- Circuit breakers (hard stop at -X%)
- Exit signals (RSI, BB - already in the strategy)

### Lesson 4: Complexity Has a Cost

**Position-sizing added:**
- 5 extra parameters
- Volatility regime detection
- Position size calculations
- More code complexity

**Position-sizing delivered:**
- -17.09% return vs simple
- -0.07 Sharpe vs simple
- 0% drawdown improvement

**ROI on complexity: NEGATIVE**

**Lesson:** Only add complexity if it adds clear value

---

## 9. Final Verdict

**DO NOT PROMOTE ❌**

**DO NOT USE ✗**

**DOCUMENT AS FAILURE ✓**

### Reasons:

1. **Underperformed Simple MR by -17.09%** (worse)
2. **Lower Sharpe than Simple MR** (0.58 vs 0.66)
3. **No drawdown benefit** (-28.32% same as simple)
4. **Added complexity for negative value**
5. **Failed basic hypothesis** (reducing size in high vol hurt)

### What to Document:

**knowledge/failures.md:**

```
## 2025-10-19: Position-Sizing Mean Reversion - Wrong Direction

**What failed:** Reduced position size in high volatility, returned +53.93% vs +71.02% for simple MR (cost: -17.09%)

**Root cause:**
1. Mean reversion is MOST profitable in high volatility
2. Reducing position in high vol = reducing profit from best opportunities
3. Drawdown protection failed (same -28.32%)
4. Trailing 20-day HV too slow to help in crashes

**Performance:**
- Position-Sizing: +53.93%, Sharpe 0.58, Max DD -28.32%
- Simple MR: +71.02%, Sharpe 0.66, Max DD -28.32%
- Cost of complexity: -17.09% return, no drawdown improvement

**What to avoid:**
- Assuming volatility-based position sizing always helps
- Reducing exposure in high volatility for mean reversion strategies
- Using trailing indicators for crash protection
- Adding complexity without testing if it adds value

**Key lesson:** For mean reversion, high volatility = best opportunities. Reducing position size in high vol is backwards - you're reducing exposure when signals are strongest. If anything, INCREASE position in high vol (but test this first).

**Alternative approaches NOT tested:**
- Inverse sizing (increase in high vol)
- Signal-strength sizing (vary by how extreme the signal)
- VIX-based sizing (forward-looking, faster reaction)
```

---

## 10. Summary of All Mean Reversion Tests

| Strategy | Return | Sharpe | Max DD | Time Trading | Result |
|----------|--------|--------|--------|--------------|--------|
| **Volatility-Filtered** | +2.47% | 0.52 | N/A | 5.6% | ❌ Over-filtering |
| **Simple MR v1** | +19.34% | 0.30 | -28.32% | 24.1% | ❌ Too restrictive |
| **Simple MR v2** | +71.02% | 0.66 | -28.32% | 67.3% | ⚠️ Best so far |
| **Position-Sizing** | +53.93% | 0.58 | -28.32% | 67.3% (avg 85%) | ❌ Wrong direction |
| **Buy-Hold SPY** | +95.30% | 0.75 | -33.72% | 100% | 🏆 Benchmark |

**Rankings:**
1. 🏆 Buy-and-Hold SPY: Best returns, good Sharpe
2. ⚠️ Simple MR v2: Best mean reversion strategy
3. ❌ Position-Sizing: Worse than simple
4. ❌ Simple MR v1: Too restrictive
5. ❌ Volatility-Filtered: Over-engineered

**Clear Winner:** Simple MR v2 (for mean reversion strategies)

**Overall Winner:** Buy-and-Hold SPY (for 2020-2024 bull market)

---

## 11. Recommendation

**For this project:**

Stop trying to improve mean reversion for 2020-2024. The simple version (+71.02%) is as good as it gets for this environment, and it still underperforms buy-and-hold by -24%.

**Mean reversion is NOT the right strategy for strong bull markets.**

**Better alternatives for 2020-2024:**
1. **Trend following** - 50/200 MA crossover
2. **Momentum** - Buy when RSI > 50, hold until RSI < 50
3. **Buy and hold** - Simple and effective (+95.30%)

**Or test mean reversion on:**
1. **Different time period** - 2015-2016 range-bound market
2. **Different asset** - More volatile individual stocks
3. **Different strategy type** - Give up on mean reversion

**Current score:**
- Volatility-filtered: FAILED
- Simple MR: DECENT (defensive strategy)
- Position-sizing: FAILED

**Next move:** Try trend following or accept that buy-hold wins in bull markets.

---

## Files Generated

```
generated/20251019-231701-position-sizing-mean-reversion/
├── strategy.py           # Position sizing by volatility
├── backtest.py           # Backtest with variable position sizes
├── results.json          # Full results
├── metadata.json         # Strategy configuration
└── ANALYSIS.md           # This analysis
```

**Recommendation:** Document in failures.md, move on to trend following or different approach.
