"""Sorting and searching, run for real and recorded step by step.

State keys every frame carries (the bars view draws them):
    a        the array (None marks an empty slot, e.g. the hole in insertion sort)
    cmp      [i, j] being compared                    swap   [i, j] being swapped / written
    sorted   indices already in their final place     range  [lo, hi] the part being worked on
    marks    {"i": 3, "j": 4, "min": 2, ...} pointers drawn under the bars
    pivot    index of the pivot (quick sort)          key    {"v": 42, "at": 3} a lifted value
    aux      helper row (merge sort copy, radix buckets)
    heap     size of the heap part (heap sort)        target value searched for
    ncmp     comparisons so far                       nswp   swaps / writes so far
"""
from __future__ import annotations

from .rng import Rng
from .trace import Recorder, Trace

ORDERS = ["random", "sorted", "reversed", "nearly", "few"]
MAX_N = 20


class ArrayError(ValueError):
    """The array text cannot be used; the message is a key of the interface texts."""


def parse_array(text: str) -> list[int]:
    """'5, 3 8;1' → [5, 3, 8, 1]: whole numbers 0…999, 2…20 of them."""
    parts = [p for p in text.replace(";", " ").replace(",", " ").split() if p]
    try:
        vals = [int(float(p)) for p in parts]
    except ValueError:
        raise ArrayError("arr_bad") from None
    if not 2 <= len(vals) <= MAX_N:
        raise ArrayError("arr_len")
    if any(v < 0 or v > 999 for v in vals):
        raise ArrayError("arr_range")
    return vals


def make_array(size: int = 10, order: str = "random", seed: int = 7, array: str = "") -> list[int]:
    """The input of every sorting lesson. Built from integer draws only, so the npm and
    crates.io ports produce exactly the same array."""
    if array and array.strip():
        return parse_array(array)
    n = max(2, min(MAX_N, int(size)))
    r = Rng(int(seed))
    if order == "few":
        return [15 * (1 + r.below(5)) for _ in range(n)]
    vals = [10 + r.below(90) for _ in range(n)]
    if order == "sorted":
        vals.sort()
    elif order == "reversed":
        vals.sort(reverse=True)
    elif order == "nearly":
        vals.sort()
        for _ in range(max(1, n // 6)):
            i, j = r.below(n), r.below(n)
            vals[i], vals[j] = vals[j], vals[i]
    return vals


def _rec(a: list[int]) -> Recorder:
    return Recorder(a=list(a), cmp=[], swap=[], sorted=[], range=[], marks={}, pivot=-1, key=None, aux=None,
                    heap=-1, target=None, ncmp=0, nswp=0)


def _clear(rec: Recorder) -> None:
    rec.set(cmp=[], swap=[])


def _done(rec: Recorder, phase: str, n: int, concept: str) -> None:
    rec.set(cmp=[], swap=[], sorted=list(range(n)), range=[], marks={}, pivot=-1, key=None, heap=-1)
    s = rec.state
    rec.add(phase, f"[{', '.join(map(str, s['a']))}]   ·   cmp = {s['ncmp']}   ·   swap/write = {s['nswp']}", concept,
            ncmp=s["ncmp"], nswp=s["nswp"], n=n)


def _result(rec: Recorder) -> dict:
    return {"final": list(rec.state["a"]), "cmp": rec.state["ncmp"], "swp": rec.state["nswp"]}


# ====================================================================== bubble sort
def build_bubble(size=10, order="random", seed=7, array="") -> Trace:
    a = make_array(size, order, seed, array)
    n = len(a)
    rec = _rec(a)
    rec.add("bu_start", f"n = {n}", "unsorted_array", n=n)
    for p in range(n - 1):
        rec.t = p
        swapped = False
        last = n - 1 - p
        rec.set(range=[0, last])
        for j in range(last):
            x, y = a[j], a[j + 1]
            rec.state["ncmp"] += 1
            rec.set(cmp=[j, j + 1], swap=[], marks={"j": j, "j+1": j + 1})
            big = x > y
            rec.add("bu_compare", f"a[{j}] = {x}  {'>' if big else '≤'}  {y} = a[{j + 1}]", "comparison",
                    active=[f"bar:{j}", f"bar:{j + 1}"], a=x, b=y, i=j, j=j + 1)
            if big:
                a[j], a[j + 1] = y, x
                swapped = True
                rec.state["nswp"] += 1
                rec.set(a=list(a), cmp=[], swap=[j, j + 1])
                rec.add("bu_swap", f"a[{j}] ⇄ a[{j + 1}]   →   {y}, {x}", "swap", active=[f"bar:{j}", f"bar:{j + 1}"],
                        a=x, b=y, i=j, j=j + 1)
        _clear(rec)
        rec.state["sorted"] = sorted(set(rec.state["sorted"]) | {last})
        rec.set(marks={})
        rec.add("bu_pass", f"pass {p + 1}:  a[{last}] = {a[last]}  ✓", "bubble_pass", p=p + 1, v=a[last], k=n - last)
        if not swapped:
            rec.add("bu_early", f"pass {p + 1}:  0 ⇄", "early_exit", p=p + 1)
            break
    rec.t = n
    _done(rec, "bu_done", n, "bubble_cost")
    return rec.trace("bubble", n=n, result=_result(rec))


# ====================================================================== selection sort
def build_selection(size=10, order="random", seed=7, array="") -> Trace:
    a = make_array(size, order, seed, array)
    n = len(a)
    rec = _rec(a)
    rec.add("se_start", f"n = {n}", "unsorted_array", n=n)
    for i in range(n - 1):
        rec.t = i
        m = i
        rec.set(range=[i, n - 1], marks={"i": i, "min": m})
        rec.add("se_pass", f"min = a[{i}] = {a[i]}", "selection_min", i=i, v=a[i])
        for j in range(i + 1, n):
            rec.state["ncmp"] += 1
            less = a[j] < a[m]
            rec.set(cmp=[j, m], marks={"i": i, "j": j, "min": m})
            rec.add("se_compare", f"a[{j}] = {a[j]}  {'<' if less else '≥'}  {a[m]} = min", "comparison",
                    active=[f"bar:{j}", f"bar:{m}"], a=a[j], b=a[m], j=j)
            if less:
                m = j
                rec.set(cmp=[], marks={"i": i, "j": j, "min": m})
                rec.add("se_newmin", f"min ← a[{m}] = {a[m]}", "selection_min", active=[f"bar:{m}"], v=a[m], j=m)
        if m != i:
            a[i], a[m] = a[m], a[i]
            rec.state["nswp"] += 1
            rec.set(a=list(a), cmp=[], swap=[i, m], marks={"i": i, "min": m})
            rec.add("se_swap", f"a[{i}] ⇄ a[{m}]   →   {a[i]}, {a[m]}", "swap", active=[f"bar:{i}", f"bar:{m}"],
                    v=a[i], i=i, m=m)
        else:
            rec.set(cmp=[], swap=[], marks={"i": i})
            rec.add("se_stay", f"min = a[{i}] = {a[i]}  ✓", "selection_min", v=a[i], i=i)
        _clear(rec)
        rec.state["sorted"] = list(range(i + 1))
    rec.t = n
    _done(rec, "se_done", n, "selection_cost")
    return rec.trace("selection", n=n, result=_result(rec))


# ====================================================================== insertion sort
def build_insertion(size=10, order="random", seed=7, array="") -> Trace:
    a = make_array(size, order, seed, array)
    n = len(a)
    rec = _rec(a)
    rec.set(sorted=[0])
    rec.add("in_start", f"n = {n}   ·   [{a[0]}] ✓", "insertion_idea", n=n, v=a[0])
    for i in range(1, n):
        rec.t = i
        key = a[i]
        slots = list(a)
        slots[i] = None
        rec.set(a=slots, key={"v": key, "at": i}, range=[0, i], marks={"i": i})
        rec.add("in_pick", f"key = a[{i}] = {key}", "insertion_key", active=[f"bar:{i}"], v=key, i=i)
        j = i - 1
        while j >= 0:
            rec.state["ncmp"] += 1
            big = a[j] > key
            rec.set(cmp=[j], marks={"j": j})
            rec.add("in_compare", f"a[{j}] = {a[j]}  {'>' if big else '≤'}  {key} = key", "comparison",
                    active=[f"bar:{j}"], a=a[j], b=key, j=j)
            if not big:
                break
            a[j + 1] = a[j]
            rec.state["nswp"] += 1
            slots = list(a)
            slots[j] = None
            rec.set(a=slots, cmp=[], swap=[j + 1], key={"v": key, "at": j}, marks={"j": j})
            rec.add("in_shift", f"a[{j + 1}] ← a[{j}] = {a[j]}", "shift", active=[f"bar:{j + 1}"], v=a[j], j=j)
            j -= 1
        a[j + 1] = key
        rec.state["nswp"] += 1
        rec.set(a=list(a), cmp=[], swap=[j + 1], key=None, marks={}, sorted=list(range(i + 1)))
        rec.add("in_insert", f"a[{j + 1}] ← {key}", "insertion_key", active=[f"bar:{j + 1}"], v=key, j=j + 1)
        _clear(rec)
    rec.t = n
    _done(rec, "in_done", n, "insertion_cost")
    return rec.trace("insertion", n=n, result=_result(rec))


# ====================================================================== merge sort
def build_merge(size=10, order="random", seed=7, array="") -> Trace:
    a = make_array(size, order, seed, array)
    n = len(a)
    rec = _rec(a)
    rec.add("me_start", f"n = {n}", "divide_conquer", n=n)
    counter = [0]

    def sort(lo: int, hi: int, depth: int) -> None:
        if hi - lo <= 1:
            return
        mid = (lo + hi) // 2
        rec.set(range=[lo, hi - 1], marks={"lo": lo, "mid": mid, "hi": hi - 1}, aux=None)
        rec.add("me_split", f"[{lo}…{hi - 1}]  →  [{lo}…{mid - 1}] + [{mid}…{hi - 1}]", "divide_conquer",
                lo=lo, mid=mid, hi=hi - 1, d=depth)
        sort(lo, mid, depth + 1)
        sort(mid, hi, depth + 1)
        merge(lo, mid, hi)

    def merge(lo: int, mid: int, hi: int) -> None:
        rec.t = counter[0]
        counter[0] += 1
        aux = [None] * n
        for k in range(lo, hi):
            aux[k] = a[k]
        rec.set(range=[lo, hi - 1], aux=list(aux), marks={"lo": lo, "mid": mid, "hi": hi - 1}, cmp=[], swap=[])
        rec.add("me_copy", f"aux[{lo}…{hi - 1}] ← a[{lo}…{hi - 1}]", "merge_step", lo=lo, mid=mid, hi=hi - 1)
        i, j, k = lo, mid, lo
        while i < mid and j < hi:
            rec.state["ncmp"] += 1
            take_left = aux[i] <= aux[j]
            rec.set(cmp=[], swap=[], marks={"i": i, "j": j, "k": k}, auxcmp=[i, j])
            rec.add("me_compare", f"aux[{i}] = {aux[i]}  {'≤' if take_left else '>'}  {aux[j]} = aux[{j}]", "comparison",
                    a=aux[i], b=aux[j], left=int(take_left))
            v = aux[i] if take_left else aux[j]
            a[k] = v
            rec.state["nswp"] += 1
            if take_left:
                aux[i] = None
                i += 1
            else:
                aux[j] = None
                j += 1
            rec.set(a=list(a), aux=list(aux), swap=[k], auxcmp=[], marks={"i": i, "j": j, "k": k})
            rec.add("me_write", f"a[{k}] ← {v}", "merge_step", active=[f"bar:{k}"], v=v, k=k)
            k += 1
        while i < mid or j < hi:
            src = i if i < mid else j
            v = aux[src]
            a[k] = v
            aux[src] = None
            rec.state["nswp"] += 1
            if i < mid:
                i += 1
            else:
                j += 1
            rec.set(a=list(a), aux=list(aux), swap=[k], auxcmp=[], marks={"k": k})
            rec.add("me_rest", f"a[{k}] ← {v}", "merge_step", active=[f"bar:{k}"], v=v, k=k)
            k += 1
        rec.set(aux=None, swap=[], marks={}, auxcmp=[])
        if lo == 0 and hi == n:
            rec.state["sorted"] = list(range(n))
        rec.add("me_merged", f"[{', '.join(map(str, a[lo:hi]))}]  ✓", "merge_step", lo=lo, hi=hi - 1, m=hi - lo)

    rec.set(auxcmp=[])
    sort(0, n, 0)
    rec.t = counter[0]
    _done(rec, "me_done", n, "merge_cost")
    return rec.trace("merge", n=n, result=_result(rec))


# ====================================================================== quick sort
def build_quick(size=10, order="random", seed=7, array="", pivot="last") -> Trace:
    a = make_array(size, order, seed, array)
    n = len(a)
    rec = _rec(a)
    rec.add("qu_start", f"n = {n}", "divide_conquer", n=n)
    done: set[int] = set()
    counter = [0]

    def mark_sorted(*idx) -> None:
        done.update(idx)
        rec.state["sorted"] = sorted(done)

    def partition(lo: int, hi: int) -> int:
        rec.t = counter[0]
        counter[0] += 1
        if pivot == "middle":
            m = (lo + hi) // 2
            if m != hi:
                a[m], a[hi] = a[hi], a[m]
                rec.state["nswp"] += 1
                rec.set(a=list(a), swap=[m, hi], range=[lo, hi], marks={"lo": lo, "hi": hi})
                rec.add("qu_mid", f"a[{m}] ⇄ a[{hi}]", "pivot", active=[f"bar:{hi}"], m=m, hi=hi)
        pv = a[hi]
        rec.set(range=[lo, hi], pivot=hi, swap=[], cmp=[], marks={"i": lo - 1, "j": lo} if lo <= hi - 1 else {})
        rec.add("qu_pivot", f"pivot = a[{hi}] = {pv}   ·   [{lo}…{hi}]", "pivot", active=[f"bar:{hi}"], v=pv, lo=lo, hi=hi)
        i = lo - 1
        for j in range(lo, hi):
            rec.state["ncmp"] += 1
            small = a[j] <= pv
            rec.set(cmp=[j, hi], swap=[], marks={"i": i, "j": j})
            rec.add("qu_compare", f"a[{j}] = {a[j]}  {'≤' if small else '>'}  {pv} = pivot", "comparison",
                    active=[f"bar:{j}"], a=a[j], b=pv, j=j)
            if small:
                i += 1
                if i != j:
                    a[i], a[j] = a[j], a[i]
                    rec.state["nswp"] += 1
                    rec.set(a=list(a), cmp=[], swap=[i, j], marks={"i": i, "j": j})
                    rec.add("qu_swap", f"a[{i}] ⇄ a[{j}]   →   {a[i]}, {a[j]}", "partition",
                            active=[f"bar:{i}", f"bar:{j}"], i=i, j=j, v=a[i])
                else:
                    rec.set(cmp=[], marks={"i": i, "j": j})
                    rec.add("qu_grow", f"i = {i}", "partition", i=i, v=a[i])
        p = i + 1
        if p != hi:
            a[p], a[hi] = a[hi], a[p]
            rec.state["nswp"] += 1
        rec.set(a=list(a), cmp=[], swap=[p, hi] if p != hi else [p], pivot=p, marks={"p": p})
        mark_sorted(p)
        rec.add("qu_place", f"a[{p}] = {pv}  ✓   ·   [{lo}…{p - 1}] ≤ {pv} < [{p + 1}…{hi}]", "partition",
                active=[f"bar:{p}"], v=pv, p=p)
        return p

    def sort(lo: int, hi: int) -> None:
        if lo > hi:
            return
        if lo == hi:
            mark_sorted(lo)
            return
        p = partition(lo, hi)
        rec.set(pivot=-1)
        sort(lo, p - 1)
        sort(p + 1, hi)

    sort(0, n - 1)
    rec.t = counter[0]
    _done(rec, "qu_done", n, "quick_cost")
    return rec.trace("quick", n=n, result=_result(rec))


# ====================================================================== heap sort
def build_heap(size=10, order="random", seed=7, array="") -> Trace:
    a = make_array(size, order, seed, array)
    n = len(a)
    rec = _rec(a)
    rec.set(heap=n)
    rec.add("he_start", f"n = {n}   ·   i → 2i+1, 2i+2", "heap_tree", n=n)

    def sift(i: int, size: int) -> None:
        while True:
            l, r = 2 * i + 1, 2 * i + 2
            if l >= size:
                rec.set(cmp=[], swap=[], marks={"i": i})
                rec.add("he_leaf", f"a[{i}] = {a[i]}:  2·{i}+1 = {l} ≥ {size}", "heap_property", active=[f"node:{i}"],
                        i=i, v=a[i])
                return
            big = i
            rec.state["ncmp"] += 1
            if a[l] > a[big]:
                big = l
            if r < size:
                rec.state["ncmp"] += 1
                if a[r] > a[big]:
                    big = r
            kids = [l] + ([r] if r < size else [])
            rec.set(cmp=[i] + kids, swap=[], marks={"i": i, "max": big})
            vals = ", ".join(f"{a[k]}" for k in kids)
            rec.add("he_compare", f"max({a[i]}; {vals}) = {a[big]}", "heap_property",
                    active=[f"node:{k}" for k in [i] + kids], v=a[i], m=a[big], i=i)
            if big == i:
                rec.set(cmp=[], marks={"i": i})
                rec.add("he_ok", f"a[{i}] = {a[i]} ≥ {vals}  ✓", "heap_property", active=[f"node:{i}"], v=a[i], i=i)
                return
            a[i], a[big] = a[big], a[i]
            rec.state["nswp"] += 1
            rec.set(a=list(a), cmp=[], swap=[i, big], marks={"i": big})
            rec.add("he_swap", f"a[{i}] ⇄ a[{big}]   →   {a[i]} ↑  {a[big]} ↓", "sift_down",
                    active=[f"node:{i}", f"node:{big}"], up=a[i], down=a[big])
            i = big

    rec.t = 0
    for i in range(n // 2 - 1, -1, -1):
        rec.set(marks={"i": i}, cmp=[], swap=[])
        rec.add("he_build", f"sift_down({i})", "build_heap", active=[f"node:{i}"], i=i, v=a[i])
        sift(i, n)
    rec.set(cmp=[], swap=[], marks={})
    rec.add("he_built", f"max = a[0] = {a[0]}", "heap_tree", v=a[0])
    for end in range(n - 1, 0, -1):
        rec.t = n - end
        a[0], a[end] = a[end], a[0]
        rec.state["nswp"] += 1
        rec.state["sorted"] = list(range(end, n))
        rec.set(a=list(a), heap=end, swap=[0, end], cmp=[], marks={})
        rec.add("he_extract", f"a[0] ⇄ a[{end}]   →   {a[end]} ✓", "heap_extract", active=[f"bar:{end}"], v=a[end],
                end=end)
        sift(0, end)
    rec.t = n
    _done(rec, "he_done", n, "heap_cost")
    return rec.trace("heap", n=n, result=_result(rec))


# ====================================================================== radix sort (LSD, base 10)
def build_radix(size=10, order="random", seed=7, array="") -> Trace:
    a = make_array(size, order, seed, array)
    n = len(a)
    digits = max(1, len(str(max(a))))
    rec = _rec(a)
    rec.set(aux=[[] for _ in range(10)])
    rec.add("ra_start", f"n = {n}   ·   {digits} × 10 buckets", "radix_idea", n=n, d=digits)
    place = 1
    for d in range(digits):
        rec.t = d
        buckets: list[list[int]] = [[] for _ in range(10)]
        rec.set(aux=[[] for _ in range(10)], digit=d)
        rec.add("ra_pass", f"digit = ⌊x / {place}⌋ mod 10", "radix_digit", d=d + 1, place=place)
        src = list(a)
        for i, v in enumerate(src):
            dig = (v // place) % 10
            buckets[dig].append(v)
            rec.state["nswp"] += 1
            slots = [None if k <= i else src[k] for k in range(n)]
            rec.set(a=slots, aux=[list(b) for b in buckets], swap=[], cmp=[i], marks={"i": i}, bucket=dig)
            rec.add("ra_put", f"⌊{v} / {place}⌋ mod 10 = {dig}   →   bucket {dig}", "bucket", active=[f"bucket:{dig}"],
                    v=v, dig=dig)
        k = 0
        for b in range(10):
            for v in buckets[b]:
                a[k] = v
                k += 1
        rec.state["nswp"] += n
        rec.set(a=list(a), aux=[[] for _ in range(10)], cmp=[], marks={}, bucket=-1, swap=list(range(n)))
        rec.add("ra_collect", "0 → 9:  [" + ", ".join(map(str, a)) + "]", "stable_sort", d=d + 1)
        place *= 10
    rec.set(aux=None, digit=-1)
    rec.t = digits
    _done(rec, "ra_done", n, "radix_cost")
    return rec.trace("radix", n=n, result=_result(rec))


# ====================================================================== linear search
def _target(a: list[int], target: int, seed: int) -> int:
    if target and target > 0:
        return int(target)
    return a[Rng(int(seed) + 101).below(len(a))]


def build_linear(size=10, order="random", seed=7, array="", target=0) -> Trace:
    a = make_array(size, order, seed, array)
    n = len(a)
    x = _target(a, target, seed)
    rec = _rec(a)
    rec.set(target=x)
    rec.add("li_start", f"x = {x}   ·   n = {n}", "search_problem", x=x, n=n)
    found = -1
    for i, v in enumerate(a):
        rec.t = i
        rec.state["ncmp"] += 1
        hit = v == x
        rec.set(cmp=[i], marks={"i": i})
        rec.add("li_compare", f"a[{i}] = {v}  {'=' if hit else '≠'}  {x}", "comparison", active=[f"bar:{i}"], v=v, x=x, i=i)
        if hit:
            found = i
            break
    rec.t = n
    rec.set(cmp=[], marks={"i": found} if found >= 0 else {}, sorted=[found] if found >= 0 else [], range=[])
    if found >= 0:
        rec.add("li_found", f"a[{found}] = {x}   ·   cmp = {rec.state['ncmp']}", "linear_cost", active=[f"bar:{found}"],
                x=x, i=found, c=rec.state["ncmp"])
    else:
        rec.add("li_none", f"{x} ∉ a   ·   cmp = {rec.state['ncmp']}", "linear_cost", x=x, c=rec.state["ncmp"])
    return rec.trace("linear", n=n, result={"index": found, "cmp": rec.state["ncmp"], "target": x})


# ====================================================================== binary search
def build_binary(size=12, order="random", seed=7, array="", target=0) -> Trace:
    a = sorted(make_array(size, order, seed, array))
    n = len(a)
    x = _target(a, target, seed)
    rec = _rec(a)
    rec.set(target=x, range=[0, n - 1], marks={"lo": 0, "hi": n - 1})
    rec.add("bi_start", f"x = {x}   ·   lo = 0, hi = {n - 1}", "sorted_input", x=x, n=n)
    lo, hi, found, step = 0, n - 1, -1, 0
    while lo <= hi:
        rec.t = step
        step += 1
        mid = (lo + hi) // 2
        rec.state["ncmp"] += 1
        rec.set(range=[lo, hi], cmp=[mid], marks={"lo": lo, "mid": mid, "hi": hi})
        rel = "=" if a[mid] == x else ("<" if a[mid] < x else ">")
        rec.add("bi_mid", f"mid = ⌊({lo} + {hi}) / 2⌋ = {mid}   ·   a[{mid}] = {a[mid]} {rel} {x}", "middle",
                active=[f"bar:{mid}"], lo=lo, hi=hi, mid=mid, v=a[mid], x=x)
        if a[mid] == x:
            found = mid
            break
        if a[mid] < x:
            lo = mid + 1
            rec.set(range=[lo, hi] if lo <= hi else [], cmp=[], marks={"lo": lo, "hi": hi})
            rec.add("bi_right", f"lo ← {mid} + 1 = {lo}", "halving", v=a[mid], x=x, lo=lo, hi=hi, k=max(0, hi - lo + 1))
        else:
            hi = mid - 1
            rec.set(range=[lo, hi] if lo <= hi else [], cmp=[], marks={"lo": lo, "hi": hi})
            rec.add("bi_left", f"hi ← {mid} − 1 = {hi}", "halving", v=a[mid], x=x, lo=lo, hi=hi, k=max(0, hi - lo + 1))
    rec.t = step
    rec.set(cmp=[], range=[], marks={"mid": found} if found >= 0 else {}, sorted=[found] if found >= 0 else [])
    if found >= 0:
        rec.add("bi_found", f"a[{found}] = {x}   ·   {step} ≤ ⌈log₂({n}+1)⌉", "log_time", active=[f"bar:{found}"], x=x,
                i=found, c=step, n=n)
    else:
        rec.add("bi_none", f"lo = {lo} > hi = {hi}   ·   {x} ∉ a", "log_time", x=x, c=step, n=n)
    return rec.trace("binary", n=n, result={"index": found, "cmp": rec.state["ncmp"], "target": x, "array": a})


# ====================================================================== counting sort
COUNT_SPAN = 20


def make_small_array(size: int = 10, seed: int = 7, array: str = "", order: str = "random") -> list[int]:
    """Counting sort needs a small range of keys: values 0…9 from the seed, or your own (max − min ≤ 20)."""
    if array and array.strip():
        a = parse_array(array)
        if max(a) - min(a) > COUNT_SPAN:
            raise ArrayError("arr_span")
        return a
    n = max(2, min(MAX_N, int(size)))
    r = Rng(int(seed))
    a = [r.below(10) for _ in range(n)]
    if order == "sorted":
        a.sort()
    elif order == "reversed":
        a.sort(reverse=True)
    return a


def build_counting(size=10, order="random", seed=7, array="") -> Trace:
    a = make_small_array(size, seed, array, order)
    n = len(a)
    lo, hi = min(a), max(a)
    k = hi - lo + 1
    rec = _rec(a)
    count = [0] * k
    out: list = [None] * n
    rec.set(counts=list(count), clo=lo, out=list(out), cidx=-1)
    rec.add("co_start", f"n = {n}   ·   {lo} … {hi}   ·   k = {k}", "counting_idea", n=n, lo=lo, hi=hi, k=k)
    rec.t = 0
    for i, v in enumerate(a):
        count[v - lo] += 1
        rec.state["nswp"] += 1
        rec.set(counts=list(count), cidx=v - lo, cmp=[i], marks={"i": i})
        rec.add("co_count", f"count[{v}] = {count[v - lo]}", "count_array", active=[f"count:{v - lo}"], v=v, c=count[v - lo])
    rec.t = 1
    rec.set(cmp=[], marks={})
    for j in range(1, k):
        count[j] += count[j - 1]
        rec.set(counts=list(count), cidx=j)
        rec.add("co_prefix", f"count[{j + lo}] += count[{j + lo - 1}]  →  {count[j]}", "prefix_sum", active=[f"count:{j}"],
                v=j + lo, c=count[j])
    rec.t = 2
    for i in range(n - 1, -1, -1):
        v = a[i]
        count[v - lo] -= 1
        pos = count[v - lo]
        out[pos] = v
        rec.state["nswp"] += 1
        rec.set(counts=list(count), cidx=v - lo, out=list(out), cmp=[i], marks={"i": i}, opos=pos)
        rec.add("co_place", f"out[{pos}] ← {v}   ·   count[{v}] = {pos}", "stable_sort", active=[f"out:{pos}"], v=v, p=pos,
                i=i)
    rec.t = 3
    a[:] = out
    rec.set(a=list(a), out=list(out), cidx=-1, cmp=[], marks={}, opos=-1)
    _done(rec, "co_done", n, "counting_cost")
    return rec.trace("counting", n=n, result=_result(rec))


# ====================================================================== shell sort
def build_shell(size=12, order="random", seed=7, array="") -> Trace:
    a = make_array(size, order, seed, array)
    n = len(a)
    rec = _rec(a)
    rec.set(gap=0)
    rec.add("sh_start", f"n = {n}   ·   gap = {n // 2}, {n // 4}, … 1", "shell_idea", n=n)
    gap = n // 2
    rnd = 0
    while gap > 0:
        rec.t = rnd
        rnd += 1
        rec.set(gap=gap, cmp=[], swap=[], marks={})
        rec.add("sh_gap", f"gap = {gap}", "gap_sequence", g=gap)
        for i in range(gap, n):
            j = i
            while j >= gap:
                rec.state["ncmp"] += 1
                big = a[j - gap] > a[j]
                rec.set(cmp=[j - gap, j], swap=[], marks={"j−g": j - gap, "j": j})
                rec.add("sh_compare", f"a[{j - gap}] = {a[j - gap]}  {'>' if big else '≤'}  {a[j]} = a[{j}]   ·   gap {gap}",
                        "comparison", active=[f"bar:{j - gap}", f"bar:{j}"], a=a[j - gap], b=a[j], g=gap)
                if not big:
                    break
                a[j - gap], a[j] = a[j], a[j - gap]
                rec.state["nswp"] += 1
                rec.set(a=list(a), cmp=[], swap=[j - gap, j])
                rec.add("sh_swap", f"a[{j - gap}] ⇄ a[{j}]", "swap", active=[f"bar:{j - gap}", f"bar:{j}"], a=a[j], b=a[j - gap],
                        g=gap)
                j -= gap
        gap //= 2
    rec.t = rnd
    rec.set(gap=0)
    _done(rec, "sh_done", n, "shell_cost")
    return rec.trace("shell", n=n, result=_result(rec))
