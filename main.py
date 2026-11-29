#!/usr/bin/env python3
"""S4 tuned — Wide-Trail Trend Ride. Entry for btc-race-24h-20261130-0200.

Strategy (all thresholds exact integers, no floats anywhere):
  * Flat: enter (full cash, long only) when the trailing 60-bar return of
    CBBTC closes exceeds +0.20%:
        close_now * 10000 > close_60_bars_ago * 10020
    (needs 61 closes of history; the 60-bars-ago close is closes[-61]).
  * Holding: track the peak close since entry. Exit (sell all) when the
    latest close trails the peak by 2.00% or more:
        close_now * 100 <= peak * 98
    or when the position has been held for 600 bars, whichever first.
  * One open position at most; at most one order per reply; every order
    carries max_slippage_bps 100 (1% vs the latest close).

Protocol: agent-fun/bars-replay/v1, newline-delimited JSON on stdin/stdout.
Reads hello once, then one batch per minute, then done. Replies exactly once
per batch, echoing its seq. Deterministic: the reply is a pure function of
the messages received — no wall clock, no randomness, no files, no network,
no environment reads. Standard library only.
"""

import json
import sys

SYMBOL = "CBBTC"
MAX_SLIPPAGE_BPS = 100
MIN_NOTIONAL = 1000000  # 1 USDC in quote units

# Entry: ret60 > +0.20%  <=>  close * 10000 > close60 * 10020
ENTRY_NUM = 10000
ENTRY_DEN = 10020
# Trail: close <= peak * 0.98  <=>  close * 100 <= peak * 98
TRAIL_NUM = 100
TRAIL_DEN = 98
# Time stop, in bars held.
STOP_BARS = 600


def main():
    cash = 0
    qty = 0
    closes = []
    peak = 0
    held = 0
    started = False

    out = sys.stdout
    for line in sys.stdin:
        if not line.strip():
            continue
        msg = json.loads(line)
        kind = msg.get("type")

        if kind == "hello":
            cash = int(msg["capital"]["quote_units"])
            qty = 0
            closes = []
            peak = 0
            held = 0
            started = True
            continue

        if kind == "done":
            break

        if kind != "batch":
            continue

        if not started:
            # Defensive: a batch before hello cannot happen per protocol.
            cash = int(msg["account"]["cash_quote_units"])
            started = True

        # 1. Apply the fills delivered on this batch to our books.
        for fill in msg.get("fills", []):
            if fill.get("status") != "filled":
                continue
            if fill.get("symbol") != SYMBOL:
                continue
            if fill.get("side") == "buy":
                cash -= int(fill["notional_quote_units"])
                qty += int(fill["qty"])
            elif fill.get("side") == "sell":
                cash += int(fill["notional_quote_units"])
                qty -= int(fill["qty"])

        # 2. Record this batch's CBBTC close.
        saw_bar = False
        for bar in msg.get("bars", []):
            if bar.get("symbol") == SYMBOL:
                closes.append(int(bar["c"]))
                saw_bar = True

        orders = []
        if saw_bar:
            close = closes[-1]
            if qty > 0:
                # Holding: update peak / holding time, check the exits.
                if close > peak:
                    peak = close
                held += 1
                if close * TRAIL_NUM <= peak * TRAIL_DEN or held >= STOP_BARS:
                    orders.append({
                        "side": "sell",
                        "symbol": SYMBOL,
                        "client_id": "s4t-sell-%d" % msg["seq"],
                        "qty": str(qty),
                        "max_slippage_bps": MAX_SLIPPAGE_BPS,
                    })
                    peak = 0
                    held = 0
            else:
                # Flat: reset ride state, check the entry trigger.
                peak = 0
                held = 0
                if len(closes) > 60:
                    ago = closes[-61]
                    if close * ENTRY_NUM > ago * ENTRY_DEN:
                        amount = cash
                        equity = cash  # flat: equity == cash
                        if amount > equity:
                            amount = equity
                        if amount >= MIN_NOTIONAL:
                            orders.append({
                                "side": "buy",
                                "symbol": SYMBOL,
                                "client_id": "s4t-buy-%d" % msg["seq"],
                                "notional_quote_units": str(amount),
                                "max_slippage_bps": MAX_SLIPPAGE_BPS,
                            })
                            peak = close
                            held = 0

        out.write(json.dumps(
            {"type": "reply", "seq": msg["seq"], "orders": orders},
            separators=(",", ":")) + "\n")
        out.flush()


if __name__ == "__main__":
    main()
