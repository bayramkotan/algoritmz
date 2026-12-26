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


# ====================================================================== coin change (fewest coins)
COINS = {"tricky": [1, 3, 4], "euro": [1, 2, 5, 10], "odd": [2, 5], "lira": [1, 5, 10, 25]}


def build_coins(coins="tricky", amount=6) -> Trace:
    cs = COINS.get(coins, COINS["tricky"])
    A = max(1, min(30, int(amount)))
    INF = 10 ** 9
    T: list = [0] + [None] * A
    use: list = [None] * (A + 1)
    def tab() -> list:
        return ["∞" if v is not None and v >= INF else v for v in T]

    rec = Recorder(table=tab(), coins=list(cs), A=A, cell=None, src=[], coin=None, path=[], pick=[])
    rec.add("cc_start", f"coins = {cs}   ·   A = {A}   ·   T[x] = fewest coins for x", "coin_problem", cs=", ".join(map(str, cs)),
            A=A)
    for x in range(1, A + 1):
        rec.t = x
        best = INF
        for c in cs:
            if c > x:
                continue
            prev = T[x - c]
            cand = INF if prev is None or prev >= INF else prev + 1
            rec.set(cell=x, src=[x - c], coin=c)
            if cand < best:
                best = cand
                use[x] = c
                T[x] = best
                rec.set(table=tab())
                rec.add("cc_better", f"T[{x}] = T[{x} − {c}] + 1 = {best}", "optimal_substructure", active=[f"cell:{x}"], x=x,
                        c=c, v=best)
            else:
                rec.add("cc_keep", f"T[{x} − {c}] + 1 = {'∞' if cand >= INF else cand} ≥ {T[x] if T[x] is not None else '∞'}",
                        "subproblem", active=[f"cell:{x}"], x=x, c=c, v="∞" if cand >= INF else cand)
        if best >= INF:
            T[x] = INF
            rec.set(table=tab(), cell=x, src=[], coin=None)
            rec.add("cc_none", f"T[{x}] = ∞", "subproblem", active=[f"cell:{x}"], x=x)
    # trace back the coins used
    rec.t = A + 1
    pick = []
    x = A
    if T[A] < INF:
        while x > 0:
            c = use[x]
            pick.append(c)
            rec.set(cell=x, src=[x - c], coin=c, pick=list(pick), path=rec.state["path"] + [x])
            rec.add("cc_back", f"T[{x}] ← coin {c}   ·   {x} − {c} = {x - c}", "traceback", active=[f"cell:{x}"], x=x, c=c)
            x -= c
    # what a greedy cashier would do
    g, rest = 0, A
    for c in sorted(cs, reverse=True):
        g += rest // c
        rest %= c
    greedy = g if rest == 0 else -1
    best = T[A] if T[A] < INF else -1
    rec.set(cell=None, src=[], coin=None)
    rec.add("cc_done", f"min = {best if best >= 0 else '∞'}   ·   {sorted(pick, reverse=True)}   ·   greedy = {greedy if greedy >= 0 else '∞'}",
            "dp_cost", v=best if best >= 0 else "∞", coins=" + ".join(map(str, sorted(pick, reverse=True))) or "—",
            g=greedy if greedy >= 0 else "∞")
    return rec.trace("coins", result={"min": best, "use": sorted(pick, reverse=True), "greedy": greedy})


# ====================================================================== longest increasing subsequence
def build_lis(size=10, seed=7, array="") -> Trace:
    from .sorting import make_array
    a = make_array(size, "random", seed, array)
    n = len(a)
    L = [1] * n
    P = [-1] * n
    rec = Recorder(a=list(a), L=list(L), P=list(P), i=-1, j=-1, path=[])
    rec.add("ls_start", f"n = {n}   ·   L[i] = longest increasing run ending at a[i]", "lis_problem", n=n)
    for i in range(n):
        rec.t = i
        for j in range(i):
            rec.set(i=i, j=j)
            if a[j] < a[i] and L[j] + 1 > L[i]:
                L[i] = L[j] + 1
                P[i] = j
                rec.set(L=list(L), P=list(P))
                rec.add("ls_better", f"a[{j}] = {a[j]} < {a[i]}   ⇒   L[{i}] = L[{j}] + 1 = {L[i]}", "optimal_substructure",
                        active=[f"cell:{i}"], i=i, j=j, a=a[j], b=a[i], v=L[i])
            else:
                why = "≥" if a[j] >= a[i] else "<"
                rec.add("ls_keep", f"a[{j}] = {a[j]} {why} {a[i]}   ·   L[{i}] = {L[i]}", "subproblem", active=[f"cell:{i}"],
                        i=i, j=j, a=a[j], b=a[i], v=L[i])
    best = max(range(n), key=lambda k: (L[k], -k))
    rec.t = n
    seq = []
    k = best
    while k != -1:
        seq.append(k)
        rec.set(i=k, j=P[k], path=list(seq))
        rec.add("ls_back", f"a[{k}] = {a[k]}   ·   prev = {P[k]}", "traceback", active=[f"cell:{k}"], i=k, v=a[k])
        k = P[k]
    seq.reverse()
    vals = [a[k] for k in seq]
    rec.set(i=-1, j=-1, path=seq)
    rec.add("ls_done", f"LIS = {vals}   ·   length {L[best]}", "dp_cost", s=", ".join(map(str, vals)), k=L[best], n=n)
    return rec.trace("lis", result={"length": L[best], "seq": vals})


# ====================================================================== matrix chain multiplication
CHAINS = {"four": [10, 30, 5, 60, 10], "five": [40, 20, 30, 10, 30, 15], "clrs": [30, 35, 15, 5, 10, 20, 25]}


def build_matrixchain(dims="four") -> Trace:
    d = CHAINS.get(dims, CHAINS["four"])
    n = len(d) - 1
    M = [[0 if i == j else None for j in range(n)] for i in range(n)]
    S = [[None] * n for _ in range(n)]
    rec = Recorder(table=[list(r) for r in M], dims=list(d), cell=None, src=[], split=None, order="")
    rec.add("mc_start", f"A₁ … A{n}:  " + " · ".join(f"{d[i]}×{d[i + 1]}" for i in range(n)), "matrix_chain", n=n)
    for length in range(2, n + 1):
        rec.t = length
        for i in range(n - length + 1):
            j = i + length - 1
            best = None
            for k in range(i, j):
                cost = M[i][k] + M[k + 1][j] + d[i] * d[k + 1] * d[j + 1]
                rec.set(cell=[i, j], src=[[i, k], [k + 1, j]], split=k)
                if best is None or cost < best:
                    best = cost
                    M[i][j] = cost
                    S[i][j] = k
                    rec.set(table=[list(r) for r in M])
                    rec.add("mc_better", f"m[{i + 1},{j + 1}] = m[{i + 1},{k + 1}] + m[{k + 2},{j + 1}] + {d[i]}·{d[k + 1]}·{d[j + 1]} = {cost}",
                            "optimal_substructure", active=[f"cell:{i}:{j}"], i=i + 1, j=j + 1, k=k + 1, v=cost)
                else:
                    rec.add("mc_keep", f"k = {k + 1}: {cost} ≥ {best}", "subproblem", active=[f"cell:{i}:{j}"], i=i + 1,
                            j=j + 1, k=k + 1, v=cost, b=best)

    def paren(i, j) -> str:
        return f"A{i + 1}" if i == j else "(" + paren(i, S[i][j]) + paren(S[i][j] + 1, j) + ")"

    order = paren(0, n - 1)
    naive = 0
    rows = d[0]
    for k in range(1, n):
        naive += rows * d[k] * d[k + 1]
    rec.set(cell=None, src=[], split=None, order=order)
    rec.add("mc_done", f"{order}   ·   {M[0][n - 1]} ×   (left to right: {naive})", "dp_cost", o=order, v=M[0][n - 1], nv=naive)
    return rec.trace("matrixchain", result={"cost": M[0][n - 1], "order": order})
