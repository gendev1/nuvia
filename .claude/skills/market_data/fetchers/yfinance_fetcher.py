import yfinance as yf
import pandas as pd
from typing import Union, List
import time
from pathlib import Path
from .base_fetcher import BaseFetcher

class YFinanceFetcher(BaseFetcher):
    """
    Fetcher for stock data using yfinance.
    Handles retries, validation, and error logging.
    """

    def __init__(self, max_retries=3, retry_delay=2):
        self.max_retries = max_retries
        self.retry_delay = retry_delay

    def fetch(self, symbol: str, start: str, end: str, interval: str = '1d') -> pd.DataFrame:
        """
        Fetch data from yfinance with retry logic.
        """
        for attempt in range(self.max_retries):
            try:
                ticker = yf.Ticker(symbol)
                df = ticker.history(start=start, end=end, interval=interval)

                if df.empty:
                    raise ValueError(f"No data returned for {symbol}")

                # Standardize column names
                df = df.rename(columns={
                    'Open': 'Open',
                    'High': 'High',
                    'Low': 'Low',
                    'Close': 'Close',
                    'Volume': 'Volume'
                })

                # Keep only OHLCV
                df = df[['Open', 'High', 'Low', 'Close', 'Volume']]

                if self.validate(df):
                    return df
                else:
                    raise ValueError(f"Validation failed for {symbol}")

            except Exception as e:
                if attempt < self.max_retries - 1:
                    time.sleep(self.retry_delay * (attempt + 1))
                    continue
                else:
                    self._log_error(symbol, start, end, str(e))
                    raise

    def fetch_multiple(self, symbols: List[str], start: str, end: str, interval: str = '1d') -> dict:
        """
        Optimized batch fetching for multiple symbols.
        """
        try:
            # yfinance supports batch download
            data = yf.download(symbols, start=start, end=end, interval=interval, group_by='ticker')

            results = {}
            for symbol in symbols:
                if len(symbols) == 1:
                    df = data
                else:
                    df = data[symbol]

                # Standardize
                df = df[['Open', 'High', 'Low', 'Close', 'Volume']]

                if self.validate(df):
                    results[symbol] = df
                else:
                    results[symbol] = None

            return results

        except Exception as e:
            # Fallback to one-by-one
            return super().fetch_multiple(symbols, start, end, interval)

    def validate(self, df: pd.DataFrame) -> bool:
        """
        Basic validation checks.
        """
        if df.empty:
            return False

        # Check for required columns
        required = ['Open', 'High', 'Low', 'Close', 'Volume']
        if not all(col in df.columns for col in required):
            return False

        # Check High >= Low
        if (df['High'] < df['Low']).any():
            return False

        # Check Close in [Low, High]
        if ((df['Close'] < df['Low']) | (df['Close'] > df['High'])).any():
            return False

        # Check Volume >= 0
        if (df['Volume'] < 0).any():
            return False

        return True

    def _log_error(self, symbol, start, end, error):
        """Log fetch errors to knowledge base."""
        import datetime
        knowledge_dir = Path(__file__).parent.parent / 'knowledge'
        knowledge_dir.mkdir(exist_ok=True)

        log_entry = f"""
## {datetime.datetime.now().isoformat()}
**Symbol:** {symbol}
**Date range:** {start} to {end}
**Error:** {error}
**Resolution:** Failed after {self.max_retries} retries
"""
        with open(knowledge_dir / 'data_issues.md', 'a') as f:
            f.write(log_entry)
