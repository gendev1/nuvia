# Nuvia Trading System

An automated trading algorithm development and backtesting framework powered by Claude AI skills. This system generates, tests, evaluates, and evolves trading strategies using market data and advanced analytics.

## Overview

Nuvia is a self-improving algorithmic trading system built on two core skills:

- **Market Data Skill**: Intelligent data fetching, caching, validation, and preprocessing
- **Algorithm Forge Skill**: Automated strategy generation, backtesting, and evolution

The system learns from each backtest, documenting successes and failures to improve future strategy generation.

## Features

- **Automated Strategy Generation**: Generate trading algorithms from natural language descriptions
- **Intelligent Data Management**: Automatic caching, validation, and preprocessing of market data
- **Professional Analytics**: Technical indicators (TA-Lib), statistical tests (statsmodels), ML (scikit-learn)
- **Multi-Asset Backtesting**: Test strategies on single symbols or entire portfolios
- **Self-Improving**: Learns from results and builds a knowledge base of trading patterns
- **Performance Metrics**: Sharpe ratio, max drawdown, win rate, alpha vs buy-and-hold
- **Strategy Promotion**: Best strategies become reusable skills for composition

## Quick Start

### Prerequisites

- Python 3.8+
- Claude Code CLI with skills support

### Installation

1. Clone this repository:
```bash
git clone <your-repo-url>
cd nuvia
```

2. Install dependencies (handled automatically by skills):
```bash
pip install -r .claude/skills/requirements.txt
```

### Basic Usage

#### Using the Market Data Skill

```python
from market_data import get_data

# Fetch data with technical indicators
df = get_data('AAPL',
              start='2024-01-01',
              end='2024-10-18',
              indicators=['SMA_15', 'SMA_30', 'RSI', 'BBands'])
```

#### Using Algorithm Forge

Via Claude Code CLI:

```
Generate a SMA crossover strategy for FAANG stocks
Test a mean reversion strategy using Bollinger Bands on SPY
Create a momentum strategy for tech sector ETFs
```

The algo-forge skill will:
1. Generate the strategy code
2. Create appropriate backtest harness
3. Execute the backtest
4. Evaluate results vs buy-and-hold
5. Document findings in the knowledge base

## Project Structure

```
nuvia/
├── .claude/
│   └── skills/
│       ├── market_data/           # Data fetching and preprocessing
│       │   ├── fetchers/          # Data source connectors (yfinance)
│       │   ├── preprocessors/     # Technical indicators, cleaning
│       │   ├── validators/        # Data quality checks
│       │   ├── cache/             # Cached market data (parquet)
│       │   └── skill.md           # Market data skill definition
│       │
│       └── algo-forge/            # Strategy generation and testing
│           ├── templates/         # Strategy and backtest templates
│           │   ├── base_strategy.py
│           │   ├── backtest_harness.py        # Single-asset
│           │   ├── portfolio_backtest.py      # Multi-asset
│           │   ├── metrics.py
│           │   └── ...
│           ├── generated/         # Generated strategies with results
│           │   └── {timestamp}-{name}/
│           │       ├── strategy.py
│           │       ├── backtest.py
│           │       ├── results.json
│           │       ├── SUMMARY.md
│           │       └── metadata.json
│           ├── knowledge/         # Learning database
│           │   ├── lessons.md     # What worked
│           │   ├── failures.md    # What didn't work
│           │   ├── patterns.md    # Strategy patterns
│           │   └── data_issues.md # Data quality log
│           ├── promoted/          # Promoted strategies (skills)
│           ├── scripts/           # Evaluation and management
│           └── skill.md           # Algo-forge skill definition
│
├── README.md                      # This file
└── .gitignore                     # Git ignore rules
```

## Strategy Development Workflow

### Phase 1: Generate
Ask Claude to generate a strategy:
```
Create a mean reversion strategy using RSI and Bollinger Bands for SPY
```

Algorithm Forge will:
- Parse requirements
- Check knowledge base for relevant patterns
- Generate strategy code inheriting from BaseStrategy
- Create appropriate backtest harness (single or portfolio)
- Document expected behavior

### Phase 2: Execute
The skill automatically runs the backtest:
- Fetches data using market-data skill (cached for speed)
- Executes strategy logic
- Tracks all trades and positions
- Calculates performance metrics

### Phase 3: Evaluate
Results are analyzed for:
- Total return vs buy-and-hold benchmark
- Risk-adjusted returns (Sharpe ratio)
- Maximum drawdown
- Win rate and trade statistics
- Sanity checks (unrealistic returns flagged)

### Phase 4: Learn
Findings are documented:
- Successful patterns → `knowledge/lessons.md`
- Failed strategies → `knowledge/failures.md`
- Data issues → `knowledge/data_issues.md`
- Meta-patterns extracted via `scripts/synthesize.py`

### Phase 5: Promote (Optional)
High-performing strategies meeting criteria:
- Sharpe ratio > 1.5
- Max drawdown < 20%
- Total trades > 30
- Total return > 10%
- Works across multiple symbols/timeframes

...become reusable skills in `promoted/` for strategy composition.

## Advanced Features

### Professional Trading Libraries

The system includes:

- **TA-Lib**: 150+ technical indicators (10-100x faster than pure Python)
- **statsmodels**: Statistical tests (ADF for mean reversion, cointegration)
- **prophet**: Time series forecasting with seasonality
- **scikit-learn**: Machine learning for signal generation
- **PyPortfolioOpt**: Modern portfolio theory optimization
- **numba**: JIT compilation for performance
- **backtrader**: Professional backtesting framework

See [.claude/skills/algo-forge/knowledge/library_usage_guide.md](.claude/skills/algo-forge/knowledge/library_usage_guide.md) for examples.

### Multi-Asset Portfolio Strategies

Use `portfolio_backtest.py` template for:
- Multiple symbol strategies
- Portfolio rebalancing
- Sector rotation
- Pairs trading

Example:
```python
from backtest_harness import fetch_data
from portfolio_backtest import PortfolioBacktestEngine

symbols = ['AAPL', 'MSFT', 'GOOGL', 'META', 'NVDA']
data_dict = {s: fetch_data(s, '2024-01-01', '2024-10-18',
                           indicators=['SMA_15', 'SMA_30'])
             for s in symbols}

# Strategy generates signals for each symbol
signals_dict = {s: strategy.run(data_dict[s]) for s in symbols}

# Equal weight allocation
allocations = {s: 1.0/len(symbols) for s in symbols}

# Run portfolio backtest
engine = PortfolioBacktestEngine(initial_capital=100000)
results = engine.run(data_dict, signals_dict, allocations)
```

### Caching System

Market data is automatically cached in Parquet format:
- First fetch: Downloads from yfinance
- Subsequent fetches: Instant load from cache
- Smart invalidation: Daily data refreshed after 1 day

Location: `.claude/skills/market_data/cache/`

## Available Technical Indicators

### Trend
- `SMA_{period}` - Simple Moving Average (e.g., SMA_20, SMA_50)
- `EMA_{period}` - Exponential Moving Average
- `WMA_{period}` - Weighted Moving Average

### Momentum
- `RSI` - Relative Strength Index (14 period)
- `MACD` - MACD with signal line
- `Stochastic` - Stochastic oscillator

### Volatility
- `BBands` - Bollinger Bands (20 period, 2 std)
- `ATR` - Average True Range (14 period)
- `HV_{period}` - Historical Volatility

### Volume
- `OBV` - On-Balance Volume
- `VWAP` - Volume-Weighted Average Price
- `Volume_SMA_{period}` - Volume moving average

## Knowledge Base

The system builds institutional knowledge over time:

### [lessons.md](.claude/skills/algo-forge/knowledge/lessons.md)
Documents successful strategies:
- What worked and why
- When to use the pattern
- Variations to try

### [failures.md](.claude/skills/algo-forge/knowledge/failures.md)
Documents failed strategies:
- What failed and root cause
- What to avoid
- Lessons learned

### [patterns.md](.claude/skills/algo-forge/knowledge/patterns.md)
Catalog of strategy types:
- Time series (ARIMA, Prophet, LSTM)
- Mean reversion (Bollinger, RSI, pairs)
- Momentum (trend following, breakouts)
- Machine learning approaches

## Best Practices

### Data Access
Always use the market-data skill:
```python
# ✅ DO THIS
from market_data import get_data
df = get_data('SPY', start='2020-01-01', end='2023-01-01')

# ❌ DON'T DO THIS
import yfinance as yf
df = yf.download('SPY', start='2020-01-01', end='2023-01-01')
```

### Backtest Engine Selection
- **Single symbol** → Use `backtest_harness.py`
- **Multiple symbols** → Use `portfolio_backtest.py`

Using the wrong engine produces invalid results!

### Evaluation
- Always compare to buy-and-hold benchmark
- Sanity check returns (>1000% likely indicates a bug)
- Consider risk-adjusted returns, not just absolute returns
- Document market regime context (bull/bear/sideways)

## Example Strategies

See the `generated/` directory for example strategies:

- SMA Crossover (15/30) on FAANG+NVDA
- Mean Reversion using Bollinger Bands
- Momentum with RSI confirmation
- Statistical arbitrage pairs trading

Each strategy folder contains:
- Strategy implementation
- Backtest results
- Performance summary
- Trade log

## Contributing

This is a self-improving system. Contribute by:

1. Running backtests and documenting results
2. Adding new technical indicators to market_data
3. Creating new strategy templates
4. Improving evaluation criteria
5. Expanding the knowledge base

## Troubleshooting

### Data fetch failures
- Check internet connection
- Verify symbol exists (use yfinance directly to test)
- Check `knowledge/data_issues.md` for logged problems

### Unrealistic backtest results
- Returns > 1000%: Likely a bug in position tracking
- All trades same date: Position management issue
- Win rate > 80%: Check for lookahead bias

### Cache issues
- Force refresh: `get_data(..., force_refresh=True)`
- Clear cache: Delete files in `.claude/skills/market_data/cache/`

## License

This project is for educational and research purposes. Not financial advice. Trade at your own risk.

## Acknowledgments

Built with:
- Claude AI and Claude Code SDK
- yfinance for market data
- TA-Lib, statsmodels, scikit-learn for analytics
- pandas, numpy for data processing
