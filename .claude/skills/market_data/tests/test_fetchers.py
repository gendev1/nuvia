#!/usr/bin/env python3
"""
Basic tests for market-data fetchers.

Run with: python -m pytest tests/test_fetchers.py
Or directly: python tests/test_fetchers.py
"""

import sys
from pathlib import Path

# Add parent directory to path
sys.path.insert(0, str(Path(__file__).parent.parent))

from fetchers.yfinance_fetcher import YFinanceFetcher
from fetchers.cache_manager import CacheManager
import pandas as pd


def test_yfinance_basic_fetch():
    """Test basic data fetching from yfinance."""
    fetcher = YFinanceFetcher()

    # Fetch SPY data
    df = fetcher.fetch('SPY', start='2023-01-01', end='2023-01-31', interval='1d')

    # Assertions
    assert df is not None, "Data should not be None"
    assert not df.empty, "Data should not be empty"
    assert len(df) > 0, "Should have data points"

    # Check columns
    required_cols = ['Open', 'High', 'Low', 'Close', 'Volume']
    for col in required_cols:
        assert col in df.columns, f"Missing column: {col}"

    print("✓ Basic fetch test passed")
    return df


def test_yfinance_validation():
    """Test data validation."""
    fetcher = YFinanceFetcher()

    # Create valid data
    valid_data = pd.DataFrame({
        'Open': [100, 101, 102],
        'High': [105, 106, 107],
        'Low': [99, 100, 101],
        'Close': [103, 104, 105],
        'Volume': [1000000, 1100000, 1200000]
    })

    assert fetcher.validate(valid_data), "Valid data should pass validation"

    # Create invalid data (High < Low)
    invalid_data = pd.DataFrame({
        'Open': [100, 101, 102],
        'High': [105, 100, 107],  # Second High < Low
        'Low': [99, 106, 101],    # Second Low > High
        'Close': [103, 104, 105],
        'Volume': [1000000, 1100000, 1200000]
    })

    assert not fetcher.validate(invalid_data), "Invalid data should fail validation"

    print("✓ Validation test passed")


def test_cache_manager():
    """Test cache manager functionality."""
    cache = CacheManager()

    # Create test data
    test_data = pd.DataFrame({
        'Open': [100, 101],
        'High': [105, 106],
        'Low': [99, 100],
        'Close': [103, 104],
        'Volume': [1000000, 1100000]
    })

    # Test cache set and get
    symbol = 'TEST'
    start = '2023-01-01'
    end = '2023-01-31'
    interval = '1d'

    # Save to cache
    cache.set(test_data, symbol, start, end, interval)

    # Retrieve from cache
    cached_data = cache.get(symbol, start, end, interval)

    assert cached_data is not None, "Cached data should be retrievable"
    assert len(cached_data) == len(test_data), "Cached data should match original"

    print("✓ Cache manager test passed")


def test_full_api():
    """Test full API integration."""
    # Import from parent package
    from market_data import get_data

    # Fetch data with indicators
    df = get_data(
        'SPY',
        start='2023-01-01',
        end='2023-01-31',
        indicators=['SMA_20', 'RSI']
    )

    assert df is not None, "Data should not be None"
    assert 'SMA_20' in df.columns, "Should have SMA_20 indicator"
    assert 'RSI' in df.columns, "Should have RSI indicator"
    assert 'Returns' in df.columns, "Should have Returns column"
    assert 'Log_Returns' in df.columns, "Should have Log_Returns column"

    print("✓ Full API test passed")
    print(f"  Fetched {len(df)} rows with columns: {df.columns.tolist()}")


if __name__ == '__main__':
    print("\n" + "="*60)
    print("Running Market Data Tests")
    print("="*60 + "\n")

    try:
        print("Test 1: Basic fetch from yfinance")
        test_yfinance_basic_fetch()

        print("\nTest 2: Data validation")
        test_yfinance_validation()

        print("\nTest 3: Cache manager")
        test_cache_manager()

        print("\nTest 4: Full API integration")
        test_full_api()

        print("\n" + "="*60)
        print("✅ All tests passed!")
        print("="*60 + "\n")

    except AssertionError as e:
        print(f"\n❌ Test failed: {e}")
        sys.exit(1)
    except Exception as e:
        print(f"\n❌ Error: {e}")
        import traceback
        traceback.print_exc()
        sys.exit(1)
