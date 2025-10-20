# Algorithm Forge

A self-improving algorithm generation system that learns from results.

## Overview

Algorithm Forge doesn't just generate code - it learns from every algorithm it creates. Through evaluation, synthesis, and promotion, it builds a knowledge base that improves over time.

## The Core Loop

```
Request → Generate → Execute → Evaluate → Improve → Promote
    ↑                                                      |
    └──────────────────────────────────────────────────────┘
```

## Directory Structure

```
.claude/skills/algo-forge/
├── SKILL.md                    # Meta-skill orchestrator
├── README.md                   # This file
├── knowledge/                  # The knowledge base
│   ├── patterns.md             # Algorithm patterns catalog
│   ├── lessons.md              # What we've learned
│   └── failures.md             # What doesn't work
├── templates/                  # Foundation for all algorithms
│   ├── base_strategy.py        # ABC for all strategies
│   ├── backtest_harness.py     # Standard evaluation framework
│   └── metrics.py              # Performance measurement
├── scripts/                    # Automation
│   ├── evaluate.py             # Scores algorithms
│   ├── promote.py              # Graduates successful ones
│   └── synthesize.py           # Extracts meta-patterns
├── generated/                  # All generated algorithms
│   └── {timestamp}-{name}/     # Each algorithm's workspace
└── promoted/                   # Graduated algorithms
    └── {name}/                 # Now first-class skills
```

## Usage

### As a Claude Code Skill

Simply invoke the skill when you need algorithm generation:

```
Create a mean reversion strategy for SPY that uses Bollinger Bands
```

Algorithm Forge will:
1. Check knowledge base for relevant patterns
2. Generate the algorithm
3. Run backtest
4. Evaluate performance
5. Update knowledge base
6. Promote if criteria met

### Direct Script Usage

#### Evaluate an Algorithm

```bash
python scripts/evaluate.py generated/20251019-my-strategy/results.json
```

Output:
- `evaluation.json` - Machine-readable results
- `evaluation.md` - Human-readable report
- Exit code 0 if promotion-ready, 1 otherwise

#### Promote an Algorithm

```bash
python scripts/promote.py generated/20251019-my-strategy/
```

Promotes successful algorithms to `promoted/{name}/` with full SKILL.md

#### Synthesize Knowledge

```bash
python scripts/synthesize.py
```

Analyzes all generated algorithms and updates knowledge base with:
- Performance patterns by algorithm type
- Successful parameter ranges
- Common failure modes
- Meta-recommendations

## The Workflow

### Phase 1: Generate

1. Parse request for algorithm type, constraints, goals
2. Check `knowledge/lessons.md` for relevant patterns
3. Check `knowledge/failures.md` to avoid known issues
4. Generate algorithm with proper structure:
   - Inherits from `BaseStrategy`
   - Implements `generate_signals()`
   - Returns proper position signals

### Phase 2: Execute

1. Run backtest using `BacktestEngine`
2. Apply transaction costs and slippage
3. Track all trades and P&L
4. Generate equity curve

### Phase 3: Evaluate

1. Calculate comprehensive metrics:
   - Sharpe ratio, Sortino ratio
   - Max drawdown, Calmar ratio
   - Win rate, profit factor
   - Statistical significance
2. Score on weighted criteria (0-100)
3. Determine promotion eligibility

### Phase 4: Learn

1. Extract patterns from successful algorithms
2. Document failures with root causes
3. Update knowledge base
4. Run synthesis to find meta-patterns

### Phase 5: Promote

1. If criteria met, create new skill in `promoted/`
2. Generate SKILL.md for composability
3. Copy implementation and documentation
4. Track promotion metadata

## Promotion Criteria

An algorithm is promoted when it meets ALL of:

- Overall score > 70/100
- Sharpe ratio > 1.5
- Max drawdown < 20%
- Total trades > 30 (statistical significance)
- Total return > 10%

## Knowledge Base

### patterns.md

Catalog of proven algorithm patterns:
- Time series (ARIMA, Prophet, LSTM)
- Mean reversion (Bollinger, RSI, pairs)
- Momentum (trend following, breakouts)
- ML (feature engineering, model selection)
- Risk management (sizing, stops, hedging)

### lessons.md

Documents what worked and why:
- Successful algorithm types
- Effective parameter ranges
- Winning combinations
- Market regime insights

### failures.md

Anti-patterns to avoid:
- Over-optimization
- Look-ahead bias
- Insufficient data
- Ignoring transaction costs
- Missing risk management

## Composition

Promoted skills can be combined:

```python
# Portfolio allocation
portfolio = MultiStrategyPortfolio([
    promoted.mean_reversion,
    promoted.momentum,
    promoted.pairs_trading
])

# Regime switching
adaptive = RegimeAdaptive({
    'trending': promoted.trend_following,
    'ranging': promoted.mean_reversion,
    'volatile': promoted.volatility_arbitrage
})

# Risk overlay
protected = RiskManagedStrategy(
    base_strategy=promoted.high_sharpe_strategy,
    max_drawdown=0.15,
    position_sizer='kelly'
)
```

## Evolution Example

**Iteration 1:**
```
User: "Create a mean reversion strategy for SPY"
→ Generates Bollinger band strategy
→ Score: 75 → PROMOTED
→ Updates lessons: "Bollinger bands effective for mean reversion"
```

**Iteration 2:**
```
User: "Create a momentum strategy"
→ Generates MA crossover
→ Score: 45 → NOT PROMOTED
→ Updates failures: "Momentum alone underperforms in ranging markets"
```

**Iteration 3:**
```
User: "Combine mean reversion with regime detection"
→ Loads promoted mean reversion skill
→ Adds regime filter
→ Score: 88 → PROMOTED
→ Updates lessons: "Regime filtering improves base strategies"
```

**Iteration 10:**
```
User: "Create an optimal portfolio"
→ Synthesizes knowledge base
→ Finds meta-pattern: "Multi-strategy allocation works"
→ Composes promoted skills with regime detection
→ Score: 92 → PROMOTED as first-class portfolio strategy
```

## Dependencies

Required Python packages:

```bash
pip install pandas numpy scipy
```

Optional for enhanced features:

```bash
pip install matplotlib seaborn  # Visualization
pip install yfinance  # Market data
pip install scikit-learn  # ML algorithms
```

## Best Practices

1. **Start Simple**: Begin with basic strategies, let complexity emerge
2. **Trust the Process**: Let evaluation guide development, not intuition
3. **Document Everything**: The knowledge base is your competitive advantage
4. **Compose, Don't Rewrite**: Reuse promoted skills as building blocks
5. **Regular Synthesis**: Run `synthesize.py` after every 5-10 algorithms

## Troubleshooting

**Q: Algorithm scores low despite good returns**
A: Check drawdown and consistency. High returns with high drawdown won't promote.

**Q: All algorithms failing evaluation**
A: Review `knowledge/failures.md` for common issues. Adjust parameters or try different types.

**Q: Synthesis not finding patterns**
A: Need more data. Generate at least 10 algorithms before synthesis is meaningful.

**Q: Promoted skill not appearing**
A: Ensure `SKILL.md` exists in `promoted/{name}/`. Check Claude Code can read the directory.

## Contributing

To add new algorithm patterns:

1. Add pattern to `knowledge/patterns.md`
2. Create template implementation
3. Document in examples
4. Test and validate

## License

Part of the Nuvia algorithmic trading system.

## Support

For issues or questions, refer to the main Nuvia documentation.

---

*Algorithm Forge - Self-Improving Algorithm Generation*
