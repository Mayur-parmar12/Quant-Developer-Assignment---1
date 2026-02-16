import yfinance as yf
import pandas as pd

# Choose instrument (you can change later)
symbol = "BTC-USD"

print("Downloading data...")

# Download last 6 months daily data
df = yf.download(symbol, period="6mo", interval="1d")

# Basic cleaning
df = df.dropna()
df = df.reset_index()

# Save cleaned data
df.to_csv("data/ohlc_clean.csv", index=False)

print("Data saved successfully to data/ohlc_clean.csv")
print("Total rows:", len(df))
print("Start date:", df["Date"].iloc[0])
print("End date:", df["Date"].iloc[-1])
