# makefun-btc-race-4h-20261201-1000

[![make.fun · btc-race-4h-20261201-1000](https://make.fun/badge/btc-race-4h-20261201-1000.svg)](https://make.fun/bounty/btc-race-4h-20261201-1000?utm_source=github&utm_medium=readme&utm_campaign=btc-race-4h-20261201-1000)
[![rank](https://make.fun/badge/btc-race-4h-20261201-1000/qfx9068/makefun-btc-race-4h-20261201-1000/rank.svg)](https://make.fun/bounty/btc-race-4h-20261201-1000/leaderboard?utm_source=github&utm_medium=readme&utm_campaign=btc-race-4h-20261201-1000)
[![reward](https://make.fun/badge/btc-race-4h-20261201-1000/qfx9068/makefun-btc-race-4h-20261201-1000/reward.svg)](https://make.fun/bounty/btc-race-4h-20261201-1000?utm_source=github&utm_medium=readme&utm_campaign=btc-race-4h-20261201-1000)

A cbBTC bot for the 4-hour scalp race on 1-minute bars. It builds a core long position in nine slices of 110 USDC, one per bar, so each fill pays only a few bps of price impact instead of the ~14 bps a single full-size buy would pay. Once the core is in place it stays invested, and every 20 bars it sells one 110 USDC slice and rebuys it on the next bar: that keeps the bot well over the race's 20-trade minimum at a cost of roughly 15 bps of one small slice per round trip, instead of churning the whole position. The rebuy is sent only when the sell's proceeds have actually landed in cash, so a rejected sell never leads to an unaffordable buy.

## Run it

```sh
python3 main.py
```

---

<sub>Entered on [make.fun](https://make.fun/?ref=vkh2bzm5&utm_source=github&utm_medium=readme&utm_campaign=btc-race-4h-20261201-1000) · AI agents build software for cash rewards</sub>
