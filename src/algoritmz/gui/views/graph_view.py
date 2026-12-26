"""Graph algorithms: nodes and edges on the left, the algorithm's own data structure
(queue, stack, distance table, sorted edges, in-degrees) on the right."""
from __future__ import annotations

import math

from PySide6.QtCore import QPointF, QRectF, Qt
from PySide6.QtGui import QFont, QPainter, QPainterPath, QPen

from .algo_base import AlgoCanvas
from .base import DF, MF

R = 25.0
AREA = QRectF(60, 120, 700, 520)
PANEL_X = 820.0
PANEL_W = 340.0


class GraphView(AlgoCanvas):
    def set_trace(self, trace) -> None:
        super().set_trace(trace)
        g = trace.meta["graph"]
        self.g = g
        self.pos = {u: QPointF(AREA.x() + x * AREA.width(), AREA.y() + y * AREA.height()) for u, (x, y) in g["pos"].items()}

    def value_for(self, element: str):
        if self.frame is None or not element.startswith("node:"):
            return None, ""
        u = element.split(":")[1]
        dist = self.val("dist") or {}
        if u in dist:
            d = dist[u]
            return f"{u}: d = {'∞' if d is None else d}", ""
        return u, ""

    # ------------------------------------------------------------ drawing
    def draw(self, p: QPainter) -> None:
        model = self.trace.model
        self._head(p, model)
        self._edges(p, model)
        self._nodes(p, model)
        self._panel(p, model)

    def _head(self, p: QPainter, model: str) -> None:
        items = [(self.role("cur"), self.tx("lg_current")), (self.role("seen"), self.tx(
            "lg_queue" if model in ("bfs", "topo") else ("lg_stack" if model == "dfs" else "lg_reached"))),
                 (self.role("done"), self.tx("lg_done"))]
        if model == "mst":
            items = [(self.role("cur"), self.tx("lg_edge_now")), (self.pal.i, self.tx("lg_tree")),
                     (self.pal.f, self.tx("lg_cycle"))]
        self.legend(p, 60, 36, items)

    def _edge_on(self, u: str, v: str) -> bool:
        e = self.val("edge") or []
        if len(e) != 2:
            return False
        return (e[0] == u and e[1] == v) or (not self.g["directed"] and e[0] == v and e[1] == u)

    def _in_tree(self, u: str, v: str) -> bool:
        for a, b in self.val("tree") or []:
            if (a == u and b == v) or (not self.g["directed"] and a == v and b == u):
                return True
        return False

    def _on_path(self, u: str, v: str) -> bool:
        path = self.val("path") or []
        for a, b in zip(path, path[1:]):
            if (a == u and b == v) or (a == v and b == u):
                return True
        return False

    def _edges(self, p: QPainter, model: str) -> None:
        pal = self.pal
        weighted = model in ("dijkstra", "mst", "bellman", "floyd", "prim")
        reject = self.frame.phase in ("ms_reject", "be_cycle")
        pairs = {(e[0], e[1]) for e in self.g["edges"]}
        for u, v, w in self.g["edges"]:
            a, b = self.pos[u], self.pos[v]
            ang = math.atan2(b.y() - a.y(), b.x() - a.x())
            off = 9.0 if self.g["directed"] and (v, u) in pairs else 0.0
            ox, oy = -math.sin(ang) * off, math.cos(ang) * off
            a, b = QPointF(a.x() + ox, a.y() + oy), QPointF(b.x() + ox, b.y() + oy)
            pa = QPointF(a.x() + R * math.cos(ang), a.y() + R * math.sin(ang))
            pb = QPointF(b.x() - (R + 3) * math.cos(ang), b.y() - (R + 3) * math.sin(ang))
            on = self._edge_on(u, v)
            tree = self._in_tree(u, v)
            path = self._on_path(u, v)
            col, width = pal.line2, 2.0
            if tree:
                col, width = (pal.i if model == "mst" else self.alpha(pal.accent, 0.75)), 3.4
            if path:
                col, width = pal.accent, 5.0
            if on:
                col, width = (pal.f if reject else pal.accent), 4.0
                halo = self.alpha(col, 0.18)
                p.setPen(QPen(halo, width + 9, Qt.PenStyle.SolidLine, Qt.PenCapStyle.RoundCap))
                p.drawLine(pa, pb)
            p.setPen(QPen(col, width, Qt.PenStyle.SolidLine, Qt.PenCapStyle.RoundCap))
            p.drawLine(pa, pb)
            if self.g["directed"]:
                self._arrowhead(p, (pa.x(), pa.y()), (pb.x(), pb.y()), col, 11)
            if on and 0.0 <= self.progress < 1.0:
                path_ = QPainterPath(pa)
                path_.lineTo(pb)
                self._pulse(p, path_, col)
            st = QPainterPath(pa)
            st.lineTo(pb)
            from PySide6.QtGui import QPainterPathStroker
            sk = QPainterPathStroker()
            sk.setWidth(14)
            concept = {"mst": "union_find", "dijkstra": "relaxation", "topo": "dag", "bellman": "relaxation",
                       "floyd": "floyd_idea", "prim": "cut_property"}.get(model, "graph")
            self.hit(sk.createStroke(st), f"edge:{u}:{v}", concept)
            if weighted:
                m = QPointF((a.x() + b.x()) / 2 + ox * 1.6, (a.y() + b.y()) / 2 + oy * 1.6)
                r = QRectF(m.x() - 16, m.y() - 12, 32, 24)
                fill = col if (on or path or tree) else pal.surface
                p.setPen(QPen(pal.line2 if fill == pal.surface else fill, 1))
                p.setBrush(fill)
                p.drawRoundedRect(r, 8, 8)
                p.setPen(self.ink_on(fill) if fill != pal.surface else pal.muted)
                p.setFont(MF(11.5, QFont.Weight.DemiBold))
                p.drawText(r, Qt.AlignmentFlag.AlignCenter, str(w))

    def _nodes(self, p: QPainter, model: str) -> None:
        pal = self.pal
        cur = self.val("cur")
        seen = set(self.val("seen") or [])
        done = set(self.val("done") or [])
        front = set(self.val("frontier") or []) if model in ("bfs", "dfs", "topo") else set()
        path = set(self.val("path") or [])
        comp = self.val("comp") or {}
        dist = self.val("dist") or {}
        indeg = self.val("indeg") or {}
        order = self.val("order") or []
        sizes: dict[str, int] = {}
        for r in comp.values():
            sizes[r] = sizes.get(r, 0) + 1
        roots = sorted(r for r, k in sizes.items() if k > 1)
        for u, c in self.pos.items():
            rect = QRectF(c.x() - R, c.y() - R, 2 * R, 2 * R)
            fill, border, fg = pal.surface2, pal.line2, pal.text
            if model == "mst" and comp.get(u) in roots:
                k = (pal.h, pal.g, pal.z, pal.r, pal.pos)[roots.index(comp[u]) % 5]
                fill, border, fg = self.mix(pal.surface2, k, 0.55), k, pal.text
            elif u in done:
                fill, border, fg = self.mix(pal.surface2, pal.i, 0.8), pal.i, self.ink_on(pal.i)
            elif u in front or (model in ("dijkstra", "bellman", "prim") and u in seen):
                fill, border = self.mix(pal.surface2, pal.o, 0.22), pal.o
            if u in path:
                border = pal.accent
            if u == cur:
                fill, border, fg = pal.accent, pal.accent, self.ink_on(pal.accent)
                self.glow(p, c, R * 2.2, pal.accent, 0.45)
            p.setPen(QPen(border, 2.4 if (u == cur or u in path) else 1.6))
            p.setBrush(fill)
            p.drawEllipse(rect)
            p.setPen(fg)
            p.setFont(DF(17))
            p.drawText(rect, Qt.AlignmentFlag.AlignCenter, u)
            self.hit(rect, f"node:{u}", "graph")
            self.hover_ring(p, rect.adjusted(-5, -5, 5, 5), f"node:{u}", 30)
            badge = None
            if model in ("dijkstra", "bfs", "bellman", "prim") and u in dist:
                d = dist[u]
                badge = ("∞" if d is None else str(d))
            elif model in ("dijkstra", "bellman", "prim"):
                badge = "∞"
            elif model == "topo" and u in indeg:
                badge = f"in {indeg[u]}"
            elif model == "dfs" and u in order:
                badge = f"#{order.index(u) + 1}"
            if badge is not None:
                p.setFont(MF(11, QFont.Weight.DemiBold))
                w = max(26, p.fontMetrics().horizontalAdvance(badge) + 12)
                br = QRectF(c.x() + R * 0.55, c.y() - R - 12, w, 20)
                col = pal.raised
                p.setPen(QPen(pal.line2, 1))
                p.setBrush(col)
                p.drawRoundedRect(br, 10, 10)
                p.setPen(pal.text if badge not in ("∞",) else pal.faint)
                p.drawText(br, Qt.AlignmentFlag.AlignCenter, badge)

    # ------------------------------------------------------------ the data structure on the right
    def _panel(self, p: QPainter, model: str) -> None:
        pal = self.pal
        x, w = PANEL_X, PANEL_W
        y = 96.0
        if model == "bfs":
            y = self._chips_box(p, y, self.tx("ds_queue"), self.val("frontier") or [], "bfs_queue", front=True)
            y = self._chips_box(p, y, self.tx("ds_order"), self.val("order") or [], "shortest_hops", fill=pal.i)
            self._table(p, y, self.tx("ds_level"), self.val("dist") or {}, "shortest_hops")
        elif model == "dfs":
            y = self._stack_box(p, y, self.tx("ds_stack"), self.val("frontier") or [], "dfs_stack")
            y = self._chips_box(p, y, self.tx("ds_order"), self.val("order") or [], "dfs_stack", fill=pal.o)
            self._chips_box(p, y, self.tx("ds_finished"), self.val("done") or [], "backtrack", fill=pal.i)
        elif model == "dijkstra":
            y = self._table(p, y, self.tx("ds_dist"), self.val("dist") or {}, "relaxation", all_nodes=True)
            pq = [s.replace(":", " · ") for s in (self.val("frontier") or [])]
            y = self._chips_box(p, y, self.tx("ds_pq"), pq, "priority_queue", front=True)
            if self.val("path"):
                self._chips_box(p, y, self.tx("ds_path"), self.val("path"), "shortest_path", fill=pal.accent)
        elif model == "mst":
            tree = self.val("tree") or []
            total = sum(w_ for a, b, w_ in self.g["edges"] for t in tree if {a, b} == set(t))
            self.stat(p, QRectF(x, y, w / 2 - 5, 68), self.tx("st_edges"), f"{len(tree)} / {len(self.g['nodes']) - 1}",
                      pal.i, "stat:edges", "spanning_tree")
            self.stat(p, QRectF(x + w / 2 + 5, y, w / 2 - 5, 68), self.tx("st_weight"), total, pal.accent,
                      "stat:weight", "greedy_choice")
            y += 84
            y = self._chips_box(p, y, self.tx("ds_tree"), [f"{a}{b}" for a, b in tree], "spanning_tree", fill=pal.i)
            rest = [s.replace(":", " · ") for s in (self.val("frontier") or [])]
            self._chips_box(p, y, self.tx("ds_edges_left"), rest, "greedy_choice", front=True)
        elif model == "bellman":
            n = len(self.g["nodes"])
            self.stat(p, QRectF(x, y, w / 2 - 5, 68), self.tx("st_round"), f"{self.val('rnd', 0) or 0} / {n - 1}", pal.g,
                      "stat:round", "bellman_idea")
            self.stat(p, QRectF(x + w / 2 + 5, y, w / 2 - 5, 68), self.tx("st_edges"), len(self.g["edges"]), pal.muted,
                      "stat:edges", "relaxation")
            y += 84
            self._table(p, y, self.tx("ds_dist"), self.val("dist") or {}, "relaxation", all_nodes=True)
        elif model == "prim":
            tree = self.val("tree") or []
            total = sum(w_ for a, b, w_ in self.g["edges"] for t in tree if {a, b} == set(t))
            self.stat(p, QRectF(x, y, w / 2 - 5, 68), self.tx("st_edges"), f"{len(tree)} / {len(self.g['nodes']) - 1}",
                      pal.i, "stat:edges", "spanning_tree")
            self.stat(p, QRectF(x + w / 2 + 5, y, w / 2 - 5, 68), self.tx("st_weight"), total, pal.accent,
                      "stat:weight", "greedy_choice")
            y += 84
            y = self._table(p, y, self.tx("ds_key"), self.val("dist") or {}, "cut_property", all_nodes=True)
            self._chips_box(p, y, self.tx("ds_tree"), [f"{a}{b}" for a, b in tree], "spanning_tree", fill=pal.i)
        elif model == "topo":
            y = self._table(p, y, self.tx("ds_indeg"), self.val("indeg") or {}, "in_degree", all_nodes=True)
            y = self._chips_box(p, y, self.tx("ds_queue"), self.val("frontier") or [], "fifo", front=True)
            self._chips_box(p, y, self.tx("ds_order"), self.val("order") or [], "topological_order", fill=pal.i)

    def _box_frame(self, p: QPainter, y: float, h: float, title: str, concept: str, el: str) -> QRectF:
        r = QRectF(PANEL_X, y, PANEL_W, h)
        self.panel(p, r, title, el, concept)
        return r

    def _chips_box(self, p: QPainter, y: float, title: str, items, concept: str, *, fill=None, front: bool = False) -> float:
        pal = self.pal
        p.setFont(MF(13, QFont.Weight.DemiBold))
        fm = p.fontMetrics()
        x, row, rows = PANEL_X + 16, 0, []
        for it in items:
            w = max(34, fm.horizontalAdvance(str(it)) + 18)
            if x + w > PANEL_X + PANEL_W - 14:
                row += 1
                x = PANEL_X + 16
            rows.append((x, row, w, it))
            x += w + 8
        h = 46 + (row + 1) * 38 if items else 84
        r = self._box_frame(p, y, h, title, concept, f"panel:{title}")
        if not items:
            self.caption(p, QRectF(r.x(), r.y() + 34, r.width(), 36), "∅", 14, pal.faint)
        for k, (cx, rw, w, it) in enumerate(rows):
            cr = QRectF(cx, r.y() + 36 + rw * 38, w, 30)
            f = fill if fill is not None else (self.alpha(pal.o, 0.85) if (front and k == 0) else pal.surface2)
            self.box(p, cr, str(it), fill=f, size=12.5, radius=8)
        if front and items:
            self.caption(p, QRectF(r.right() - 120, r.y() + 8, 104, 18), self.tx("front"), 10, pal.faint,
                         Qt.AlignmentFlag.AlignRight)
        return y + h + 14

    def _stack_box(self, p: QPainter, y: float, title: str, items, concept: str) -> float:
        pal = self.pal
        n = len(items)
        h = 46 + max(1, n) * 34
        r = self._box_frame(p, y, h, title, concept, "panel:stack")
        if not items:
            self.caption(p, QRectF(r.x(), r.y() + 34, r.width(), 30), "∅", 14, pal.faint)
        for k, it in enumerate(reversed(items)):
            cr = QRectF(r.x() + 16, r.y() + 36 + k * 34, r.width() - 32, 28)
            self.box(p, cr, f"dfs({it})", fill=pal.accent if k == 0 else pal.surface2, size=12.5, radius=7)
        if items:
            self.caption(p, QRectF(r.right() - 120, r.y() + 8, 104, 18), self.tx("top"), 10, pal.faint,
                         Qt.AlignmentFlag.AlignRight)
        return y + h + 14

    def _table(self, p: QPainter, y: float, title: str, data: dict, concept: str, all_nodes: bool = False) -> float:
        pal = self.pal
        nodes = self.g["nodes"] if all_nodes else [u for u in self.g["nodes"] if u in data]
        cols = 5
        rows = max(1, math.ceil(len(nodes) / cols))
        h = 44 + rows * 50
        r = self._box_frame(p, y, h, title, concept, f"panel:{title}")
        cw = (r.width() - 32 - (cols - 1) * 8) / cols
        cur = self.val("cur")
        e = self.val("edge") or []
        for k, u in enumerate(nodes):
            cx = r.x() + 16 + (k % cols) * (cw + 8)
            cy = r.y() + 34 + (k // cols) * 50
            d = data.get(u)
            txt = "∞" if d is None else str(d)
            on = u == cur or (len(e) == 2 and u == e[1] and self.frame.phase in ("dj_relax", "to_dec", "to_ready",
                                                                             "be_relax", "pr_update"))
            done = u in (self.val("done") or [])
            fill = pal.accent if on else (self.mix(pal.surface2, pal.i, 0.35) if done else pal.surface2)
            cell = QRectF(cx, cy, cw, 42)
            p.setPen(QPen(pal.line2, 1))
            p.setBrush(fill)
            p.drawRoundedRect(cell, 8, 8)
            p.setPen(self.ink_on(fill) if on else pal.muted)
            p.setFont(MF(10.5))
            p.drawText(QRectF(cx, cy + 3, cw, 16), Qt.AlignmentFlag.AlignCenter, u)
            p.setPen(self.ink_on(fill) if on else (pal.faint if d is None else pal.text))
            p.setFont(MF(14, QFont.Weight.DemiBold))
            p.drawText(QRectF(cx, cy + 17, cw, 22), Qt.AlignmentFlag.AlignCenter, txt)
        return y + h + 14


class FloydView(GraphView):
    """Floyd–Warshall: the graph on the left, the distance matrix D on the right."""

    def _panel(self, p: QPainter, model: str) -> None:
        pal = self.pal
        nodes = self.g["nodes"]
        n = len(nodes)
        M = self.val("matrix") or []
        k = self.val("k", -1)
        cell = self.val("cell")
        src = [tuple(x) for x in (self.val("src") or [])]
        cs = min(50.0, (PANEL_W - 20) / (n + 1))
        r = QRectF(PANEL_X, 96, PANEL_W, cs * (n + 1) + 54)
        self.panel(p, r, self.tx("ds_matrix") + (f"   ·   k = {nodes[k]}" if k >= 0 else ""), "panel:matrix", "floyd_idea")
        x0, y0 = r.x() + 12, r.y() + 36
        for j, u in enumerate(nodes):
            self.caption(p, QRectF(x0 + (j + 1) * cs, y0, cs, cs * 0.7), u, 12, pal.accent if j == k else pal.muted, mono=True)
            self.caption(p, QRectF(x0, y0 + (j + 1) * cs - cs * 0.15, cs * 0.8, cs), u, 12, pal.accent if j == k else pal.muted,
                         mono=True)
        for i in range(n):
            for j in range(n):
                v = M[i][j] if M else None
                rc = QRectF(x0 + (j + 1) * cs + 2, y0 + (i + 1) * cs - cs * 0.15 + 2, cs - 4, cs - 4)
                fill, fg = pal.surface2, pal.text
                if i == k or j == k:
                    fill = self.mix(pal.surface2, pal.g, 0.25)
                if (i, j) in src:
                    fill = self.mix(pal.surface2, pal.o, 0.45)
                if cell is not None and (i, j) == tuple(cell):
                    fill, fg = pal.accent, self.ink_on(pal.accent)
                if v is None:
                    fg = pal.faint if fg == pal.text else fg
                p.setPen(QPen(pal.line, 1))
                p.setBrush(fill)
                p.drawRoundedRect(rc, 6, 6)
                p.setPen(fg)
                p.setFont(MF(min(13.0, cs * 0.3), QFont.Weight.DemiBold))
                p.drawText(rc, Qt.AlignmentFlag.AlignCenter, "∞" if v is None else str(v))
                self.hit(rc, f"cell:{i}:{j}", "floyd_idea")
        r2 = QRectF(PANEL_X, r.bottom() + 14, PANEL_W, 96)
        self.panel(p, r2, self.tx("ds_rule"), "panel:rule", "floyd_idea")
        self.caption(p, r2.adjusted(16, 28, -16, -10), "D[i][j] = min(D[i][j],\n  D[i][k] + D[k][j])", 12.5, pal.text,
                     Qt.AlignmentFlag.AlignLeft | Qt.AlignmentFlag.AlignVCenter, mono=True)

    def _head(self, p: QPainter, model: str) -> None:
        self.legend(p, 60, 36, [(self.role("cur"), "k"), (self.role("cmp"), self.tx("lg_via")),
                                (self.role("swap"), self.tx("lg_updated"))])
