"""Numbers and geometry: the sieve of Eratosthenes and the convex hull (Andrew's monotone chain)."""
from __future__ import annotations

from .rng import Rng
from .trace import Recorder, Trace


# ====================================================================== sieve of Eratosthenes
def build_sieve(n=60) -> Trace:
    n = max(10, min(120, int(n)))
    st: list = [None] * (n + 1)
    st[0] = st[1] = False
    rec = Recorder(st=list(st), n=n, p=None, m=None, crossed=0)
    rec.add("si_start", f"2 … {n}", "sieve_idea", n=n)
    crossed = 0
    p = 2
    while p * p <= n:
        rec.t = p
        if st[p] is False:
            rec.set(p=p, m=None)
            rec.add("si_skip", f"{p} ✗", "sieve_idea", p=p)
            p += 1
            continue
        st[p] = True
        rec.set(st=list(st), p=p, m=None)
        rec.add("si_prime", f"{p} ✓   ·   {p}² = {p * p}", "prime", p=p, q=p * p)
        for m in range(p * p, n + 1, p):
            if st[m] is False:
                continue
            st[m] = False
            crossed += 1
            rec.set(st=list(st), m=m, crossed=crossed)
            rec.add("si_cross", f"{m} = {p} · {m // p}  ✗", "multiple", active=[f"num:{m}"], p=p, m=m, k=m // p)
        p += 1
    rec.t = p
    rec.set(p=None, m=None)
    rec.add("si_stop", f"{p}² = {p * p} > {n}", "sqrt_bound", p=p, q=p * p, n=n)
    for k in range(2, n + 1):
        if st[k] is None:
            st[k] = True
    primes = [k for k in range(n + 1) if st[k]]
    rec.set(st=list(st))
    rec.add("si_done", f"π({n}) = {len(primes)}   ·   crossed = {crossed}", "sieve_cost", n=n, k=len(primes), c=crossed)
    return rec.trace("sieve", result={"primes": primes, "crossed": crossed})


# ====================================================================== convex hull
def make_points(count: int = 12, seed: int = 4) -> list[list[int]]:
    r = Rng(int(seed))
    pts: list[list[int]] = []
    guard = 0
    while len(pts) < count and guard < 10000:
        guard += 1
        p = [5 + r.below(91), 5 + r.below(91)]
        if p not in pts:
            pts.append(p)
    return pts


def cross(o, a, b) -> int:
    return (a[0] - o[0]) * (b[1] - o[1]) - (a[1] - o[1]) * (b[0] - o[0])


def build_hull(count=12, seed=4) -> Trace:
    pts = sorted(make_points(max(3, min(24, int(count))), seed))
    rec = Recorder(pts=[list(p) for p in pts], stack=[], lower=[], cur=None, tri=None, phase="lower", hull=[], pops=0)
    rec.add("ch_start", f"n = {len(pts)}   ·   sort by x, then y", "convex_hull", n=len(pts))
    pops = [0]

    def chain(seq, name: str) -> list:
        st: list = []
        for k, p in enumerate(seq):
            rec.t = k if name == "lower" else len(pts) + k
            while len(st) >= 2:
                c = cross(st[-2], st[-1], p)
                rec.set(stack=[list(q) for q in st], cur=list(p), tri=[list(st[-2]), list(st[-1]), list(p)], phase=name)
                if c > 0:
                    rec.add("ch_left", f"cross = {c} > 0   ⇒   left turn", "orientation", c=c)
                    break
                st.pop()
                pops[0] += 1
                rec.set(stack=[list(q) for q in st], pops=pops[0])
                rec.add("ch_pop", f"cross = {c} ≤ 0   ⇒   pop", "orientation", c=c)
            st.append(p)
            rec.set(stack=[list(q) for q in st], cur=list(p), tri=None, phase=name)
            rec.add("ch_push", f"push ({p[0]}, {p[1]})   ·   |stack| = {len(st)}", "convex_hull", active=[f"pt:{p[0]}:{p[1]}"],
                    x=p[0], y=p[1], k=len(st))
        return st

    lower = chain(pts, "lower")
    rec.set(lower=[list(q) for q in lower], stack=[])
    rec.add("ch_lower", f"lower = {len(lower)} points", "convex_hull", k=len(lower))
    upper = chain(list(reversed(pts)), "upper")
    hull = lower[:-1] + upper[:-1]
    rec.t = 2 * len(pts)
    rec.set(hull=[list(q) for q in hull], stack=[], lower=[], cur=None, tri=None, phase="done")
    rec.add("ch_done", f"hull = {len(hull)} of {len(pts)}   ·   pops = {pops[0]}", "hull_cost", k=len(hull), n=len(pts),
            p=pops[0])
    return rec.trace("hull", result={"hull": [list(q) for q in hull], "pops": pops[0]})
