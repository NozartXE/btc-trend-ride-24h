# PROOF — S4 tuned, built entry (step b)

Built 2026-11-30 ~06:15 WIB, in `entry/` (`main.py` + `README.md` + `LICENSE`).
`main.py` was written fresh in this session: exact-integer arithmetic, stdlib
only, no network / wall clock / files / randomness. The scratch measurement
code (`scratch/`) was used for measurement only; no line of it was copied
into the entry.

## Dev grade (faithful subprocess driver, `grade/driver.py`)

Two executions on the full 1,440-bar dev window, run 2026-11-30 ~06:15 WIB:

| | Run 1 | Run 2 |
|---|---|---|
| Net PnL | +$8.846869 | +$8.846869 |
| Trades | 4 | 4 |
| Fees | $1.592623 | $1.592623 |
| Max DD | 2.675% | 2.675% |
| Rejected orders | 0 | 0 |
| Action-log sha256 | `4cfd90e9…66decd` | `4cfd90e9…66decd` |

Full hash: `4cfd90e97dd57cfcdd8321c719fc1db9408c8957809e3a8c8002581e4466decd`.
Full metrics in `dev-grade.json`.

- **Determinism: PASS** — byte-identical action logs across the two runs
  (identical sha256, identical full metrics dicts).
- **Dev gate: PASS** — +$8.846869 > $0. The exact-integer port reproduces the
  scratch float verification (+$8.8469, 4 trades) to the quote unit, so the
  port changed no trade.
- **Race guardrails: PASS** — 4 trades (≥1), max DD 2.675% (≤25%).

## Build decisions (measured in `scratch/stepb-measure.json`, step b)

- Three-way choice on the 11-23 window's 6 non-overlapping 240-bar blocks:
  tuned 2/6 positive, block sum −$12.81, median −$2.57; midpoint 2/6,
  −$14.59, −$2.57; base 2/6, −$17.94, −$3.71. Tuned wins every block metric
  and both full windows (dev +$8.85, 11-23 +$22.38). Built tuned as-is.
- Size: full beats 60% on absolute PnL on both full windows (dev +$8.85 vs
  +$6.90; 11-23 +$22.38 vs +$15.28). 60% wins only on truncated-block
  robustness (3/6 vs 2/6, sum −$4.34 vs −$12.81). Race ranks absolute PnL;
  DD is 9× below the guardrail. Built full size.
- $5 daily loss cap: **rejected by measurement** — dev −$7.82 (2 trades),
  fails the gate; it kills the ride that makes the money.
- S2 ±0.35% guard band: **rejected by measurement** — dev −$11.55 (gap 3),
  −$9.73 (gap 5); with the cap, dev −$6.20 and 11-23 −$8.60. No
  dev-positive S2 variant exists; no fallback.

## Honest estimate

Dev +$8.85 clears the gate but is NOT evidence of a top-50 race outcome:
4 trades, 1/6 dev blocks positive, 2/6 11-23 blocks positive, negative on
the 4h window (−$13.69). The block verdict the step-(a) panel asked for
(positive on at least half the blocks) was NOT met by any plateau point —
tuned still wins the three-way comparison, so it is built, but the race PnL
on the unseen window remains a coin flip between roughly +$20ish (trending
window) and −$13ish (choppy window).
