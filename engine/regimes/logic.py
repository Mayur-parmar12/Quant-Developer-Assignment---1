import pandas as pd
import numpy as np


def calculate_atr(df, window=14):
    """
    Simple ATR calculation
    """
    high_low = df["High"] - df["Low"]
    high_close = np.abs(df["High"] - df["Close"].shift())
    low_close = np.abs(df["Low"] - df["Close"].shift())

    tr = pd.concat([high_low, high_close, low_close], axis=1).max(axis=1)

    atr = tr.rolling(window=window).mean()
    return atr


def detect_regime(df, config):
    """
    Detect regime using:
    - Moving Average
    - ATR percentile
    """

    df = df.copy()

    ma_window = config["trend_ma"]
    atr_window = config["atr_window"]

    # Moving Average
    df["ma"] = df["Close"].rolling(ma_window).mean()

    # ATR
    df["atr"] = calculate_atr(df, window=atr_window)

    # Drop early NaN rows
    df = df.dropna()

    latest = df.iloc[-1]

    atr_series = df["atr"]

    high_vol_threshold = atr_series.quantile(0.7)
    low_vol_threshold = atr_series.quantile(0.3)

    # Volatility regimes
    if latest["atr"] > high_vol_threshold:
        return "volatile"

    if latest["atr"] < low_vol_threshold:
        return "low_vol"

    # Trend regime
    if latest["Close"] > latest["ma"]:
        return "trend"

    # Otherwise
    return "range"
