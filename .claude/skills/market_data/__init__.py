import pandas as pd
import numpy as np
from typing import Union, List, Optional
from .fetchers.yfinance_fetcher import YFinanceFetcher
from .fetchers.cache_manager import CacheManager
from .preprocessors.technical_indicators import TechnicalIndicators
from .preprocessors.cleaning import clean_data, add_basic_features
from .validators.data_quality import DataQualityValidator

# Initialize components
_fetcher = YFinanceFetcher()
_cache = CacheManager()
_validator = DataQualityValidator()

def get_data(
    symbols: Union[str, List[str]],
    start: str,
    end: str,
    interval: str = '1d',
    indicators: Optional[List[str]] = None,
    force_refresh: bool = False,
    validate: bool = True
) -> Union[pd.DataFrame, dict]:
    """
    Main API function. See SKILL.md for full documentation.

    Args:
        symbols: Ticker symbol(s) - string for single, list for multiple
        start: Start date (YYYY-MM-DD)
        end: End date (YYYY-MM-DD)
        interval: Data frequency ('1d', '1h', '5m', etc.)
        indicators: List of technical indicators to add
        force_refresh: Skip cache, fetch fresh data
        validate: Run quality checks (recommended: True)

    Returns:
        Single symbol: DataFrame with OHLCV + indicators
        Multiple symbols: Dict[symbol -> DataFrame]
    """

    # Normalize inputs
    single_symbol = isinstance(symbols, str)
    if single_symbol:
        symbols = [symbols]

    results = {}

    for symbol in symbols:
        # Check cache first
        if not force_refresh:
            cached = _cache.get(symbol, start, end, interval, indicators)
            if cached is not None:
                results[symbol] = cached
                continue

        # Fetch fresh data
        try:
            df = _fetcher.fetch(symbol, start, end, interval)

            # Clean data
            df = clean_data(df)

            # Add basic features
            df = add_basic_features(df)

            # Add technical indicators
            if indicators:
                df = TechnicalIndicators.add_indicators(df, indicators)

            # Validate if requested
            if validate:
                issues = _validator.check(df, symbol)
                if issues:
                    _validator.log_issues(symbol, issues)

            # Cache the result
            _cache.set(df, symbol, start, end, interval, indicators)

            results[symbol] = df

        except Exception as e:
            print(f"Error fetching {symbol}: {e}")
            results[symbol] = None

    # Return single DataFrame or dict
    if single_symbol:
        return results[symbols[0]]
    else:
        return results

# Export cache manager for direct access
cache = _cache

__all__ = ['get_data', 'cache']
