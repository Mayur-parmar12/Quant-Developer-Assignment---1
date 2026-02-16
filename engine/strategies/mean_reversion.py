import pandas as pd
import numpy as np

def generate_signals(df):
    df = df.copy()

    df["ma"] = df["Close"].rolling(20).mean()
    df["std"] = df["Close"].rolling(20).std()

    df["upper_band"] = df["ma"] + 2 * df["std"]
    df["lower_band"] = df["ma"] - 2 * df["std"]

    df["signal"] = 0

    df.loc[df["Close"] < df["lower_band"], "signal"] = 1   # BUY
    df.loc[df["Close"] > df["upper_band"], "signal"] = -1  # SELL

    df["position"] = df["signal"]
    df["position"] = df["position"].replace(0, pd.NA)
    df["position"] = df["position"].ffill()
    df["position"] = df["position"].fillna(0)

   

    return df
