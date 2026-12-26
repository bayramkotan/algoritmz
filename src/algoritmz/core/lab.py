"""Fast counters for the race and complexity lab: the same sorting algorithms as the lessons,
without recording frames, so they can run on arrays of hundreds of elements.

count(name, a) returns (comparisons, swaps / writes) exactly as the lesson of that algorithm
counts them (tests check this against the lesson results for small arrays).
"""
from __future__ import annotations

import math

from .rng import Rng

RACE = ["bubble", "selection", "insertion", "shell", "merge", "quick", "heap", "radix"]
CURVES = ["bubble", "selection", "insertion", "shell", "merge", "quick", "heap", "counting", "radix"]
ORDERS = ["random", "sorted", "reversed", "nearly"]
METRICS = ["cmp", "swp", "both"]


def lab_array(n: int, order: str = "random", seed: int = 7) -> list[int]:
    r = Rng(int(seed))
    a = [10 + r.below(990) for _ in range(n)]
    if order == "sorted":
        a.sort()
    elif order == "reversed":
        a.sort(reverse=True)
    elif order == "nearly":
        a.sort()
        for _ in range(max(1, n // 6)):
            i, j = r.below(n), r.below(n)
            a[i], a[j] = a[j], a[i]
    return a


def _bubble(a):
    n, cmp, swp = len(a), 0, 0
    for p in range(n - 1):
        swapped = False
        for j in range(n - 1 - p):
            cmp += 1
            if a[j] > a[j + 1]:
                a[j], a[j + 1] = a[j + 1], a[j]
                swp += 1
                swapped = True
        if not swapped:
            break
    return cmp, swp


def _selection(a):
    n, cmp, swp = len(a), 0, 0
    for i in range(n - 1):
        m = i
        for j in range(i + 1, n):
            cmp += 1
            if a[j] < a[m]:
                m = j
        if m != i:
            a[i], a[m] = a[m], a[i]
            swp += 1
    return cmp, swp


def _insertion(a):
    cmp = swp = 0
    for i in range(1, len(a)):
        key, j = a[i], i - 1
        while j >= 0:
            cmp += 1
            if not a[j] > key:
                break
            a[j + 1] = a[j]
            swp += 1
            j -= 1
        a[j + 1] = key
        swp += 1
    return cmp, swp


def _shell(a):
    n, cmp, swp = len(a), 0, 0
    gap = n // 2
    while gap > 0:
        for i in range(gap, n):
            j = i
            while j >= gap:
                cmp += 1
                if not a[j - gap] > a[j]:
                    break
                a[j - gap], a[j] = a[j], a[j - gap]
                swp += 1
                j -= gap
        gap //= 2
    return cmp, swp


def _merge(a):
    c = [0, 0]

    def sort(lo, hi):
        if hi - lo <= 1:
            return
        mid = (lo + hi) // 2
        sort(lo, mid)
        sort(mid, hi)
        aux = a[lo:hi]
        i, j, k, L, H = 0, mid - lo, lo, mid - lo, hi - lo
        while i < L and j < H:
            c[0] += 1
            if aux[i] <= aux[j]:
                a[k] = aux[i]
                i += 1
            else:
                a[k] = aux[j]
                j += 1
            k += 1
            c[1] += 1
        rest = aux[i:L] + aux[j:H]
        a[k:hi] = rest
        c[1] += len(rest)

    sort(0, len(a))
    return c[0], c[1]


def _quick(a):
    c = [0, 0]

    def part(lo, hi):
        pv, i = a[hi], lo - 1
        for j in range(lo, hi):
            c[0] += 1
            if a[j] <= pv:
                i += 1
                if i != j:
                    a[i], a[j] = a[j], a[i]
                    c[1] += 1
        p = i + 1
        if p != hi:
            a[p], a[hi] = a[hi], a[p]
            c[1] += 1
        return p

    stack = [(0, len(a) - 1)]          # explicit stack: sorted input would recurse n deep
    while stack:
        lo, hi = stack.pop()
        if lo >= hi:
            continue
        p = part(lo, hi)
        stack.append((p + 1, hi))
        stack.append((lo, p - 1))
    return c[0], c[1]


def _heap(a):
    n, c = len(a), [0, 0]

    def sift(i, size):
        while True:
            lft, rgt, big = 2 * i + 1, 2 * i + 2, i
            if lft >= size:
                return
            c[0] += 1
            if a[lft] > a[big]:
                big = lft
            if rgt < size:
                c[0] += 1
                if a[rgt] > a[big]:
                    big = rgt
            if big == i:
                return
            a[i], a[big] = a[big], a[i]
            c[1] += 1
            i = big

    for i in range(n // 2 - 1, -1, -1):
        sift(i, n)
    for end in range(n - 1, 0, -1):
        a[0], a[end] = a[end], a[0]
        c[1] += 1
        sift(0, end)
    return c[0], c[1]


def _counting(a):
    lo, k = min(a), max(a) - min(a) + 1
    cnt, swp = [0] * k, 0
    for v in a:
        cnt[v - lo] += 1
        swp += 1
    return 0, swp + len(a)


def _radix(a):
    n, swp, place = len(a), 0, 1
    for _ in range(max(1, len(str(max(a))))):
        b = [[] for _ in range(10)]
        for v in a:
            b[v // place % 10].append(v)
            swp += 1
        a[:] = [v for bucket in b for v in bucket]
        swp += n
        place *= 10
    return 0, swp


KERNELS = {"bubble": _bubble, "selection": _selection, "insertion": _insertion, "shell": _shell, "merge": _merge,
           "quick": _quick, "heap": _heap, "counting": _counting, "radix": _radix}


def count(name: str, a: list[int]) -> tuple[int, int]:
    return KERNELS[name](list(a))


def curve(name: str, ns: list[int], order: str = "random", seed: int = 7, metric: str = "cmp") -> list[int]:
    out = []
    for n in ns:
        c, s = count(name, lab_array(n, order, seed))
        out.append(c if metric == "cmp" else s if metric == "swp" else c + s)
    return out


def reference(kind: str, ns: list[int]) -> list[float]:
    if kind == "n2":
        return [n * (n - 1) / 2 for n in ns]
    if kind == "nlogn":
        return [n * math.log2(n) if n > 1 else 0 for n in ns]
    return [float(n) for n in ns]
