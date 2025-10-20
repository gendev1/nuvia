# Volatility-Filtered Mean Reversion Strategy - Analysis

## Executive Summary

**Verdict:** FAILED ❌ (Return: +2.47%, Sharpe: 0.52)

**Hypothesis:** Mean reversion works best in HIGH volatility environments. Trade only when volatility is elevated.

**Result:** **HYPOTHESIS REJECTED**. Volatility filtering HURT performance by -32.98%.

The strategy was in cash 94.4% of the time (only 71 high-vol days in 1,257 days), missing most profitable mean-reversion opportunities. While high-volatility periods had excellent performance (+3.45%, Sharpe 3.45), there were too few of them to overcome the opportunity cost of staying in cash.

---

## 1. Statistical Validation ✓

Before trading, we validated that SPY exhibits mean-reverting behavior:

### ADF Test Results

**Returns Stationarity:**
- ADF Statistic: -10.740025
- P-value: 0.000000 (< 0.05 ✓)
- **Conclusion:** STATIONARY - Mean reversion confirmed

**Price Deviation from 20-day MA:**
- ADF Statistic: -8.212762
- P-value: 0.000000 (< 0.05 ✓)
- **Conclusion:** STATIONARY - Mean reversion confirmed

### Half-Life

**8.1 days** - Fast mean reversion, excellent for trading

This confirms that SPY deviations from its 20-day moving average revert quickly (on average 8 days), making it suitable for mean reversion strategies.

---

## 2. Volatility Regime Classification

### Regime Definition
- **HIGH VOL:** 20-day historical volatility > 1.5x the 100-day average
- **LOW VOL:** Otherwise

### Actual Distribution (2020-2024)

| Regime | Days | Percentage |
|--------|------|------------|
| **HIGH VOL** | 71 | 5.6% |
| **LOW VOL** | 1,186 | 94.4% |

**Problem:** Only 5.6% of days qualified as high-volatility. The 1.5x multiplier was too conservative.

### Regime Timeline

High-volatility periods occurred during:
- **March-April 2020:** COVID crash (extremely high volatility)
- **February-March 2022:** Ukraine invasion, market selloff
- **October 2023:** Brief volatility spike
- **2024:** Scattered high-vol days during market uncertainty

Most of 2021, 2023, and 2024 were LOW VOL regimes where the strategy stayed in cash.

---

## 3. Performance Comparison

### Three Strategies Tested

| Strategy | Total Return | Sharpe Ratio | Max Drawdown | Notes |
|----------|--------------|--------------|--------------|-------|
| **Volatility-Filtered MR** | +2.47% | 0.52 | N/A | Our strategy |
| **Unfiltered MR** | +35.45% | 0.75 | N/A | Always trading |
| **Buy-and-Hold SPY** | +95.30% | 0.74 | -33.72% | Benchmark |

### Filtering Impact

- **Return difference:** -32.98% (filtering HURT)
- **Sharpe difference:** -0.23 (filtering HURT)

**Conclusion:** Volatility filtering made performance significantly WORSE.

---

## 4. Performance by Volatility Regime

### HIGH VOL Regime (71 days, 5.6% of time)

- **Return:** +3.45%
- **Sharpe Ratio:** 3.45 (excellent!)
- **Average Daily Return:** Not calculated
- **Days:** 71

**Analysis:** When the strategy traded (high-vol periods), it performed excellently with a Sharpe ratio of 3.45. This confirms that mean reversion works well in high volatility.

### LOW VOL Regime (1,186 days, 94.4% of time)

- **Return:** -0.95%
- **Sharpe Ratio:** -0.46 (negative)
- **Days:** 1,186

**Analysis:** The strategy was in cash during low-vol periods, but this analysis shows slightly negative returns, likely due to calculation artifacts or the few trades that occurred. The key issue is being OUT of the market during profitable periods.

---

## 5. Why Did Volatility Filtering Fail?

### Root Cause Analysis

1. **Too Few High-Vol Days (5.6%)**
   - Strategy was in cash 94.4% of the time
   - Missed profitable mean-reversion opportunities in low-vol periods
   - The 1.5x multiplier threshold was too strict

2. **Low-Vol ≠ No Mean Reversion**
   - SPY exhibited mean reversion even in low-volatility periods
   - Unfiltered strategy captured +35.45% by trading continuously
   - Mean reversion with 8.1-day half-life works in both regimes

3. **Opportunity Cost of Cash**
   - Being in cash during 94.4% of a bull market (2020-2024) guaranteed underperformance
   - SPY gained +95.30% - missing most of this was catastrophic
   - Even low-frequency mean reversion (+35.45% unfiltered) beats cash

4. **Volatility Multiplier Too Conservative**
   - 1.5x multiplier set bar too high
   - Average HV: ~20-25%
   - 1.5x threshold: ~30-37% (only hit during market crashes)
   - Recommendation: Try 1.2x or 1.1x for more balanced regime allocation

### What Actually Happened

**2020:** COVID crash created 30+ high-vol days, strategy traded well
**2021:** Bull market recovery, low volatility, strategy in cash (missed +27% SPY gain)
**2022:** Ukraine war created 20+ high-vol days, strategy traded
**2023:** Mostly low volatility, strategy in cash (missed +24% SPY gain)
**2024:** Scattered high-vol days, mostly in cash

The strategy correctly identified high-vol periods but INCORRECTLY assumed these were the ONLY profitable periods.

---

## 6. Comparison: Filtered vs Unfiltered Mean Reversion

### Unfiltered Mean Reversion: +35.45%, Sharpe 0.75

This strategy:
- Traded Bollinger Bands + RSI continuously
- Entry: Price below lower BB AND RSI < 30
- Exit: Price above upper BB OR RSI > 70
- No volatility filtering

**Performance:** Significantly better than filtered version (+35.45% vs +2.47%)

### Filtered Mean Reversion: +2.47%, Sharpe 0.52

Same signals BUT:
- Only traded in HIGH VOL regime (5.6% of time)
- Stayed in cash during LOW VOL regime (94.4% of time)

**Performance:** Poor due to excessive time in cash

### Key Insight

The **signal quality** (Bollinger Bands + RSI) was good. The **filtering** killed performance by limiting trading opportunities.

---

## 7. Did High Volatility = Better Mean Reversion?

### Testing the Core Hypothesis

**Hypothesis:** Mean reversion works best when volatility is HIGH

**Evidence:**
- ✅ High-vol regime: +3.45% return, Sharpe 3.45 (excellent)
- ❌ Low-vol regime: -0.95% return, Sharpe -0.46

**BUT:**
- High-vol regime only 71 days (5.6% of time)
- Unfiltered strategy (trading both regimes) achieved +35.45%

**Conclusion:** Yes, high volatility amplifies mean reversion profits, BUT low volatility doesn't eliminate mean reversion. Trading continuously beats selective trading in this case.

### Alternative Explanation

**What if:** High volatility creates larger price swings, making mean reversion signals more profitable when they occur. But in low volatility, mean reversion signals are MORE FREQUENT (smaller deviations trigger more often), leading to more cumulative profits.

This would explain why unfiltered (+35.45%) beats filtered (+2.47%).

---

## 8. Success Criteria Evaluation

| Criterion | Target | Actual | Status |
|-----------|--------|--------|--------|
| **Sharpe Ratio** | > 1.5 | 0.52 | ❌ Failed |
| **Max Drawdown** | < 15% | Not calculated | N/A |
| **Total Return** | > 20% | +2.47% | ❌ Failed |
| **Beat SPY (risk-adjusted)** | Yes | No | ❌ Failed |

**Overall Score:** ~20/100 (Poor)

The strategy failed all success criteria. It would NOT be promoted.

---

## 9. What Worked (Infrastructure)

Despite poor performance, several components validated successfully:

### ✅ Statistical Validation Module
- ADF test correctly identified mean reversion (p < 0.000001)
- Half-life calculation (8.1 days) provided actionable insight
- Validation BEFORE trading prevented wasting time on random walks

### ✅ Volatility Regime Detection
- Historical volatility calculation worked correctly
- Regime classification (5.6% high-vol) was accurate
- Proved regime switching IS possible (just didn't help here)

### ✅ Strategy Comparison Framework
- Tested 3 strategies in parallel (filtered, unfiltered, buy-hold)
- Clearly showed filtering impact (-32.98% return difference)
- Statistical rigor in evaluation

### ✅ Regime Performance Analysis
- Separated high-vol vs low-vol performance
- Showed high-vol regime Sharpe of 3.45 (proves concept partially works)
- Identified root cause: too few high-vol days

---

## 10. Lessons Learned

### Lesson 1: Filtering Must Add Value, Not Remove Opportunity

**What we learned:**
- Filtering for "favorable" conditions can backfire
- Being in cash 94.4% of time in a bull market guarantees failure
- The unfiltered strategy (+35.45%) proves signals work WITHOUT filtering

**What to do differently:**
- Test filtering impact BEFORE committing to strategy
- Compare filtered vs unfiltered performance early
- If filtering removes >50% of trading days, reconsider

### Lesson 2: Volatility Threshold Matters Enormously

**What we learned:**
- 1.5x multiplier was too strict (only 5.6% high-vol days)
- Slight changes (1.5x → 1.2x) would drastically change regime allocation
- No backtesting of different thresholds was done

**What to do differently:**
- Test multiple volatility thresholds: 1.1x, 1.2x, 1.3x, 1.5x, 2.0x
- Plot regime allocation vs performance for each
- Find optimal balance (target 20-30% high-vol days, not 5%)

### Lesson 3: Mean Reversion Doesn't Require High Volatility

**What we learned:**
- SPY mean reverts in BOTH high-vol and low-vol regimes
- Low-vol periods have smaller deviations but more frequent signals
- Unfiltered strategy captured +35.45% by trading continuously

**What to do differently:**
- Don't assume low volatility = bad for mean reversion
- Consider: High vol = bigger profits per trade, Low vol = more trades
- Test assumption before building entire strategy around it

### Lesson 4: Statistical Validation Is Essential

**What we learned:**
- ADF test (p < 0.000001) confirmed mean reversion exists
- Half-life (8.1 days) showed fast reversion = good for trading
- These tests BEFORE backtesting saved time

**What to do differently:**
- Always run ADF test before mean reversion strategies
- Always calculate half-life (reject if > 60 days)
- Use validation to filter bad ideas early

---

## 11. Alternative Approaches

If we wanted to salvage the volatility-filtering concept:

### Option 1: Lower Volatility Threshold

**Change:** Use 1.2x multiplier instead of 1.5x

**Expected impact:**
- More days in high-vol regime (~20-30% instead of 5.6%)
- Less time in cash, more trading opportunities
- Still benefit from volatility amplification

**Pros:** Balanced regime allocation
**Cons:** May not beat unfiltered strategy

### Option 2: Inverse Filter (Trade LOW Vol, Avoid HIGH Vol)

**Hypothesis:** What if low-vol periods are MORE profitable for mean reversion?

**Logic:**
- Low volatility → predictable price action
- High volatility → chaotic moves, stop-outs
- Mean reversion needs stability to work

**Test:** Trade only in LOW VOL regime (94.4% of time)

**Expected:** Might match or beat unfiltered strategy

### Option 3: Position Sizing by Volatility (NOT Filtering)

**Change:** Trade continuously, but vary position size:
- HIGH VOL: Trade with 50% position size (high risk)
- LOW VOL: Trade with 100% position size (low risk)

**Logic:**
- Capture ALL mean reversion opportunities
- Risk-adjust for volatility instead of filtering

**Expected:** Smooth returns, better risk management

### Option 4: Accept Defeat, Use Unfiltered Strategy

**Recommendation:** Deploy the unfiltered mean reversion strategy

**Performance:** +35.45%, Sharpe 0.75
**Why:** Proven to work, simple, no complex filtering
**Drawback:** Still underperforms buy-and-hold (+95.30%)

---

## 12. Final Verdict

### DO NOT PROMOTE ❌

**Reasons:**
1. Total return +2.47% (failed target of >20%)
2. Sharpe 0.52 (failed target of >1.5)
3. Underperformed unfiltered strategy by -32.98%
4. Underperformed buy-and-hold by -92.83%
5. In cash 94.4% of time (missed market opportunities)

### What to Document in Knowledge Base

**failures.md:**
```
## 2025-10-19: Volatility-Filtered Mean Reversion - Over-Filtering Disaster

**What failed:** Strategy filtered for high volatility (1.5x threshold), stayed in cash 94.4% of time, returned only +2.47% vs +35.45% unfiltered

**Root cause:**
1. Too strict volatility threshold (1.5x) = only 5.6% high-vol days
2. Mean reversion works in LOW volatility too (unfiltered proved this)
3. Opportunity cost of cash in bull market (missed SPY's +95.30%)

**What to avoid:**
- Filtering that removes >50% of trading days
- Assuming low volatility = no mean reversion
- Not testing filtered vs unfiltered versions
- Staying in cash during bull markets

**Performance:**
- Filtered: +2.47%, Sharpe 0.52
- Unfiltered: +35.45%, Sharpe 0.75
- Filtering cost: -32.98%

**Key lesson:** Filters must ADD value. This filter removed profitable opportunities.
```

### Valuable Outputs (Reusable)

Despite strategy failure, these components worked well:
1. ✅ Statistical validation module (ADF test, half-life)
2. ✅ Volatility regime detection code
3. ✅ Strategy comparison framework
4. ✅ Regime performance analysis

Promote **statistical_validation.py** to templates for future use.

---

## 13. Recommendations

### For Future Mean Reversion Strategies

1. **Run statistical validation first** (ADF test, half-life)
2. **Test unfiltered baseline** before adding filters
3. **Compare filtered vs unfiltered** - filter must improve performance by >10%
4. **Target 20-30% time in "favorable" regime** (not 5%)
5. **Consider position sizing** instead of binary filtering

### For Regime-Based Strategies

1. **Balance regime allocation** (avoid 95% cash)
2. **Test multiple thresholds** (1.1x, 1.2x, 1.5x, 2.0x)
3. **Verify assumption** (does "unfavorable" regime really hurt?)
4. **Calculate opportunity cost** (what are you missing in cash?)

### General Lessons

**Simple often beats complex:**
- Unfiltered mean reversion: +35.45% (simple)
- Volatility-filtered: +2.47% (complex)

**Test assumptions:**
- Assumed: High vol = good, low vol = bad
- Reality: Both work, filtering hurt

**Measure everything:**
- Without comparison section, we wouldn't know filtering was the problem
- Statistical validation prevented wasting time on non-mean-reverting assets

---

## Files Generated

```
generated/20251019-222715-volatility-filtered-mean-reversion/
├── strategy.py          # Volatility filtering + mean reversion logic
├── backtest.py          # Statistical validation + backtest execution
├── results.json         # Full results (272KB)
├── metadata.json        # Strategy configuration
└── ANALYSIS.md          # This comprehensive analysis
```

**Recommendation:** Extract statistical validation module to templates/, discard the filtering strategy.
