"""Write tests/golden.json: the contract between the Python app and the npm / crates.io ports.

Every lesson is run with a few settings and its result (comparisons, swaps, orders, tables,
paths) is stored. The JavaScript and Rust tests must reproduce every result exactly.

    python tools/make_golden.py
"""
from __future__ import annotations

import json
import pathlib
import sys

ROOT = pathlib.Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))

from algoritmz.core import topics  # noqa: E402
from algoritmz.core.rng import Rng  # noqa: E402
from algoritmz.core.sorting import make_array  # noqa: E402

SORTS = [{}, {"order": "reversed", "size": 12}, {"order": "sorted", "size": 8}, {"order": "nearly", "size": 15, "seed": 3},
         {"order": "few", "size": 14, "seed": 21}, {"array": "38, 27, 43, 3, 9, 82, 10"}, {"size": 20, "seed": 99},
         {"array": "170, 45, 75, 90, 802, 24, 2, 66"}]
CASES = {
    "bubble": SORTS, "selection": SORTS, "insertion": SORTS, "merge": SORTS, "heap": SORTS, "radix": SORTS,
    "quick": SORTS + [{"pivot": "middle"}, {"pivot": "middle", "order": "sorted", "size": 16}],
    "linear": [{}, {"target": 500}, {"seed": 12, "size": 18}, {"array": "4, 8, 15, 16, 23, 42", "target": 23}],
    "binary": [{}, {"target": 1}, {"seed": 12, "size": 20}, {"array": "4, 8, 15, 16, 23, 42", "target": 42},
               {"target": 999}],
    "stackqueue": [{}, {"mode": "queue"}, {"ops": "push 1, push 2, push 3, pop, pop, pop", "mode": "queue"}],
    "linkedlist": [{}, {"ops": "append 1, append 2, append 3, reverse"},
                   {"ops": "prepend 3, prepend 2, prepend 1, delete 2, find 3, insert 9 7"}],
    "bst": [{}, {"seed": 17, "size": 12}, {"array": "10, 20, 30, 40, 50"}, {"find": 46, "remove": 94},
            {"array": "50, 30, 70, 20, 40, 60, 80", "remove": 50}],
    "hashtable": [{}, {"method": "probe"}, {"buckets": 5, "size": 10}, {"method": "probe", "buckets": 11, "seed": 4}],
    "bfs": [{"graph": g, "start": s} for g in ("tree", "city", "web") for s in ("A", "D")],
    "dfs": [{"graph": g, "start": s} for g in ("tree", "city", "web") for s in ("A", "D")],
    "dijkstra": [{"graph": g, "start": s, "target": t} for g in ("city", "tree", "web") for s, t in (("A", "G"), ("E", "C"))],
    "astar": [{"maze": m, "heuristic": h} for m in ("wall", "maze", "rooms", "open") for h in ("manhattan", "zero")],
    "mst": [{"graph": g} for g in ("city", "tree", "web")],
    "topo": [{"graph": g} for g in ("courses", "dress", "cycle")],
    "fib": [{"n": n, "method": m} for n in (2, 6, 7, 12) for m in ("memo", "naive", "table")],
    "knapsack": [{"items": i, "capacity": c} for i in ("camp", "gold", "small") for c in (1, 7, 12)],
    "lcs": [{}, {"a": "AGGTAB", "b": "GXTXAYB"}, {"a": "algoritma", "b": "logaritma"}, {"a": "kitap", "b": "kayıt"}],
    "editdist": [{}, {"a": "sunday", "b": "saturday"}, {"a": "kalem", "b": "kelime"}, {"a": "ağaç", "b": "ağa"}],
    "hanoi": [{"disks": d} for d in range(1, 7)],
    "nqueens": [{"board": n} for n in range(4, 8)],
    "kmp": [{}, {"text": "AABAACAADAABAABA", "pattern": "AABA"}, {"text": "bir ar bir arı bir arıza", "pattern": "arı"}],
}


def main() -> None:
    r = Rng(2024)
    out = {"rng": {"seed": 2024, "values": [r.next_u32() for _ in range(8)]}, "array": make_array(), "topics": {}}
    for topic in topics.TOPICS:
        out["topics"][topic] = [{"params": p, "result": topics.build(topic, **p).meta["result"]} for p in CASES[topic]]
    path = ROOT / "tests" / "golden.json"
    path.write_text(json.dumps(out, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
    print(path, sum(len(v) for v in out["topics"].values()), "cases")


if __name__ == "__main__":
    main()
