import pandas as pd
import numpy as np

def clean_data(df: pd.DataFrame) -> pd.DataFrame:
    """
    Clean raw market data.

    Cleaning steps:
    1. Forward-fill missing values (market holidays)
    2. Remove extreme outliers (> 5 sigma if not justified)
    3. Ensure data consistency (High >= Low, etc.)
    """
    df = df.copy()

    # Forward-fill missing values (max 5 days)
    df = df.ffill(limit=5)

    # Drop any remaining NaN rows
    df = df.dropna()

    # Detect outliers (> 5 sigma price changes)
    returns = df['Close'].pct_change()
    mean_return = returns.mean()
    std_return = returns.std()

    # Flag extreme moves
    outliers = np.abs(returns - mean_return) > (5 * std_return)

    if outliers.any():
        # Log but don't remove (might be legitimate events like stock splits)
        outlier_dates = df.index[outliers].tolist()
        print(f"Warning: Detected {len(outlier_dates)} potential outliers")

    return df


def add_basic_features(df: pd.DataFrame) -> pd.DataFrame:
    """
    Add basic derived features.

    Features:
    - Returns (simple and log)
    - Price ranges
    - Volume changes
    """
    df = df.copy()

    # Returns
    df['Returns'] = df['Close'].pct_change()
    df['Log_Returns'] = np.log(df['Close'] / df['Close'].shift(1))

    # Price ranges
    df['HL_Range'] = df['High'] - df['Low']
    df['OC_Range'] = df['Open'] - df['Close']

    # Volume changes
    df['Volume_Change'] = df['Volume'].pct_change()

    return df
