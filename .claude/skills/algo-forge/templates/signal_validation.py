"""
Signal Validation Utility

Validates trading signals BEFORE running backtest to catch common errors:
- Signal imbalance (too few buy or sell signals)
- Extreme imbalance ratios
- Zero signals
- Constant signals

Use this to catch strategy bugs early and save computation time.
"""

import pandas as pd
import numpy as np
from typing import Dict, Any, Optional


def validate_signals(
    signals: pd.Series,
    data: pd.DataFrame,
    min_signal_rate: float = 0.01,
    max_imbalance_ratio: float = 100,
    warn_only: bool = False,
    strategy_name: str = "Strategy"
) -> Dict[str, Any]:
    """
    Validate signal quality before running backtest.

    Args:
        signals: Generated signals (-1, 0, 1)
        data: Market data (for date range context)
        min_signal_rate: Minimum acceptable signal rate (default 1% of days)
        max_imbalance_ratio: Max acceptable buy/sell ratio (default 100:1)
        warn_only: If True, print warnings but don't raise errors
        strategy_name: Name of strategy for error messages

    Returns:
        Dictionary with validation results and statistics

    Raises:
        ValueError: If signals are severely imbalanced (unless warn_only=True)
    """
    total_days = len(signals)
    buy_count = (signals == 1).sum()
    sell_count = (signals == -1).sum()
    flat_count = (signals == 0).sum()

    print(f"\n{'='*60}")
    print(f"📊 SIGNAL VALIDATION: {strategy_name}")
    print('='*60)
    print(f"\nTotal days: {total_days}")
    print(f"\nSignal Distribution:")
    print(f"  Buy signals:  {buy_count:6d} ({buy_count/total_days*100:6.2f}%)")
    print(f"  Sell signals: {sell_count:6d} ({sell_count/total_days*100:6.2f}%)")
    print(f"  Flat days:    {flat_count:6d} ({flat_count/total_days*100:6.2f}%)")

    # Calculate statistics
    min_signals = int(total_days * min_signal_rate)
    errors = []
    warnings = []

    # Check for zero signals
    if buy_count == 0:
        errors.append(f"ZERO BUY SIGNALS - Strategy will never enter long positions")

    if sell_count == 0:
        warnings.append(f"Zero sell signals - Long-only strategy (may be intentional)")

    # Check for too few signals
    if 0 < buy_count < min_signals:
        errors.append(
            f"TOO FEW BUY SIGNALS: {buy_count} < {min_signals} "
            f"({min_signal_rate*100:.1f}% threshold)"
        )

    if 0 < sell_count < min_signals:
        warnings.append(
            f"Few sell signals: {sell_count} < {min_signals} "
            f"(may indicate long-only strategy)"
        )

    # Check for extreme imbalance
    if buy_count > 0 and sell_count > 0:
        ratio = max(buy_count, sell_count) / min(buy_count, sell_count)
        imbalance_direction = "sell" if sell_count > buy_count else "buy"

        if ratio > max_imbalance_ratio:
            errors.append(
                f"EXTREME SIGNAL IMBALANCE: {ratio:.0f}:1 ratio favoring {imbalance_direction} "
                f"(check AND/OR logic in signal generation)"
            )
        elif ratio > 10:
            warnings.append(
                f"Signal imbalance: {ratio:.1f}:1 ratio favoring {imbalance_direction}"
            )

    # Check for constant signals (all same value)
    unique_signals = signals.nunique()
    if unique_signals == 1:
        signal_value = signals.iloc[0]
        errors.append(f"CONSTANT SIGNAL: All signals are {signal_value} (strategy never changes position)")

    # Check signal transitions
    signal_changes = (signals != signals.shift(1)).sum()
    change_rate = signal_changes / total_days

    print(f"\nSignal Activity:")
    print(f"  Signal changes: {signal_changes} ({change_rate*100:.2f}% of days)")
    print(f"  Avg hold period: {total_days / max(signal_changes, 1):.1f} days")

    if signal_changes == 0:
        warnings.append("No signal changes - strategy maintains constant position")
    elif signal_changes == total_days - 1:
        warnings.append("Signal changes every day - may be overtrading")

    # Print validation results
    print(f"\n{'='*60}")
    if errors:
        print(f"❌ VALIDATION FAILED - {len(errors)} error(s):")
        for i, error in enumerate(errors, 1):
            print(f"  {i}. {error}")
    else:
        print(f"✅ VALIDATION PASSED")

    if warnings:
        print(f"\n⚠️  {len(warnings)} warning(s):")
        for i, warning in enumerate(warnings, 1):
            print(f"  {i}. {warning}")

    print('='*60)

    # Compile results
    results = {
        'valid': len(errors) == 0,
        'total_days': total_days,
        'buy_count': buy_count,
        'sell_count': sell_count,
        'flat_count': flat_count,
        'buy_rate': buy_count / total_days,
        'sell_rate': sell_count / total_days,
        'signal_changes': signal_changes,
        'change_rate': change_rate,
        'errors': errors,
        'warnings': warnings
    }

    # Raise error if validation failed (unless warn_only mode)
    if errors and not warn_only:
        error_msg = f"\n❌ Signal validation failed for {strategy_name}:\n"
        error_msg += "\n".join(f"  - {e}" for e in errors)
        error_msg += f"\n\nSet warn_only=True to bypass validation and run anyway."
        raise ValueError(error_msg)

    return results


def validate_indicator_thresholds(
    data: pd.DataFrame,
    indicator_name: str,
    threshold: float,
    direction: str = 'above',
    min_occurrence_rate: float = 0.05
) -> Dict[str, Any]:
    """
    Validate that an indicator threshold will trigger often enough.

    Args:
        data: DataFrame with indicator column
        indicator_name: Name of indicator column
        threshold: Threshold value to test
        direction: 'above' or 'below' threshold
        min_occurrence_rate: Minimum acceptable occurrence rate (default 5%)

    Returns:
        Dictionary with validation results

    Example:
        >>> validate_indicator_thresholds(data, 'ADX', 25, 'above', 0.1)
        # Checks if ADX > 25 occurs at least 10% of the time
    """
    if indicator_name not in data.columns:
        raise ValueError(f"Indicator '{indicator_name}' not found in data")

    indicator_values = data[indicator_name].dropna()
    total_values = len(indicator_values)

    if direction == 'above':
        occurrences = (indicator_values > threshold).sum()
        condition_str = f"{indicator_name} > {threshold}"
    elif direction == 'below':
        occurrences = (indicator_values < threshold).sum()
        condition_str = f"{indicator_name} < {threshold}"
    else:
        raise ValueError(f"Invalid direction: {direction} (use 'above' or 'below')")

    occurrence_rate = occurrences / total_values
    min_occurrences = int(total_values * min_occurrence_rate)

    # Calculate indicator statistics
    indicator_mean = indicator_values.mean()
    indicator_median = indicator_values.median()
    indicator_std = indicator_values.std()
    percentile_25 = indicator_values.quantile(0.25)
    percentile_75 = indicator_values.quantile(0.75)

    print(f"\n{'='*60}")
    print(f"📈 INDICATOR THRESHOLD VALIDATION: {indicator_name}")
    print('='*60)
    print(f"\nThreshold Test: {condition_str}")
    print(f"\nIndicator Statistics:")
    print(f"  Mean:   {indicator_mean:.2f}")
    print(f"  Median: {indicator_median:.2f}")
    print(f"  Std Dev: {indicator_std:.2f}")
    print(f"  25th percentile: {percentile_25:.2f}")
    print(f"  75th percentile: {percentile_75:.2f}")
    print(f"\nThreshold Analysis:")
    print(f"  Threshold value: {threshold:.2f}")
    print(f"  Occurrences: {occurrences} / {total_values}")
    print(f"  Occurrence rate: {occurrence_rate*100:.2f}%")
    print(f"  Required minimum: {min_occurrence_rate*100:.2f}%")

    # Validation
    valid = occurrences >= min_occurrences

    if valid:
        print(f"\n✅ THRESHOLD VALID - Occurs {occurrence_rate*100:.2f}% of time")
    else:
        print(f"\n❌ THRESHOLD TOO RESTRICTIVE")
        print(f"   Only occurs {occurrence_rate*100:.2f}% of time (need {min_occurrence_rate*100:.2f}%)")
        print(f"\n💡 Suggestions:")
        if direction == 'above':
            print(f"   - Lower threshold to {percentile_25:.1f} (25th percentile)")
            print(f"   - Or use {indicator_median:.1f} (median)")
        else:
            print(f"   - Raise threshold to {percentile_75:.1f} (75th percentile)")
            print(f"   - Or use {indicator_median:.1f} (median)")

    print('='*60)

    return {
        'valid': valid,
        'indicator_name': indicator_name,
        'threshold': threshold,
        'direction': direction,
        'occurrences': occurrences,
        'total_values': total_values,
        'occurrence_rate': occurrence_rate,
        'mean': indicator_mean,
        'median': indicator_median,
        'std': indicator_std,
        'percentile_25': percentile_25,
        'percentile_75': percentile_75
    }


def print_signal_summary(signals: pd.Series, strategy_name: str = "Strategy"):
    """Quick signal summary without validation (for debugging)."""
    total = len(signals)
    buys = (signals == 1).sum()
    sells = (signals == -1).sum()
    flats = (signals == 0).sum()
    changes = (signals != signals.shift(1)).sum()

    print(f"\n{strategy_name} Signal Summary:")
    print(f"  Buys:  {buys:6d} ({buys/total*100:5.2f}%)")
    print(f"  Sells: {sells:6d} ({sells/total*100:5.2f}%)")
    print(f"  Flat:  {flats:6d} ({flats/total*100:5.2f}%)")
    print(f"  Signal changes: {changes} ({changes/total*100:.2f}%)")


# Example usage
if __name__ == '__main__':
    """Demonstrate signal validation utility."""

    print("Signal Validation Utility")
    print("=" * 60)
    print()
    print("This utility validates trading signals before backtesting to catch:")
    print("  1. Signal imbalance (too few buy or sell signals)")
    print("  2. Extreme imbalance ratios (AND/OR logic errors)")
    print("  3. Zero or constant signals")
    print("  4. Indicator thresholds that are too restrictive")
    print()
    print("Usage in your strategy:")
    print()
    print("```python")
    print("from signal_validation import validate_signals")
    print()
    print("# Generate signals")
    print("strategy = MyStrategy()")
    print("signals = strategy.generate_signals(data)")
    print()
    print("# Validate BEFORE backtest")
    print("validate_signals(signals, data, min_signal_rate=0.01)")
    print()
    print("# If validation passes, run backtest")
    print("results = backtest_engine.run(data, signals)")
    print("```")
    print()
    print("This saves time by catching broken strategies early!")
