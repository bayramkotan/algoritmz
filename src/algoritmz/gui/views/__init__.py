"""One diagram class per kind of lesson; VIEW_FOR maps every topic to its class."""
from __future__ import annotations

from .bars_view import BarsView
from .graph_view import FloydView, GraphView
from .extra_views import BoyerMooreView, HullView, RabinKarpView, SieveView, SudokuView
from .ds_views import BSTView, HashView, LinkedListView, StackQueueView, TrieView, UnionFindView
from .table_views import DPTableView, FibView, RowDPView
from .grid_views import AStarView, HanoiView, KMPView, QueensView

VIEW_FOR = {t: BarsView for t in ("bubble", "selection", "insertion", "merge", "quick", "heap", "radix", "linear",
                                  "binary", "shell", "counting")}
VIEW_FOR.update({t: GraphView for t in ("bfs", "dfs", "dijkstra", "mst", "topo", "bellman", "prim")})
VIEW_FOR["floyd"] = FloydView
VIEW_FOR.update({"astar": AStarView, "nqueens": QueensView, "hanoi": HanoiView, "kmp": KMPView})
VIEW_FOR.update({"knapsack": DPTableView, "lcs": DPTableView, "editdist": DPTableView, "fib": FibView})
VIEW_FOR.update({"stackqueue": StackQueueView, "linkedlist": LinkedListView, "bst": BSTView, "hashtable": HashView,
                 "avl": BSTView})
VIEW_FOR.update({"trie": TrieView, "unionfind": UnionFindView})
VIEW_FOR.update({"matrixchain": DPTableView, "coins": RowDPView, "lis": RowDPView})
VIEW_FOR.update({"sudoku": SudokuView, "sieve": SieveView, "hull": HullView, "rabinkarp": RabinKarpView,
                 "boyermoore": BoyerMooreView})
