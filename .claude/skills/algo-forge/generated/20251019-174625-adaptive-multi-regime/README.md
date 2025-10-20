# Adaptive Multi-Regime Trading System

**Created:** October 19, 2025
**Status:** ❌ Not Ready for Promotion (Score: 22.7/100)

## Quick Summary

This sophisticated trading system was designed to adapt to market conditions by detecting regimes and applying regime-specific strategies. While technically successful in implementation, **it significantly underperformed buy-and-hold SPY**.

### Performance at a Glance

| Metric | Strategy | SPY B&H | Winner |
|--------|----------|---------|--------|
| **Return** | 0.71% | 79.99% | SPY 🏆 |
| **Sharpe** | 0.06 | 0.93 | SPY 🏆 |
| **Max DD** | -25.80% | ~-24% | SPY 🏆 |
| **Complexity** | High | None | SPY 🏆 |

**Verdict:** Simple buy-and-hold beat the sophisticated strategy by 79.28%!

## What Worked ✅

1. **Mean Reversion Strategy** - Generated $6,797 profit (95% of total)
2. **Regime Detection** - Successfully identified market regimes
3. **Circuit Breaker** - Prevented complete disaster in 2022
4. **System Architecture** - Clean, well-documented code

## What Failed ❌

1. **Trending Up Strategy** - Lost $1,168 during bull markets (fatal flaw!)
2. **Overall Returns** - Missed the entire 2020-2024 bull run
3. **Risk Management** - Stopped out of winners too early
4. **Complexity** - Added no value over simple buy-and-hold

## Key Insight 💡

**The mean reversion component works brilliantly, but the trending strategies (especially Trending Up) are fundamentally broken and offset all gains.**

A better approach would be:
- **Volatile markets:** Use mean reversion (which worked)
- **Trending markets:** Just buy and hold (don't fight the trend)

## Files in This Directory

### Code
- `strategy.py` - Regime detector and strategy implementation
- `backtest.py` - Multi-asset portfolio backtesting engine
- `plot_results.py` - Visualization script
- `metadata.json` - Strategy configuration

### Results
- `results.json` - Complete backtest results
- `trades.json` - All 169 trades with details
- `regime_history.csv` - Daily regime classifications

### Analysis
- `ANALYSIS.md` - **📊 Comprehensive 10-section analysis** (READ THIS FIRST!)
- `evaluation.md` - Official evaluation report
- `evaluation.json` - Evaluation scores
- `README.md` - This file

## How to Run

### Run the Backtest
```bash
cd /Users/eswar/Desktop/nuvia/.claude/skills/algo-forge/generated/20251019-174625-adaptive-multi-regime
python3 backtest.py
```

### Generate Visualizations
```bash
python3 plot_results.py
```

This creates `strategy_analysis.png` with:
- Equity curves (Strategy vs SPY)
- Regime transitions over time
- Drawdown chart
- Regime-specific P&L
- Complete statistics

## Regime Analysis

### Regime Distribution (4+ years)
- **Mean Reverting:** 45.4% of time - Generated +$6,797 ⭐
- **Trending Up:** 41.7% of time - Lost -$1,168 ❌
- **Trending Down:** 12.9% of time - Made +$721 ✓

### Key Finding
The strategy spent 45% of the time in "Mean Reverting" regime because the 2020-2024 period was highly volatile (COVID, inflation, bear market, recovery). The mean reversion strategy capitalized on this volatility extremely well.

## Why It Failed

### Root Cause Analysis

1. **Trending Up Strategy is Broken**
   - Used: "Buy when price > SMA_20 and RSI < 70"
   - Problem: Too conservative, RSI stays > 70 in strong trends
   - Result: Missed most of the 2020-2024 bull market
   - Impact: Lost $1,168 instead of making $60,000+

2. **Over-Trading**
   - 169 trades in 4 years (~42 trades/year)
   - Transaction costs: ~$8,000 in commissions and slippage
   - Frequent rebalancing cut winners short

3. **Stop Losses Too Tight**
   - 5% stop-loss triggered frequently
   - Prevented catastrophic losses but also cut profitable trends

4. **Regime Misclassification**
   - May have classified bull markets as "mean reverting" too often
   - Trending strategies activated too rarely

## Recommendations

### If You Want to Fix This Strategy

**Option 1: Extract Mean Reversion Only**
- Drop the trending strategies entirely
- Only trade in mean-reverting regimes
- Otherwise stay in cash or hold SPY
- Estimated improvement: Significantly better, but still likely underperform

**Option 2: Redesign Trending Up**
- Replace momentum signals with pure trend-following
- Use: "Buy when SMA_50 > SMA_200, hold until crossover"
- Remove RSI filter (it hurts in strong trends)
- Widen stop-loss to 10%
- Estimated improvement: Could match or beat SPY

**Option 3: Simplify Everything**
- Just buy SPY and hold 😄
- Save yourself the complexity
- Better returns, lower costs, less stress

### If You Want to Improve Regime Detection

1. Add VIX as regime indicator
2. Use 10-day persistence instead of 5
3. Incorporate momentum indicators (ROC, MACD)
4. Backtest on 2008-2019 data

## Lessons Learned

### For Algorithm Forge Knowledge Base

**What Worked:**
- Bollinger Band mean reversion + RSI confirmation in volatile markets
- Circuit breaker prevents disaster
- Regime persistence (5 days) reduces whipsaws

**What Failed:**
- Conservative momentum strategies miss trends
- Weekly rebalancing is too frequent
- Complex != better (simple SPY won by 79%!)

**When to Use Mean Reversion:**
- High volatility environments (VIX > 20)
- Range-bound markets
- Post-crisis recovery periods

**When NOT to Use:**
- Strong trending bull markets
- Low volatility environments
- When transaction costs are high

## Next Steps

1. ✅ Document in `knowledge/failures.md`
2. ⏭️ Extract mean reversion as standalone strategy
3. ⏭️ Test simpler approaches
4. ⏭️ Consider: "Mean revert in choppy markets, hold in trends"

## Conclusion

This was an excellent **learning exercise** that produced valuable insights:

**✅ Success:** Built a sophisticated multi-regime system with comprehensive risk management
**✅ Discovery:** Mean reversion works extremely well in volatile markets
**❌ Reality Check:** Complexity did not beat simple buy-and-hold
**💡 Lesson:** A strategy can be technically perfect but fundamentally flawed

**Final Score: 22.7/100** - Not recommended for real money.

---

*For detailed analysis, see ANALYSIS.md*
*For visualization, run plot_results.py*
