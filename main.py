import yfinance as yf
import pandas as pd
import numpy as np

import matplotlib.pyplot as plt
import matplotlib.patches as mpatches


tickers = ["EURUSD=X", "GBPUSD=X", "AUDUSD=X", "NZDUSD=X"]
stdWindow = 21
corrWindow = 21
percentileWindow = 252
lowerPercentileVal = 25
upperPercentileVal = 75


def FetchData(tickers):
    global stdWindow
    d = yf.download(tickers, start="2023-01-01")
    for t in tickers:
        d["Log Price", t] = np.log(d["Close", t])
        d["Volatility", t] = d["Log Price", t].rolling(stdWindow).std()
    d.to_csv(f"Data.csv")
    return d

pairs = []

categories = {}

for ticker1 in tickers:
    categories[ticker1] = []

    for ticker2 in tickers:
        if not (ticker2, ticker1) in pairs and ticker1 != ticker2:
            _ = ticker1, ticker2
            pairs.append(_)

print(pairs)

if "__main__" == __name__:


    data = FetchData(tickers)
    fig, axs = plt.subplots(len(tickers), 1, figsize=(12, 8), sharex=True)


    for i in range(len(tickers)):
        ticker = tickers[i]
        ax = axs[i]
        fixedTickerName = ticker.replace('=X', '')

        logRets = data["Log Price", ticker].pct_change()
        volatility = data["Volatility", ticker].copy()

        lowerPercentile = volatility.rolling(percentileWindow).apply(lambda x: np.percentile(x, lowerPercentileVal))
        upperPercentile = volatility.rolling(percentileWindow).apply(lambda x: np.percentile(x, upperPercentileVal))

        category = []
        for i in range(len(volatility.index)):
            if volatility[i] <= lowerPercentile[i]:
                category.append(0) # Low
            elif volatility[i] >= upperPercentile[i]:
                category.append(2) # High
            elif volatility[i] >= lowerPercentile[i] and volatility[i] <= upperPercentile[i]:
                category.append(1) # Normal
            else:
                category.append(-1) # Nothing

        category = pd.Series(category, index=volatility.index)
        # Plot low volatility
        ax.plot(volatility, color="black")

        for i in range(len(volatility) - 1):
            if category.iloc[i] == 0:
                ax.axvspan(volatility.index[i], volatility.index[i + 1],
                            color="green", alpha=0.15)
            elif category.iloc[i] == 1:
                ax.axvspan(volatility.index[i], volatility.index[i + 1],
                            color="yellow", alpha=0.15)
            elif category.iloc[i] == 2:  # High
                ax.axvspan(volatility.index[i], volatility.index[i + 1],
                            color="red", alpha=0.15)

        lowLabel = mpatches.Patch(color="green", alpha=0.4, label=f"{fixedTickerName} Low Volatility <{lowerPercentileVal}%")
        normalLabel = mpatches.Patch(color="yellow", alpha=0.4, label=f"{fixedTickerName} Normal Volatility")
        highLabel = mpatches.Patch(color="red", alpha=0.4, label=f"{fixedTickerName} High Volatility >{upperPercentileVal}%")

        ax.legend(
            handles=[lowLabel, normalLabel, highLabel],
            loc="lower left",
            fontsize=6,
            frameon=True,
            framealpha=0.6,
            labelspacing=0.2,
            handlelength=1.2,
            handleheight=0.6,
            borderpad=0.2,
        )
        ax.set_title(f"{fixedTickerName} Volatility Regimes")

        categories[ticker] = category

    plt.show()
