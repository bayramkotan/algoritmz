"""One diagram class per kind of lesson; VIEW_FOR maps every topic to its class."""
from __future__ import annotations

from .bars_view import BarsView
from .graph_view import GraphView
from .ds_views import BSTView, HashView, LinkedListView, StackQueueView
from .table_views import DPTableView, FibView
from .grid_views import AStarView, HanoiView, KMPView, QueensView

VIEW_FOR = {t: BarsView for t in ("bubble", "selection", "insertion", "merge", "quick", "heap", "radix", "linear",
                                  "binary")}
VIEW_FOR.update({t: GraphView for t in ("bfs", "dfs", "dijkstra", "mst", "topo")})
VIEW_FOR.update({"astar": AStarView, "nqueens": QueensView, "hanoi": HanoiView, "kmp": KMPView})
VIEW_FOR.update({"knapsack": DPTableView, "lcs": DPTableView, "editdist": DPTableView, "fib": FibView})
VIEW_FOR.update({"stackqueue": StackQueueView, "linkedlist": LinkedListView, "bst": BSTView, "hashtable": HashView})
