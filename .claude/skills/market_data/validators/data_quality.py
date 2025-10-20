import pandas as pd
import numpy as np
from typing import List, Dict, Any
from pathlib import Path
from datetime import datetime

class DataQualityValidator:
    """
    Validates data quality and logs issues.
    """

    def __init__(self):
        self.issues = []

    def check(self, df: pd.DataFrame, symbol: str) -> List[Dict[str, Any]]:
        """
        Run all validation checks.

        Returns:
            List of issues found (empty if all checks pass)
        """
        self.issues = []

        self._check_completeness(df, symbol)
        self._check_consistency(df, symbol)
        self._check_continuity(df, symbol)

        return self.issues

    def _check_completeness(self, df: pd.DataFrame, symbol: str):
        """Check for missing data."""
        # Check for NaN values
        if df.isnull().any().any():
            null_cols = df.columns[df.isnull().any()].tolist()
            self.issues.append({
                'severity': 'WARNING',
                'check': 'completeness',
                'symbol': symbol,
                'message': f"Missing values in columns: {null_cols}"
            })

        # Check for sufficient data points
        if len(df) < 30:
            self.issues.append({
                'severity': 'WARNING',
                'check': 'completeness',
                'symbol': symbol,
                'message': f"Only {len(df)} data points (< 30 recommended)"
            })

    def _check_consistency(self, df: pd.DataFrame, symbol: str):
        """Check data consistency."""
        # High >= Low
        if (df['High'] < df['Low']).any():
            self.issues.append({
                'severity': 'ERROR',
                'check': 'consistency',
                'symbol': symbol,
                'message': "High < Low detected"
            })

        # Close in [Low, High]
        if ((df['Close'] < df['Low']) | (df['Close'] > df['High'])).any():
            self.issues.append({
                'severity': 'ERROR',
                'check': 'consistency',
                'symbol': symbol,
                'message': "Close outside [Low, High] range"
            })

        # Volume >= 0
        if (df['Volume'] < 0).any():
            self.issues.append({
                'severity': 'ERROR',
                'check': 'consistency',
                'symbol': symbol,
                'message': "Negative volume detected"
            })

    def _check_continuity(self, df: pd.DataFrame, symbol: str):
        """Check price continuity."""
        if 'Close' in df.columns:
            returns = df['Close'].pct_change()
            mean_return = returns.mean()
            std_return = returns.std()

            # Detect extreme moves (> 5 sigma)
            outliers = np.abs(returns - mean_return) > (5 * std_return)

            if outliers.any():
                num_outliers = outliers.sum()
                self.issues.append({
                    'severity': 'WARNING',
                    'check': 'continuity',
                    'symbol': symbol,
                    'message': f"{num_outliers} extreme price moves (> 5 sigma) detected"
                })

    def log_issues(self, symbol: str, issues: List[Dict[str, Any]]):
        """Log issues to knowledge base."""
        if not issues:
            return

        knowledge_dir = Path(__file__).parent.parent / 'knowledge'
        knowledge_dir.mkdir(exist_ok=True)

        log_entry = f"\n## {datetime.now().isoformat()}\n"
        log_entry += f"**Symbol:** {symbol}\n\n"

        for issue in issues:
            log_entry += f"- **{issue['severity']}** ({issue['check']}): {issue['message']}\n"

        with open(knowledge_dir / 'data_issues.md', 'a') as f:
            f.write(log_entry)
