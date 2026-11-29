# S4 tuned — Wide-Trail Trend Ride

Entry for **btc-race-24h-20261130-0200** (make.fun, 24h BTC race, $100 prize,
50 paid places, free entry). One file, `main.py`, Python 3.13 standard library
only, exact-integer arithmetic throughout, deterministic.

## Strategy

Long-only trend ride on CBBTC/USDC, 1-minute bars, $1,000 starting cash.

- **Entry (flat only):** buy with the full cash balance when the trailing
  60-bar close-to-close return exceeds **+0.20%**:
  `close_now * 10000 > close_60_bars_ago * 10020`.
- **Exit (holding only):** sell the whole position when the latest close
  trails the peak close since entry by **2.00%** or more
  (`close_now * 100 <= peak * 98`), or when the position has been held for
  **600 bars**, whichever comes first.
- At most one open position, at most one order per reply, every order with
  `max_slippage_bps` 100 (1% vs the latest close).

No network, no wall clock, no files outside the repo, no randomness. The
reply to each batch is a pure function of the messages received, so two
executions on the same data produce byte-identical action logs.

## Measured results (faithful local driver, `grade/driver.py`)

| Window | Net PnL | Trades | Fees | Max DD |
|---|---|---|---|---|
| Dev (2026-11-29 21:49 → 2026-11-30 21:48 UTC, 1,440 bars) | **+$8.85** | 4 | $1.59 | 2.68% |
| 11-23 window (+3.64% rising, 1,440 bars) | +$22.38 | 5 | — | 2.01% |
| 4h window (+1.05%, 240 bars) | −$13.69 | 5 | — | — |

Dev gate: **PASS** (net PnL > $0). Race guardrails: ≥1 trade (4) and max DD
≤25% (2.68%) — both hold with wide margin.

## Why this point, not a neighbour

The (entry, trail) sweep is a flat plateau: 10 of 12 entry×trail points are
dev-positive (+$6.27…+$8.85). The tuned point was picked over the plateau
midpoint (+0.225%/−1.75%, dev +$6.97) and the base point (+0.25%/−1.50%,
dev +$6.27) on the second window's non-overlapping 240-bar blocks — tuned
wins on every block metric (2/6 positive, block sum −$12.81, median −$2.57)
and on both full windows — without flipping the dev sign. Full size beats
60% size on absolute PnL on both full windows (dev +$8.85 vs +$6.90,
11-23 +$22.38 vs +$15.28); the race is ranked by absolute PnL and max DD is
9× below the guardrail, so full size is built. Claude's unmeasured proposals
were measured and **rejected**: a $5 daily loss cap flips dev to −$7.82
(it kills the ride that makes the money), and the S2 ±0.35% guard-band
fallback stays dev-negative (−$11.55 gap 3, −$9.73 gap 5) — no dev-positive
S2 variant exists.

## Honest estimate

Dev +$8.85 clears the gate but is **not** evidence of a top-50 race outcome:
4 trades decide everything, only 1 of 6 dev blocks is positive, and the
entry is negative on the 4h window. If the unseen race window trends like
11-23 it can print +$20ish; if it chops like the 4h window it can print
−$13ish. Prize probability is unquantified.

## Grade locally

```sh
python3 grade/driver.py entry/
```

Runs the bot twice through the full dev window and prints net PnL, trades,
fees, max drawdown and the action-log sha256. The two runs must agree
byte-for-byte (see `proof/`).
