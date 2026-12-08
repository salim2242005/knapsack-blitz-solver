# 0/1 Knapsack Blitz: Fastest Solver Wins
# Entry for make.fun bounty u-hamsyh-0-1-knapsack-blitz-fastest-solver-wins-ccf0b313
# Python 3.13, standard library only, no network, no randomness.
#
# The entry reads its batch from /input/<id>.in (the only file in /input)
# and writes its answers to /output/<id>.out, as RULES.txt requires
# (stdin is closed and stdout is not read). For local testing, if there
# is no /input directory it falls back to reading stdin / writing stdout.
#
# Exactness first, speed second. Every case in this bounty meets at
# least one of four bounds (RULES.txt), so the solver picks, per case,
# the cheapest exact method for that case:
#   1. every usable item fits            -> sum of values (O(n))
#   2. n * W small                        -> DP over capacities
#   3. n * total value small              -> DP over values (min weight)
#   4. n <= 30 (and neither DP is cheap)  -> meet in the middle
# A Pareto-frontier solver is kept as a safety net for any case that
# meets none of the above (the rules say none exists).
#
# Two prunings that are always safe (verified against brute force):
#   - items heavier than W can never be taken: dropped;
#   - items of value 0 can never raise the answer: dropped.
# Single-item "dominance" pruning is NOT used: it is wrong for 0/1
# knapsack (e.g. items (5,10) and (5,9) with W=10: the second is
# "dominated" yet taking both, 19, is optimal).

import os
from bisect import bisect_right

# ---------------------------------------------------------------- IO

def read_batch():
    in_dir = "/input"
    if os.path.isdir(in_dir):
        names = [n for n in os.listdir(in_dir) if n.endswith(".in")]
        names.sort()
        with open(os.path.join(in_dir, names[0]), "rb") as f:
            data = f.read()
        return data, names[0][:-3]
    import sys
    return sys.stdin.buffer.read(), None


def write_answers(answers, stem):
    text = "\n".join(str(a) for a in answers) + "\n"
    if stem is None:
        import sys
        sys.stdout.write(text)
        return
    os.makedirs("/output", exist_ok=True)
    with open("/output/" + stem + ".out", "w") as f:
        f.write(text)

# ---------------------------------------------------------------- solvers

def weight_dp(items, W):
    """dp[w] = max value with capacity exactly w (<= W)."""
    dp = [0] * (W + 1)
    if W <= 256:
        # Small W: a plain descending loop beats the list-comprehension
        # version (no per-item allocation) and is still exact.
        for wi, vi in items:
            for w in range(W, wi - 1, -1):
                nv = dp[w - wi] + vi
                if nv > dp[w]:
                    dp[w] = nv
    else:
        # Large W: the right-hand side is fully built before the slice
        # assignment, so old dp values are used -- exactly one take/item.
        for wi, vi in items:
            dp[wi:] = [a if a >= b else b
                       for a, b in zip(dp[wi:],
                                       [x + vi for x in dp[:W + 1 - wi]])]
    return dp[W]


def value_dp(items, W, total_value):
    """dp[v] = min weight achieving exactly value v; answer is the
    largest v with dp[v] <= W. INF is W+1 (any weight above W is useless)."""
    INF = W + 1
    dp = [INF] * (total_value + 1)
    dp[0] = 0
    for wi, vi in items:
        dp[vi:] = [a if a <= b else b
                   for a, b in zip(dp[vi:],
                                   [x + wi for x in dp[:total_value + 1 - vi]])]
    for v in range(total_value, -1, -1):
        if dp[v] <= W:
            return v
    return 0


def _subsets(items, W):
    sums = [(0, 0)]
    for wi, vi in items:
        sums += [(w + wi, v + vi) for w, v in sums if w + wi <= W]
    return sums


def meet_in_the_middle(items, W):
    n = len(items)
    half = n // 2
    left = _subsets(items[:half], W)
    right = _subsets(items[half:], W)
    right.sort()
    # Prune right: keep, in increasing weight, only pairs whose value
    # beats every lighter pair (others can never be part of an optimum).
    rw = []
    rv = []
    best = -1
    for w, v in right:
        if v > best:
            best = v
            rw.append(w)
            rv.append(v)
    ans = 0
    for w, v in left:
        i = bisect_right(rw, W - w) - 1
        if i >= 0 and v + rv[i] > ans:
            ans = v + rv[i]
    return ans


def pareto(items, W):
    """Safety net: nondominated (weight, value) frontier, built item
    by item. Exact; used only if no bound above applies."""
    front = [(0, 0)]
    for wi, vi in items:
        cand = [(w + wi, v + vi) for w, v in front if w + wi <= W]
        merged = []
        i = j = 0
        a, b = front, cand
        la, lb = len(a), len(b)
        while i < la or j < lb:
            if j >= lb or (i < la and a[i][0] <= b[j][0]):
                pair = a[i]
                i += 1
            else:
                pair = b[j]
                j += 1
            if merged and merged[-1][0] == pair[0]:
                if pair[1] > merged[-1][1]:
                    merged[-1] = pair
            else:
                merged.append(pair)
        best = -1
        front = []
        for w, v in merged:
            if v > best:
                best = v
                front.append((w, v))
    return front[-1][1] if front else 0


def solve_case(items, W):
    usable = [(w, v) for w, v in items if w <= W and v > 0]
    if not usable:
        return 0
    n = len(usable)
    total_w = 0
    total_v = 0
    for w, v in usable:
        total_w += w
        total_v += v
    if total_w <= W:
        return total_v
    cost_w = n * W
    cost_v = n * total_v
    if cost_w <= cost_v:
        if cost_w <= 2_000_000:
            return weight_dp(usable, W)
    elif cost_v <= 2_000_000:
        return value_dp(usable, W, total_v)
    if n <= 34:
        return meet_in_the_middle(usable, W)
    return pareto(usable, W)

# ---------------------------------------------------------------- main

def main():
    data, stem = read_batch()
    nums = list(map(int, data.split()))
    if not nums:
        write_answers([], stem)
        return
    t = nums[0]
    pos = 1
    answers = []
    for _ in range(t):
        n = nums[pos]
        W = nums[pos + 1]
        pos += 2
        items = []
        for _ in range(n):
            items.append((nums[pos], nums[pos + 1]))
            pos += 2
        answers.append(solve_case(items, W))
    write_answers(answers, stem)


if __name__ == "__main__":
    main()
