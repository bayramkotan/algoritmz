"""Recursion and backtracking (Towers of Hanoi, N queens) and string matching (KMP)."""
from __future__ import annotations

from .trace import Recorder, Trace


# ====================================================================== Towers of Hanoi
def build_hanoi(disks=3) -> Trace:
    n = max(1, min(6, int(disks)))
    pegs = [list(range(n, 0, -1)), [], []]
    rec = Recorder(pegs=[list(p) for p in pegs], move=None, stack=[], n=n, moves=0)
    rec.add("ha_start", f"hanoi({n}, A → C)   ·   2^{n} − 1 = {2 ** n - 1}", "hanoi_rule", n=n, m=2 ** n - 1)
    names = "ABC"
    count = [0]
    stack: list[str] = []

    def solve(k: int, src: int, dst: int, via: int) -> None:
        stack.append(f"{k}:{names[src]}→{names[dst]}")
        if k == 0:
            stack.pop()
            return
        solve(k - 1, src, via, dst)
        disk = pegs[src].pop()
        pegs[dst].append(disk)
        count[0] += 1
        rec.t = count[0] - 1
        rec.set(pegs=[list(p) for p in pegs], move=[src, dst, disk], stack=list(stack), moves=count[0])
        rec.add("ha_move", f"#{count[0]}: disk {disk}  {names[src]} → {names[dst]}   ·   depth {len(stack)}",
                "recursion" if k > 1 else "base_case", active=[f"peg:{dst}"], d=disk, a=names[src], b=names[dst],
                k=count[0], depth=len(stack))
        solve(k - 1, via, dst, src)
        stack.pop()

    solve(n, 0, 2, 1)
    rec.t = count[0]
    rec.set(move=None, stack=[])
    rec.add("ha_done", f"{count[0]} = 2^{n} − 1", "exponential", n=n, m=count[0])
    return rec.trace("hanoi", result={"moves": count[0]})


# ====================================================================== N queens (backtracking)
def build_nqueens(n=5) -> Trace:
    n = max(4, min(8, int(n)))
    board = [-1] * n
    rec = Recorder(board=list(board), n=n, row=-1, col=-1, hit=None, tries=0, backs=0)
    rec.add("nq_start", f"n = {n}   ·   1 queen per row", "backtracking", n=n)
    tries = [0]
    backs = [0]

    def conflict(r: int, c: int):
        for rr in range(r):
            cc = board[rr]
            if cc == c or abs(cc - c) == r - rr:
                return [rr, cc]
        return None

    def place(r: int) -> bool:
        if r == n:
            return True
        for c in range(n):
            tries[0] += 1
            rec.t = r
            hit = conflict(r, c)
            rec.set(row=r, col=c, hit=hit, tries=tries[0])
            if hit:
                rec.add("nq_conflict", f"({r},{c}) × ({hit[0]},{hit[1]})" + ("  |" if hit[1] == c else "  ╲"),
                        "constraint", active=[f"sq:{r}:{c}"], r=r + 1, c=c + 1, hr=hit[0] + 1, hc=hit[1] + 1)
                continue
            board[r] = c
            rec.set(board=list(board), hit=None)
            rec.add("nq_place", f"Q({r},{c})   ·   row {r + 1} / {n}", "backtracking", active=[f"sq:{r}:{c}"], r=r + 1,
                    c=c + 1)
            if place(r + 1):
                return True
            board[r] = -1
            backs[0] += 1
            rec.t = r
            rec.set(board=list(board), row=r, col=c, hit=None, backs=backs[0])
            rec.add("nq_back", f"row {r + 2}: ∅   ⇒   remove Q({r},{c})", "dead_end", active=[f"sq:{r}:{c}"], r=r + 1,
                    c=c + 1, nr=r + 2)
        return False

    ok = place(0)
    rec.t = n
    rec.set(row=-1, col=-1, hit=None)
    rec.add("nq_done", f"[{', '.join(str(c + 1) for c in board)}]   ·   tries = {tries[0]}, back = {backs[0]}",
            "search_tree", k=tries[0], b=backs[0], ok=int(ok))
    return rec.trace("nqueens", result={"board": list(board), "tries": tries[0], "backs": backs[0]})


# ====================================================================== Knuth–Morris–Pratt
def build_kmp(text="ABABDABACDABABCABAB", pattern="ABABCABAB") -> Trace:
    from .dp import clean
    text = "".join(ch for ch in (text or "") if not ch.isspace())[:30] or "ABABDABACDABABCABAB"
    pattern = clean(pattern, "ABABCABAB")
    m = len(pattern)
    lps = [0] * m
    rec = Recorder(text=text, pat=pattern, lps=[None] * m, i=-1, j=-1, shift=0, phase="lps", found=[], ncmp=0)
    rec.add("km_start", f"|T| = {len(text)}, |P| = {m}", "string_matching", n=len(text), m=m)
    rec.set(lps=[0] + [None] * (m - 1))
    k, q = 0, 1
    rec.t = 0
    while q < m:
        rec.state["ncmp"] += 1
        if pattern[q] == pattern[k]:
            k += 1
            lps[q] = k
            rec.set(lps=lps[:q + 1] + [None] * (m - q - 1), i=q, j=k - 1)
            rec.add("km_lps_eq", f"P[{q}] = P[{k - 1}] = {pattern[q]}   ⇒   π[{q}] = {k}", "prefix_function",
                    active=[f"lps:{q}"], q=q, k=k, ch=pattern[q])
            q += 1
        elif k > 0:
            rec.set(i=q, j=k)
            rec.add("km_lps_fall", f"P[{q}] ≠ P[{k}]   ⇒   k ← π[{k - 1}] = {lps[k - 1]}", "prefix_function",
                    active=[f"lps:{q}"], q=q, k=k, nk=lps[k - 1])
            k = lps[k - 1]
        else:
            lps[q] = 0
            rec.set(lps=lps[:q + 1] + [None] * (m - q - 1), i=q, j=0)
            rec.add("km_lps_zero", f"π[{q}] = 0", "prefix_function", active=[f"lps:{q}"], q=q)
            q += 1
    rec.set(phase="match", i=0, j=0, shift=0)
    rec.add("km_lps_done", "π = [" + ", ".join(map(str, lps)) + "]", "prefix_function", p=", ".join(map(str, lps)))
    i = j = 0
    found = []
    naive = 0
    while i < len(text):
        rec.t = 1 + len(found)
        rec.state["ncmp"] += 1
        if text[i] == pattern[j]:
            rec.set(i=i, j=j, shift=i - j)
            rec.add("km_eq", f"T[{i}] = P[{j}] = {text[i]}", "string_matching", active=[f"t:{i}"], i=i, j=j, ch=text[i])
            i += 1
            j += 1
            if j == m:
                found.append(i - m)
                rec.set(found=list(found), i=i - 1, j=m - 1, shift=i - m)
                rec.add("km_found", f"P @ {i - m}   ·   j ← π[{m - 1}] = {lps[m - 1]}", "kmp_skip", s=i - m,
                        nj=lps[m - 1])
                j = lps[m - 1]
        elif j > 0:
            rec.set(i=i, j=j, shift=i - j)
            rec.add("km_skip", f"T[{i}] = {text[i]} ≠ {pattern[j]} = P[{j}]   ⇒   j ← π[{j - 1}] = {lps[j - 1]}", "kmp_skip",
                    active=[f"t:{i}"], i=i, j=j, nj=lps[j - 1], a=text[i], b=pattern[j])
            j = lps[j - 1]
        else:
            rec.set(i=i, j=0, shift=i)
            rec.add("km_next", f"T[{i}] = {text[i]} ≠ {pattern[0]} = P[0]   ⇒   i + 1", "string_matching",
                    active=[f"t:{i}"], i=i, a=text[i], b=pattern[0])
            i += 1
    for s in range(len(text) - m + 1):
        for q2 in range(m):
            naive += 1
            if text[s + q2] != pattern[q2]:
                break
    rec.t = 2 + len(found)
    rec.set(i=-1, j=-1, found=found)
    rec.add("km_done", f"found = {found}   ·   cmp = {rec.state['ncmp']} (naive: {naive})", "kmp_skip",
            k=len(found), c=rec.state["ncmp"], nv=naive, pos=", ".join(map(str, found)) or "—")
    return rec.trace("kmp", result={"lps": lps, "found": found, "cmp": rec.state["ncmp"]})
