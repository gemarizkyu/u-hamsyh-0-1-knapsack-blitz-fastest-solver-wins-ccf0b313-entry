"""0/1 knapsack solver -- exact, deterministic, standard library only.

Reads one batch from /input/<id>.in and writes the answers to
/output/<id>.out (file I/O, not stdin/stdout, per the kit rules).

Input format: first line T, then per case a line with N and W, then N
lines of weight and value. One answer line per case: the maximum total
value of a subset of items whose total weight is at most W.

Per case the solver picks the cheapest exact method the case's bounds
allow: DP over capacities, DP over values, meet-in-the-middle, or the
take-everything sum when every usable item fits. Usable means weight
at most W and value above 0.
"""

import os
from bisect import bisect_right

_INDIR = "/input"
_OUTDIR = "/output"


def _dp_weight(items, W):
    """Classic 0/1 DP over capacities, list-comprehension inner loop."""
    dp = [0] * (W + 1)
    for w, v in items:
        add = v.__add__
        dp[w:] = [a if a >= b else b
                  for a, b in zip(dp[w:], map(add, dp[:W + 1 - w]))]
    return dp[W]


def _dp_value(items, total_v, W):
    """DP over values: dp[x] = min weight achieving total value x."""
    INF = 1 << 62
    dp = [INF] * (total_v + 1)
    dp[0] = 0
    for w, v in items:
        add = w.__add__
        dp[v:] = [a if a <= b else b
                  for a, b in zip(dp[v:], map(add, dp[:total_v + 1 - v]))]
    for val in range(total_v, -1, -1):
        if dp[val] <= W:
            return val
    return 0


def _mitm(items, W):
    """Meet in the middle for n <= 34, with Pareto-filtered halves."""
    half = len(items) // 2
    left = items[:half]
    right = items[half:]

    def pareto(part):
        subs = [(0, 0)]
        for w, v in part:
            subs += [(sw + w, sv + v) for sw, sv in subs if sw + w <= W]
        subs.sort()
        out = []
        best = -1
        for sw, sv in subs:
            if sv > best:
                out.append((sw, sv))
                best = sv
        return out

    lb = pareto(right)
    bw = [w for w, _ in lb]
    bv = [v for _, v in lb]
    best = 0
    for w, v in pareto(left):
        i = bisect_right(bw, W - w) - 1
        if i >= 0 and v + bv[i] > best:
            best = v + bv[i]
    return best


def _pareto_dp(items, W):
    """Sparse Pareto-frontier DP; fallback when no DP bound is small."""
    frontier = [(0, 0)]
    for w, v in items:
        new = [(sw + w, sv + v) for sw, sv in frontier if sw + w <= W]
        merged = sorted(frontier + new)
        out = []
        best = -1
        for sw, sv in merged:
            if sv > best:
                out.append((sw, sv))
                best = sv
        frontier = out
    return frontier[-1][1]


def solve_case(items, W):
    """items: usable only (0 < weight <= W, value > 0). Exact optimum."""
    n = len(items)
    if n == 0:
        return 0
    total_w = 0
    total_v = 0
    for w, v in items:
        total_w += w
        total_v += v
    if total_w <= W:
        return total_v
    cost_w = n * (W + 1)
    cost_v = n * (total_v + 1)
    if n <= 34:
        mitm_cost = 1 << (n // 2 + 1)
        if mitm_cost <= cost_w and mitm_cost <= cost_v:
            return _mitm(items, W)
    if cost_w <= 2_000_000 and cost_w <= cost_v:
        return _dp_weight(items, W)
    if cost_v <= 2_000_000:
        return _dp_value(items, total_v, W)
    if n <= 34:
        return _mitm(items, W)
    # Per the bounty rules every case meets one of the four bounds, so this
    # is unreachable on valid inputs; Pareto DP degrades gracefully
    # instead of allocating a W-sized list.
    return _pareto_dp(items, W)


def main():
    names = os.listdir(_INDIR)
    name = names[0]
    with open(os.path.join(_INDIR, name), "rb") as f:
        data = f.read()
    nums = list(map(int, data.split()))
    t = nums[0]
    pos = 1
    out = []
    append = out.append
    for _ in range(t):
        n_items = nums[pos]
        W = nums[pos + 1]
        pos += 2
        items = []
        for _ in range(n_items):
            w = nums[pos]
            v = nums[pos + 1]
            pos += 2
            if v > 0 and w <= W:
                items.append((w, v))
        append(str(solve_case(items, W)))
    os.makedirs(_OUTDIR, exist_ok=True)
    out_name = name[:-3] + ".out" if name.endswith(".in") else name + ".out"
    with open(os.path.join(_OUTDIR, out_name), "w") as f:
        f.write("\n".join(out))
        f.write("\n")


if __name__ == "__main__":
    main()
