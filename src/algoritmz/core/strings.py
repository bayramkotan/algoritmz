"""String matching with hashing (Rabin–Karp) and skipping from the right (Boyer–Moore)."""
from __future__ import annotations

from .trace import Recorder, Trace


def _text(text: str, default: str, limit: int = 30) -> str:
    t = "".join(ch for ch in (text or "") if not ch.isspace())[:limit]
    return t or default


# ====================================================================== Rabin–Karp
def build_rabinkarp(text="2359023141526739921", pattern="31415", q=13) -> Trace:
    T = _text(text, "2359023141526739921")
    P = _text(pattern, "31415", 12)
    q = int(q)
    digits = T.isdigit() and P.isdigit()
    d = 10 if digits else 256

    def code(ch: str) -> int:
        return int(ch) if digits else ord(ch) % 256

    n, m = len(T), len(P)
    rec = Recorder(text=T, pat=P, i=-1, shift=0, ph=None, th=None, found=[], hits=[], spurious=[], ncmp=0, q=q, d=d,
                   jcmp=-1)
    rec.add("rk_start", f"d = {d}, q = {q}   ·   |T| = {n}, |P| = {m}", "rolling_hash", d=d, q=q, n=n, m=m)
    if m > n:
        rec.add("rk_done", "|P| > |T|", "rolling_hash", k=0, s=0, c=0, pos="—")
        return rec.trace("rabinkarp", result={"found": [], "hits": 0, "spurious": 0})
    h = pow(d, m - 1, q)
    ph = th = 0
    for k in range(m):
        ph = (d * ph + code(P[k])) % q
        th = (d * th + code(T[k])) % q
    rec.set(ph=ph, th=th, shift=0)
    rec.add("rk_phash", f"h(P) = {ph}   ·   h(T[0…{m - 1}]) = {th}   (mod {q})", "hash_function", p=ph, h=th, q=q, m=m)
    found, hits, spur = [], [], []
    for s in range(n - m + 1):
        rec.t = s
        rec.set(shift=s, th=th, jcmp=-1)
        if th == ph:
            hits.append(s)
            rec.set(hits=list(hits))
            rec.add("rk_hit", f"h = {th} = h(P)   ⇒   check letters", "hash_collision", s=s, h=th)
            ok = True
            for k in range(m):
                rec.state["ncmp"] += 1
                rec.set(jcmp=k)
                if T[s + k] != P[k]:
                    ok = False
                    break
            if ok:
                found.append(s)
                rec.set(found=list(found), jcmp=-1)
                rec.add("rk_found", f"P @ {s}", "string_matching", s=s)
            else:
                spur.append(s)
                rec.set(spurious=list(spur))
                rec.add("rk_spurious", f"h = {th} but {T[s + k]} ≠ {P[k]}", "hash_collision", s=s, a=T[s + k], b=P[k])
        else:
            rec.add("rk_skip", f"h(T[{s}…{s + m - 1}]) = {th} ≠ {ph}", "rolling_hash", s=s, h=th, p=ph)
        if s < n - m:
            old = th
            th = (d * (th - code(T[s]) * h) + code(T[s + m])) % q
            rec.set(th=th, shift=s + 1, jcmp=-1)
            rec.add("rk_roll", f"({d}·({old} − {code(T[s])}·{h}) + {code(T[s + m])}) mod {q} = {th}", "rolling_hash",
                    out=T[s], inn=T[s + m], h=th)
    rec.t = n
    rec.set(shift=0, jcmp=-1)
    rec.add("rk_done", f"found = {found}   ·   hash hits = {len(hits)}, spurious = {len(spur)}", "rolling_hash", k=len(found),
            s=len(spur), c=rec.state["ncmp"], pos=", ".join(map(str, found)) or "—")
    return rec.trace("rabinkarp", result={"found": found, "hits": len(hits), "spurious": len(spur)})


# ====================================================================== Boyer–Moore (bad-character rule)
def build_boyermoore(text="HEREISASIMPLEEXAMPLE", pattern="EXAMPLE") -> Trace:
    T = _text(text, "HEREISASIMPLEEXAMPLE")
    P = _text(pattern, "EXAMPLE", 12)
    n, m = len(T), len(P)
    last: dict[str, int] = {}
    for k, ch in enumerate(P):
        last[ch] = k
    rec = Recorder(text=T, pat=P, shift=0, j=-1, last=dict(last), found=[], ncmp=0, shifts=0, jump=0)
    rec.add("bm_start", "last(c) = " + ", ".join(f"{c}:{k}" for c, k in last.items()), "bad_character", m=m, n=n)
    s = 0
    found = []
    shifts = 0
    while s <= n - m:
        rec.t = shifts
        j = m - 1
        while j >= 0:
            rec.state["ncmp"] += 1
            eq = P[j] == T[s + j]
            rec.set(shift=s, j=j)
            if not eq:
                break
            rec.add("bm_eq", f"P[{j}] = T[{s + j}] = {P[j]}   ←", "right_to_left", active=[f"t:{s + j}"], j=j, ch=P[j])
            j -= 1
        if j < 0:
            found.append(s)
            jump = m - last.get(T[s + m], -1) if s + m < n else 1
            rec.set(found=list(found), j=-1, jump=jump)
            rec.add("bm_found", f"P @ {s}   ·   shift {jump}", "string_matching", s=s, k=jump)
        else:
            c = T[s + j]
            jump = max(1, j - last.get(c, -1))
            rec.set(jump=jump)
            if c in last:
                rec.add("bm_shift", f"T[{s + j}] = {c} ≠ {P[j]}   ·   last({c}) = {last[c]}   ⇒   +{jump}", "bad_character",
                        active=[f"t:{s + j}"], c=c, j=j, l=last[c], k=jump)
            else:
                rec.add("bm_jump", f"T[{s + j}] = {c} ∉ P   ⇒   +{jump}", "bad_character", active=[f"t:{s + j}"], c=c, j=j,
                        k=jump)
        s += jump
        shifts += 1
        rec.set(shifts=shifts)
    rec.t = shifts
    rec.set(j=-1, shift=min(s, max(0, n - m)), jump=0)
    rec.add("bm_done", f"found = {found}   ·   cmp = {rec.state['ncmp']}   ·   n = {n}", "bad_character", k=len(found),
            c=rec.state["ncmp"], n=n, pos=", ".join(map(str, found)) or "—")
    return rec.trace("boyermoore", result={"found": found, "cmp": rec.state["ncmp"], "shifts": shifts})
