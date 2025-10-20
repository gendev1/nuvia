"""
Visualization script for Adaptive Multi-Regime Strategy

Creates plots for:
1. Equity curve comparison (Strategy vs SPY Buy-and-Hold)
2. Regime transitions over time
3. Drawdown chart
4. Regime-specific performance
"""

import json
import pandas as pd
import matplotlib.pyplot as plt
import matplotlib.dates as mdates
from pathlib import Path
import numpy as np

# Set plot style
plt.style.use('seaborn-v0_8-darkgrid')

# Load data
current_dir = Path(__file__).parent

print("Loading results...")
with open(current_dir / 'results.json', 'r') as f:
    results = json.load(f)

print("Loading regime history...")
regime_df = pd.read_csv(current_dir / 'regime_history.csv')
regime_df['date'] = pd.to_datetime(regime_df['date'])

# Create figure with subplots
fig = plt.figure(figsize=(16, 12))

# 1. Equity Curve Comparison
ax1 = plt.subplot(3, 2, (1, 2))
dates = regime_df['date']
equity_curve = results['equity_curve']

# Strategy equity
ax1.plot(dates, equity_curve, label='Adaptive Multi-Regime Strategy', linewidth=2, color='blue')

# SPY buy-and-hold benchmark
spy_initial = 100000
spy_final = results['benchmark']['final_capital']
spy_return = results['benchmark']['total_return']
spy_equity = [spy_initial * (1 + spy_return * i / len(dates)) for i in range(len(dates))]
ax1.plot(dates, spy_equity, label='SPY Buy-and-Hold', linewidth=2, color='green', alpha=0.7)

# Mark circuit breaker event
circuit_breaker_date = pd.to_datetime('2022-02-22')
if circuit_breaker_date in dates.values:
    idx = dates[dates == circuit_breaker_date].index[0]
    ax1.axvline(circuit_breaker_date, color='red', linestyle='--', alpha=0.5, label='Circuit Breaker')
    ax1.scatter([circuit_breaker_date], [equity_curve[idx]], color='red', s=100, zorder=5)

ax1.set_title('Equity Curve: Strategy vs Benchmark', fontsize=14, fontweight='bold')
ax1.set_xlabel('Date')
ax1.set_ylabel('Portfolio Value ($)')
ax1.legend(loc='best')
ax1.grid(True, alpha=0.3)
ax1.xaxis.set_major_formatter(mdates.DateFormatter('%Y-%m'))
ax1.xaxis.set_major_locator(mdates.MonthLocator(interval=6))
plt.setp(ax1.xaxis.get_majorticklabels(), rotation=45)

# Add performance text
perf_text = f"Strategy Return: {results['total_return']*100:.2f}%\n"
perf_text += f"SPY Return: {results['benchmark']['total_return']*100:.2f}%\n"
perf_text += f"Underperformance: {(results['total_return'] - results['benchmark']['total_return'])*100:.2f}%"
ax1.text(0.02, 0.98, perf_text, transform=ax1.transAxes, fontsize=10,
         verticalalignment='top', bbox=dict(boxstyle='round', facecolor='wheat', alpha=0.5))

# 2. Regime Transitions
ax2 = plt.subplot(3, 2, 3)
regime_colors = {'Mean Reverting': 'orange', 'Trending Up': 'green', 'Trending Down': 'red'}
regime_mapping = {'Mean Reverting': 0, 'Trending Up': 1, 'Trending Down': -1}

# Create colored background for regimes
for regime_name, color in regime_colors.items():
    regime_mask = regime_df['regime_name'] == regime_name
    regime_periods = regime_df[regime_mask]
    for i in range(len(regime_periods)):
        ax2.axvspan(regime_periods.iloc[i]['date'],
                   regime_periods.iloc[i]['date'] + pd.Timedelta(days=1),
                   alpha=0.3, color=color)

ax2.plot(dates, regime_df['regime'], linewidth=1.5, color='black', alpha=0.7)
ax2.set_title('Market Regime Transitions', fontsize=12, fontweight='bold')
ax2.set_xlabel('Date')
ax2.set_ylabel('Regime')
ax2.set_yticks([-1, 0, 1])
ax2.set_yticklabels(['Trending Down', 'Mean Reverting', 'Trending Up'])
ax2.grid(True, alpha=0.3)
ax2.xaxis.set_major_formatter(mdates.DateFormatter('%Y-%m'))
ax2.xaxis.set_major_locator(mdates.MonthLocator(interval=6))
plt.setp(ax2.xaxis.get_majorticklabels(), rotation=45)

# Add legend
from matplotlib.patches import Patch
legend_elements = [Patch(facecolor=color, alpha=0.3, label=name)
                  for name, color in regime_colors.items()]
ax2.legend(handles=legend_elements, loc='upper left', fontsize=9)

# 3. Drawdown Chart
ax3 = plt.subplot(3, 2, 4)
equity_series = pd.Series(equity_curve, index=dates)
running_max = equity_series.expanding().max()
drawdown = (equity_series - running_max) / running_max * 100

ax3.fill_between(dates, drawdown, 0, alpha=0.3, color='red')
ax3.plot(dates, drawdown, linewidth=1.5, color='darkred')
ax3.axhline(y=-20, color='orange', linestyle='--', label='Target Max DD (-20%)')
ax3.axhline(y=results['max_drawdown']*100, color='red', linestyle='--',
           label=f'Actual Max DD ({results["max_drawdown"]*100:.2f}%)')
ax3.set_title('Strategy Drawdown', fontsize=12, fontweight='bold')
ax3.set_xlabel('Date')
ax3.set_ylabel('Drawdown (%)')
ax3.legend(loc='lower left')
ax3.grid(True, alpha=0.3)
ax3.xaxis.set_major_formatter(mdates.DateFormatter('%Y-%m'))
ax3.xaxis.set_major_locator(mdates.MonthLocator(interval=6))
plt.setp(ax3.xaxis.get_majorticklabels(), rotation=45)

# 4. Regime Performance Bar Chart
ax4 = plt.subplot(3, 2, 5)
regime_perf = results['regime_performance']
regimes = list(regime_perf.keys())
pnls = [regime_perf[r]['pnl'] for r in regimes]
colors_map = {'Trending_Up': 'green', 'Trending_Down': 'red', 'Mean_Reverting': 'orange'}
bar_colors = [colors_map[r] for r in regimes]

bars = ax4.bar(range(len(regimes)), pnls, color=bar_colors, alpha=0.7)
ax4.set_title('P&L by Regime', fontsize=12, fontweight='bold')
ax4.set_xlabel('Regime')
ax4.set_ylabel('Total P&L ($)')
ax4.set_xticks(range(len(regimes)))
ax4.set_xticklabels([r.replace('_', ' ') for r in regimes], rotation=0)
ax4.axhline(y=0, color='black', linestyle='-', linewidth=0.5)
ax4.grid(True, alpha=0.3, axis='y')

# Add value labels on bars
for i, (bar, pnl) in enumerate(zip(bars, pnls)):
    height = bar.get_height()
    ax4.text(bar.get_x() + bar.get_width()/2., height,
            f'${pnl:,.0f}',
            ha='center', va='bottom' if pnl > 0 else 'top',
            fontsize=10, fontweight='bold')

# 5. Trade Statistics
ax5 = plt.subplot(3, 2, 6)
ax5.axis('off')

stats_text = "STRATEGY STATISTICS\n"
stats_text += "=" * 40 + "\n\n"
stats_text += f"Total Return:        {results['total_return']*100:>8.2f}%\n"
stats_text += f"Sharpe Ratio:        {results['sharpe_ratio']:>8.2f}\n"
stats_text += f"Sortino Ratio:       {results['sortino_ratio']:>8.2f}\n"
stats_text += f"Max Drawdown:        {results['max_drawdown']*100:>8.2f}%\n"
stats_text += f"\n"
stats_text += f"Total Trades:        {results['total_trades']:>8}\n"
stats_text += f"Winning Trades:      {results['winning_trades']:>8}\n"
stats_text += f"Losing Trades:       {results['losing_trades']:>8}\n"
stats_text += f"Win Rate:            {results['win_rate']*100:>8.2f}%\n"
stats_text += f"\n"
stats_text += f"Avg Win:             ${results['avg_win']:>8,.2f}\n"
stats_text += f"Avg Loss:            ${results['avg_loss']:>8,.2f}\n"
stats_text += f"\n"
stats_text += "REGIME DISTRIBUTION\n"
stats_text += "-" * 40 + "\n"
for regime, stats in results['regime_stats']['regime_distribution'].items():
    stats_text += f"{regime:>18s}: {stats['percentage']:>5.1f}% ({stats['days']:>3} days)\n"
stats_text += f"\n"
stats_text += f"Regime Transitions:  {results['regime_stats']['regime_transitions']:>8}\n"
stats_text += f"\n"
stats_text += "EVALUATION SCORE\n"
stats_text += "-" * 40 + "\n"
stats_text += f"Overall Score:       22.7/100\n"
stats_text += f"Promotion:           REJECTED\n"

ax5.text(0.1, 0.95, stats_text, transform=ax5.transAxes,
        fontfamily='monospace', fontsize=10,
        verticalalignment='top',
        bbox=dict(boxstyle='round', facecolor='lightgray', alpha=0.8))

# Overall title
fig.suptitle('Adaptive Multi-Regime Portfolio Strategy - Complete Analysis',
            fontsize=16, fontweight='bold', y=0.995)

plt.tight_layout(rect=[0, 0, 1, 0.99])

# Save plot
output_file = current_dir / 'strategy_analysis.png'
plt.savefig(output_file, dpi=300, bbox_inches='tight')
print(f"\nVisualization saved to: {output_file}")

# Show plot
print("\nDisplaying plots...")
plt.show()
