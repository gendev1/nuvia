"""
Performance Metrics

Comprehensive metrics for evaluating trading strategies.
"""

import numpy as np
import pandas as pd
from typing import Dict, Any, Optional
from scipy import stats


def calculate_sharpe_ratio(returns: pd.Series, risk_free_rate: float = 0.02, periods_per_year: int = 252) -> float:
    """
    Calculate annualized Sharpe ratio.

    Args:
        returns: Series of returns
        risk_free_rate: Annual risk-free rate (default 2%)
        periods_per_year: Trading periods per year (252 for daily, 12 for monthly)

    Returns:
        Sharpe ratio
    """
    if len(returns) < 2:
        return 0.0

    excess_returns = returns - (risk_free_rate / periods_per_year)

    if excess_returns.std() == 0:
        return 0.0

    sharpe = excess_returns.mean() / excess_returns.std() * np.sqrt(periods_per_year)
    return sharpe


def calculate_sortino_ratio(returns: pd.Series, risk_free_rate: float = 0.02, periods_per_year: int = 252) -> float:
    """
    Calculate annualized Sortino ratio (uses downside deviation).

    Args:
        returns: Series of returns
        risk_free_rate: Annual risk-free rate
        periods_per_year: Trading periods per year

    Returns:
        Sortino ratio
    """
    if len(returns) < 2:
        return 0.0

    excess_returns = returns - (risk_free_rate / periods_per_year)
    downside_returns = excess_returns[excess_returns < 0]

    if len(downside_returns) == 0 or downside_returns.std() == 0:
        return 0.0

    sortino = excess_returns.mean() / downside_returns.std() * np.sqrt(periods_per_year)
    return sortino


def calculate_max_drawdown(equity_curve: pd.Series) -> float:
    """
    Calculate maximum drawdown.

    Args:
        equity_curve: Series of portfolio values

    Returns:
        Max drawdown as positive fraction (0.2 = 20% drawdown)
    """
    if len(equity_curve) < 2:
        return 0.0

    # Calculate running maximum
    running_max = equity_curve.expanding().max()

    # Calculate drawdown
    drawdown = (equity_curve - running_max) / running_max

    # Return maximum drawdown as positive number
    return abs(drawdown.min())


def calculate_calmar_ratio(returns: pd.Series, equity_curve: pd.Series, periods_per_year: int = 252) -> float:
    """
    Calculate Calmar ratio (annual return / max drawdown).

    Args:
        returns: Series of returns
        equity_curve: Series of portfolio values
        periods_per_year: Trading periods per year

    Returns:
        Calmar ratio
    """
    annual_return = returns.mean() * periods_per_year
    max_dd = calculate_max_drawdown(equity_curve)

    if max_dd == 0:
        return 0.0

    return annual_return / max_dd


def calculate_win_rate(trades: list) -> float:
    """
    Calculate win rate from trade list.

    Args:
        trades: List of trade dictionaries with 'pnl' key

    Returns:
        Win rate as fraction (0.6 = 60%)
    """
    if len(trades) == 0:
        return 0.0

    winning_trades = len([t for t in trades if t['pnl'] > 0])
    return winning_trades / len(trades)


def calculate_profit_factor(trades: list) -> float:
    """
    Calculate profit factor (gross profit / gross loss).

    Args:
        trades: List of trade dictionaries with 'pnl' key

    Returns:
        Profit factor (>1 means profitable)
    """
    if len(trades) == 0:
        return 0.0

    gross_profit = sum([t['pnl'] for t in trades if t['pnl'] > 0])
    gross_loss = abs(sum([t['pnl'] for t in trades if t['pnl'] < 0]))

    if gross_loss == 0:
        return float('inf') if gross_profit > 0 else 0.0

    return gross_profit / gross_loss


def calculate_average_trade(trades: list) -> Dict[str, float]:
    """
    Calculate average trade statistics.

    Args:
        trades: List of trade dictionaries with 'pnl' key

    Returns:
        Dictionary with avg_win, avg_loss, avg_trade
    """
    if len(trades) == 0:
        return {'avg_win': 0.0, 'avg_loss': 0.0, 'avg_trade': 0.0}

    wins = [t['pnl'] for t in trades if t['pnl'] > 0]
    losses = [t['pnl'] for t in trades if t['pnl'] < 0]

    return {
        'avg_win': np.mean(wins) if wins else 0.0,
        'avg_loss': np.mean(losses) if losses else 0.0,
        'avg_trade': np.mean([t['pnl'] for t in trades])
    }


def calculate_statistical_significance(returns: pd.Series, benchmark_returns: Optional[pd.Series] = None) -> Dict[str, Any]:
    """
    Test statistical significance of returns.

    Args:
        returns: Strategy returns
        benchmark_returns: Optional benchmark returns for comparison

    Returns:
        Dictionary with t-statistic, p-value, and interpretation
    """
    # T-test: Are returns significantly different from zero?
    t_stat, p_value = stats.ttest_1samp(returns.dropna(), 0)

    results = {
        't_statistic': t_stat,
        'p_value': p_value,
        'significant_at_5pct': p_value < 0.05,
        'significant_at_1pct': p_value < 0.01
    }

    # If benchmark provided, test if strategy outperforms
    if benchmark_returns is not None:
        excess = returns - benchmark_returns
        t_stat_excess, p_value_excess = stats.ttest_1samp(excess.dropna(), 0)
        results['excess_t_statistic'] = t_stat_excess
        results['excess_p_value'] = p_value_excess
        results['outperforms_benchmark'] = p_value_excess < 0.05 and t_stat_excess > 0

    return results


def comprehensive_metrics(results: Dict[str, Any]) -> Dict[str, Any]:
    """
    Calculate comprehensive performance metrics from backtest results.

    Args:
        results: Backtest results dictionary

    Returns:
        Dictionary with all performance metrics
    """
    returns = pd.Series(results['returns']).dropna()
    equity_curve = pd.Series(results['equity_curve'])
    trades = results.get('trades', [])

    metrics = {
        # Return metrics
        'total_return': results['total_return'],
        'annual_return': returns.mean() * 252,  # Assuming daily data

        # Risk metrics
        'sharpe_ratio': calculate_sharpe_ratio(returns),
        'sortino_ratio': calculate_sortino_ratio(returns),
        'max_drawdown': calculate_max_drawdown(equity_curve),
        'calmar_ratio': calculate_calmar_ratio(returns, equity_curve),
        'volatility': returns.std() * np.sqrt(252),

        # Trade metrics
        'total_trades': results['total_trades'],
        'win_rate': calculate_win_rate(trades),
        'profit_factor': calculate_profit_factor(trades),
        **calculate_average_trade(trades),

        # Statistical significance
        **calculate_statistical_significance(returns)
    }

    return metrics


def print_metrics(metrics: Dict[str, Any]) -> str:
    """
    Format metrics for display.

    Args:
        metrics: Metrics dictionary

    Returns:
        Formatted string
    """
    output = []
    output.append("=" * 50)
    output.append("PERFORMANCE METRICS")
    output.append("=" * 50)
    output.append(f"Total Return:        {metrics['total_return']:>8.2%}")
    output.append(f"Annual Return:       {metrics['annual_return']:>8.2%}")
    output.append(f"Sharpe Ratio:        {metrics['sharpe_ratio']:>8.2f}")
    output.append(f"Sortino Ratio:       {metrics['sortino_ratio']:>8.2f}")
    output.append(f"Max Drawdown:        {metrics['max_drawdown']:>8.2%}")
    output.append(f"Calmar Ratio:        {metrics['calmar_ratio']:>8.2f}")
    output.append(f"Volatility:          {metrics['volatility']:>8.2%}")
    output.append("")
    output.append(f"Total Trades:        {metrics['total_trades']:>8}")
    output.append(f"Win Rate:            {metrics['win_rate']:>8.2%}")
    output.append(f"Profit Factor:       {metrics['profit_factor']:>8.2f}")
    output.append(f"Avg Win:             ${metrics['avg_win']:>8.2f}")
    output.append(f"Avg Loss:            ${metrics['avg_loss']:>8.2f}")
    output.append(f"Avg Trade:           ${metrics['avg_trade']:>8.2f}")
    output.append("")
    output.append(f"T-Statistic:         {metrics['t_statistic']:>8.2f}")
    output.append(f"P-Value:             {metrics['p_value']:>8.4f}")
    output.append(f"Significant (5%):    {metrics['significant_at_5pct']}")
    output.append("=" * 50)

    return "\n".join(output)
