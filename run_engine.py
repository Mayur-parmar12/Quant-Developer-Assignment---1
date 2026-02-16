import json
import pandas as pd
from engine.regimes.logic import detect_regime
from engine.strategies.selector import select_strategy
from engine.strategies.mean_reversion import generate_signals
from engine.backtest import run_backtest

# Load config
with open("configs/engine.json") as f:
    config = json.load(f)

# Load data
df = pd.read_csv(config["data_file"])

# Clean data
df = df[df["Date"].notna()]
df["Date"] = pd.to_datetime(df["Date"], errors="coerce")

numeric_cols = ["Open", "High", "Low", "Close", "Volume"]
for col in numeric_cols:
    df[col] = pd.to_numeric(df[col], errors="coerce")

df = df.dropna(subset=["Close"])

# 1️⃣ Detect regime
regime = detect_regime(df, config["regime_classifier"])

# 2️⃣ Select strategy  ← THIS MUST EXIST
strategy = select_strategy(regime)

# 3️⃣ Run strategy + backtest
if strategy == "mean_reversion":
    df = generate_signals(df)
    results = run_backtest(df, config["start_equity"])
else:
    results = "No backtest run"

# 4️⃣ Print results
print("Detected Regime:", regime)
print("Selected Strategy:", strategy)
print("Backtest Results:", results)




