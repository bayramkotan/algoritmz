"""Graph algorithms on small built-in graphs, run for real and recorded step by step.

Graphs are drawn in a unit square: every node has a position (x, y) in 0…1. Neighbours
are always visited in alphabetical order, so the runs (and the npm / crates.io ports)
are deterministic.

State keys (the graph view draws them):
    cur      node being processed            edge    [u, v] edge being looked at
    seen     discovered nodes                done    finished nodes
    frontier queue / stack / priority list   tree    edges chosen so far [[u, v], …]
    dist     {node: distance or level}       path    final path [nodes]
    comp     {node: component id} (Kruskal)  indeg   {node: in-degree} (topological sort)
"""
from __future__ import annotations

from .trace import Recorder, Trace

INF = 10 ** 9

GRAPHS = {
    # weighted, undirected: a small road map
    "city": {
        "pos": {"A": (0.06, 0.50), "B": (0.27, 0.14), "C": (0.25, 0.84), "D": (0.50, 0.46), "E": (0.73, 0.12),
                "F": (0.74, 0.80), "G": (0.95, 0.46), "H": (0.50, 0.95)},
        "edges": [("A", "B", 4), ("A", "C", 2), ("B", "C", 1), ("B", "D", 5), ("C", "D", 8), ("C", "H", 10),
                  ("D", "E", 3), ("D", "F", 6), ("D", "H", 2), ("E", "G", 4), ("F", "G", 1), ("H", "F", 3),
                  ("B", "E", 11)],
    },
    # a tree with one extra edge: BFS and DFS orders differ a lot
    "tree": {
        "pos": {"A": (0.50, 0.06), "B": (0.24, 0.34), "C": (0.76, 0.34), "D": (0.10, 0.66), "E": (0.36, 0.66),
                "F": (0.64, 0.66), "G": (0.90, 0.66), "H": (0.24, 0.94), "I": (0.50, 0.94)},
        "edges": [("A", "B", 3), ("A", "C", 2), ("B", "D", 4), ("B", "E", 1), ("C", "F", 5), ("C", "G", 2),
                  ("E", "H", 2), ("E", "I", 6), ("F", "I", 1)],
    },
    # a denser web with cycles
    "web": {
        "pos": {"A": (0.08, 0.20), "B": (0.36, 0.08), "C": (0.66, 0.14), "D": (0.92, 0.30), "E": (0.20, 0.56),
                "F": (0.50, 0.46), "G": (0.80, 0.62), "H": (0.10, 0.92), "I": (0.44, 0.88), "J": (0.80, 0.94)},
        "edges": [("A", "B", 7), ("A", "E", 3), ("B", "C", 2), ("B", "F", 6), ("C", "D", 4), ("C", "F", 3),
                  ("D", "G", 5), ("E", "F", 4), ("E", "H", 6), ("F", "G", 2), ("F", "I", 5), ("G", "J", 3),
                  ("H", "I", 2), ("I", "J", 8), ("A", "F", 9), ("D", "J", 12)],
    },
}

DAGS = {
    # directed acyclic: courses and their prerequisites
    "courses": {
        "pos": {"D": (0.06, 0.20), "A": (0.06, 0.78), "F": (0.34, 0.08), "B": (0.34, 0.50), "H": (0.34, 0.92),
                "C": (0.64, 0.28), "G": (0.64, 0.74), "E": (0.94, 0.50)},
        "edges": [("D", "F", 1), ("D", "B", 1), ("A", "B", 1), ("A", "H", 1), ("F", "C", 1), ("B", "C", 1),
                  ("B", "G", 1), ("H", "G", 1), ("C", "E", 1), ("G", "E", 1)],
    },
    # getting dressed (the classic example)
    "dress": {
        "pos": {"B": (0.08, 0.16), "A": (0.08, 0.60), "E": (0.36, 0.30), "C": (0.36, 0.78), "H": (0.62, 0.12),
                "D": (0.62, 0.56), "G": (0.92, 0.36), "F": (0.92, 0.84)},
        "edges": [("B", "E", 1), ("A", "E", 1), ("A", "C", 1), ("E", "H", 1), ("E", "D", 1), ("C", "F", 1),
                  ("H", "G", 1), ("D", "G", 1), ("D", "F", 1)],
    },
    # a cycle hidden inside: Kahn's algorithm notices it
    "cycle": {
        "pos": {"A": (0.08, 0.50), "B": (0.34, 0.16), "C": (0.34, 0.84), "D": (0.62, 0.50), "E": (0.90, 0.16),
                "F": (0.90, 0.84)},
        "edges": [("A", "B", 1), ("A", "C", 1), ("B", "D", 1), ("D", "E", 1), ("E", "B", 1), ("C", "F", 1)],
    },
}


def graph(name: str, directed: bool = False) -> dict:
    g = (DAGS if directed else GRAPHS).get(name) or (DAGS["courses"] if directed else GRAPHS["city"])
    nodes = sorted(g["pos"])
    adj: dict[str, list[tuple[str, int]]] = {u: [] for u in nodes}
    for u, v, w in g["edges"]:
        adj[u].append((v, w))
        if not directed:
            adj[v].append((u, w))
    for u in adj:
        adj[u].sort()
    return {"nodes": nodes, "adj": adj, "edges": [list(e) for e in g["edges"]], "pos": g["pos"], "directed": directed}


def _rec(g: dict) -> Recorder:
    return Recorder(cur=None, edge=[], seen=[], done=[], frontier=[], tree=[], dist={}, path=[], comp={}, indeg={},
                    order=[])


def _start(name: str, g: dict, start: str) -> str:
    return start if start in g["nodes"] else g["nodes"][0]


# ====================================================================== breadth-first search
def build_bfs(graph_name="tree", start="A") -> Trace:
    g = graph(graph_name)
    s = _start(graph_name, g, start)
    rec = _rec(g)
    rec.set(seen=[s], frontier=[s], dist={s: 0})
    rec.add("bf_start", f"queue = [{s}]   ·   level({s}) = 0", "bfs_queue", active=[f"node:{s}"], s=s)
    order = []
    while rec.state["frontier"]:
        q = rec.state["frontier"]
        u = q.pop(0)
        rec.t = len(order)
        order.append(u)
        rec.set(cur=u, edge=[], order=list(order))
        rec.add("bf_dequeue", f"u = dequeue() = {u}   ·   level = {rec.state['dist'][u]}", "fifo",
                active=[f"node:{u}"], u=u, d=rec.state["dist"][u], t=len(order) - 1)
        for v, _w in g["adj"][u]:
            rec.set(edge=[u, v])
            if v in rec.state["seen"]:
                rec.add("bf_seen", f"{u} → {v}:  {v} ∈ seen", "visited_set", wires=[f"edge:{u}:{v}"], u=u, v=v)
                continue
            rec.state["seen"].append(v)
            rec.state["frontier"].append(v)
            rec.state["dist"][v] = rec.state["dist"][u] + 1
            rec.state["tree"].append([u, v])
            rec.add("bf_enqueue", f"{u} → {v}:  enqueue({v})   ·   level({v}) = {rec.state['dist'][v]}", "bfs_queue",
                    active=[f"node:{v}"], wires=[f"edge:{u}:{v}"], u=u, v=v, d=rec.state["dist"][v])
        rec.state["done"].append(u)
        rec.set(edge=[])
    rec.t = len(order)
    rec.set(cur=None, edge=[])
    rec.add("bf_done", " → ".join(order), "shortest_hops", order=" → ".join(order), k=len(order))
    return rec.trace("bfs", graph=g, result={"order": order, "dist": dict(rec.state["dist"])})


# ====================================================================== depth-first search
def build_dfs(graph_name="tree", start="A") -> Trace:
    g = graph(graph_name)
    s = _start(graph_name, g, start)
    rec = _rec(g)
    rec.add("df_start", f"dfs({s})", "dfs_stack", active=[f"node:{s}"], s=s)
    order: list[str] = []

    def visit(u: str, parent: str | None) -> None:
        rec.t = len(order)
        order.append(u)
        rec.state["seen"].append(u)
        rec.state["frontier"].append(u)
        if parent is not None:
            rec.state["tree"].append([parent, u])
        rec.set(cur=u, edge=[], order=list(order))
        rec.add("df_visit", f"dfs({u})   ·   stack = [{', '.join(rec.state['frontier'])}]", "dfs_stack",
                active=[f"node:{u}"], u=u, depth=len(rec.state["frontier"]) - 1)
        for v, _w in g["adj"][u]:
            rec.set(cur=u, edge=[u, v])
            if v in rec.state["seen"]:
                rec.add("df_seen", f"{u} → {v}:  {v} ∈ seen", "visited_set", wires=[f"edge:{u}:{v}"], u=u, v=v)
                continue
            rec.add("df_go", f"{u} → {v}:  dfs({v})", "recursion", wires=[f"edge:{u}:{v}"], u=u, v=v)
            visit(v, u)
            rec.set(cur=u, edge=[])
        rec.state["frontier"].pop()
        rec.state["done"].append(u)
        back = rec.state["frontier"][-1] if rec.state["frontier"] else None
        rec.set(cur=back, edge=[])
        rec.add("df_back", f"{u} ✓   ·   stack = [{', '.join(rec.state['frontier'])}]", "backtrack",
                active=[f"node:{u}"], u=u, b=back or "—")

    visit(s, None)
    rec.t = len(order)
    rec.set(cur=None, edge=[])
    rec.add("df_done", " → ".join(order), "dfs_stack", order=" → ".join(order), k=len(order))
    return rec.trace("dfs", graph=g, result={"order": order, "finish": list(rec.state["done"])})


# ====================================================================== Dijkstra
def _path(prev: dict, t: str) -> list[str]:
    out = []
    while t is not None:
        out.append(t)
        t = prev.get(t)
    return out[::-1]


def build_dijkstra(graph_name="city", start="A", target="G") -> Trace:
    g = graph(graph_name)
    s = _start(graph_name, g, start)
    tgt = target if target in g["nodes"] else g["nodes"][-1]
    rec = _rec(g)
    dist = {u: INF for u in g["nodes"]}
    dist[s] = 0
    prev: dict[str, str | None] = {s: None}

    def show() -> dict:
        return {u: (d if d < INF else None) for u, d in dist.items()}

    def pq() -> list:
        return [f"{u}:{dist[u]}" for u in sorted((u for u in g["nodes"] if u not in rec.state["done"] and dist[u] < INF),
                                                 key=lambda x: (dist[x], x))]

    rec.set(dist=show(), seen=[s])
    rec.set(frontier=pq())
    rec.add("dj_start", f"d({s}) = 0   ·   d(·) = ∞", "dijkstra_idea", active=[f"node:{s}"], s=s, tg=tgt)
    step = 0
    while True:
        cand = [u for u in g["nodes"] if u not in rec.state["done"] and dist[u] < INF]
        if not cand:
            break
        u = min(cand, key=lambda x: (dist[x], x))
        rec.t = step
        step += 1
        rec.set(cur=u, edge=[])
        rec.add("dj_pop", f"u = {u}   ·   d({u}) = {dist[u]}  (min)", "priority_queue", active=[f"node:{u}"],
                u=u, d=dist[u])
        for v, w in g["adj"][u]:
            if v in rec.state["done"]:
                continue
            old = dist[v]
            new = dist[u] + w
            rec.set(edge=[u, v])
            if new < old:
                dist[v] = new
                prev[v] = u
                if v not in rec.state["seen"]:
                    rec.state["seen"].append(v)
                rec.set(dist=show(), frontier=pq(), tree=[[prev[x], x] for x in g["nodes"] if prev.get(x)])
                rec.add("dj_relax", f"d({v}) = min({'∞' if old >= INF else old}, {dist[u]} + {w}) = {new}", "relaxation",
                        active=[f"node:{v}"], wires=[f"edge:{u}:{v}"], u=u, v=v, w=w, old="∞" if old >= INF else old,
                        new=new)
            else:
                rec.add("dj_keep", f"d({v}) = {old} ≤ {dist[u]} + {w} = {new}", "relaxation", wires=[f"edge:{u}:{v}"],
                        u=u, v=v, w=w, old=old, new=new)
        rec.state["done"].append(u)
        rec.set(edge=[], frontier=pq())
        rec.add("dj_final", f"d({u}) = {dist[u]}  ✓", "greedy_choice", active=[f"node:{u}"], u=u, d=dist[u])
    rec.t = step
    path = _path(prev, tgt) if dist[tgt] < INF else []
    rec.set(cur=None, edge=[], path=path)
    rec.add("dj_done", f"{' → '.join(path)}   ·   d({tgt}) = {dist[tgt]}", "shortest_path", tg=tgt, d=dist[tgt],
            path=" → ".join(path))
    return rec.trace("dijkstra", graph=g, result={"dist": show(), "path": path})


# ====================================================================== Kruskal's minimum spanning tree
def build_mst(graph_name="city") -> Trace:
    g = graph(graph_name)
    rec = _rec(g)
    parent = {u: u for u in g["nodes"]}

    def find(x: str) -> str:
        while parent[x] != x:
            x = parent[x]
        return x

    edges = sorted(g["edges"], key=lambda e: (e[2], e[0], e[1]))
    rec.set(comp={u: u for u in g["nodes"]}, frontier=[f"{u}{v}:{w}" for u, v, w in edges])
    rec.add("ms_start", "sort(E) by w:  " + ", ".join(f"{u}{v}={w}" for u, v, w in edges[:6]) + " …", "spanning_tree",
            n=len(g["nodes"]), m=len(edges))
    total = 0
    taken = 0
    for k, (u, v, w) in enumerate(edges):
        rec.t = k
        ru, rv = find(u), find(v)
        rec.set(edge=[u, v], frontier=[f"{a}{b}:{c}" for a, b, c in edges[k + 1:]])
        rec.add("ms_consider", f"{u}{v} = {w}   ·   find({u}) = {ru}, find({v}) = {rv}", "union_find",
                wires=[f"edge:{u}:{v}"], u=u, v=v, w=w, ru=ru, rv=rv)
        if ru == rv:
            rec.add("ms_reject", f"{ru} = {rv}  ⇒  cycle", "cycle", wires=[f"edge:{u}:{v}"], u=u, v=v, w=w)
            continue
        parent[rv] = ru
        total += w
        taken += 1
        rec.state["tree"].append([u, v])
        rec.set(comp={x: find(x) for x in g["nodes"]})
        rec.add("ms_take", f"T ← T ∪ {{{u}{v}}}   ·   Σw = {total}", "greedy_choice", active=[f"node:{u}", f"node:{v}"],
                wires=[f"edge:{u}:{v}"], u=u, v=v, w=w, total=total)
        if taken == len(g["nodes"]) - 1:
            break
    rec.t = len(edges)
    rec.set(edge=[], frontier=[])
    rec.add("ms_done", f"|T| = {taken}   ·   Σw = {total}", "spanning_tree", total=total, k=taken)
    return rec.trace("mst", graph=g, result={"tree": [list(e) for e in rec.state["tree"]], "total": total})


# ====================================================================== topological sort (Kahn)
def build_topo(graph_name="courses") -> Trace:
    g = graph(graph_name, directed=True)
    rec = _rec(g)
    indeg = {u: 0 for u in g["nodes"]}
    for u, v, _w in g["edges"]:
        indeg[v] += 1
    ready = [u for u in g["nodes"] if indeg[u] == 0]
    rec.set(indeg=dict(indeg), frontier=list(ready))
    rec.add("to_start", "in(·) = " + ", ".join(f"{u}:{indeg[u]}" for u in g["nodes"]), "in_degree",
            ready=", ".join(ready))
    order: list[str] = []
    while rec.state["frontier"]:
        u = rec.state["frontier"].pop(0)
        rec.t = len(order)
        order.append(u)
        rec.state["done"].append(u)
        rec.set(cur=u, edge=[], order=list(order))
        rec.add("to_take", f"order = [{', '.join(order)}]", "topological_order", active=[f"node:{u}"], u=u)
        for v, _w in g["adj"][u]:
            indeg[v] -= 1
            rec.set(edge=[u, v], indeg=dict(indeg))
            if indeg[v] == 0:
                rec.state["frontier"].append(v)
                rec.add("to_ready", f"in({v}) = {indeg[v]}   ⇒   queue ← {v}", "in_degree", active=[f"node:{v}"],
                        wires=[f"edge:{u}:{v}"], u=u, v=v)
            else:
                rec.add("to_dec", f"in({v}) = {indeg[v]}", "in_degree", wires=[f"edge:{u}:{v}"], u=u, v=v, d=indeg[v])
    rec.t = len(order)
    rec.set(cur=None, edge=[])
    if len(order) < len(g["nodes"]):
        left = [u for u in g["nodes"] if u not in order]
        rec.add("to_cycle", f"|order| = {len(order)} < {len(g['nodes'])}   ·   {', '.join(left)}", "cycle",
                left=", ".join(left))
    else:
        rec.add("to_done", " → ".join(order), "topological_order", order=" → ".join(order))
    return rec.trace("topo", graph=g, result={"order": order})


# ====================================================================== A* on a grid
COLS, ROWS = 14, 9
MAZES = {
    "open": [],
    "wall": [(6, y) for y in range(0, 7)] + [(9, y) for y in range(2, 9)],
    "maze": ([(3, y) for y in range(0, 6)] + [(6, y) for y in range(3, 9)] + [(9, y) for y in range(0, 6)]
             + [(11, y) for y in range(4, 9)] + [(4, 7), (5, 7)]),
    "rooms": ([(x, 4) for x in range(0, 14) if x not in (2, 10)] + [(7, y) for y in range(0, 9) if y not in (2, 6)]),
}
START, GOAL = (1, 4), (12, 4)


def _cell(c) -> str:
    return f"{c[0]},{c[1]}"


def build_astar(maze="wall", heuristic="manhattan") -> Trace:
    walls = set(MAZES.get(maze, MAZES["wall"]))
    walls.discard(START)
    walls.discard(GOAL)

    def h(c) -> int:
        return (abs(c[0] - GOAL[0]) + abs(c[1] - GOAL[1])) if heuristic == "manhattan" else 0

    rec = Recorder(walls=[_cell(w) for w in sorted(walls)], start=_cell(START), goal=_cell(GOAL), cols=COLS, rows=ROWS,
                   open={}, closed=[], cur=None, path=[], nb=[], g={})
    g = {START: 0}
    prev: dict = {START: None}
    openl = [(h(START), h(START), 0, START)]
    cnt = 1
    closed: set = set()
    rec.set(open={_cell(START): [0, h(START)]}, g={_cell(START): 0})
    rec.add("as_start", f"f(S) = g + h = 0 + {h(START)} = {h(START)}", "astar_idea", h=h(START))
    step = 0
    found = False
    while openl:
        best = min(openl)
        openl.remove(best)
        f, hh, _k, c = best
        if c in closed:
            continue
        closed.add(c)
        rec.t = step
        step += 1
        rec.state["open"].pop(_cell(c), None)
        rec.state["closed"].append(_cell(c))
        rec.set(cur=_cell(c), nb=[])
        if c == GOAL:
            found = True
            rec.add("as_goal", f"G: g = {g[c]}", "astar_idea", active=[f"cell:{_cell(c)}"], d=g[c])
            break
        nbs = []
        for dx, dy in ((1, 0), (0, 1), (-1, 0), (0, -1)):
            n = (c[0] + dx, c[1] + dy)
            if not (0 <= n[0] < COLS and 0 <= n[1] < ROWS) or n in walls or n in closed:
                continue
            ng = g[c] + 1
            if ng < g.get(n, INF):
                g[n] = ng
                prev[n] = c
                openl.append((ng + h(n), h(n), cnt, n))
                cnt += 1
                rec.state["open"][_cell(n)] = [ng, h(n)]
                rec.state["g"][_cell(n)] = ng
                nbs.append(_cell(n))
        rec.set(nb=nbs)
        rec.add("as_expand", f"({c[0]},{c[1]}):  f = {g[c]} + {hh} = {f}   ·   +{len(nbs)}", "f_score",
                active=[f"cell:{_cell(c)}"], x=c[0], y=c[1], g=g[c], h=hh, f=f, k=len(nbs))
    path = []
    if found:
        c = GOAL
        while c is not None:
            path.append(_cell(c))
            c = prev[c]
        path.reverse()
    rec.t = step
    rec.set(cur=None, nb=[], path=path)
    if found:
        rec.add("as_done", f"|path| = {len(path) - 1}   ·   expanded = {len(closed)}", "heuristic", d=len(path) - 1,
                k=len(closed))
    else:
        rec.add("as_none", f"expanded = {len(closed)}", "heuristic", k=len(closed))
    return rec.trace("astar", h0=heuristic == "zero", result={"length": len(path) - 1 if path else -1, "expanded": len(closed)})
