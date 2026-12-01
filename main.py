"""cbBTC scalp-race bot: sliced core position plus periodic slice trim/rebuy.

Design (all amounts in quote units, USDC with 6 decimals):
- Build a core long position in slices of 110 USDC, one buy per bar, until the
  position is worth about 900 USDC at the latest close. Slicing keeps each
  fill's price impact near 1-2 bps instead of the ~14 bps a single 990 USDC
  buy would pay against the pool depth seen on the dev window.
- After that, every 20 bars sell one 110 USDC slice and rebuy it on the next
  bar. The pair keeps the bot over the race's 20-trade bar (31 trades in a
  240-bar window, so a few pairs lost to missing bars still leave it above
  the bar) at a cost of about 15 bps of one small slice per round trip,
  while the core stays invested.
- The rebuy is decided only when the cash from the sell has actually landed
  (cash >= one slice). If the sell was rejected, no rebuy is attempted and the
  next scheduled trim simply tries again.
"""

import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "vendor"))

import makefun_bars  # noqa: E402

SLICE_QUOTE_UNITS = 110_000_000  # 110 USDC, just above the 100 USDC minimum buy
ENTRY_TARGET_QUOTE_UNITS = 900_000_000  # stop adding slices near a 990 USDC core
CHURN_EVERY_BARS = 20
MAX_SLIPPAGE_BPS = 1000

_state = {"rebuy_pending": False}


def _buy(symbol):
    return {"side": "buy", "symbol": symbol,
            "notional_quote_units": SLICE_QUOTE_UNITS,
            "max_slippage_bps": MAX_SLIPPAGE_BPS}


def on_batch(state, batch):
    if state.warming_up:
        return []
    symbol = next(iter(state.symbols))
    close = state.close(symbol)
    if close is None:
        return []
    holding = state.positions.get(symbol)
    held_qty = holding.qty if holding else 0
    held_value = state.value(symbol, held_qty) if held_qty else 0

    # Rebuy the slice sold on the previous bar, but only from landed proceeds:
    # with the core fully built the free cash is below one slice, so a filled
    # sell is exactly what makes this buy affordable.
    if _state["rebuy_pending"]:
        _state["rebuy_pending"] = False
        if state.cash >= SLICE_QUOTE_UNITS:
            return [_buy(symbol)]
        # The sell did not fill; fall through with the position still intact.

    # Entry phase: one slice per bar until the core reaches its target value.
    if held_value < ENTRY_TARGET_QUOTE_UNITS and state.cash >= SLICE_QUOTE_UNITS:
        return [_buy(symbol)]

    # Churn: trim one slice on schedule; the rebuy follows on the next bar.
    if held_qty and state.seq > 0 and state.seq % CHURN_EVERY_BARS == 0:
        info = state.symbols[symbol]
        # qty whose value at the latest close is one slice, in qty units:
        # value = qty * close * 10**quote_scale // 10**(qty_scale + price_scale)
        qty = (SLICE_QUOTE_UNITS * 10 ** (info["qty_scale"] + info["price_scale"])
               // (close * 10 ** state.hello["capital"]["quote_scale"]))
        if 0 < qty < held_qty:
            _state["rebuy_pending"] = True
            return [{"side": "sell", "symbol": symbol, "qty": qty,
                     "max_slippage_bps": MAX_SLIPPAGE_BPS}]
    return []


if __name__ == "__main__":
    makefun_bars.run(on_batch)
