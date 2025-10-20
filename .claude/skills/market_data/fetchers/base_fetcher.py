from abc import ABC, abstractmethod
import pandas as pd
from typing import Union, List, Optional

class BaseFetcher(ABC):
    """
    Base class for all data fetchers.
    Inherit and implement fetch() and validate().
    """

    @abstractmethod
    def fetch(self,
              symbol: str,
              start: str,
              end: str,
              interval: str = '1d') -> pd.DataFrame:
        """
        Fetch raw data from source.

        Returns:
            DataFrame with columns: Date (index), Open, High, Low, Close, Volume
        """
        pass

    @abstractmethod
    def validate(self, df: pd.DataFrame) -> bool:
        """
        Check if fetched data is valid.

        Returns:
            True if valid, False otherwise
        """
        pass

    def fetch_multiple(self,
                      symbols: List[str],
                      start: str,
                      end: str,
                      interval: str = '1d') -> dict:
        """
        Fetch multiple symbols.
        Default implementation: fetch one by one.
        Override for batch optimization.
        """
        results = {}
        for symbol in symbols:
            try:
                results[symbol] = self.fetch(symbol, start, end, interval)
            except Exception as e:
                print(f"Failed to fetch {symbol}: {e}")
                results[symbol] = None
        return results
