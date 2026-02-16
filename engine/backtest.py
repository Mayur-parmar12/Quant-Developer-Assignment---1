import numpy as np
import pandas as pd

def run_backtest(df, start_equity=100000):

    try:
        if df is None or df.empty:
            raise ValueError("Input DataFrame is empty.")

        if "Close" not in df.columns:
            raise ValueError("Column 'Close' missing from DataFrame.")

        if "position" not in df.columns:
            raise ValueError("Column 'position' missing from DataFrame.")

        df = df.copy()

        # =========================
        # 🔹 RETURN CALCULATION
        # =========================
        df["returns"] = df["Close"].pct_change()

        transaction_cost = 0.001
        risk_allocation = 0.5

        df["trade"] = df["position"].diff().abs()

        df["strategy_returns"] = (
            df["position"].shift(1)
            * df["returns"]
            * risk_allocation
            - df["trade"] * transaction_cost
        )

        df["equity"] = (1 + df["strategy_returns"]).cumprod() * start_equity

        # =========================
        # 🔹 TRADE LOG GENERATION
        # =========================
        trades = []
        current_trade = None

        for i in range(1, len(df)):

            prev_pos = df["position"].iloc[i - 1]
            curr_pos = df["position"].iloc[i]

            if prev_pos != curr_pos:

                if current_trade is not None:
                    current_trade["exit_dt"] = df.index[i]
                    current_trade["exit_price"] = df["Close"].iloc[i]

                    direction = 1 if current_trade["side"] == "BUY" else -1

                    current_trade["pnl"] = (
                        (current_trade["exit_price"] - current_trade["entry_price"])
                        * direction
                        * risk_allocation
                    )

                    current_trade["bars_held"] = i - df.index.get_loc(current_trade["entry_dt"])

                    trades.append(current_trade)
                    current_trade = None

                if curr_pos != 0:
                    current_trade = {
                        "entry_dt": df.index[i],
                        "entry_price": df["Close"].iloc[i],
                        "qty": 1,
                        "side": "BUY" if curr_pos == 1 else "SELL",
                        "strategy_used": "mean_reversion",
                        "regime": "volatile"
                    }

        # Close last trade
        if current_trade is not None:
            current_trade["exit_dt"] = df.index[-1]
            current_trade["exit_price"] = df["Close"].iloc[-1]

            direction = 1 if current_trade["side"] == "BUY" else -1

            current_trade["pnl"] = (
                (current_trade["exit_price"] - current_trade["entry_price"])
                * direction
                * risk_allocation
            )

            current_trade["bars_held"] = len(df) - df.index.get_loc(current_trade["entry_dt"])

            trades.append(current_trade)

        orders_df = pd.DataFrame(trades)

        if not orders_df.empty:
            orders_df = orders_df.sort_values("entry_dt")
            orders_df.to_excel("orders.xlsx", index=False)
            print("Orders file generated. Number of trades:", len(orders_df))
        else:
            print("No trades generated.")

        # =========================
        # 🔹 PERFORMANCE METRICS
        # =========================
        total_return = (df["equity"].iloc[-1] / start_equity - 1) * 100

        rolling_max = df["equity"].cummax()
        drawdown = df["equity"] / rolling_max - 1
        max_drawdown = drawdown.min() * 100

        if df["strategy_returns"].std() == 0:
            sharpe = 0
        else:
            sharpe = np.sqrt(252) * df["strategy_returns"].mean() / df["strategy_returns"].std()

        return {
            "Total Return %": round(total_return, 2),
            "Max Drawdown %": round(max_drawdown, 2),
            "Sharpe Ratio": round(float(sharpe), 2)
        }

    except Exception as e:
        print("Error in backtest:", str(e))
        return None
