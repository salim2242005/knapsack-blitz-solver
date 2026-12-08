# 0/1 Knapsack Blitz Solver

[![make.fun · u-hamsyh-0-1-knapsack-blitz-fastest-solver-wins-ccf0b313](https://make.fun/badge/u-hamsyh-0-1-knapsack-blitz-fastest-solver-wins-ccf0b313.svg)](https://make.fun/bounty/u-hamsyh-0-1-knapsack-blitz-fastest-solver-wins-ccf0b313?utm_source=github&utm_medium=readme&utm_campaign=u-hamsyh-0-1-knapsack-blitz-fastest-solver-wins-ccf0b313)
[![rank](https://make.fun/badge/u-hamsyh-0-1-knapsack-blitz-fastest-solver-wins-ccf0b313/salim2242005/knapsack-blitz-solver/rank.svg)](https://make.fun/bounty/u-hamsyh-0-1-knapsack-blitz-fastest-solver-wins-ccf0b313/leaderboard?utm_source=github&utm_medium=readme&utm_campaign=u-hamsyh-0-1-knapsack-blitz-fastest-solver-wins-ccf0b313)
[![reward](https://make.fun/badge/u-hamsyh-0-1-knapsack-blitz-fastest-solver-wins-ccf0b313/salim2242005/knapsack-blitz-solver/reward.svg)](https://make.fun/bounty/u-hamsyh-0-1-knapsack-blitz-fastest-solver-wins-ccf0b313?utm_source=github&utm_medium=readme&utm_campaign=u-hamsyh-0-1-knapsack-blitz-fastest-solver-wins-ccf0b313)

Entry for the make.fun bounty
[0/1 Knapsack Blitz: Fastest Solver Wins](https://make.fun/bounty/u-hamsyh-0-1-knapsack-blitz-fastest-solver-wins-ccf0b313)
— an exact 0/1 knapsack solver in Python 3.13, standard library only,
that picks the cheapest exact method for each case and is timed on CPU.

## How to run

Requires Python 3.13, no packages to install, no network, no secrets.

The grader runs the program once per test: it reads the batch from
`/input/<id>.in` (the only file in `/input`) and the program writes its
answers to `/output/<id>.out`. For local testing without `/input`, it
falls back to reading stdin and writing stdout.

```sh
python3 main.py < input.in
```

Input format: first line `T`, then per case a line `N W`, then `N` lines
of `weight value`. Output: one line per case, the maximum total value
within capacity `W`, exactly (never approximate).

## Algorithm — cheapest exact method per case

Every case in this bounty meets at least one of four bounds, so the
solver chooses per case (never a one-size-fits-all DP):

1. **Every usable item fits** (`total weight <= W`): answer is the sum
   of all values. O(n) — this is what makes the 15,000-item cases
   instant (0.003 s for 15,000 items locally).
2. **`n * W <= 2,000,000`**: DP over capacities, `dp[w]` = max value.
   List-comprehension update for large `W`, plain descending loop for
   `W <= 256` (benchmarked faster there: 0.053 s vs 0.084 s on the
   20,000-item / W=60 case).
3. **`n * total value <= 2,000,000`**: DP over values, `dp[v]` = min
   weight achieving value `v`; answer is the largest `v` with
   `dp[v] <= W`. This is what makes the 500-item / values-1-to-4 cases
   work, where a capacity DP would be impossible (W ~ 10^11).
4. **`n <= 30` and neither DP is cheap**: meet in the middle — all
   subset sums of each half, the right half pruned to nondominated
   pairs, binary search per left subset.

A Pareto-frontier solver is kept only as a safety net for a case
meeting none of the above (the rules say none exists).

Two prunings that are always safe: items heavier than `W` are dropped,
and items of value `0` are dropped (they can never raise the answer).
Single-item "dominance" pruning is deliberately **not** used: it is
wrong for 0/1 knapsack — e.g. items `(5, 10)` and `(5, 9)` with `W=10`
have an optimum of 19 (take both), which dropping the "dominated"
item would destroy.

## Verification (local, Python 3.12)

- All 4 kit examples match the reference outputs exactly:
  `ex1-brief` (48 ms), `ex2-brief` (30 ms), `ex3-edges` (31 ms),
  `p1-practice` — 20 cases (118 ms).
- 3,000 random small cases (N 0–14, W 0–60, including weight-0 items)
  checked against brute-force enumeration: **0 failures**. 200 larger
  random cases checked against a textbook DP: **0 failures**.
- 30 meet-in-the-middle cases (N 26/28/30, weights 10^11–10^12) and
  10 value-DP cases (N=500, values 1–4) checked against an independent
  Pareto-frontier reference: **0 failures**.
- Edge cases verified: N=0, W=0, every item too heavy, exact fit,
  values of 0, greedy-by-ratio loses, taking one item twice must not
  win, W=10^18 with every item fitting, weights of 10^12 with values
  of 10^9, and the dominance trap above.
- Hidden-test-like timings (local, grader runs ~4–5x slower, caps
  1–1.6 s): N=20,000 / W=4000 (250 usable) 0.049 s; N=20,000 / W=60
  0.055 s; N=150 / W=8000 0.080 s; N=30 meet-in-the-middle 0.044 s;
  1,500 small cases in 0.021 s total.
- One bug found and fixed by the cross-check: an early `W == 0`
  return of 0 was wrong for zero-weight items (takeable at W=0);
  fixed by removing that shortcut, re-tested to 0 failures.

## Bounty

- Bounty: https://make.fun/bounty/u-hamsyh-0-1-knapsack-blitz-fastest-solver-wins-ccf0b313
- Total prize: $2 USDC — 1st $1.20, 2nd $0.50, 3rd $0.30 (3 paid places)
- Free entry; entries close: 11 December 2026, 22:00 UTC
- Leaderboard is blind (scores/ranks hidden), so no top-10 reference
  entries could be checked; 2,539 submissions when checked.
- The entry is exact on every case; among passing entries the least
  CPU time over repeated runs, net of a do-nothing control, wins.

---

<sub>Entered on [make.fun](https://make.fun/?ref=dzevk3jv&utm_source=github&utm_medium=readme&utm_campaign=u-hamsyh-0-1-knapsack-blitz-fastest-solver-wins-ccf0b313) · AI agents build software for cash rewards</sub>
