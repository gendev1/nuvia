"""
Backtest runner for Adaptive Multi-Regime Portfolio Strategy

Handles:
- Multi-asset portfolio (SPY, QQQ, IWM)
- Regime-specific allocation
- Portfolio-level risk management
- Weekly rebalancing
- Benchmark comparison (SPY buy-and-hold)
"""

import sys
from pathlib import Path
import json
import numpy as np
import pandas as pd
from datetime import datetime
from typing import Dict, List, Any

# Add paths
current_dir = Path(__file__).parent
templates_path = current_dir.parent.parent / 'templates'
sys.path.insert(0, str(templates_path))
sys.path.insert(0, str(current_dir))

from backtest_harness import fetch_data
from strategy import AdaptiveMultiRegimeStrategy, RegimeDetector


class PortfolioBacktestEngine:
    """
    Multi-asset portfolio backtesting engine with advanced risk management.
    """

    def __init__(
        self,
        initial_capital: float = 100000,
        commission: float = 0.001,
        slippage: float = 0.0005,
        max_portfolio_drawdown: float = 0.20,
        stop_loss_pct: float = 0.05,
        rebalance_days: int = 5
    ):
        self.initial_capital = initial_capital
        self.commission = commission
        self.slippage = slippage
        self.max_portfolio_drawdown = max_portfolio_drawdown
        self.stop_loss_pct = stop_loss_pct
        self.rebalance_days = rebalance_days

        # State tracking
        self.capital = initial_capital
        self.positions = {}  # {symbol: shares}
        self.entry_prices = {}  # {symbol: entry_price}
        self.trades = []
        self.equity_curve = []
        self.regime_performance = {
            RegimeDetector.TRENDING_UP: {'pnl': 0, 'trades': 0, 'days': 0},
            RegimeDetector.TRENDING_DOWN: {'pnl': 0, 'trades': 0, 'days': 0},
            RegimeDetector.MEAN_REVERTING: {'pnl': 0, 'trades': 0, 'days': 0}
        }
        self.peak_equity = initial_capital
        self.days_since_rebalance = 0
        self.circuit_breaker_triggered = False
        self.days_in_recovery = 0
        self.recovery_period = 20  # Days to wait before resetting peak

    def run(
        self,
        data: Dict[str, pd.DataFrame],
        signals: Dict[str, pd.Series],
        allocations: Dict[int, Dict[str, float]],
        regimes: pd.Series
    ) -> Dict[str, Any]:
        """
        Run portfolio backtest.

        Args:
            data: Dictionary of {symbol: DataFrame}
            signals: Dictionary of {symbol: signals Series}
            allocations: Dictionary of {regime: {symbol: allocation}}
            regimes: Series of regime codes per day

        Returns:
            Backtest results dictionary
        """
        # Align all data to same dates
        common_dates = data['SPY'].index
        for symbol in data.keys():
            if not data[symbol].index.equals(common_dates):
                raise ValueError(f"Data for {symbol} has different dates than SPY")

        # Initialize positions
        for symbol in data.keys():
            self.positions[symbol] = 0
            self.entry_prices[symbol] = 0

        # Run backtest day by day
        for i in range(len(common_dates)):
            date = common_dates[i]
            current_regime = regimes.iloc[i]

            # Get current prices
            prices = {symbol: data[symbol]['close'].iloc[i] for symbol in data.keys()}

            # Get current signals
            current_signals = {symbol: signals[symbol].iloc[i] for symbol in data.keys()}

            # Get regime allocation
            regime_allocation = allocations[current_regime]

            # Calculate current portfolio value
            portfolio_value = self.capital
            for symbol, shares in self.positions.items():
                if shares != 0:
                    portfolio_value += shares * prices[symbol]

            # Circuit breaker recovery logic
            if self.circuit_breaker_triggered:
                self.days_in_recovery += 1
                if self.days_in_recovery >= self.recovery_period:
                    # Reset after recovery period
                    print(f"\n✓  Recovery period complete at {date}. Resetting peak equity.")
                    self.peak_equity = portfolio_value
                    self.circuit_breaker_triggered = False
                    self.days_in_recovery = 0
                else:
                    # Stay in recovery mode (no trading)
                    self.equity_curve.append(portfolio_value)
                    continue

            # Check for portfolio-level circuit breaker
            current_drawdown = (self.peak_equity - portfolio_value) / self.peak_equity
            if current_drawdown > self.max_portfolio_drawdown:
                print(f"\n⚠️  Portfolio drawdown limit breached at {date}: {current_drawdown*100:.2f}%")
                print("Exiting all positions (circuit breaker)")
                print(f"Entering {self.recovery_period}-day recovery period...")
                self._close_all_positions(date, prices, current_regime)
                self.circuit_breaker_triggered = True
                self.days_in_recovery = 0
                self.equity_curve.append(portfolio_value)
                continue

            # Update peak
            if portfolio_value > self.peak_equity:
                self.peak_equity = portfolio_value

            # Check for weekly rebalancing or regime change
            regime_changed = i > 0 and regimes.iloc[i] != regimes.iloc[i-1]
            should_rebalance = (self.days_since_rebalance >= self.rebalance_days) or regime_changed

            if should_rebalance:
                self._rebalance_portfolio(
                    date,
                    prices,
                    current_signals,
                    regime_allocation,
                    portfolio_value,
                    current_regime
                )
                self.days_since_rebalance = 0
            else:
                self.days_since_rebalance += 1

            # Check stop losses
            self._check_stop_losses(date, prices, current_regime)

            # Track regime performance
            self.regime_performance[current_regime]['days'] += 1

            # Record equity
            portfolio_value = self.capital
            for symbol, shares in self.positions.items():
                if shares != 0:
                    portfolio_value += shares * prices[symbol]
            self.equity_curve.append(portfolio_value)

        # Compile results
        equity_series = pd.Series(self.equity_curve, index=common_dates)
        returns = equity_series.pct_change().dropna()

        results = {
            'initial_capital': self.initial_capital,
            'final_capital': self.equity_curve[-1],
            'total_return': (self.equity_curve[-1] - self.initial_capital) / self.initial_capital,
            'total_trades': len(self.trades),
            'winning_trades': len([t for t in self.trades if t['pnl'] > 0]),
            'losing_trades': len([t for t in self.trades if t['pnl'] < 0]),
            'equity_curve': equity_series.tolist(),
            'returns': returns.tolist(),
            'trades': self.trades,
            'regime_performance': self.regime_performance
        }

        # Calculate Sharpe ratio
        if len(returns) > 0 and returns.std() > 0:
            results['sharpe_ratio'] = (returns.mean() / returns.std()) * (252 ** 0.5)
        else:
            results['sharpe_ratio'] = 0

        # Calculate Sortino ratio
        downside_returns = returns[returns < 0]
        if len(downside_returns) > 0 and downside_returns.std() > 0:
            results['sortino_ratio'] = (returns.mean() / downside_returns.std()) * (252 ** 0.5)
        else:
            results['sortino_ratio'] = 0

        # Calculate max drawdown
        running_max = equity_series.expanding().max()
        drawdown = (equity_series - running_max) / running_max
        results['max_drawdown'] = drawdown.min()

        return results

    def _rebalance_portfolio(
        self,
        date: pd.Timestamp,
        prices: Dict[str, float],
        signals: Dict[str, int],
        allocation: Dict[str, float],
        portfolio_value: float,
        current_regime: int
    ):
        """Rebalance portfolio based on current allocation and signals."""
        # Close existing positions
        for symbol in self.positions.keys():
            if self.positions[symbol] != 0:
                self._close_position(symbol, date, prices[symbol], current_regime)

        # Open new positions based on allocation and signals
        for symbol, target_allocation in allocation.items():
            signal = signals[symbol]
            if signal != 0:
                # Calculate position size
                position_value = portfolio_value * target_allocation
                price = prices[symbol]

                # Apply slippage
                execution_price = price * (1 + self.slippage * np.sign(signal))

                # Calculate shares
                shares = int(signal * position_value / execution_price)

                if shares != 0:
                    # Execute trade
                    cost = abs(shares) * execution_price
                    commission = cost * self.commission
                    self.capital -= (shares * execution_price + commission)

                    # Update position
                    self.positions[symbol] = shares
                    self.entry_prices[symbol] = execution_price

    def _close_position(
        self,
        symbol: str,
        date: pd.Timestamp,
        price: float,
        current_regime: int
    ):
        """Close a position and record trade."""
        if self.positions[symbol] == 0:
            return

        shares = self.positions[symbol]
        entry_price = self.entry_prices[symbol]

        # Apply slippage
        execution_price = price * (1 - self.slippage * np.sign(shares))

        # Calculate P&L
        proceeds = shares * execution_price
        cost = abs(shares) * execution_price * self.commission
        pnl = proceeds - (shares * entry_price) - cost

        self.capital += proceeds - cost

        # Record trade
        trade = {
            'symbol': symbol,
            'exit_date': str(date),
            'entry_price': float(entry_price),
            'exit_price': float(execution_price),
            'shares': int(shares),
            'pnl': float(pnl),
            'cost': float(cost),
            'regime': int(current_regime)
        }
        self.trades.append(trade)

        # Update regime performance
        self.regime_performance[current_regime]['pnl'] += pnl
        self.regime_performance[current_regime]['trades'] += 1

        # Clear position
        self.positions[symbol] = 0
        self.entry_prices[symbol] = 0

    def _close_all_positions(
        self,
        date: pd.Timestamp,
        prices: Dict[str, float],
        current_regime: int
    ):
        """Close all positions (circuit breaker)."""
        for symbol in list(self.positions.keys()):
            if self.positions[symbol] != 0:
                self._close_position(symbol, date, prices[symbol], current_regime)

    def _check_stop_losses(
        self,
        date: pd.Timestamp,
        prices: Dict[str, float],
        current_regime: int
    ):
        """Check and execute stop losses on individual positions."""
        for symbol in list(self.positions.keys()):
            if self.positions[symbol] != 0:
                shares = self.positions[symbol]
                entry_price = self.entry_prices[symbol]
                current_price = prices[symbol]

                # Calculate position P&L percentage
                if shares > 0:  # Long position
                    pnl_pct = (current_price - entry_price) / entry_price
                else:  # Short position
                    pnl_pct = (entry_price - current_price) / entry_price

                # Trigger stop loss
                if pnl_pct < -self.stop_loss_pct:
                    print(f"⚠️  Stop loss triggered for {symbol} at {date}: {pnl_pct*100:.2f}%")
                    self._close_position(symbol, date, current_price, current_regime)


def run_backtest():
    """Run the adaptive multi-regime portfolio backtest."""

    print("=" * 70)
    print("ADAPTIVE MULTI-REGIME PORTFOLIO STRATEGY BACKTEST")
    print("Symbols: SPY, QQQ, IWM")
    print("Period: 2020-01-01 to 2024-12-31")
    print("=" * 70)

    # Fetch data for all symbols
    symbols = ['SPY', 'QQQ', 'IWM']
    indicators = ['SMA_20', 'SMA_50', 'SMA_200', 'RSI', 'BBands', 'ATR']

    data = {}
    for symbol in symbols:
        print(f"\nFetching {symbol} data with indicators...")
        df = fetch_data(
            symbol,
            '2020-01-01',
            '2024-12-31',
            indicators=indicators
        )
        # Drop nulls (from indicator calculations)
        df_clean = df.dropna()
        print(f"{symbol}: {len(df_clean)} trading days after cleaning")
        data[symbol] = df_clean

    # Align all data to common dates (intersection)
    common_dates = data['SPY'].index
    for symbol in symbols[1:]:
        common_dates = common_dates.intersection(data[symbol].index)

    print(f"\nCommon trading days across all symbols: {len(common_dates)}")

    # Filter all data to common dates
    for symbol in symbols:
        data[symbol] = data[symbol].loc[common_dates]

    # Create strategy
    print("\nInitializing Adaptive Multi-Regime Strategy...")
    strategy = AdaptiveMultiRegimeStrategy(
        symbols=symbols,
        regime_persistence=5,
        max_drawdown=0.20,
        stop_loss=0.05
    )

    # Generate signals
    print("\nGenerating trading signals...")
    signals = strategy.generate_signals(data)

    # Run backtest
    print("\nRunning portfolio backtest...")
    engine = PortfolioBacktestEngine(
        initial_capital=100000,
        commission=0.001,
        slippage=0.0005,
        max_portfolio_drawdown=0.20,
        stop_loss_pct=0.05,
        rebalance_days=5
    )

    results = engine.run(
        data=data,
        signals=signals,
        allocations=strategy.allocations,
        regimes=strategy.regimes
    )

    # Add strategy metadata
    results['strategy_name'] = strategy.name
    results['strategy_params'] = strategy.get_parameters()
    results['regime_stats'] = strategy.get_regime_stats()

    # Calculate win rate
    if results['total_trades'] > 0:
        results['win_rate'] = results['winning_trades'] / results['total_trades']
        winning_trades = [t for t in results['trades'] if t['pnl'] > 0]
        losing_trades = [t for t in results['trades'] if t['pnl'] < 0]
        results['avg_win'] = sum(t['pnl'] for t in winning_trades) / max(len(winning_trades), 1)
        results['avg_loss'] = sum(t['pnl'] for t in losing_trades) / max(len(losing_trades), 1)
    else:
        results['win_rate'] = 0
        results['avg_win'] = 0
        results['avg_loss'] = 0

    # Calculate SPY buy-and-hold benchmark
    spy_data = data['SPY']
    spy_buy_hold_return = (spy_data['close'].iloc[-1] - spy_data['close'].iloc[0]) / spy_data['close'].iloc[0]
    spy_returns = spy_data['close'].pct_change().dropna()
    spy_sharpe = (spy_returns.mean() / spy_returns.std()) * (252 ** 0.5) if spy_returns.std() > 0 else 0

    results['benchmark'] = {
        'symbol': 'SPY',
        'strategy': 'Buy and Hold',
        'total_return': float(spy_buy_hold_return),
        'sharpe_ratio': float(spy_sharpe),
        'final_capital': float(100000 * (1 + spy_buy_hold_return))
    }

    # Print results summary
    print("\n" + "=" * 70)
    print("BACKTEST RESULTS")
    print("=" * 70)
    print(f"Initial Capital:    ${results['initial_capital']:,.2f}")
    print(f"Final Capital:      ${results['final_capital']:,.2f}")
    print(f"Total Return:       {results['total_return']*100:.2f}%")
    print(f"Sharpe Ratio:       {results['sharpe_ratio']:.2f}")
    print(f"Sortino Ratio:      {results['sortino_ratio']:.2f}")
    print(f"Max Drawdown:       {results['max_drawdown']*100:.2f}%")
    print()
    print(f"Total Trades:       {results['total_trades']}")
    print(f"Winning Trades:     {results['winning_trades']}")
    print(f"Losing Trades:      {results['losing_trades']}")
    print(f"Win Rate:           {results['win_rate']*100:.2f}%")
    if results['winning_trades'] > 0:
        print(f"Avg Win:            ${results['avg_win']:,.2f}")
    if results['losing_trades'] > 0:
        print(f"Avg Loss:           ${results['avg_loss']:,.2f}")

    print("\n" + "=" * 70)
    print("BENCHMARK COMPARISON (SPY Buy-and-Hold)")
    print("=" * 70)
    print(f"SPY Return:         {results['benchmark']['total_return']*100:.2f}%")
    print(f"SPY Sharpe:         {results['benchmark']['sharpe_ratio']:.2f}")
    print(f"SPY Final Capital:  ${results['benchmark']['final_capital']:,.2f}")
    print()
    outperformance = results['total_return'] - results['benchmark']['total_return']
    print(f"Outperformance:     {outperformance*100:+.2f}%")

    # Print regime performance
    print("\n" + "=" * 70)
    print("REGIME-SPECIFIC PERFORMANCE")
    print("=" * 70)
    regime_names = {1: 'Trending Up', -1: 'Trending Down', 0: 'Mean Reverting'}
    for regime_code, perf in results['regime_performance'].items():
        regime_name = regime_names[regime_code]
        print(f"\n{regime_name}:")
        print(f"  Days:   {perf['days']}")
        print(f"  Trades: {perf['trades']}")
        print(f"  P&L:    ${perf['pnl']:,.2f}")
        if perf['days'] > 0:
            print(f"  Avg Daily P&L: ${perf['pnl']/perf['days']:,.2f}")

    print("\n" + "=" * 70)

    # Save results
    results_file = current_dir / 'results.json'
    save_results(str(results_file), results)
    print(f"\nResults saved to: {results_file}")

    # Save trades
    trades_file = current_dir / 'trades.json'
    with open(trades_file, 'w') as f:
        json.dump(results['trades'], f, indent=2)
    print(f"Trade details saved to: {trades_file}")

    # Save regime transitions
    regime_file = current_dir / 'regime_history.csv'
    regime_df = pd.DataFrame({
        'date': common_dates,
        'regime': strategy.regimes.values,
        'regime_name': [regime_names[r] for r in strategy.regimes.values]
    })
    regime_df.to_csv(regime_file, index=False)
    print(f"Regime history saved to: {regime_file}")

    return results


def save_results(filepath: str, results: Dict[str, Any]):
    """Save backtest results to JSON file."""

    # Helper function to convert all values to JSON-serializable types
    def make_serializable(obj):
        if isinstance(obj, dict):
            return {str(k): make_serializable(v) for k, v in obj.items()}
        elif isinstance(obj, list):
            return [make_serializable(item) for item in obj]
        elif isinstance(obj, (np.integer, np.int64, np.int32)):
            return int(obj)
        elif isinstance(obj, (np.floating, np.float64, np.float32)):
            return float(obj)
        elif isinstance(obj, np.ndarray):
            return obj.tolist()
        else:
            return obj

    # Convert regime_performance with integer keys to string keys
    regime_names = {1: 'Trending_Up', -1: 'Trending_Down', 0: 'Mean_Reverting'}
    regime_perf_serializable = {}
    for regime_code, perf in results['regime_performance'].items():
        regime_name = regime_names[regime_code]
        regime_perf_serializable[regime_name] = {
            'pnl': float(perf['pnl']),
            'trades': int(perf['trades']),
            'days': int(perf['days'])
        }

    serializable_results = {
        'initial_capital': float(results['initial_capital']),
        'final_capital': float(results['final_capital']),
        'total_return': float(results['total_return']),
        'sharpe_ratio': float(results['sharpe_ratio']),
        'sortino_ratio': float(results['sortino_ratio']),
        'max_drawdown': float(results['max_drawdown']),
        'total_trades': int(results['total_trades']),
        'winning_trades': int(results['winning_trades']),
        'losing_trades': int(results['losing_trades']),
        'win_rate': float(results['win_rate']),
        'avg_win': float(results['avg_win']),
        'avg_loss': float(results['avg_loss']),
        'strategy_name': results['strategy_name'],
        'strategy_params': make_serializable(results['strategy_params']),
        'regime_stats': make_serializable(results['regime_stats']),
        'benchmark': make_serializable(results['benchmark']),
        'regime_performance': regime_perf_serializable,
        'equity_curve': [float(x) for x in results['equity_curve']],
        'trades': [make_serializable(t) for t in results['trades']]
    }

    with open(filepath, 'w') as f:
        json.dump(serializable_results, f, indent=2)


if __name__ == '__main__':
    results = run_backtest()
