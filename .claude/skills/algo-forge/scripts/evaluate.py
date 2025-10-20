#!/usr/bin/env python3
"""
Algorithm Evaluation Script

Scores algorithm performance and determines if it should be promoted.
Usage: python evaluate.py <path_to_results.json>
"""

import json
import sys
from pathlib import Path
from typing import Dict, Any, Tuple
import numpy as np


def calculate_sharpe(returns: list) -> float:
    """Calculate annualized Sharpe ratio."""
    if len(returns) < 2:
        return 0.0

    returns_array = np.array(returns)
    returns_array = returns_array[~np.isnan(returns_array)]

    if len(returns_array) < 2 or returns_array.std() == 0:
        return 0.0

    # Assume daily returns, annualize
    mean_return = returns_array.mean()
    std_return = returns_array.std()
    sharpe = (mean_return / std_return) * np.sqrt(252)

    return sharpe


def calculate_max_drawdown(equity_curve: list) -> float:
    """Calculate maximum drawdown as positive fraction."""
    if len(equity_curve) < 2:
        return 0.0

    equity_array = np.array(equity_curve)
    running_max = np.maximum.accumulate(equity_array)
    drawdown = (equity_array - running_max) / running_max

    return abs(drawdown.min())


def calculate_win_rate(winning_trades: int, total_trades: int) -> float:
    """Calculate win rate."""
    if total_trades == 0:
        return 0.0
    return winning_trades / total_trades


def score_algorithm(
    sharpe: float,
    max_dd: float,
    win_rate: float,
    total_trades: int,
    total_return: float
) -> float:
    """
    Calculate overall algorithm score (0-100).

    Weighting:
    - Sharpe ratio: 40%
    - Max drawdown: 30%
    - Win rate: 15%
    - Total return: 15%
    """
    # Sharpe component (0-100): 3.0 sharpe = perfect score
    sharpe_score = min(sharpe * 33.33, 100)

    # Drawdown component (0-100): 0% DD = perfect, 50% DD = 0 score
    dd_score = max(0, (1 - max_dd * 2) * 100)

    # Win rate component (0-100)
    win_rate_score = win_rate * 100

    # Return component (0-100): 50% return = perfect score
    return_score = min(total_return * 200, 100)

    # Weighted average
    score = (
        sharpe_score * 0.40 +
        dd_score * 0.30 +
        win_rate_score * 0.15 +
        return_score * 0.15
    )

    return score


def get_promotion_decision(
    score: float,
    sharpe: float,
    max_dd: float,
    total_trades: int,
    total_return: float
) -> Tuple[bool, str]:
    """
    Decide if algorithm should be promoted.

    Promotion criteria:
    - Overall score > 70
    - Sharpe ratio > 1.5
    - Max drawdown < 20%
    - Total trades > 30 (statistical significance)
    - Total return > 10%
    """
    reasons = []

    if score <= 70:
        reasons.append(f"Score {score:.1f} <= 70")

    if sharpe <= 1.5:
        reasons.append(f"Sharpe {sharpe:.2f} <= 1.5")

    if max_dd >= 0.20:
        reasons.append(f"Max drawdown {max_dd:.1%} >= 20%")

    if total_trades < 30:
        reasons.append(f"Total trades {total_trades} < 30")

    if total_return <= 0.10:
        reasons.append(f"Total return {total_return:.1%} <= 10%")

    promote = len(reasons) == 0

    if promote:
        reason = "All promotion criteria met - algorithm is ready for production"
    else:
        reason = "Not ready for promotion: " + "; ".join(reasons)

    return promote, reason


def evaluate(results_path: str) -> Dict[str, Any]:
    """
    Evaluate algorithm performance from results file.

    Args:
        results_path: Path to results.json file

    Returns:
        Dictionary with evaluation results
    """
    # Load results
    with open(results_path) as f:
        results = json.load(f)

    # Extract metrics
    returns = results.get('returns', [])
    equity_curve = results.get('equity_curve', [])
    total_trades = results.get('total_trades', 0)
    winning_trades = results.get('winning_trades', 0)
    total_return = results.get('total_return', 0.0)

    # Calculate metrics
    sharpe = calculate_sharpe(returns)
    max_dd = calculate_max_drawdown(equity_curve)
    win_rate = calculate_win_rate(winning_trades, total_trades)

    # Calculate score
    score = score_algorithm(sharpe, max_dd, win_rate, total_trades, total_return)

    # Promotion decision
    promote, reason = get_promotion_decision(
        score, sharpe, max_dd, total_trades, total_return
    )

    # Compile evaluation
    evaluation = {
        'score': round(score, 2),
        'metrics': {
            'sharpe_ratio': round(sharpe, 3),
            'max_drawdown': round(max_dd, 3),
            'win_rate': round(win_rate, 3),
            'total_return': round(total_return, 3),
            'total_trades': total_trades,
            'winning_trades': winning_trades,
            'losing_trades': total_trades - winning_trades
        },
        'promotion': {
            'promote': promote,
            'reason': reason
        },
        'evaluation_date': Path(results_path).stat().st_mtime
    }

    return evaluation


def save_evaluation(evaluation: Dict[str, Any], output_path: str):
    """Save evaluation to JSON file."""
    with open(output_path, 'w') as f:
        json.dump(evaluation, f, indent=2)


def generate_evaluation_markdown(evaluation: Dict[str, Any]) -> str:
    """Generate markdown report of evaluation."""
    promote = evaluation['promotion']['promote']
    emoji = "✅" if promote else "❌"

    md = f"""# Algorithm Evaluation Report

## Overall Score: {evaluation['score']:.1f}/100 {emoji}

## Performance Metrics

| Metric | Value | Target |
|--------|-------|--------|
| Sharpe Ratio | {evaluation['metrics']['sharpe_ratio']:.2f} | > 1.5 |
| Max Drawdown | {evaluation['metrics']['max_drawdown']:.1%} | < 20% |
| Total Return | {evaluation['metrics']['total_return']:.1%} | > 10% |
| Win Rate | {evaluation['metrics']['win_rate']:.1%} | N/A |
| Total Trades | {evaluation['metrics']['total_trades']} | > 30 |
| Winning Trades | {evaluation['metrics']['winning_trades']} | N/A |
| Losing Trades | {evaluation['metrics']['losing_trades']} | N/A |

## Promotion Decision

**Status:** {"APPROVED ✅" if promote else "REJECTED ❌"}

**Reason:** {evaluation['promotion']['reason']}

## Score Breakdown

- **Sharpe Component (40%):** {min(evaluation['metrics']['sharpe_ratio'] * 33.33, 100):.1f}/100
- **Drawdown Component (30%):** {max(0, (1 - evaluation['metrics']['max_drawdown'] * 2) * 100):.1f}/100
- **Win Rate Component (15%):** {evaluation['metrics']['win_rate'] * 100:.1f}/100
- **Return Component (15%):** {min(evaluation['metrics']['total_return'] * 200, 100):.1f}/100

## Next Steps

"""

    if promote:
        md += """1. Run `python scripts/promote.py <algorithm_dir>` to promote to production
2. Algorithm will be available as a composable skill
3. Performance will be tracked in knowledge base
"""
    else:
        md += """1. Review the metrics that failed to meet criteria
2. Consider adjusting strategy parameters
3. Test on different symbols or timeframes
4. Document learnings in knowledge/failures.md
"""

    return md


def main():
    """Main entry point."""
    if len(sys.argv) < 2:
        print("Usage: python evaluate.py <path_to_results.json>")
        sys.exit(1)

    results_path = sys.argv[1]

    if not Path(results_path).exists():
        print(f"Error: Results file not found: {results_path}")
        sys.exit(1)

    # Evaluate
    evaluation = evaluate(results_path)

    # Save evaluation
    results_dir = Path(results_path).parent
    eval_json_path = results_dir / 'evaluation.json'
    eval_md_path = results_dir / 'evaluation.md'

    save_evaluation(evaluation, str(eval_json_path))

    md_report = generate_evaluation_markdown(evaluation)
    with open(eval_md_path, 'w') as f:
        f.write(md_report)

    # Print results
    print(json.dumps(evaluation, indent=2))
    print(f"\nEvaluation saved to:")
    print(f"  - {eval_json_path}")
    print(f"  - {eval_md_path}")

    # Exit code based on promotion decision
    sys.exit(0 if evaluation['promotion']['promote'] else 1)


if __name__ == '__main__':
    main()
