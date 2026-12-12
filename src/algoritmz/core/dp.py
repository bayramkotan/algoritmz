"""Dynamic programming: Fibonacci three ways, 0/1 knapsack, longest common subsequence
and edit distance. Tables are filled cell by cell and every cell is a frame."""
from __future__ import annotations

from .trace import Recorder, Trace

MAX_STR = 12


def clean(text: str, default: str) -> str:
    t = "".join(ch for ch in (text or "").strip() if not ch.isspace())
    return (t or default)[:MAX_STR]


# ====================================================================== Fibonacci
def build_fib(n=6, method="memo") -> Trace:
    n = max(2, min(12, int(n)))
    if method == "naive":
        n = min(n, 7)
    rec = Recorder(calls=[], cur=None, memo={}, table=[], method=method, n=n, ncalls=0)
    rec.add("fi_start", "F(n) = F(n−1) + F(n−2)   ·   F(0) = 0, F(1) = 1", "recurrence", n=n, method=method)
    if method == "table":
        table: list = [None] * (n + 1)
        table[0], table[1] = 0, 1
        rec.set(table=list(table))
        rec.add("fi_base", "T[0] = 0,  T[1] = 1", "base_case")
        for i in range(2, n + 1):
            rec.t = i
            table[i] = table[i - 1] + table[i - 2]
            rec.set(table=list(table), cur=i)
            rec.add("fi_cell", f"T[{i}] = T[{i - 1}] + T[{i - 2}] = {table[i - 1]} + {table[i - 2]} = {table[i]}",
                    "tabulation", active=[f"cell:{i}"], i=i, a=table[i - 1], b=table[i - 2], v=table[i])
        rec.set(cur=None)
        rec.add("fi_done", f"F({n}) = {table[n]}   ·   {n - 1} +", "tabulation", n=n, v=table[n], c=n - 1)
        return rec.trace("fib", result={"value": table[n], "calls": 0})

    calls: list[dict] = []
    memo: dict[int, int] = {}

    def f(k: int, parent: int | None) -> int:
        cid = len(calls)
        calls.append({"id": cid, "n": k, "p": parent, "v": None, "hit": False})
        rec.state["ncalls"] = len(calls)
        rec.t = cid
        if method == "memo" and k in memo:
            calls[cid]["v"] = memo[k]
            calls[cid]["hit"] = True
            rec.set(calls=[dict(c) for c in calls], cur=cid)
            rec.add("fi_hit", f"F({k}) = memo[{k}] = {memo[k]}", "memoization", active=[f"call:{cid}"], k=k, v=memo[k])
            return memo[k]
        rec.set(calls=[dict(c) for c in calls], cur=cid)
        if k < 2:
            calls[cid]["v"] = k
            rec.set(calls=[dict(c) for c in calls])
            rec.add("fi_leaf", f"F({k}) = {k}", "base_case", active=[f"call:{cid}"], k=k)
            if method == "memo":
                memo[k] = k
                rec.set(memo={str(a): b for a, b in memo.items()})
            return k
        rec.add("fi_call", f"F({k}) = F({k - 1}) + F({k - 2})", "recursion", active=[f"call:{cid}"], k=k)
        v = f(k - 1, cid) + f(k - 2, cid)
        calls[cid]["v"] = v
        if method == "memo":
            memo[k] = v
        rec.t = cid
        rec.set(calls=[dict(c) for c in calls], cur=cid, memo={str(a): b for a, b in memo.items()})
        rec.add("fi_return", f"F({k}) = {v}" + (f"   ·   memo[{k}] ← {v}" if method == "memo" else ""),
                "memoization" if method == "memo" else "overlapping", active=[f"call:{cid}"], k=k, v=v)
        return v

    v = f(n, None)
    rec.t = len(calls)
    rec.set(cur=None)
    rec.add("fi_done_calls", f"F({n}) = {v}   ·   calls = {len(calls)}", "overlapping" if method == "naive" else "memoization",
            n=n, v=v, c=len(calls))
    return rec.trace("fib", result={"value": v, "calls": len(calls)})


# ====================================================================== 0/1 knapsack
ITEMS = {"camp": [(1, 1), (3, 4), (4, 5), (5, 7)], "gold": [(2, 3), (3, 4), (4, 5), (5, 8), (9, 10)],
         "small": [(2, 3), (3, 4), (4, 6)]}


def build_knapsack(items="camp", capacity=7) -> Trace:
    it = ITEMS.get(items, ITEMS["camp"])
    W = max(1, min(12, int(capacity)))
    n = len(it)
    T = [[0] * (W + 1)] + [[None] * (W + 1) for _ in range(n)]
    rec = Recorder(items=[list(x) for x in it], W=W, table=[list(r) for r in T], cell=None, src=[], pick=[], take=[])
    rec.add("kn_start", f"n = {n}, W = {W}   ·   T[i][w] = best value with items 1…i, capacity w", "knapsack_problem",
            n=n, W=W)
    for i in range(1, n + 1):
        wi, vi = it[i - 1]
        rec.t = i
        T[i][0] = 0
        for w in range(1, W + 1):
            skip = T[i - 1][w]
            if wi > w:
                T[i][w] = skip
                rec.set(table=[list(r) for r in T], cell=[i, w], src=[[i - 1, w]])
                rec.add("kn_heavy", f"w{i} = {wi} > {w}   ⇒   T[{i}][{w}] = T[{i - 1}][{w}] = {skip}", "subproblem",
                        active=[f"cell:{i}:{w}"], i=i, w=w, wi=wi, v=skip)
            else:
                take = T[i - 1][w - wi] + vi
                best = max(skip, take)
                T[i][w] = best
                rec.set(table=[list(r) for r in T], cell=[i, w], src=[[i - 1, w], [i - 1, w - wi]])
                rec.add("kn_choose", f"T[{i}][{w}] = max({skip}, {T[i - 1][w - wi]} + {vi}) = {best}", "optimal_substructure",
                        active=[f"cell:{i}:{w}"], i=i, w=w, skip=skip, take=take, v=best, took=int(take > skip))
    # trace back which items were taken
    rec.t = n + 1
    w = W
    take = []
    for i in range(n, 0, -1):
        took = T[i][w] != T[i - 1][w]
        rec.set(cell=[i, w], src=[[i - 1, w - it[i - 1][0]] if took else [i - 1, w]], pick=[i] if took else [])
        if took:
            take.append(i)
            rec.set(take=sorted(take))
            rec.add("kn_back_take", f"T[{i}][{w}] ≠ T[{i - 1}][{w}]   ⇒   item {i} ✓", "traceback",
                    active=[f"cell:{i}:{w}"], i=i, w=w)
            w -= it[i - 1][0]
        else:
            rec.add("kn_back_skip", f"T[{i}][{w}] = T[{i - 1}][{w}]   ⇒   item {i} ✗", "traceback",
                    active=[f"cell:{i}:{w}"], i=i, w=w)
    rec.set(cell=None, src=[], pick=[])
    tw = sum(it[i - 1][0] for i in take)
    rec.add("kn_done", f"value = {T[n][W]}   ·   weight = {tw} ≤ {W}   ·   items {sorted(take)}", "dp_cost",
            v=T[n][W], tw=tw, W=W, items=", ".join(map(str, sorted(take))) or "—", cells=n * W)
    return rec.trace("knapsack", result={"value": T[n][W], "take": sorted(take)})


# ====================================================================== longest common subsequence
def build_lcs(a="ABCBDAB", b="BDCABA") -> Trace:
    a, b = clean(a, "ABCBDAB"), clean(b, "BDCABA")
    n, m = len(a), len(b)
    T = [[0] * (m + 1)] + [[0] + [None] * m for _ in range(n)]
    rec = Recorder(a=a, b=b, table=[list(r) for r in T], cell=None, src=[], path=[], match=[])
    rec.add("lc_start", f"|a| = {n}, |b| = {m}   ·   T[i][j] = LCS(a[1…i], b[1…j])", "lcs_problem", a=a, b=b)
    for i in range(1, n + 1):
        rec.t = i
        for j in range(1, m + 1):
            if a[i - 1] == b[j - 1]:
                T[i][j] = T[i - 1][j - 1] + 1
                rec.set(table=[list(r) for r in T], cell=[i, j], src=[[i - 1, j - 1]])
                rec.add("lc_match", f"a{i} = b{j} = {a[i - 1]}   ⇒   T[{i}][{j}] = T[{i - 1}][{j - 1}] + 1 = {T[i][j]}",
                        "optimal_substructure", active=[f"cell:{i}:{j}"], i=i, j=j, ch=a[i - 1], v=T[i][j])
            else:
                T[i][j] = max(T[i - 1][j], T[i][j - 1])
                rec.set(table=[list(r) for r in T], cell=[i, j], src=[[i - 1, j], [i, j - 1]])
                rec.add("lc_max", f"{a[i - 1]} ≠ {b[j - 1]}   ⇒   T[{i}][{j}] = max({T[i - 1][j]}, {T[i][j - 1]}) = {T[i][j]}",
                        "subproblem", active=[f"cell:{i}:{j}"], i=i, j=j, x=a[i - 1], y=b[j - 1], v=T[i][j])
    rec.t = n + 1
    i, j, out, path = n, m, [], []
    while i > 0 and j > 0:
        path.append([i, j])
        if a[i - 1] == b[j - 1]:
            out.append(a[i - 1])
            rec.set(cell=[i, j], src=[], path=list(path), match=list(out[::-1]))
            rec.add("lc_take", f"{a[i - 1]} ∈ LCS   ↖", "traceback", active=[f"cell:{i}:{j}"], ch=a[i - 1])
            i, j = i - 1, j - 1
        elif T[i - 1][j] >= T[i][j - 1]:
            i -= 1
        else:
            j -= 1
    lcs = "".join(out[::-1])
    rec.set(cell=None, path=path, match=list(lcs))
    rec.add("lc_done", f"LCS = \"{lcs}\"   ·   |LCS| = {T[n][m]}", "dp_cost", s=lcs, k=T[n][m], cells=n * m)
    return rec.trace("lcs", result={"lcs": lcs, "length": T[n][m]})


# ====================================================================== edit distance (Levenshtein)
def build_editdist(a="kitten", b="sitting") -> Trace:
    a, b = clean(a, "kitten"), clean(b, "sitting")
    n, m = len(a), len(b)
    T = [[j for j in range(m + 1)]] + [[i] + [None] * m for i in range(1, n + 1)]
    rec = Recorder(a=a, b=b, table=[list(r) for r in T], cell=None, src=[], path=[], ops=[])
    rec.add("ed_start", f"\"{a}\" → \"{b}\"   ·   T[i][0] = i,  T[0][j] = j", "edit_problem", a=a, b=b)
    for i in range(1, n + 1):
        rec.t = i
        for j in range(1, m + 1):
            cost = 0 if a[i - 1] == b[j - 1] else 1
            de, ins, sub = T[i - 1][j] + 1, T[i][j - 1] + 1, T[i - 1][j - 1] + cost
            T[i][j] = min(de, ins, sub)
            rec.set(table=[list(r) for r in T], cell=[i, j], src=[[i - 1, j], [i, j - 1], [i - 1, j - 1]])
            rec.add("ed_cell" if cost else "ed_same",
                    f"T[{i}][{j}] = min({de}, {ins}, {sub}) = {T[i][j]}" + ("" if cost else f"   ·   {a[i - 1]} = {b[j - 1]}"),
                    "subproblem", active=[f"cell:{i}:{j}"], i=i, j=j, x=a[i - 1], y=b[j - 1], d=de, n=ins, s=sub,
                    v=T[i][j])
    rec.t = n + 1
    i, j, path, ops = n, m, [], []
    while i > 0 or j > 0:
        path.append([i, j])
        if i > 0 and j > 0 and a[i - 1] == b[j - 1] and T[i][j] == T[i - 1][j - 1]:
            i, j = i - 1, j - 1
            continue
        if i > 0 and j > 0 and T[i][j] == T[i - 1][j - 1] + 1:
            ops.append(f"{a[i - 1]}→{b[j - 1]}")
            kind = "sub"
            i, j = i - 1, j - 1
        elif i > 0 and T[i][j] == T[i - 1][j] + 1:
            ops.append(f"−{a[i - 1]}")
            kind = "del"
            i -= 1
        else:
            ops.append(f"+{b[j - 1]}")
            kind = "ins"
            j -= 1
        rec.set(cell=path[-1], src=[], path=list(path), ops=list(ops[::-1]))
        rec.add("ed_" + kind, ops[-1], "traceback", active=[f"cell:{path[-1][0]}:{path[-1][1]}"], op=ops[-1])
    path.append([0, 0])
    rec.set(cell=None, path=path, ops=list(ops[::-1]))
    rec.add("ed_done", f"d(\"{a}\", \"{b}\") = {T[n][m]}   ·   " + ", ".join(ops[::-1]), "dp_cost", a=a, b=b, d=T[n][m],
            cells=n * m)
    return rec.trace("editdist", result={"distance": T[n][m], "ops": ops[::-1]})
