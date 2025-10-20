#!/usr/bin/env python3
"""
Knowledge Synthesis Script

Analyzes all generated algorithms to find meta-patterns and insights.
Updates knowledge base with learnings.

Usage: python synthesize.py [--generated-dir PATH] [--output-file PATH]
"""

import json
import argparse
from pathlib import Path
from collections import Counter, defaultdict
from typing import Dict, Any, List
from datetime import datetime
import statistics


class AlgorithmSynthesizer:
    """Analyzes algorithm results to extract insights."""

    def __init__(self, generated_dir: Path):
        self.generated_dir = generated_dir
        self.algorithms: List[Dict[str, Any]] = []

    def load_algorithms(self):
        """Load all algorithm results from generated directory."""
        for algo_dir in self.generated_dir.iterdir():
            if not algo_dir.is_dir():
                continue

            results_file = algo_dir / 'results.json'
            metadata_file = algo_dir / 'metadata.json'
            eval_file = algo_dir / 'evaluation.json'

            if not all([results_file.exists(), metadata_file.exists()]):
                continue

            try:
                with open(results_file) as f:
                    results = json.load(f)
                with open(metadata_file) as f:
                    metadata = json.load(f)

                # Load evaluation if available
                evaluation = {}
                if eval_file.exists():
                    with open(eval_file) as f:
                        evaluation = json.load(f)

                self.algorithms.append({
                    'name': algo_dir.name,
                    'path': str(algo_dir),
                    'metadata': metadata,
                    'results': results,
                    'evaluation': evaluation
                })

            except Exception as e:
                print(f"⚠ Warning: Could not load {algo_dir.name}: {e}")

        print(f"📊 Loaded {len(self.algorithms)} algorithms for analysis")

    def analyze_performance_by_type(self) -> Dict[str, Any]:
        """Analyze performance patterns by algorithm type."""
        type_stats = defaultdict(lambda: {
            'count': 0,
            'scores': [],
            'sharpes': [],
            'drawdowns': [],
            'returns': []
        })

        for algo in self.algorithms:
            algo_type = algo['metadata'].get('algorithm_type', 'unknown')
            eval_data = algo.get('evaluation', {})
            metrics = eval_data.get('metrics', {})

            stats = type_stats[algo_type]
            stats['count'] += 1

            if 'score' in eval_data:
                stats['scores'].append(eval_data['score'])
            if 'sharpe_ratio' in metrics:
                stats['sharpes'].append(metrics['sharpe_ratio'])
            if 'max_drawdown' in metrics:
                stats['drawdowns'].append(metrics['max_drawdown'])
            if 'total_return' in metrics:
                stats['returns'].append(metrics['total_return'])

        # Calculate summary statistics
        summary = {}
        for algo_type, stats in type_stats.items():
            summary[algo_type] = {
                'count': stats['count'],
                'avg_score': statistics.mean(stats['scores']) if stats['scores'] else 0,
                'avg_sharpe': statistics.mean(stats['sharpes']) if stats['sharpes'] else 0,
                'avg_drawdown': statistics.mean(stats['drawdowns']) if stats['drawdowns'] else 0,
                'avg_return': statistics.mean(stats['returns']) if stats['returns'] else 0,
                'success_rate': len([s for s in stats['scores'] if s > 70]) / stats['count'] if stats['count'] > 0 else 0
            }

        return summary

    def analyze_parameter_patterns(self) -> Dict[str, Any]:
        """Identify successful parameter ranges."""
        param_analysis = defaultdict(lambda: {
            'successful': [],
            'failed': []
        })

        for algo in self.algorithms:
            params = algo['metadata'].get('params', {})
            score = algo.get('evaluation', {}).get('score', 0)
            success = score > 70

            for param_name, param_value in params.items():
                if isinstance(param_value, (int, float)):
                    category = 'successful' if success else 'failed'
                    param_analysis[param_name][category].append(param_value)

        # Calculate successful ranges
        successful_ranges = {}
        for param_name, values in param_analysis.items():
            if values['successful']:
                successful_ranges[param_name] = {
                    'min': min(values['successful']),
                    'max': max(values['successful']),
                    'mean': statistics.mean(values['successful']),
                    'median': statistics.median(values['successful']),
                    'sample_size': len(values['successful'])
                }

        return successful_ranges

    def identify_failure_modes(self) -> List[Dict[str, Any]]:
        """Identify common failure patterns."""
        failures = []

        for algo in self.algorithms:
            eval_data = algo.get('evaluation', {})
            score = eval_data.get('score', 0)

            if score < 30:  # Consider low-scoring algorithms
                metrics = eval_data.get('metrics', {})
                metadata = algo['metadata']

                failure = {
                    'name': algo['name'],
                    'type': metadata.get('algorithm_type', 'unknown'),
                    'score': score,
                    'issues': []
                }

                # Identify specific issues
                if metrics.get('sharpe_ratio', 0) < 0.5:
                    failure['issues'].append('Very low Sharpe ratio')
                if metrics.get('max_drawdown', 0) > 0.5:
                    failure['issues'].append('Excessive drawdown')
                if metrics.get('win_rate', 0) < 0.3:
                    failure['issues'].append('Low win rate')
                if metrics.get('total_trades', 0) < 10:
                    failure['issues'].append('Insufficient trades')

                failures.append(failure)

        return failures

    def identify_success_patterns(self) -> List[Dict[str, Any]]:
        """Identify patterns from successful algorithms."""
        successes = []

        for algo in self.algorithms:
            eval_data = algo.get('evaluation', {})
            score = eval_data.get('score', 0)

            if score > 70:  # High-scoring algorithms
                metrics = eval_data.get('metrics', {})
                metadata = algo['metadata']

                success = {
                    'name': algo['name'],
                    'type': metadata.get('algorithm_type', 'unknown'),
                    'score': score,
                    'sharpe': metrics.get('sharpe_ratio', 0),
                    'params': metadata.get('params', {}),
                    'key_features': []
                }

                # Identify success factors
                if metrics.get('sharpe_ratio', 0) > 2.0:
                    success['key_features'].append('Excellent risk-adjusted returns')
                if metrics.get('max_drawdown', 0) < 0.1:
                    success['key_features'].append('Low drawdown')
                if metrics.get('win_rate', 0) > 0.6:
                    success['key_features'].append('High win rate')

                successes.append(success)

        return successes

    def generate_insights(self) -> Dict[str, Any]:
        """Generate comprehensive insights from all analyses."""
        return {
            'timestamp': datetime.now().isoformat(),
            'total_algorithms': len(self.algorithms),
            'performance_by_type': self.analyze_performance_by_type(),
            'parameter_patterns': self.analyze_parameter_patterns(),
            'failure_modes': self.identify_failure_modes(),
            'success_patterns': self.identify_success_patterns(),
            'recommendations': self.generate_recommendations()
        }

    def generate_recommendations(self) -> List[str]:
        """Generate actionable recommendations based on analysis."""
        recommendations = []
        perf_by_type = self.analyze_performance_by_type()

        # Recommend best-performing types
        if perf_by_type:
            best_type = max(perf_by_type.items(), key=lambda x: x[1]['avg_score'])
            recommendations.append(
                f"Focus on {best_type[0]} strategies - highest average score ({best_type[1]['avg_score']:.1f})"
            )

        # Recommend based on success rate
        high_success = [t for t, s in perf_by_type.items() if s['success_rate'] > 0.5]
        if high_success:
            recommendations.append(
                f"These types have >50% success rate: {', '.join(high_success)}"
            )

        # General recommendations
        param_patterns = self.analyze_parameter_patterns()
        if param_patterns:
            recommendations.append(
                f"Optimize these parameters: {', '.join(list(param_patterns.keys())[:3])}"
            )

        return recommendations

    def update_lessons(self, insights: Dict[str, Any]):
        """Append new lessons to knowledge/lessons.md."""
        lessons_file = self.generated_dir.parent / 'knowledge' / 'lessons.md'

        with open(lessons_file, 'a') as f:
            f.write(f"\n\n## Synthesis: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}\n\n")
            f.write(f"**Total Algorithms Analyzed**: {insights['total_algorithms']}\n\n")

            # Performance by type
            f.write("### Performance by Algorithm Type\n\n")
            for algo_type, stats in insights['performance_by_type'].items():
                f.write(f"- **{algo_type}**: ")
                f.write(f"Avg score {stats['avg_score']:.1f}, ")
                f.write(f"Sharpe {stats['avg_sharpe']:.2f}, ")
                f.write(f"Success rate {stats['success_rate']:.1%}\n")

            # Top successes
            if insights['success_patterns']:
                f.write("\n### Top Performing Strategies\n\n")
                for success in sorted(insights['success_patterns'], key=lambda x: x['score'], reverse=True)[:3]:
                    f.write(f"- **{success['name']}** (Score: {success['score']:.1f})\n")
                    f.write(f"  - Type: {success['type']}\n")
                    f.write(f"  - Sharpe: {success['sharpe']:.2f}\n")
                    f.write(f"  - Features: {', '.join(success['key_features'])}\n")

            # Recommendations
            f.write("\n### Recommendations\n\n")
            for rec in insights['recommendations']:
                f.write(f"- {rec}\n")

        print(f"✓ Updated lessons: {lessons_file}")

    def update_failures(self, insights: Dict[str, Any]):
        """Append failure patterns to knowledge/failures.md."""
        failures_file = self.generated_dir.parent / 'knowledge' / 'failures.md'

        if not insights['failure_modes']:
            return

        with open(failures_file, 'a') as f:
            f.write(f"\n\n## Synthesis: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}\n\n")

            for failure in insights['failure_modes'][:5]:  # Top 5 failures
                f.write(f"### {failure['name']} (Score: {failure['score']:.1f})\n\n")
                f.write(f"**Type**: {failure['type']}\n\n")
                f.write(f"**Issues**:\n")
                for issue in failure['issues']:
                    f.write(f"- {issue}\n")
                f.write("\n")

        print(f"✓ Updated failures: {failures_file}")


def main():
    """Main entry point."""
    parser = argparse.ArgumentParser(description="Synthesize knowledge from generated algorithms")
    parser.add_argument(
        '--generated-dir',
        type=Path,
        default=Path(__file__).parent.parent / 'generated',
        help='Path to generated algorithms directory'
    )
    parser.add_argument(
        '--output-file',
        type=Path,
        default=None,
        help='Path to save synthesis results (optional)'
    )
    args = parser.parse_args()

    if not args.generated_dir.exists():
        print(f"❌ Generated directory not found: {args.generated_dir}")
        print("   No algorithms to synthesize yet.")
        return

    # Run synthesis
    synthesizer = AlgorithmSynthesizer(args.generated_dir)
    synthesizer.load_algorithms()

    if len(synthesizer.algorithms) == 0:
        print("📭 No algorithms found to analyze")
        return

    print("🔬 Analyzing patterns...")
    insights = synthesizer.generate_insights()

    # Save insights
    if args.output_file:
        with open(args.output_file, 'w') as f:
            json.dump(insights, f, indent=2)
        print(f"✓ Saved insights to: {args.output_file}")

    # Update knowledge base
    print("📚 Updating knowledge base...")
    synthesizer.update_lessons(insights)
    synthesizer.update_failures(insights)

    print("\n✅ Synthesis complete!")
    print(f"\nKey Insights:")
    print(f"- Analyzed {insights['total_algorithms']} algorithms")
    print(f"- Found {len(insights['success_patterns'])} successful patterns")
    print(f"- Identified {len(insights['failure_modes'])} failure modes")
    print(f"\nRecommendations:")
    for rec in insights['recommendations']:
        print(f"  • {rec}")


if __name__ == '__main__':
    main()
