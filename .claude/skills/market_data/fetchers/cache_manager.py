import pandas as pd
import hashlib
from pathlib import Path
from datetime import datetime, timedelta
from typing import Optional, List

class CacheManager:
    """
    Manages caching of fetched data.
    Uses Parquet format for speed and compression.
    """

    def __init__(self, cache_dir='cache'):
        self.cache_dir = Path(__file__).parent.parent / cache_dir
        self.cache_dir.mkdir(exist_ok=True)

    def get_cache_key(self, symbol: str, start: str, end: str,
                     interval: str, indicators: Optional[List[str]] = None) -> str:
        """
        Generate unique cache key.
        Includes indicators hash so same data with different indicators = different cache.
        """
        indicator_str = ','.join(sorted(indicators or []))
        indicator_hash = hashlib.md5(indicator_str.encode()).hexdigest()[:8]

        return f"{symbol}_{start}_{end}_{interval}_{indicator_hash}.parquet"

    def get(self, symbol: str, start: str, end: str,
            interval: str, indicators: Optional[List[str]] = None) -> Optional[pd.DataFrame]:
        """
        Retrieve from cache if fresh enough.
        """
        cache_key = self.get_cache_key(symbol, start, end, interval, indicators)
        cache_path = self.cache_dir / cache_key

        if not cache_path.exists():
            return None

        # Check staleness
        if self._is_stale(cache_path, interval):
            return None

        try:
            df = pd.read_parquet(cache_path)
            return df
        except Exception as e:
            print(f"Cache read error: {e}")
            return None

    def set(self, df: pd.DataFrame, symbol: str, start: str, end: str,
            interval: str, indicators: Optional[List[str]] = None):
        """
        Save to cache.
        """
        cache_key = self.get_cache_key(symbol, start, end, interval, indicators)
        cache_path = self.cache_dir / cache_key

        try:
            df.to_parquet(cache_path, compression='snappy')
        except Exception as e:
            print(f"Cache write error: {e}")

    def _is_stale(self, cache_path: Path, interval: str) -> bool:
        """
        Check if cached data is too old.
        """
        mod_time = datetime.fromtimestamp(cache_path.stat().st_mtime)
        age = datetime.now() - mod_time

        # Staleness rules
        if interval == '1d':
            return age > timedelta(days=1)
        elif interval == '1h':
            return age > timedelta(hours=1)
        elif interval in ['5m', '15m', '30m']:
            return age > timedelta(minutes=int(interval[:-1]))
        else:
            return age > timedelta(days=1)

    def stats(self) -> dict:
        """
        Cache statistics.
        """
        files = list(self.cache_dir.glob('*.parquet'))
        total_size = sum(f.stat().st_size for f in files) / (1024 * 1024)  # MB

        if files:
            oldest = min(f.stat().st_mtime for f in files)
            oldest_date = datetime.fromtimestamp(oldest).strftime('%Y-%m-%d')
        else:
            oldest_date = None

        return {
            'size_mb': round(total_size, 2),
            'num_files': len(files),
            'oldest': oldest_date
        }

    def clear(self, symbol: Optional[str] = None, older_than_days: Optional[int] = None):
        """
        Clear cache.
        """
        files = list(self.cache_dir.glob('*.parquet'))

        for f in files:
            should_delete = True

            if symbol and not f.name.startswith(symbol):
                should_delete = False

            if older_than_days:
                age = datetime.now() - datetime.fromtimestamp(f.stat().st_mtime)
                if age < timedelta(days=older_than_days):
                    should_delete = False

            if should_delete:
                f.unlink()
                print(f"Deleted: {f.name}")
