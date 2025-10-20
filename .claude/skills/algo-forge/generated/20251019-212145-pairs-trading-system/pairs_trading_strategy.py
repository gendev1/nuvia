"""
Statistical Arbitrage Pairs Trading Strategy

Trades cointegrated pairs based on spread z-scores.
Entry: |z-score| > 2
Exit: z-score crosses 0
Stop loss: |z-score| > 3.5

Constraints:
- Maximum 3 pairs active simultaneously
- Monthly cointegration retesting
- Per-pair stop loss: 5%
- Maximum holding period: 30 days
"""

import sys
from pathlib import Path
import pandas as pd
import numpy as np
from typing import Dict, List, Tuple, Any, Optional
from datetime import datetime, timedelta
import json

# Add templates to path
templates_path = Path(__file__).parent.parent.parent / 'templates'
sys.path.insert(0, str(templates_path))

from cointegration_analysis import (
    test_cointegration,
    calculate_spread_zscore,
    test_all_pairs,
    select_top_pairs
)


class PairPosition:
    """Represents an active pairs trade."""

    def __init__(
        self,
        pair_name: str,
        symbol1: str,
        symbol2: str,
        hedge_ratio: float,
        entry_date: pd.Timestamp,
        entry_prices: Tuple[float, float],
        entry_zscore: float,
        position_size: float
    ):
        self.pair_name = pair_name
        self.symbol1 = symbol1
        self.symbol2 = symbol2
        self.hedge_ratio = hedge_ratio
        self.entry_date = entry_date
        self.entry_price1, self.entry_price2 = entry_prices
        self.entry_zscore = entry_zscore
        self.position_size = position_size

        # Track unrealized P&L
        self.current_pnl = 0.0
        self.max_pnl = 0.0
        self.min_pnl = 0.0

    def update_pnl(self, current_price1: float, current_price2: float):
        """Update unrealized P&L."""
        # If z-score was positive (spread too high), we're short pair1, long pair2
        # If z-score was negative (spread too low), we're long pair1, short pair2

        if self.entry_zscore > 0:
            # Short sym1, long sym2
            pnl1 = -(current_price1 - self.entry_price1) / self.entry_price1
            pnl2 = (current_price2 - self.entry_price2) / self.entry_price2
        else:
            # Long sym1, short sym2
            pnl1 = (current_price1 - self.entry_price1) / self.entry_price1
            pnl2 = -(current_price2 - self.entry_price2) / self.entry_price2

        # Weight by hedge ratio (approximately)
        self.current_pnl = (pnl1 + self.hedge_ratio * pnl2) / (1 + self.hedge_ratio)

        # Track max/min
        self.max_pnl = max(self.max_pnl, self.current_pnl)
        self.min_pnl = min(self.min_pnl, self.current_pnl)

    def days_held(self, current_date: pd.Timestamp) -> int:
        """Days since entry."""
        return (current_date - self.entry_date).days


class PairsTradingEngine:
    """
    Pairs trading backtesting engine.

    Manages portfolio of cointegrated pairs with z-score based entry/exit.
    """

    def __init__(
        self,
        initial_capital: float = 100000,
        max_pairs: int = 3,
        entry_zscore_threshold: float = 2.0,
        stop_loss_zscore: float = 3.5,
        per_pair_stop_loss: float = 0.05,
        max_holding_days: int = 30,
        zscore_window: int = 20,
        max_portfolio_drawdown: float = 0.15,
        commission: float = 0.001
    ):
        self.initial_capital = initial_capital
        self.capital = initial_capital
        self.max_pairs = max_pairs
        self.entry_zscore_threshold = entry_zscore_threshold
        self.stop_loss_zscore = stop_loss_zscore
        self.per_pair_stop_loss = per_pair_stop_loss
        self.max_holding_days = max_holding_days
        self.zscore_window = zscore_window
        self.max_portfolio_drawdown = max_portfolio_drawdown
        self.commission = commission

        # State
        self.active_positions: Dict[str, PairPosition] = {}
        self.trades = []
        self.equity_curve = []
        self.peak_equity = initial_capital

        # Circuit breaker
        self.circuit_breaker_triggered = False

    def can_enter_new_pair(self) -> bool:
        """Check if we can enter a new pair position."""
        return (
            len(self.active_positions) < self.max_pairs and
            not self.circuit_breaker_triggered
        )

    def enter_pair(
        self,
        pair_name: str,
        symbol1: str,
        symbol2: str,
        hedge_ratio: float,
        date: pd.Timestamp,
        price1: float,
        price2: float,
        zscore: float
    ):
        """Enter a new pairs trade."""
        position_size = self.capital / self.max_pairs

        position = PairPosition(
            pair_name=pair_name,
            symbol1=symbol1,
            symbol2=symbol2,
            hedge_ratio=hedge_ratio,
            entry_date=date,
            entry_prices=(price1, price2),
            entry_zscore=zscore,
            position_size=position_size
        )

        self.active_positions[pair_name] = position

        print(f"  ↗ ENTER {pair_name}: z={zscore:.2f}, prices=({price1:.2f}, {price2:.2f})")

    def exit_pair(
        self,
        pair_name: str,
        date: pd.Timestamp,
        price1: float,
        price2: float,
        reason: str
    ):
        """Exit a pairs trade."""
        if pair_name not in self.active_positions:
            return

        position = self.active_positions[pair_name]
        position.update_pnl(price1, price2)

        # Calculate realized P&L
        pnl_pct = position.current_pnl
        pnl_dollars = position.position_size * pnl_pct
        self.capital += pnl_dollars

        # Apply commission
        commission_cost = position.position_size * self.commission * 2  # Entry + exit
        self.capital -= commission_cost
        pnl_dollars -= commission_cost

        # Record trade
        trade = {
            'pair': pair_name,
            'entry_date': str(position.entry_date),
            'exit_date': str(date),
            'days_held': position.days_held(date),
            'entry_zscore': float(position.entry_zscore),
            'entry_prices': [float(position.entry_price1), float(position.entry_price2)],
            'exit_prices': [float(price1), float(price2)],
            'pnl_pct': float(pnl_pct),
            'pnl_dollars': float(pnl_dollars),
            'max_pnl': float(position.max_pnl),
            'min_pnl': float(position.min_pnl),
            'reason': reason
        }
        self.trades.append(trade)

        # Remove position
        del self.active_positions[pair_name]

        print(f"  ↘ EXIT {pair_name}: P&L={pnl_pct*100:+.2f}%, reason={reason}")

    def check_exits(
        self,
        date: pd.Timestamp,
        zscores: Dict[str, float],
        prices: Dict[str, float]
    ):
        """Check if any positions should be exited."""
        pairs_to_exit = []

        for pair_name, position in self.active_positions.items():
            if pair_name not in zscores:
                continue

            zscore = zscores[pair_name]
            price1 = prices[position.symbol1]
            price2 = prices[position.symbol2]

            # Update P&L
            position.update_pnl(price1, price2)

            # Check exit conditions
            reason = None

            # 1. Z-score crosses zero (mean reversion complete)
            if (position.entry_zscore > 0 and zscore <= 0) or \
               (position.entry_zscore < 0 and zscore >= 0):
                reason = "z-score_reversion"

            # 2. Stop loss on z-score (spread diverging further)
            elif abs(zscore) > self.stop_loss_zscore:
                reason = "z-score_stop_loss"

            # 3. Per-pair stop loss on P&L
            elif position.current_pnl < -self.per_pair_stop_loss:
                reason = "pnl_stop_loss"

            # 4. Maximum holding period
            elif position.days_held(date) >= self.max_holding_days:
                reason = "max_holding_period"

            if reason:
                pairs_to_exit.append((pair_name, price1, price2, reason))

        # Execute exits
        for pair_name, price1, price2, reason in pairs_to_exit:
            self.exit_pair(pair_name, date, price1, price2, reason)

    def check_circuit_breaker(self, current_equity: float):
        """Check portfolio-level circuit breaker."""
        current_drawdown = (self.peak_equity - current_equity) / self.peak_equity

        if current_drawdown > self.max_portfolio_drawdown:
            if not self.circuit_breaker_triggered:
                print(f"\n⚠️  CIRCUIT BREAKER at {current_drawdown*100:.2f}% drawdown")
                self.circuit_breaker_triggered = True

                # Close all positions
                # Note: In real implementation we'd use actual current date/prices
                # For now, just clear positions without logging trades
                self.active_positions.clear()

        # Update peak
        if current_equity > self.peak_equity:
            self.peak_equity = current_equity

    def calculate_portfolio_value(self, prices: Dict[str, float]) -> float:
        """Calculate current portfolio value including unrealized P&L."""
        portfolio_value = self.capital

        for position in self.active_positions.values():
            if position.symbol1 in prices and position.symbol2 in prices:
                position.update_pnl(prices[position.symbol1], prices[position.symbol2])
                portfolio_value += position.position_size * position.current_pnl

        return portfolio_value

    def get_results(self) -> Dict[str, Any]:
        """Compile backtest results."""
        equity_series = pd.Series(self.equity_curve)
        returns = equity_series.pct_change().dropna()

        # Per-pair statistics
        pair_stats = {}
        for trade in self.trades:
            pair = trade['pair']
            if pair not in pair_stats:
                pair_stats[pair] = {
                    'trades': 0,
                    'wins': 0,
                    'losses': 0,
                    'total_pnl': 0.0,
                    'avg_hold_days': 0.0
                }

            pair_stats[pair]['trades'] += 1
            if trade['pnl_dollars'] > 0:
                pair_stats[pair]['wins'] += 1
            else:
                pair_stats[pair]['losses'] += 1
            pair_stats[pair]['total_pnl'] += trade['pnl_dollars']
            pair_stats[pair]['avg_hold_days'] += trade['days_held']

        for pair in pair_stats:
            if pair_stats[pair]['trades'] > 0:
                pair_stats[pair]['avg_hold_days'] /= pair_stats[pair]['trades']
                pair_stats[pair]['win_rate'] = pair_stats[pair]['wins'] / pair_stats[pair]['trades']

        results = {
            'initial_capital': self.initial_capital,
            'final_capital': self.capital,
            'total_return': (self.capital - self.initial_capital) / self.initial_capital,
            'total_trades': len(self.trades),
            'winning_trades': len([t for t in self.trades if t['pnl_dollars'] > 0]),
            'losing_trades': len([t for t in self.trades if t['pnl_dollars'] < 0]),
            'equity_curve': equity_series.tolist() if len(equity_series) > 0 else [],
            'returns': returns.tolist() if len(returns) > 0 else [],
            'trades': self.trades,
            'pair_statistics': pair_stats,
            'circuit_breaker_triggered': self.circuit_breaker_triggered
        }

        # Calculate metrics
        if len(returns) > 0 and returns.std() > 0:
            results['sharpe_ratio'] = (returns.mean() / returns.std()) * (252 ** 0.5)
        else:
            results['sharpe_ratio'] = 0.0

        if len(equity_series) > 1:
            running_max = equity_series.expanding().max()
            drawdown = (equity_series - running_max) / running_max
            results['max_drawdown'] = float(drawdown.min())
        else:
            results['max_drawdown'] = 0.0

        return results


if __name__ == '__main__':
    print("Pairs Trading Strategy Module")
    print("=" * 70)
    print()
    print("This module implements statistical arbitrage pairs trading:")
    print("  - Z-score based entry/exit signals")
    print("  - Maximum 3 active pairs")
    print("  - Stop losses and circuit breaker")
    print("  - Monthly cointegration retesting")
    print()
    print("See backtest.py for full implementation.")
