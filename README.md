# Stock Trading Agents

A paper trading system for US stocks, run by a group of agents. Three desks (day, swing, long-term) each have a researcher and a trader. A challenger argues against every trade, a manager grades the results, and a training lab evolves the models behind each desk.

It trades on an [Alpaca](https://alpaca.markets) paper account, so no real money.

## How a trade happens

1. The researcher ranks stocks from price data, news and SEC filings, and writes a brief.
2. The trader scores it with the desk's model and sizes it under fixed risk limits.
3. The challenger makes the case for and against, then approves, shrinks or rejects it.
4. The order goes out as a bracket, so the stop-loss sits at the broker even if the PC crashes.
5. When it closes, the manager grades it against the S&P 500 and writes down a lesson for next time.

LLMs only filter trades. If every provider is down, the desks keep going on the numbers.

## Training

Each desk runs a small neural network plus its trade rules. A population of 32 is replayed over market history, and the best ones breed and mutate. A new model only goes live if it also wins on recent data it never trained on, and it starts at half size.

If live results fall behind the backtest, the desk's size is cut. If vetoed stocks do better than the bought ones, the LLM loses its veto.

## The Studio

`http://localhost:8765` shows the agents walking around an office, along with positions, debates, training history and reports. You can click one and ask what it's doing.

## Run it

Windows, Python 3.11+. Copy `.env.example` to `.env` and add your Alpaca paper keys. Free LLM keys (Groq, Gemini, Mistral) are optional.

```
./setup.ps1
./start.ps1
./studio.ps1
./status.ps1
./stop.ps1
```

Creating a file named `STOP_TRADING` blocks all new buys. To run it on a server, see [deploy/CLOUD.md](deploy/CLOUD.md).

## Code

| | |
|---|---|
| `trader/agents/` | Researchers, traders, challenger, manager, lab |
| `trader/evolution.py`, `brain.py` | Neuroevolution and the models |
| `trader/risk.py` | Hard limits |
| `trader/llm.py` | Falls back between LLM providers |
| `studio/` | Web interface |

## Limits

The stock list is today's S&P 500, so backtests have survivorship bias, and paper fills are kinder than real ones. Every report compares against just holding SPY. This isn't financial advice.
