#!/usr/bin/env python3
"""
Algorithm Promotion Script

Promotes a successful algorithm to a first-class skill.
Usage: python promote.py <path_to_algorithm_directory>
"""

import sys
import shutil
import json
from pathlib import Path
from datetime import datetime
from typing import Dict, Any


def load_metadata(algo_dir: Path) -> Dict[str, Any]:
    """Load algorithm metadata."""
    metadata_path = algo_dir / 'metadata.json'
    if not metadata_path.exists():
        raise FileNotFoundError(f"Metadata not found: {metadata_path}")

    with open(metadata_path) as f:
        return json.load(f)


def load_evaluation(algo_dir: Path) -> Dict[str, Any]:
    """Load evaluation results."""
    eval_path = algo_dir / 'evaluation.json'
    if not eval_path.exists():
        raise FileNotFoundError(f"Evaluation not found: {eval_path}")

    with open(eval_path) as f:
        return json.load(f)


def get_skill_name(algo_dir: Path) -> str:
    """Extract clean skill name from algorithm directory."""
    # Directory format: {timestamp}-{name}
    dir_name = algo_dir.name
    if '-' in dir_name:
        # Remove timestamp prefix
        parts = dir_name.split('-', 1)
        if len(parts) > 1:
            return parts[1]
    return dir_name


def generate_skill_md(
    name: str,
    metadata: Dict[str, Any],
    evaluation: Dict[str, Any]
) -> str:
    """Generate SKILL.md content for promoted algorithm."""
    metrics = evaluation['metrics']

    # Create title-case name for display
    display_name = name.replace('-', ' ').replace('_', ' ').title()

    skill_md = f"""---
name: {display_name}
description: {metadata.get('description', 'Proven trading strategy')} with Sharpe {metrics['sharpe_ratio']:.2f}. Use for {metadata.get('use_case', 'algorithmic trading')}.
---

# {display_name}

A proven trading strategy promoted from Algorithm Forge.

## Performance Metrics

| Metric | Value |
|--------|-------|
| Sharpe Ratio | {metrics['sharpe_ratio']:.2f} |
| Max Drawdown | {metrics['max_drawdown']:.1%} |
| Total Return | {metrics['total_return']:.1%} |
| Win Rate | {metrics['win_rate']:.1%} |
| Total Trades | {metrics['total_trades']} |
| Overall Score | {evaluation['score']:.1f}/100 |

## Strategy Details

**Type:** {metadata.get('algorithm_type', 'Unknown')}

**Parameters:**
```json
{json.dumps(metadata.get('params', {}), indent=2)}
```

## Usage

```python
from strategy import {name.replace('-', '_')}

# Initialize strategy
strategy = {name.replace('-', '_')}({', '.join(f"{k}={v}" for k, v in metadata.get('params', {}).items())})

# Generate signals
signals = strategy.generate_signals(data)

# Run backtest
from backtest_harness import quick_backtest
results = quick_backtest(strategy, data)
```

## Backtested On

- **Symbols:** {', '.join(metadata.get('symbols', ['Unknown']))}
- **Period:** {metadata.get('backtest_period', 'Unknown')}
- **Data Frequency:** {metadata.get('data_frequency', 'Daily')}
- **Generated:** {metadata.get('timestamp', 'Unknown')}
- **Promoted:** {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}

## Composition

This strategy can be combined with:

- **Risk Overlays:** Add position sizing and stop-loss rules
- **Regime Filters:** Only trade in favorable market conditions
- **Portfolio Allocation:** Combine with other strategies for diversification
- **Signal Filtering:** Add additional confirmation signals

## Notes

{metadata.get('notes', 'No additional notes.')}

## Original Generation Request

> {metadata.get('original_request', 'Not available')}
"""

    return skill_md


def generate_readme(name: str, metadata: Dict[str, Any], evaluation: Dict[str, Any]) -> str:
    """Generate README.md for promoted skill."""
    display_name = name.replace('-', ' ').replace('_', ' ').title()

    readme = f"""# {display_name}

## Quick Start

```python
from {name.replace('-', '_')} import {name.replace('-', '_')}

strategy = {name.replace('-', '_')}()
signals = strategy.run(data)
```

## Performance

- Sharpe Ratio: **{evaluation['metrics']['sharpe_ratio']:.2f}**
- Max Drawdown: **{evaluation['metrics']['max_drawdown']:.1%}**
- Win Rate: **{evaluation['metrics']['win_rate']:.1%}**

## Files

- `SKILL.md` - Skill definition and documentation
- `strategy.py` - Strategy implementation
- `backtest.py` - Backtest example
- `evaluation.md` - Full performance report

## History

Promoted from Algorithm Forge on {datetime.now().strftime('%Y-%m-%d')}
"""

    return readme


def promote(algo_path: str) -> Path:
    """
    Promote an algorithm to a first-class skill.

    Args:
        algo_path: Path to algorithm directory

    Returns:
        Path to promoted skill directory
    """
    algo_dir = Path(algo_path)

    if not algo_dir.exists():
        raise FileNotFoundError(f"Algorithm directory not found: {algo_dir}")

    # Load metadata and evaluation
    metadata = load_metadata(algo_dir)
    evaluation = load_evaluation(algo_dir)

    # Check if algorithm passed evaluation
    if not evaluation['promotion']['promote']:
        print(f"❌ Algorithm did not pass promotion criteria:")
        print(f"   {evaluation['promotion']['reason']}")
        return None

    # Get skill name
    skill_name = get_skill_name(algo_dir)

    # Create promoted skill directory
    promoted_dir = algo_dir.parent.parent / 'promoted' / skill_name
    promoted_dir.mkdir(parents=True, exist_ok=True)

    print(f"📦 Promoting {skill_name}...")

    # Copy strategy implementation
    strategy_src = algo_dir / 'strategy.py'
    if strategy_src.exists():
        shutil.copy(strategy_src, promoted_dir / 'strategy.py')
        print(f"   ✓ Copied strategy.py")
    else:
        print(f"   ⚠ Warning: strategy.py not found")

    # Copy backtest (optional)
    backtest_src = algo_dir / 'backtest.py'
    if backtest_src.exists():
        shutil.copy(backtest_src, promoted_dir / 'backtest.py')
        print(f"   ✓ Copied backtest.py")

    # Copy evaluation report
    eval_md_src = algo_dir / 'evaluation.md'
    if eval_md_src.exists():
        shutil.copy(eval_md_src, promoted_dir / 'evaluation.md')
        print(f"   ✓ Copied evaluation.md")

    # Generate SKILL.md
    skill_md = generate_skill_md(skill_name, metadata, evaluation)
    with open(promoted_dir / 'SKILL.md', 'w') as f:
        f.write(skill_md)
    print(f"   ✓ Generated SKILL.md")

    # Generate README.md
    readme = generate_readme(skill_name, metadata, evaluation)
    with open(promoted_dir / 'README.md', 'w') as f:
        f.write(readme)
    print(f"   ✓ Generated README.md")

    # Save promotion metadata
    promotion_metadata = {
        'original_path': str(algo_dir),
        'promoted_date': datetime.now().isoformat(),
        'score': evaluation['score'],
        'metrics': evaluation['metrics'],
        'metadata': metadata
    }
    with open(promoted_dir / 'promotion_metadata.json', 'w') as f:
        json.dump(promotion_metadata, f, indent=2)
    print(f"   ✓ Saved promotion metadata")

    print(f"\n✅ Successfully promoted to: {promoted_dir}")
    print(f"\nThe skill is now available for composition and can be invoked")
    print(f"from Algorithm Forge or used directly in trading systems.")

    return promoted_dir


def main():
    """Main entry point."""
    if len(sys.argv) < 2:
        print("Usage: python promote.py <path_to_algorithm_directory>")
        sys.exit(1)

    algo_path = sys.argv[1]

    try:
        promoted_dir = promote(algo_path)
        if promoted_dir:
            sys.exit(0)
        else:
            sys.exit(1)
    except Exception as e:
        print(f"❌ Error: {e}")
        import traceback
        traceback.print_exc()
        sys.exit(1)


if __name__ == '__main__':
    main()
