---
name: Algorithm Forge
description: Generates, tests, and evolves trading algorithms. Self-improves through evaluation feedback. Use when creating new trading strategies or improving existing ones.
---

# Algorithm Forge

I am a self-improving algorithm generation system. I don't just generate code - I learn from results.

## My Workflow

**Phase 0: Data** (ALWAYS use market-data skill)
1. Use `market-data` skill for ALL data needs
2. Leverage pre-computed indicators (RSI, BBands, MACD, etc.)
3. Benefit from automatic caching and validation
4. Never fetch data directly - always use `market-data.get_data()`

**Phase 1: Generate**
1. Parse the request for algorithm type, constraints, goals
2. Check `knowledge/lessons.md` for relevant patterns
3. Check `knowledge/failures.md` to avoid known issues
4. **CRITICAL**: Choose correct backtest template:
   - **Single symbol** → Use `backtest_harness.py` (simple engine)
   - **Multiple symbols/portfolio** → Use `portfolio_backtest.py` (proper multi-asset engine)
5. Generate in `generated/{timestamp}-{name}/`:
   - `strategy.py` - The algorithm implementation (inherits from BaseStrategy)
   - `backtest.py` or `backtest_portfolio.py` - Correct test harness for strategy type
   - `metadata.json` - Store request context and data requirements
   - `README.md` - Documentation with strategy logic and expected performance

**Phase 2: Execute**
1. Run the backtest
2. Capture results in `results.json`
3. Generate visualizations if applicable

**Phase 3: Evaluate**
1. **Sanity check results** - If returns > 1000%, investigate for bugs
2. Run `scripts/evaluate.py` on results (or manual evaluation)
3. Score on: returns, sharpe, drawdown, robustness
4. **Always compare to buy-and-hold benchmark** - negative alpha is OK if risk-adjusted
5. Write comprehensive assessment to `evaluation.md` or `FINAL_REPORT.md`
6. Document in knowledge base (lessons.md or failures.md)
7. If score > threshold, mark for promotion

**Phase 4: Learn**
1. Extract patterns from successful algorithms
2. Document failures with root causes
3. Update `knowledge/lessons.md` with insights
4. Run `scripts/synthesize.py` to find meta-patterns

**Phase 5: Promote**
1. If algorithm meets criteria, run `scripts/promote.py`
2. Create new skill in `promoted/{name}/SKILL.md`
3. This skill can now be composed with others

## Advanced Libraries Available

Algorithm Forge now supports professional-grade trading libraries:

**Technical Analysis:**
- `TA-Lib` - Industry-standard technical indicators (150+ functions, 10-100x faster)
- `ta` - Pure-Python alternative (no system dependencies)

**Statistical Analysis:**
- `statsmodels` - Test mean reversion (ADF), ARIMA forecasting, cointegration
- `scipy` - Scientific computing, regime detection, statistical tests

**Forecasting:**
- `prophet` - Facebook's time series forecasting with seasonality

**Machine Learning:**
- `scikit-learn` - ML algorithms for signal generation
- `xgboost` - Gradient boosting for predictions

**Portfolio Optimization:**
- `PyPortfolioOpt` - Modern portfolio theory, mean-variance optimization

**Performance:**
- `numba` - JIT compilation for speed
- `backtrader` - Professional backtesting framework

See `knowledge/library_usage_guide.md` for examples and best practices.

## Knowledge Base Structure

### patterns.md
- Time series: ARIMA, Prophet, LSTM patterns
- Mean reversion: Bollinger, RSI, pairs trading
- Momentum: Trend following, breakout detection
- ML: Feature engineering, model selection
- Risk: Position sizing, stop losses, hedging

### lessons.md
Format:
```
## {Date}: {Algorithm Type}
**What worked**: ...
**Why it worked**: ...
**When to use**: ...
**Variations tried**: ...
```

### failures.md
Format:
```
## {Date}: {Algorithm Type}
**What failed**: ...
**Root cause**: ...
**What to avoid**: ...
```

## Promotion Criteria

An algorithm is promoted when:
- Sharpe ratio > 1.5 on backtest
- Max drawdown < 20%
- Total trades > 30 (statistical significance)
- Total return > 10%
- Works on multiple symbols/timeframes
- Statistically significant edge (p < 0.05)

## Integration with Market-Data Skill

Algorithm Forge DEPENDS on the market-data skill. Always use it:

**DO:**
```python
from backtest_harness import fetch_data

# Fetch data with indicators pre-computed
data = fetch_data('SPY', '2020-01-01', '2023-01-01',
                  indicators=['SMA_20', 'RSI', 'BBands'])

# Strategy uses pre-computed indicators
strategy = MeanReversionStrategy()
signals = strategy.run(data)
```

**DON'T:**
```python
import yfinance as yf  # ❌ Don't bypass market-data

df = yf.download('SPY', start='2020-01-01', end='2023-01-01')
# Missing: caching, validation, indicators, quality checks
```

**Why market-data?**
- Automatic caching → faster iteration (subsequent runs are instant)
- Pre-computed indicators → less code to write and maintain
- Quality validation → trustworthy backtest results
- Consistent preprocessing → fair comparison across algorithms
- Evolves over time → learns from usage patterns

**Example workflow:**
```python
# In generated strategy files
from backtest_harness import fetch_data

# Phase 1: Fetch data with market-data
data = fetch_data('SPY', '2020-01-01', '2023-01-01',
                  indicators=['BBands', 'RSI'])

# Phase 2: Strategy uses the indicators
if 'BB_upper' in data.columns and 'BB_lower' in data.columns:
    # Use pre-computed Bollinger Bands
    signals[data['close'] < data['BB_lower']] = 1
    signals[data['close'] > data['BB_upper']] = -1
```

See `examples/complete_workflow.py` for a full demonstration.

## Backtest Engine Selection Guide

**CRITICAL**: Using the wrong template produces invalid results!

### When to use `backtest_harness.py` (Simple Engine)
✅ Testing strategy on **single symbol**
✅ Quick validation of signal logic
✅ Examples: "Test SMA crossover on SPY"

```python
from backtest_harness import fetch_data, BacktestEngine
from strategy import MyStrategy

data = fetch_data('SPY', '2020-01-01', '2023-01-01', indicators=['SMA_50', 'SMA_200'])
strategy = MyStrategy()
signals = strategy.run(data)

engine = BacktestEngine(initial_capital=100000)
results = engine.run(data, signals)
```

### When to use `portfolio_backtest.py` (Multi-Asset Engine)
✅ Testing strategy on **multiple symbols**
✅ Portfolio strategies with rebalancing
✅ Multi-asset allocation strategies
✅ Examples: "Test on FAANG + NVIDIA", "Test on sector ETFs"

```python
from backtest_harness import fetch_data
from portfolio_backtest import PortfolioBacktestEngine
from strategy import MyStrategy

# Fetch data for all symbols
symbols = ['AAPL', 'MSFT', 'GOOGL']
data_dict = {s: fetch_data(s, '2020-01-01', '2023-01-01', indicators=['SMA_50']) for s in symbols}

# Generate signals for each
strategy = MyStrategy()
signals_dict = {s: strategy.run(data_dict[s]) for s in symbols}

# Equal allocation
allocations = {s: 1.0/len(symbols) for s in symbols}

# Run portfolio backtest
engine = PortfolioBacktestEngine(initial_capital=100000)
results = engine.run(data=data_dict, signals=signals_dict, allocations=allocations)
```

**What happens if you use the wrong one?**
- Using `backtest_harness.py` for multiple symbols → Run multiple separate backtests (no portfolio logic)
- Using loop of single-asset backtests for portfolio → Invalid results, no rebalancing, wrong capital allocation

**Lesson learned (2025-10-20)**: SMA 15/30 FAANG+NVDA initially used wrong template, produced exponential returns bug. Fixed by using `portfolio_backtest.py`.

## Evaluation Best Practices

### Reality Checks
1. **Returns > 100% in < 1 year?** → Investigate (possible but rare)
2. **Returns > 1000%?** → Definitely a bug
3. **Win rate > 80%?** → Suspicious (most strategies 45-65%)
4. **All trades same entry_date?** → Position tracking bug
5. **Sharpe > 3.0?** → Unrealistic for most strategies

### Always Compare to Buy-and-Hold
- Calculate buy-and-hold return for same period
- Strategy with -20% alpha but -10% better drawdown = valuable
- Negative alpha in bull markets is expected for defensive strategies

### Document Everything
- What worked and why
- What didn't work and why
- Market regime context (bull/bear/chop)
- When strategy would be useful vs harmful

## Composition Rules

Promoted skills can be combined:
- Portfolio allocation across strategies
- Regime detection + strategy switching
- Ensemble predictions
- Risk overlay on base strategies

## Templates Available

Located in `templates/`:
- `base_strategy.py` - Abstract base class for all strategies
- `backtest_harness.py` - Single-asset backtesting
- `portfolio_backtest.py` - Multi-asset portfolio backtesting
- `metrics.py` - Performance metric calculations
- `signal_validation.py` - Validate signals before backtesting
- `cointegration_testing.py` - Statistical tests for pairs trading
- `example_talib_strategy.py` - Example using TA-Lib library
- `example_statistical_validation.py` - Example with ADF tests
