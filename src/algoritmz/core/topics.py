"""The lessons of algoritmz: chapters, settings and the builder behind every topic.

Each ``build_<topic>`` function runs the algorithm once, for real, and records every
small operation as a :class:`~algoritmz.core.trace.Frame`. The GUI only plays these
frames back, so every value on screen is a value the algorithm actually produced.
"""
from __future__ import annotations

from . import dp, graphs, mathgeo, recursion, sorting, strings, structures
from .trace import Trace

CHAPTERS = [
    ("sort", ["bubble", "selection", "insertion", "shell", "merge", "quick", "heap", "counting", "radix"]),
    ("search", ["linear", "binary"]),
    ("ds", ["stackqueue", "linkedlist", "bst", "avl", "trie", "hashtable", "unionfind"]),
    ("graph", ["bfs", "dfs", "dijkstra", "bellman", "floyd", "astar", "mst", "prim", "topo"]),
    ("dp", ["fib", "coins", "lis", "knapsack", "lcs", "editdist", "matrixchain"]),
    ("rec", ["hanoi", "nqueens", "sudoku"]),
    ("str", ["kmp", "rabinkarp", "boyermoore"]),
    ("math", ["sieve", "hull"]),
]
TOPICS = [k for _, keys in CHAPTERS for k in keys]

LETTERS = list("ABCDEFGH")


def _sort_params(size: int = 10) -> dict:
    return {"array": ("array", None, ""), "size": ("int", (4, 20), size),
            "order": ("choice", sorting.ORDERS, "random"), "seed": ("int", (0, 9999), 7)}


# parameters shown in the sidebar: key → (kind, choices or range, default)
PARAMS: dict[str, dict] = {
    "bubble": _sort_params(), "selection": _sort_params(), "insertion": _sort_params(), "merge": _sort_params(),
    "quick": {**_sort_params(), "pivot": ("choice", ["last", "middle"], "last")},
    "heap": _sort_params(), "radix": _sort_params(), "shell": _sort_params(12),
    "counting": {"array": ("array", None, ""), "size": ("int", (4, 20), 10),
                 "order": ("choice", ["random", "sorted", "reversed"], "random"), "seed": ("int", (0, 9999), 7)},
    "linear": {**_sort_params(), "target": ("int", (0, 999), 0)},
    "binary": {**_sort_params(12), "target": ("int", (0, 999), 0)},
    "stackqueue": {"mode": ("choice", ["stack", "queue"], "stack"), "ops": ("ops", None, "")},
    "linkedlist": {"ops": ("ops", None, "")},
    "bst": {"array": ("array", None, ""), "size": ("int", (3, 15), 9), "seed": ("int", (0, 9999), 5),
            "find": ("int", (0, 999), 0), "remove": ("int", (0, 999), 0)},
    "avl": {"array": ("array", None, ""), "size": ("int", (3, 15), 9), "order": ("choice", ["sorted", "random"], "sorted"),
            "seed": ("int", (0, 9999), 5)},
    "trie": {"words": ("words", None, ""), "find": ("words", None, "")},
    "unionfind": {"n": ("int", (2, 12), 8), "ops": ("ops", None, "")},
    "hashtable": {"array": ("array", None, ""), "size": ("int", (3, 14), 8), "buckets": ("int", (3, 13), 7),
                  "method": ("choice", ["chain", "probe"], "chain"), "seed": ("int", (0, 9999), 11)},
    "bfs": {"graph": ("choice", ["tree", "city", "web"], "tree"), "start": ("choice", LETTERS, "A")},
    "dfs": {"graph": ("choice", ["tree", "city", "web"], "tree"), "start": ("choice", LETTERS, "A")},
    "dijkstra": {"graph": ("choice", ["city", "tree", "web"], "city"), "start": ("choice", LETTERS, "A"),
                 "target": ("choice", LETTERS + ["I", "J"], "G")},
    "astar": {"maze": ("choice", list(graphs.MAZES), "wall"), "heuristic": ("choice", ["manhattan", "zero"], "manhattan")},
    "mst": {"graph": ("choice", ["city", "tree", "web"], "city")},
    "prim": {"graph": ("choice", ["city", "tree", "web"], "city"), "start": ("choice", LETTERS, "A")},
    "bellman": {"graph": ("choice", ["neg", "negcycle"], "neg"), "start": ("choice", ["S"] + LETTERS[:5], "S")},
    "floyd": {"graph": ("choice", ["five", "neg"], "five")},
    "topo": {"graph": ("choice", list(graphs.DAGS), "courses")},
    "fib": {"n": ("int", (2, 12), 6), "method": ("choice", ["memo", "naive", "table"], "memo")},
    "coins": {"coins": ("choice", list(dp.COINS), "tricky"), "amount": ("int", (1, 30), 6)},
    "lis": {"array": ("array", None, ""), "size": ("int", (4, 16), 10), "seed": ("int", (0, 9999), 7)},
    "matrixchain": {"dims": ("choice", list(dp.CHAINS), "four")},
    "knapsack": {"items": ("choice", list(dp.ITEMS), "camp"), "capacity": ("int", (1, 12), 7)},
    "lcs": {"a": ("text", None, "ABCBDAB"), "b": ("text", None, "BDCABA")},
    "editdist": {"a": ("text", None, "kitten"), "b": ("text", None, "sitting")},
    "hanoi": {"disks": ("int", (1, 6), 3)},
    "nqueens": {"board": ("int", (4, 7), 4)},
    "sudoku": {"puzzle": ("choice", list(recursion.PUZZLES), "mini")},
    "rabinkarp": {"text": ("text", None, "2359023141526739921"), "pattern": ("text", None, "31415"),
                  "q": ("choice", [13, 101], 13)},
    "boyermoore": {"text": ("text", None, "HEREISASIMPLEEXAMPLE"), "pattern": ("text", None, "EXAMPLE")},
    "sieve": {"n": ("int", (10, 120), 60)},
    "hull": {"count": ("int", (3, 24), 12), "seed": ("int", (0, 9999), 4)},
    "kmp": {"text": ("text", None, "ABABDABACDABABCABAB"), "pattern": ("text", None, "ABABCABAB")},
}

# data drawn in the editor (hidden settings: no row in the settings pane)
for _t in ("bfs", "dfs", "dijkstra", "mst", "prim", "topo", "bellman", "floyd"):
    PARAMS[_t]["custom"] = ("custom", None, None)
PARAMS["astar"]["grid"] = ("custom", None, None)

# ready-made inputs offered under every text field
PRESETS = {
    "array": ["5, 1, 4, 2, 8", "9, 8, 7, 6, 5, 4, 3, 2, 1", "1, 2, 3, 4, 5, 6, 7, 8", "3, 3, 1, 1, 2, 2",
              "38, 27, 43, 3, 9, 82, 10", "170, 45, 75, 90, 802, 24, 2, 66"],
    "ops_stackqueue": [structures.STACK_OPS, "push 1, push 2, push 3, pop, pop, pop",
                       "push 4, pop, push 6, push 9, peek, pop, push 2"],
    "ops_linkedlist": [structures.LIST_OPS, "append 1, append 2, append 3, reverse",
                       "prepend 3, prepend 2, prepend 1, delete 2, find 3, find 8"],
    "a_lcs": ["ABCBDAB", "AGGTAB", "algoritma", "kitap"], "b_lcs": ["BDCABA", "GXTXAYB", "logaritma", "kayıt"],
    "a_editdist": ["kitten", "sunday", "algoritma", "kalem"], "b_editdist": ["sitting", "saturday", "logaritma", "kelime"],
    "ops_unionfind": [structures.UF_OPS, "union 0 1, union 1 2, union 2 3, find 3, find 0",
                      "union 4 5, union 6 7, union 4 6, find 7, union 0 4, find 5"],
    "words_trie": [structures.TRIE_WORDS, "tea, ten, to, inn, in, i", "ağaç, ağa, ağır, at, ata, atlas"],
    "find_trie": [structures.TRIE_FIND, "te, tea, inn, ink", "ağa, ağ, at, ay"],
    "text_rabinkarp": ["2359023141526739921", "3141592653589793238", "ABRACADABRA"],
    "pattern_rabinkarp": ["31415", "26", "ABRA"],
    "text_boyermoore": ["HEREISASIMPLEEXAMPLE", "ABABDABACDABABCABAB", "TRUSTHARDTOOTHBRUSHES"],
    "pattern_boyermoore": ["EXAMPLE", "ABAB", "TOOTH"],
    "text_kmp": ["ABABDABACDABABCABAB", "AABAACAADAABAABA", "bir ar bir arı bir arıza"],
    "pattern_kmp": ["ABABCABAB", "AABA", "arı"],
}


def presets(topic: str, key: str) -> list[str]:
    return PRESETS.get(f"{key}_{topic}") or PRESETS.get(key) or []


# concepts listed in the sidebar for every topic (glossary keys)
CONCEPTS = {
    "bubble": ["algorithm", "unsorted_array", "comparison", "swap", "bubble_pass", "early_exit", "big_o", "bubble_cost",
               "stable_sort", "in_place"],
    "selection": ["algorithm", "unsorted_array", "selection_min", "comparison", "swap", "selection_cost", "big_o",
                  "stable_sort"],
    "insertion": ["insertion_idea", "insertion_key", "comparison", "shift", "insertion_cost", "adaptive", "big_o"],
    "merge": ["divide_conquer", "recursion", "merge_step", "comparison", "merge_cost", "stable_sort", "in_place",
              "n_log_n"],
    "quick": ["divide_conquer", "pivot", "partition", "comparison", "swap", "quick_cost", "n_log_n", "recursion"],
    "heap": ["heap_tree", "heap_property", "build_heap", "sift_down", "heap_extract", "heap_cost", "priority_queue"],
    "radix": ["radix_idea", "radix_digit", "bucket", "stable_sort", "radix_cost", "comparison"],
    "linear": ["search_problem", "comparison", "linear_cost", "big_o"],
    "binary": ["search_problem", "sorted_input", "middle", "halving", "log_time", "big_o"],
    "stackqueue": ["stack", "queue", "push_pop", "lifo", "fifo", "underflow", "call_stack"],
    "linkedlist": ["linked_list", "pointer", "traversal", "linear_access", "reverse_list", "big_o"],
    "bst": ["tree", "bst_property", "bst_search", "tree_height", "bst_delete", "successor", "inorder"],
    "hashtable": ["hash_table", "hash_function", "collision", "chaining", "linear_probing", "hash_lookup", "load_factor"],
    "bfs": ["graph", "bfs_queue", "fifo", "visited_set", "shortest_hops", "graph_cost"],
    "dfs": ["graph", "dfs_stack", "recursion", "backtrack", "visited_set", "graph_cost"],
    "dijkstra": ["weighted_graph", "dijkstra_idea", "priority_queue", "relaxation", "greedy_choice", "shortest_path"],
    "astar": ["astar_idea", "f_score", "heuristic", "priority_queue", "shortest_path"],
    "mst": ["weighted_graph", "spanning_tree", "greedy_choice", "union_find", "cycle"],
    "topo": ["dag", "in_degree", "topological_order", "cycle", "fifo"],
    "fib": ["recurrence", "base_case", "recursion", "overlapping", "memoization", "tabulation", "exponential"],
    "knapsack": ["dynamic_programming", "knapsack_problem", "subproblem", "optimal_substructure", "traceback",
                 "dp_cost", "greedy_choice"],
    "lcs": ["dynamic_programming", "lcs_problem", "subproblem", "optimal_substructure", "traceback", "dp_cost"],
    "editdist": ["dynamic_programming", "edit_problem", "subproblem", "traceback", "dp_cost"],
    "hanoi": ["recursion", "hanoi_rule", "base_case", "call_stack", "exponential"],
    "nqueens": ["backtracking", "constraint", "dead_end", "search_tree"],
    "kmp": ["string_matching", "prefix_function", "kmp_skip", "big_o"],
    "shell": ["shell_idea", "gap_sequence", "comparison", "swap", "shell_cost", "insertion_idea"],
    "counting": ["counting_idea", "count_array", "prefix_sum", "stable_sort", "counting_cost", "comparison"],
    "avl": ["avl_balance", "avl_rotation", "bst_property", "tree_height", "big_o"],
    "trie": ["trie_idea", "shared_prefix", "trie_search", "tree"],
    "unionfind": ["disjoint_sets", "union_find", "union_rank", "path_compression"],
    "bellman": ["weighted_graph", "bellman_idea", "relaxation", "negative_cycle", "early_exit", "shortest_path"],
    "floyd": ["floyd_idea", "dynamic_programming", "weighted_graph", "shortest_path"],
    "prim": ["spanning_tree", "prim_idea", "cut_property", "greedy_choice", "priority_queue"],
    "coins": ["coin_problem", "subproblem", "optimal_substructure", "greedy_choice", "traceback", "dp_cost"],
    "lis": ["lis_problem", "subproblem", "optimal_substructure", "traceback", "dp_cost"],
    "matrixchain": ["matrix_chain", "subproblem", "optimal_substructure", "dp_cost"],
    "sudoku": ["sudoku_rules", "backtracking", "constraint", "dead_end", "search_tree"],
    "rabinkarp": ["string_matching", "hash_function", "rolling_hash", "hash_collision"],
    "boyermoore": ["string_matching", "bad_character", "right_to_left"],
    "sieve": ["sieve_idea", "prime", "multiple", "sqrt_bound", "sieve_cost"],
    "hull": ["convex_hull", "orientation", "hull_cost", "stack"],
}

# what kind of own data a lesson takes (shown in the sidebar)
_BUILD = {
    "bubble": sorting.build_bubble, "selection": sorting.build_selection, "insertion": sorting.build_insertion,
    "merge": sorting.build_merge, "quick": sorting.build_quick, "heap": sorting.build_heap, "radix": sorting.build_radix,
    "linear": sorting.build_linear, "binary": sorting.build_binary,
    "stackqueue": structures.build_stackqueue, "linkedlist": structures.build_linkedlist, "bst": structures.build_bst,
    "hashtable": structures.build_hashtable,
    "bfs": lambda graph="tree", start="A", custom=None: graphs.build_bfs(graph, start, custom),
    "dfs": lambda graph="tree", start="A", custom=None: graphs.build_dfs(graph, start, custom),
    "dijkstra": lambda graph="city", start="A", target="G", custom=None: graphs.build_dijkstra(graph, start, target,
                                                                                              custom),
    "astar": graphs.build_astar,
    "mst": lambda graph="city", custom=None: graphs.build_mst(graph, custom),
    "topo": lambda graph="courses", custom=None: graphs.build_topo(graph, custom),
    "fib": dp.build_fib, "knapsack": dp.build_knapsack, "lcs": dp.build_lcs, "editdist": dp.build_editdist,
    "hanoi": recursion.build_hanoi, "nqueens": lambda board=4: recursion.build_nqueens(board), "kmp": recursion.build_kmp,
    "shell": sorting.build_shell, "counting": sorting.build_counting,
    "avl": structures.build_avl, "trie": structures.build_trie, "unionfind": structures.build_unionfind,
    "bellman": lambda graph="neg", start="S", custom=None: graphs.build_bellman(graph, start, custom),
    "floyd": lambda graph="five", custom=None: graphs.build_floyd(graph, custom),
    "prim": lambda graph="city", start="A", custom=None: graphs.build_prim(graph, start, custom),
    "coins": dp.build_coins, "lis": dp.build_lis, "matrixchain": dp.build_matrixchain,
    "sudoku": recursion.build_sudoku, "rabinkarp": strings.build_rabinkarp, "boyermoore": strings.build_boyermoore,
    "sieve": mathgeo.build_sieve, "hull": mathgeo.build_hull,
}

INPUT_ERRORS = (sorting.ArrayError, structures.OpsError)


def defaults(topic: str) -> dict:
    return {k: v[2] for k, v in PARAMS[topic].items()}


GRAPH_TOPICS = ("bfs", "dfs", "dijkstra", "mst", "prim", "topo", "bellman", "floyd")
DIRECTED = ("topo", "bellman", "floyd")
NEGATIVE = ("bellman", "floyd")


def build(topic: str, lang: str = "en", **params) -> Trace:
    """Run ``topic`` with its defaults overridden by ``params`` (unknown keys are ignored)."""
    p = defaults(topic)
    p.update({k: v for k, v in params.items() if k in p and v is not None})
    if p.get("custom") is not None:
        p["custom"] = graphs.clean_graph(p["custom"], topic in NEGATIVE)
    for k, (kind, spec, _d) in PARAMS[topic].items():
        if kind == "int":
            p[k] = max(spec[0], min(spec[1], int(p[k])))
        elif kind == "choice" and p[k] not in spec:
            p[k] = PARAMS[topic][k][2]
    tr = _BUILD[topic](**p)
    tr.meta["topic"] = topic
    return tr
