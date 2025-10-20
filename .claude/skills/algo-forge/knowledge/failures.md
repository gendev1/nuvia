# Failure Log

This file documents failed algorithms and their root causes to avoid repeating mistakes.

## Format
```
## {Date}: {Algorithm Type}
**What failed**: ...
**Root cause**: ...
**What to avoid**: ...
**Performance metrics**: ...
```

---

## Common Failure Modes (Seed Knowledge)

### Anti-Pattern: Over-Optimization
**What failed**: Strategies with many parameters tuned to historical data
**Root cause**: Curve-fitting to noise rather than signal
**What to avoid**: Using more than 3-4 tunable parameters, optimizing on same data used for testing
**Performance metrics**: Great in-sample (Sharpe > 3), terrible out-of-sample (Sharpe < 0.5)

### Anti-Pattern: Ignoring Transaction Costs
**What failed**: High-frequency strategies without cost modeling
**Root cause**: Bid-ask spread and slippage eat all profits
**What to avoid**: Strategies with >10 trades per day without explicit cost accounting
**Performance metrics**: Positive returns on paper, negative after costs

### Anti-Pattern: Look-Ahead Bias
**What failed**: Using future information in historical backtests
**Root cause**: Using close prices for entries, not accounting for data delays
**What to avoid**: Ensure all signals use only information available at decision time
**Performance metrics**: Unrealistic Sharpe ratios (>5), poor live performance

### Anti-Pattern: Insufficient Data
**What failed**: ML models trained on <6 months of data
**Root cause**: Overfitting to limited examples, no regime diversity
**What to avoid**: Training on less than 2-3 years of data, not validating on different time periods
**Performance metrics**: High training accuracy, poor validation accuracy

### Anti-Pattern: No Risk Management
**What failed**: Strategies without stop losses or position sizing
**Root cause**: Single large loss wipes out many small wins
**What to avoid**: Any strategy without explicit risk controls
**Performance metrics**: Good average returns, catastrophic max drawdown (>50%)

---

## 2025-10-19: Volatility-Filtered Mean Reversion - Over-Filtering Disaster

**What failed**: Mean reversion strategy filtered for high volatility (1.5x threshold), stayed in cash 94.4% of time, returned only +2.47% vs +35.45% unfiltered and +95.30% buy-and-hold.

**Root cause**:
1. **Too strict volatility threshold** - 1.5x multiplier classified only 5.6% of days as high-vol (71 out of 1,257 days)
2. **False assumption** - Believed mean reversion only works in high volatility, but unfiltered strategy (+35.45%) proved it works in low vol too
3. **Opportunity cost of cash** - Being out of market 94.4% of time during 2020-2024 bull market guaranteed failure
4. **No threshold testing** - Didn't test multiple volatility multipliers (1.1x, 1.2x, 1.3x, 1.5x) to find optimal balance
5. **Didn't test baseline first** - Should have tested unfiltered mean reversion BEFORE adding filtering

**What to avoid**:
- **NEVER filter out >50% of trading days** without strong evidence filtering helps
- **Test filtered vs unfiltered** early - filter must improve performance by >10% to justify
- **Don't assume low volatility = bad** - mean reversion can work in both regimes
- **Test multiple filter thresholds** before committing to one
- **Always measure opportunity cost** - what are you missing by being in cash?
- **Simple often beats complex** - unfiltered strategy significantly outperformed filtered version

**Performance metrics**:
- Filtered strategy: +2.47% (Sharpe 0.52)
- Unfiltered mean reversion: +35.45% (Sharpe 0.75)
- Buy-and-hold SPY: +95.30% (Sharpe 0.74)
- **Filtering cost: -32.98% return difference**
- Days in cash: 94.4% (1,186 of 1,257 days)
- High-vol regime performance: +3.45% return, 3.45 Sharpe (excellent when trading!)
- Low-vol regime: Strategy in cash (missed opportunities)

**Statistical validation (what worked)**:
- ✅ ADF test confirmed mean reversion (p < 0.000001)
- ✅ Half-life calculation: 8.1 days (fast mean reversion)
- ✅ Regime detection worked correctly (just didn't help)
- ✅ Strategy comparison framework clearly showed filtering impact

**Key lesson**: Filters must ADD value, not remove opportunity. This filter eliminated 94.4% of trading days, missing the profitable low-volatility mean reversions that the unfiltered strategy captured. When in doubt, test the simple baseline (unfiltered) first - if it works, adding complexity may hurt rather than help.

**Interesting finding**: High-vol regime had Sharpe of 3.45 (excellent), confirming volatility does amplify mean reversion profits. But low-vol periods have MORE frequent signals with smaller profits each, leading to better cumulative returns. The optimal approach may be **position sizing by volatility** (larger positions in low vol, smaller in high vol) rather than binary filtering.

---

## 2025-10-19: Position-Sizing Mean Reversion - Wrong Direction

**What failed**: Reduced position size in high volatility (50% in high vol, 75% in medium vol, 100% in low vol), returned +53.93% vs +71.02% for simple MR with constant 100% position (cost: -17.09%).

**Root cause**:
1. **Mean reversion is MOST profitable in high volatility** - High vol → larger price swings → stronger signals → bigger reversions
2. **Reduced exposure at wrong time** - By cutting position to 50% in high vol, missed the best mean reversion opportunities
3. **No drawdown benefit** - Max drawdown identical (-28.32%) despite lower average position (85.1% vs 100%)
4. **Trailing indicator too slow** - 20-day historical volatility lags crashes, can't protect in real-time
5. **Wrong direction for strategy type** - Should have INCREASED position in high vol for mean reversion, not decreased

**What to avoid**:
- **Assuming volatility-based position sizing always improves performance** - depends on strategy type
- **Reducing position in high volatility for mean reversion strategies** - backwards logic, high vol = best signals
- **Using trailing volatility for crash protection** - too slow, crashes happen before HV spikes enough
- **Adding complexity without clear value** - 5 extra parameters, zero improvement
- **Not testing the OPPOSITE hypothesis** - should have tested both increase AND decrease in high vol

**Performance metrics**:
- Position-Sizing: +53.93% (Sharpe 0.58, Max DD -28.32%)
- Simple MR (100% constant): +71.02% (Sharpe 0.66, Max DD -28.32%)
- **Cost: -17.09% return, no drawdown improvement**
- Avg position when long: 85.1% (vs 100% simple)
- Regime distribution: 62.4% low vol, 32% medium vol, 5.6% high vol

**Key lesson**: For mean reversion strategies, high volatility creates the BEST opportunities (larger swings = stronger mean reversions). Reducing position size in high vol is backwards - you're cutting exposure exactly when signals are most profitable. Simple beats complex: constant 100% position outperformed dynamic sizing by 17%.

**What might have worked** (NOT tested):
1. **Inverse sizing** - INCREASE position in high vol (50% low vol, 75% medium, 100% high vol)
2. **Signal-strength sizing** - Vary by how extreme the signal (stronger signal = bigger position)
3. **VIX-based sizing** - Use forward-looking implied vol instead of trailing historical vol
4. **Just use simple MR** - Constant 100% position worked better (+71% vs +54%)

**Implication for other strategies**: Position sizing can help OR hurt depending on relationship between volatility and profitability. For mean reversion: high vol = good. For trend following or momentum: high vol might = bad (chop, whipsaws). Test both directions before assuming.

---

## 2025-10-19: Adaptive Multi-Regime Portfolio Strategy

**What failed**: Complex regime-adaptive system with 3 different strategies underperformed simple buy-and-hold by 79.28%

**Root cause**:
1. **Trending Up strategy was fundamentally broken** - Used RSI < 70 filter that blocked participation in strong bull trends
2. **Over-trading** - 169 trades in 4 years generated $8,000+ in transaction costs
3. **Tight stop losses (5%)** - Cut winning positions too early in trending markets
4. **Complexity did not add value** - Sophisticated regime detection could not overcome poor strategy components

**What to avoid**:
- Conservative momentum filters (RSI < 70) in trending markets - they block strong rallies
- Weekly rebalancing when not needed - creates excessive transaction costs
- Assuming regime switching = better performance - simple approaches often win
- Tight stop losses (5%) in bull markets - trends can have 10-15% pullbacks
- Allocating to underperforming regimes - if a component loses money, the whole system suffers

**Performance metrics**:
- Total Return: 0.71% (vs SPY 79.99%)
- Sharpe Ratio: 0.06 (vs SPY 0.93)
- Max Drawdown: -25.80% (worse than SPY's -24%)
- Total Trades: 169
- Win Rate: 53.25%
- **Evaluation Score: 22.7/100** ❌

**What actually worked**:
- Mean reversion strategy: +$6,797 (95% of total profit)
- Circuit breaker: Prevented catastrophic loss in 2022 bear market
- Regime persistence (5 days): Reduced whipsaws

**Key lesson**: Extract the working component (mean reversion) and discard the rest. Don't try to fix a fundamentally flawed trending strategy - just use buy-and-hold instead.

---

## 2025-10-19: TA-Lib Momentum Portfolio - Signal Imbalance Disaster

**What failed**: Multi-asset momentum strategy using TA-Lib (RSI + MACD + ADX) lost 76.56% of capital vs SPY's +95.30% gain (underperformance: -171.86%)

**Root cause**:
1. **Signal logic imbalance** - Buy condition used AND (all must be true), sell condition used OR (any can trigger)
   - Buy requires: RSI < 40 AND MACD cross above AND ADX > 25 (extremely rare)
   - Sell triggers: RSI > 60 OR MACD cross below OR ADX < 25 (very common)
   - Result: SPY had 1 buy signal vs 1,030 sell signals in 1,257 days!

2. **ADX threshold too high** - Set at 25, but average ADX was only 23.24 (SPY), 23.37 (QQQ), 20.97 (IWM)
   - Filtered out 80%+ of trading days
   - Prevented strategy from participating in most market moves

3. **Inappropriate short positions** - Strategy spent most time short (signals = -1)
   - Shorting a bull market (2020-2024) guaranteed losses
   - Portfolio engine wasn't designed for persistent shorts
   - Stop losses triggered 43 times on losing short positions

4. **Forward-fill on imbalanced signals** - Used `ffill()` to maintain positions
   - With sell signals dominant, positions stayed at -1 (short)
   - No mechanism to exit shorts except rare buy signals
   - Compounded losses over time

**What to avoid**:
- **NEVER use AND for buys and OR for sells** - Creates extreme signal imbalance (flip it: OR for buys, AND for sells)
- **Test signal frequency BEFORE running backtest** - If you see 1 buy in 1,257 days, stop immediately
- **Check indicator distributions** - ADX > 25 sounds reasonable, but check if your data actually reaches that level
- **Avoid forward-fill on imbalanced signals** - Use explicit state machine or separate entry/exit logic
- **Don't short bull markets** - 2020-2024 was wrong environment for shorts; use long-only or market-neutral
- **Validate indicator thresholds** - Plot histograms, check percentiles, ensure thresholds match market regime

**Performance metrics**:
- Total Return: -76.56% (vs SPY +95.30%)
- Final Capital: $23,437 (vs SPY $195,295)
- Sharpe Ratio: -1.29 (vs SPY 0.75)
- Max Drawdown: -83.07% (vs SPY -33.72%)
- Circuit Breaker Triggers: 9 (every few months)
- Total Trades: 534
- Win Rate: 37.27%
- **Evaluation Score: -34.6/100** ❌

**Signal distribution (the smoking gun)**:
- SPY: 1 buy, 1,030 sells
- QQQ: 1 buy, 1,009 sells
- IWM: 0 buys, 1,098 sells

**What actually worked** (infrastructure validation):
- ✅ BaseStrategy inheritance and portfolio_backtest.py templates
- ✅ TA-Lib fallback to 'ta' library (seamless)
- ✅ Circuit breaker recovery (20-day pause, reset peak equity - bug fix validated!)
- ✅ JSON serialization (no crashes, handles numpy types)
- ✅ Multi-asset portfolio tracking with rebalancing

**Key lesson**: Signal logic is critical. Always print signal counts and distributions BEFORE running full backtest. A strategy that generates 1 buy signal in 5 years is broken by design, no matter how sophisticated the indicators. The circuit breaker limited losses to -83% vs potential -100%, but it can't save fundamentally flawed logic.

**How to fix** (if salvaging):
1. Reverse logic: OR for buys (RSI < 40 OR MACD cross above OR ADX > 25)
2. Lower ADX threshold to 15-20 to match market conditions
3. Use long-only approach (remove short signals)
4. Add signal validation utility that checks frequency before backtest
5. Consider regime detection to avoid shorting bull markets

---

## 2025-10-19: Statistical Arbitrage Pairs Trading - Market Efficiency Wins

**What failed**: Tested 17 sector pairs for cointegration, only 2 passed tests, both lost money due to impractically long mean-reversion periods. Strategy lost -12.59% vs SPY +95.30%.

**Root cause**:
1. **Market efficiency has increased** - Traditional "textbook" pairs are arbitraged away
   - AAPL-MSFT: NOT cointegrated (p=0.66)
   - JPM-BAC: NOT cointegrated (p=0.99)
   - KO-PEP: NOT cointegrated (p=0.57)
   - Only 2/17 pairs (11.8%) showed cointegration

2. **Half-life mismatch** - V-MA (533 days) and MPC-PSX (417 days) take 14-18 months to mean revert
   - Strategy used 30-day max holding period
   - Need holding period of 0.5-1.0 × half-life for profitability
   - Both pairs lost money despite 56%+ win rates

3. **Business model divergence** - Companies in same sector actively differentiate
   - Tech: NVDA dominates AI, AMD plays catchup (p=0.985 - essentially random)
   - Finance: JPM grew investment banking, BAC focused retail (p=0.987)
   - Consumer: Product mix differences prevent cointegration

4. **Idiosyncratic risk dominates** - Company-specific events matter more than sector trends
   - COVID affected tech companies differently (MSFT WFH boom vs AAPL retail closures)
   - Energy shocks hit refiners regionally (MPC-PSX spread volatility)
   - Drug pipeline timing uncorrelated (LLY-NVO p=0.987)

**Performance metrics**:
- Total Return: -12.59% (vs SPY +95.30%)
- Alpha: -107.89%
- Sharpe Ratio: -0.68
- Max Drawdown: -15.13% (circuit breaker triggered)
- Total Trades: 72
- Win Rate: 56.9% (not enough to overcome slow mean reversion)
- **Evaluation Score: ~15/100** ❌

**Sector breakdown**:
- Finance: 1/3 cointegrated (V-MA only, but too slow)
- Energy: 1/3 cointegrated (MPC-PSX only, but too slow)
- Consumer: 0/4 cointegrated
- Technology: 0/4 cointegrated
- Healthcare: 0/3 cointegrated

**What to avoid**:
- **Assuming "similar" companies are cointegrated** - Test rigorously, most will fail
- **Using 20-30 pairs for universe** - Need 100+ pairs to find 5-10 suitable ones
- **Short holding periods with long half-lives** - If half-life > 180 days, reject the pair
- **Ignoring half-life in selection criteria** - P-value < 0.05 is necessary but not sufficient
- **Sector pairs in differentiated industries** - Tech, healthcare, consumer have high idiosyncratic risk
- **Testing pairs in single time period** - 2020-2024 was unusually volatile (COVID, inflation, war)

**What actually worked** (infrastructure):
- ✅ Cointegration testing with Engle-Granger test (statsmodels)
- ✅ Half-life calculation (Ornstein-Uhlenbeck AR(1) model)
- ✅ Hedge ratio estimation from cointegration regression
- ✅ Z-score based entry/exit system
- ✅ Circuit breaker (prevented -25%+ loss, stopped at -15%)
- ✅ Per-pair P&L tracking

**Key lesson**: **Market efficiency is real.** The pairs that "should" work (banks, tech giants, cola companies) don't. Modern markets have arbitraged away obvious relationships. Pairs trading requires:
1. Testing 100+ pairs to find a few suitable ones
2. Focusing on highly commoditized sectors (utilities, materials, ETFs)
3. Requiring half-life < 90 days (reject anything > 180 days)
4. Using longer holding periods (0.5-1.0 × half-life minimum)
5. Monthly retesting to detect regime changes
6. ETF pairs preferred over individual stocks (more stable)

The cointegration testing infrastructure is **valuable and reusable** even though this specific strategy failed. It correctly identified that most pairs don't work - which is the right answer in efficient markets.

**Interesting finding**: MCD-YUM (p=0.094, half-life 62 days) almost passed and has suitable half-life. This suggests fast-food chains might be worth deeper investigation with relaxed p-value threshold (0.10).

---

## 2025-10-20: SMA 15/30 Crossover - BacktestEngine Phantom Position Compounding Bug

**What failed**: Backtest produced impossible exponential returns (252 million% to 10^33%) due to position state bug in BacktestEngine

**Root cause**:
1. **Position tracking bug** - BacktestEngine.run() doesn't properly reset position state between trades
2. **Shared entry_date** - All 100+ trades for each symbol share the SAME entry_date (e.g., all AAPL trades entered 2024-02-13)
3. **Compounding without closure** - Each "new" position compounds on top of previous ones instead of replacing them
4. **Capital inflation** - P&L grows exponentially: first trades -$1K, last trades +$23 billion
5. **Missing validation** - No assertions to catch impossible returns or duplicate entry_dates

**What to avoid**:
- **Trusting "too good to be true" results** - 252 million% return should trigger immediate investigation
- **Iterative position tracking without validation** - Add assertions after each trade:
  ```python
  assert position in [-1, 0, 1], f"Invalid position: {position}"
  assert capital > 0, f"Negative capital: {capital}"
  assert entry_date != prev_entry_date if position != 0, "Entry date collision"
  ```
- **Not testing on simple cases first** - Test backtest engine with 1 trade before 100 trades
- **Missing reality checks** - Compare to buy-hold; alpha > 1000% means something is broken
- **Iterative state machines** - Prefer vectorized calculations (pandas) for position/P&L

**Performance metrics** (symptoms):
- AAPL: 2.52e+6% return, 177 trades, all entry_date = 2024-02-13
- META: 2.60e+13% return, 146 trades, 95.2% win rate (impossible)
- AMZN: 1.34e+8% return, 141 trades, 94.3% win rate
- NFLX: 9.32e+23% return, 126 trades, 96.8% win rate
- GOOGL: 4.88e+5% return, 132 trades, 85.6% win rate
- NVDA: 3.51e+33% return, 158 trades, 100.0% win rate (exceeds global GDP by 10^20x)

**Evidence**:
```
AAPL Trade Log:
Trade 1:   2024-02-13 -> 2024-02-15: -$700
Trade 2:   2024-02-13 -> 2024-02-16: -$1,483
Trade 173: 2024-02-13 -> 2025-06-26: +$9.6 billion ❌
Trade 177: 2024-02-13 -> 2025-07-02: +$23.7 billion ❌
```

All 177 trades share entry_date = 2024-02-13. Impossible.

**Key lesson**: **Always validate backtest results against reality.** When a simple SMA crossover produces returns exceeding global GDP, the backtest engine is broken, not the strategy. This bug would have been caught immediately with:
1. Assertion checks on position state
2. Reality checks (returns > 100% should warn)
3. Testing on 1-trade case before 100-trade case
4. Inspection of trade log (duplicate entry_dates)

**What actually worked** (not impacted by bug):
- ✅ Strategy signal generation (SMA 15/30 crossovers detected correctly)
- ✅ Data fetching (market-data skill worked after yfinance API recovered)
- ✅ Buy & hold benchmark (27-154% returns are realistic for tech stocks 2024-2025)
- ✅ Strategy code quality (inherits from BaseStrategy, clean logic)
- ✅ Multi-symbol backtest architecture (ran on 6 symbols successfully)

**Fix required**: Replace BacktestEngine.run() iterative logic with vectorized approach:

```python
# Vectorized backtest (no state machine bugs)
def run_vectorized(data: pd.DataFrame, signals: pd.Series):
    # Forward-fill signals to get positions
    positions = signals.replace(0, np.nan).ffill().fillna(0)

    # Calculate daily returns
    returns = data['close'].pct_change()
    strategy_returns = positions.shift(1) * returns

    # Apply transaction costs on position changes
    position_changes = positions.diff().abs()
    costs = position_changes * (commission + slippage)
    net_returns = strategy_returns - costs

    # Cumulative return
    equity_curve = initial_capital * (1 + net_returns).cumprod()

    return {
        'final_capital': equity_curve.iloc[-1],
        'total_return': equity_curve.iloc[-1] / initial_capital - 1,
        'equity_curve': equity_curve
    }
```

This approach eliminates state bugs by calculating everything in vectors.

**Alternative**: Use professional backtesting libraries (`backtrader`, `vectorbt`, `zipline`) instead of maintaining custom engine.

**Infrastructure impact**: All previous backtests using BacktestEngine.run() may have inflated results if they had frequent signal changes. Need to:
1. Re-validate all algorithms in generated/ folder
2. Check for duplicate entry_dates in trade logs
3. Mark suspicious results (return > 200%) as "needs re-test"

**Severity**: CRITICAL - Invalid results could lead to deploying broken strategies with real money

---

*New failures will be automatically documented here to build institutional knowledge*
