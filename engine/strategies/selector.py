def select_strategy(regime):
    if regime == "volatile":
        return "mean_reversion"

    elif regime == "trending":
        return "trend_following"

    else:
        return "no_trade"
