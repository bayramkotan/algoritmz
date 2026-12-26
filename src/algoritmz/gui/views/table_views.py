"""Dynamic programming: the table filled cell by cell (knapsack, LCS, edit distance) and
Fibonacci as a call tree, with memo or as a one-row table."""
from __future__ import annotations

import math

from PySide6.QtCore import QPointF, QRectF, Qt
from PySide6.QtGui import QFont, QPainter, QPainterPath, QPen

from .algo_base import AlgoCanvas
from .base import MF

PX = 820.0
PW = 340.0


class DPTableView(AlgoCanvas):
    def value_for(self, element: str):
        if self.frame is None or not element.startswith("cell:"):
            return None, ""
        _, i, j = element.split(":")
        t = self.val("table")
        v = t[int(i)][int(j)]
        return f"T[{i}][{j}] = {'·' if v is None else v}", ""

    def draw(self, p: QPainter) -> None:
        pal = self.pal
        model = self.trace.model
        T = self.val("table")
        rows, cols = len(T), len(T[0])
        cs = min(62.0, 700 / (cols + 1.2), 500 / (rows + 1.2))
        x0 = 60 + (720 - cs * (cols + 1)) / 2 + cs
        y0 = 104 + cs
        cell = self.val("cell")
        src = [tuple(s) for s in (self.val("src") or [])]
        path = {tuple(s) for s in (self.val("path") or [])}
        pick = set(self.val("pick") or [])
        take = set(self.val("take") or [])
        # headers
        if model == "matrixchain":
            col_h = [f"A{j + 1}" for j in range(cols)]
            row_h = [f"A{i + 1}" for i in range(rows)]
        elif model == "knapsack":
            col_h = [str(w) for w in range(cols)]
            row_h = ["∅"] + [f"{k}" for k in range(1, rows)]
            self.caption(p, QRectF(x0 - cs, y0 - cs - 22, cs * (cols + 1), 18), self.tx("capacity_w"), 10.5, pal.faint)
        else:
            a, b = self.val("a"), self.val("b")
            col_h = ["∅"] + list(b)
            row_h = ["∅"] + list(a)
        for j, h in enumerate(col_h):
            on = cell is not None and cell[1] == j
            self.caption(p, QRectF(x0 + j * cs, y0 - cs, cs, cs - 4), h, 14 if model != "knapsack" else 12,
                         pal.accent if on else pal.muted, mono=True)
        for i, h in enumerate(row_h):
            on = cell is not None and cell[0] == i
            r = QRectF(x0 - cs, y0 + i * cs, cs - 4, cs)
            self.caption(p, r, h, 14, pal.accent if on else pal.muted, mono=True)
            if model == "knapsack" and i > 0:
                w_, v_ = self.val("items")[i - 1]
                self.caption(p, QRectF(r.x() - 76, r.y(), 74, cs), f"w{w_} v{v_}", 10.5,
                             pal.i if i in take else pal.faint, Qt.AlignmentFlag.AlignRight | Qt.AlignmentFlag.AlignVCenter,
                             mono=True)
        for i in range(rows):
            for j in range(cols):
                v = T[i][j]
                if model == "matrixchain" and i > j:
                    continue
                r = QRectF(x0 + j * cs + 2, y0 + i * cs + 2, cs - 4, cs - 4)
                fill, fg, border = pal.surface, pal.text, pal.line
                if v is None:
                    fill, fg = pal.bg, pal.faint
                if (i, j) in path:
                    fill = self.mix(pal.surface2, pal.i, 0.45)
                if model == "knapsack" and i in pick:
                    border = pal.i
                if (i, j) in src:
                    fill, border = self.mix(pal.surface2, pal.o, 0.35), pal.o
                if cell is not None and (i, j) == tuple(cell):
                    fill, fg, border = pal.accent, self.ink_on(pal.accent), pal.accent
                    self.glow(p, r.center(), cs * 0.9, pal.accent, 0.35)
                p.setPen(QPen(border, 1.4))
                p.setBrush(fill)
                p.drawRoundedRect(r, 7, 7)
                p.setPen(fg)
                p.setFont(MF(min(15.0, cs * (0.34 if model != "matrixchain" else 0.24)), QFont.Weight.DemiBold))
                p.drawText(r, Qt.AlignmentFlag.AlignCenter, "·" if v is None else str(v))
                self.hit(r, f"cell:{i}:{j}", "subproblem")
        # arrows from the cells this one is computed from
        if cell is not None:
            c = QPointF(x0 + (cell[1] + 0.5) * cs, y0 + (cell[0] + 0.5) * cs)
            for (si, sj) in src:
                s = QPointF(x0 + (sj + 0.5) * cs, y0 + (si + 0.5) * cs)
                d = math.hypot(c.x() - s.x(), c.y() - s.y())
                if d < 1:
                    continue
                ux, uy = (c.x() - s.x()) / d, (c.y() - s.y()) / d
                a_ = QPointF(s.x() + ux * cs * 0.3, s.y() + uy * cs * 0.3)
                b_ = QPointF(c.x() - ux * cs * 0.36, c.y() - uy * cs * 0.36)
                p.setPen(QPen(pal.o, 2.2, Qt.PenStyle.SolidLine, Qt.PenCapStyle.RoundCap))
                p.drawLine(a_, b_)
                self._arrowhead(p, (a_.x(), a_.y()), (b_.x(), b_.y()), pal.o, 8)
        self._panel(p, model)

    def _panel(self, p: QPainter, model: str) -> None:
        pal = self.pal
        T = self.val("table")
        if model == "matrixchain":
            filled = sum(1 for i, r in enumerate(T) for j, v in enumerate(r) if j > i and v is not None)
            total = len(T) * (len(T) - 1) // 2
        else:
            filled = sum(1 for r in T[1:] for v in r[1:] if v is not None)
            total = (len(T) - 1) * (len(T[0]) - 1)
        self.stat(p, QRectF(PX, 96, PW / 2 - 5, 68), self.tx("st_cells"), f"{filled} / {total}", pal.accent, "stat:cells",
                  "dp_cost")
        if model == "knapsack":
            last = T[-1][-1]
            self.stat(p, QRectF(PX + PW / 2 + 5, 96, PW / 2 - 5, 68), self.tx("st_best"), "·" if last is None else last,
                      pal.i, "stat:best", "optimal_substructure")
            items = self.val("items")
            take = set(self.val("take") or [])
            r = QRectF(PX, 180, PW, 52 + len(items) * 40)
            self.panel(p, r, self.tx("ds_items"), "panel:items", "knapsack_problem")
            for k, (w, v) in enumerate(items, 1):
                yy = r.y() + 36 + (k - 1) * 40
                on = k in take
                self.box(p, QRectF(r.x() + 16, yy, 44, 32), str(k), fill=pal.i if on else pal.surface2, size=13)
                self.caption(p, QRectF(r.x() + 72, yy, 200, 32), self.tx("item_wv", w=w, v=v), 12.5,
                             pal.text if on else pal.muted, Qt.AlignmentFlag.AlignLeft | Qt.AlignmentFlag.AlignVCenter)
                if on:
                    self.caption(p, QRectF(r.right() - 50, yy, 34, 32), "✓", 16, pal.i)
            r2 = QRectF(PX, r.bottom() + 14, PW, 96)
            self.panel(p, r2, self.tx("ds_rule"), "panel:rule", "optimal_substructure")
            self.caption(p, r2.adjusted(16, 28, -16, -10), "T[i][w] = max(T[i−1][w],\n  T[i−1][w−wᵢ] + vᵢ)", 12.5,
                         pal.text, Qt.AlignmentFlag.AlignLeft | Qt.AlignmentFlag.AlignVCenter, mono=True)
        elif model == "matrixchain":
            last = T[0][-1]
            self.stat(p, QRectF(PX + PW / 2 + 5, 96, PW / 2 - 5, 68), self.tx("st_best"), "·" if last is None else last,
                      pal.i, "stat:best", "matrix_chain")
            d = self.val("dims")
            r = QRectF(PX, 180, PW, 52 + (len(d) - 1) * 34)
            self.panel(p, r, self.tx("ds_matrices"), "panel:dims", "matrix_chain")
            cell = self.val("cell")
            for k in range(len(d) - 1):
                on = cell is not None and cell[0] <= k <= cell[1]
                sp = self.val("split")
                self.box(p, QRectF(r.x() + 16, r.y() + 36 + k * 34, 64, 28), f"A{k + 1}",
                         fill=(pal.accent if on else pal.surface2), size=12.5)
                self.caption(p, QRectF(r.x() + 92, r.y() + 36 + k * 34, 140, 28), f"{d[k]} × {d[k + 1]}", 12.5,
                             pal.text, Qt.AlignmentFlag.AlignLeft | Qt.AlignmentFlag.AlignVCenter, mono=True)
                if sp is not None and k == sp and on:
                    self.caption(p, QRectF(r.right() - 90, r.y() + 36 + k * 34, 80, 28), "| k", 12.5, pal.o,
                                 Qt.AlignmentFlag.AlignRight | Qt.AlignmentFlag.AlignVCenter, mono=True)
            order = self.val("order") or ""
            r2 = QRectF(PX, r.bottom() + 14, PW, 110)
            self.panel(p, r2, self.tx("ds_rule"), "panel:rule", "optimal_substructure")
            txt = order if order else "m[i,j] = min over k:\n m[i,k] + m[k+1,j] + dᵢ₋₁·dₖ·dⱼ"
            self.caption(p, r2.adjusted(16, 28, -16, -10), txt, 12.5 if not order else 16, pal.text if not order else pal.i,
                         Qt.AlignmentFlag.AlignLeft | Qt.AlignmentFlag.AlignVCenter | Qt.TextFlag.TextWordWrap, mono=True)
        elif model == "lcs":
            last = T[-1][-1]
            self.stat(p, QRectF(PX + PW / 2 + 5, 96, PW / 2 - 5, 68), self.tx("st_length"), "·" if last is None else last,
                      pal.i, "stat:len", "lcs_problem")
            r = QRectF(PX, 180, PW, 110)
            self.panel(p, r, self.tx("ds_lcs"), "panel:lcs", "traceback")
            s = "".join(self.val("match") or [])
            self.caption(p, r.adjusted(16, 30, -16, -10), s or "…", 26, pal.i if s else pal.faint, mono=True)
            r2 = QRectF(PX, 304, PW, 120)
            self.panel(p, r2, self.tx("ds_rule"), "panel:rule", "optimal_substructure")
            self.caption(p, r2.adjusted(16, 28, -16, -10), "aᵢ = bⱼ:  T[i−1][j−1] + 1\naᵢ ≠ bⱼ:  max(T[i−1][j], T[i][j−1])",
                         12, pal.text, Qt.AlignmentFlag.AlignLeft | Qt.AlignmentFlag.AlignVCenter, mono=True)
        else:
            last = T[-1][-1]
            self.stat(p, QRectF(PX + PW / 2 + 5, 96, PW / 2 - 5, 68), self.tx("st_distance"), "·" if last is None else last,
                      pal.i, "stat:dist", "edit_problem")
            ops = self.val("ops") or []
            r = QRectF(PX, 180, PW, 60 + max(1, math.ceil(len(ops) / 4)) * 40)
            self.panel(p, r, self.tx("ds_ops"), "panel:ops", "traceback")
            for k, op in enumerate(ops):
                cx = r.x() + 16 + (k % 4) * 78
                cy = r.y() + 36 + (k // 4) * 40
                col = pal.o if "→" in op else (pal.f if op.startswith("−") else pal.i)
                self.box(p, QRectF(cx, cy, 70, 32), op, fill=self.mix(pal.surface2, col, 0.5), size=13)
            if not ops:
                self.caption(p, QRectF(r.x(), r.y() + 34, r.width(), 30), "…", 14, pal.faint)
            r2 = QRectF(PX, r.bottom() + 14, PW, 140)
            self.panel(p, r2, self.tx("ds_rule"), "panel:rule", "subproblem")
            self.caption(p, r2.adjusted(16, 28, -16, -10),
                         "T[i][j] = min(\n  T[i−1][j] + 1      " + self.tx("op_del") + "\n  T[i][j−1] + 1      " +
                         self.tx("op_ins") + "\n  T[i−1][j−1] + [aᵢ≠bⱼ]  " + self.tx("op_sub") + ")",
                         11.5, pal.text, Qt.AlignmentFlag.AlignLeft | Qt.AlignmentFlag.AlignVCenter, mono=True)


class FibView(AlgoCanvas):
    def draw(self, p: QPainter) -> None:
        pal = self.pal
        method = self.val("method")
        n = self.val("n")
        if method == "table":
            self._table_row(p, self.val("table") or [], 230, self.val("cur"), "T")
        else:
            self._tree(p)
            memo = self.val("memo") or {}
            if method == "memo":
                row = [memo.get(str(k)) for k in range(n + 1)]
                self._table_row(p, row, 560, None, "memo", small=True)
        calls = self.val("calls") or []
        self.stat(p, QRectF(PX, 24, PW / 2 - 5, 68), self.tx("st_calls"), len(calls) if method != "table" else "—",
                  pal.accent, "stat:calls", "overlapping")
        hits = sum(1 for c in calls if c.get("hit"))
        self.stat(p, QRectF(PX + PW / 2 + 5, 24, PW / 2 - 5, 68), self.tx("st_hits"), hits if method == "memo" else "—",
                  pal.g, "stat:hits", "memoization")

    def _table_row(self, p: QPainter, row, y: float, cur, name: str, small: bool = False) -> None:
        pal = self.pal
        n = len(row)
        cw = min(84.0 if not small else 64.0, 1080 / max(1, n))
        x0 = 60 + (1080 - cw * n) / 2
        self.eyebrow(p, x0, y - 30, name if name == "memo" else self.tx("ds_table"))
        for k, v in enumerate(row):
            r = QRectF(x0 + k * cw + 3, y, cw - 6, cw * 0.8)
            on = k == cur
            fill = pal.accent if on else (pal.surface2 if v is not None else pal.bg)
            if cur is not None and k in (cur - 1, cur - 2):
                fill = self.mix(pal.surface2, pal.o, 0.4)
            self.box(p, r, "·" if v is None else str(v), fill=fill, size=min(17, cw * 0.3))
            self.caption(p, QRectF(r.x(), r.bottom() + 4, r.width(), 16), f"{name}[{k}]" if not small else str(k), 10,
                         pal.faint, mono=True)
            self.hit(r, f"cell:{k}", "tabulation" if name == "T" else "memoization")

    def _tree(self, p: QPainter) -> None:
        pal = self.pal
        calls = self.val("calls") or []
        cur = self.val("cur")
        if not calls:
            return
        kids: dict[int, list[int]] = {}
        for c in calls:
            if c["p"] is not None:
                kids.setdefault(c["p"], []).append(c["id"])
        # final shape of the tree comes from the whole run, so nodes never jump around
        allc = self.trace[-1].values.get("calls") or calls
        allkids: dict[int, list[int]] = {}
        for c in allc:
            if c["p"] is not None:
                allkids.setdefault(c["p"], []).append(c["id"])
        pos: dict[int, tuple[float, int]] = {}
        leaf = [0]

        def lay(i: int, d: int) -> float:
            ch = allkids.get(i, [])
            if not ch:
                x = leaf[0]
                leaf[0] += 1
            else:
                xs = [lay(c, d + 1) for c in ch]
                x = sum(xs) / len(xs)
            pos[i] = (x, d)
            return x

        lay(0, 0)
        nleaf = max(1, leaf[0])
        depth = max(d for _, d in pos.values()) + 1
        w = min(110.0, 1080 / nleaf)
        x0 = 60 + (1080 - w * nleaf) / 2
        h = min(78.0, 400 / max(1, depth))
        y0 = 130

        def pt(i: int) -> QPointF:
            x, d = pos[i]
            return QPointF(x0 + (x + 0.5) * w, y0 + d * h)

        present = {c["id"]: c for c in calls}
        for c in calls:
            if c["p"] is not None:
                p.setPen(QPen(pal.line2, 1.6))
                p.drawLine(pt(c["p"]), pt(c["id"]))
        rw = min(58.0, w - 6)
        for i, c in present.items():
            q = pt(i)
            r = QRectF(q.x() - rw / 2, q.y() - 16, rw, 32)
            if i == cur:
                fill, border = pal.accent, pal.accent
            elif c.get("hit"):
                fill, border = self.mix(pal.surface2, pal.g, 0.45), pal.g
            elif c["v"] is not None:
                fill, border = self.mix(pal.surface2, pal.i, 0.35), pal.i
            else:
                fill, border = pal.surface2, pal.line2
            if i == cur:
                self.glow(p, q, rw, pal.accent, 0.35)
            p.setPen(QPen(border, 1.6, Qt.PenStyle.DashLine if c.get("hit") else Qt.PenStyle.SolidLine))
            p.setBrush(fill)
            p.drawRoundedRect(r, 9, 9)
            p.setPen(self.ink_on(fill) if i == cur else pal.text)
            p.setFont(MF(min(12.5, rw * 0.22), QFont.Weight.DemiBold))
            txt = f"F{c['n']}" if c["v"] is None else f"F{c['n']}={c['v']}"
            p.drawText(r, Qt.AlignmentFlag.AlignCenter, txt)
            self.hit(r, f"call:{i}", "memoization" if c.get("hit") else "recursion")


class RowDPView(AlgoCanvas):
    """One-dimensional tables: coin change (T[0…A]) and the longest increasing subsequence (a, L)."""

    def _row(self, p, y, vals, labels, title, concept, tag, cur=None, src=(), path=(), lit=None, h=56.0):
        pal = self.pal
        n = len(vals)
        cw = min(72.0, 1080 / max(1, n))
        x0 = 60 + (1080 - cw * n) / 2
        self.eyebrow(p, x0, y - 26, title)
        out = []
        for k, v in enumerate(vals):
            r = QRectF(x0 + k * cw + 3, y, cw - 6, h)
            fill = pal.surface2 if v is not None else pal.bg
            if k in path:
                fill = self.mix(pal.surface2, pal.i, 0.5)
            if k in src:
                fill = self.mix(pal.surface2, pal.o, 0.5)
            if lit is not None and k == lit:
                fill = self.mix(pal.surface2, pal.r, 0.55)
            if k == cur:
                fill = pal.accent
                self.glow(p, r.center(), cw, pal.accent, 0.35)
            self.box(p, r, "·" if v is None else str(v), fill=fill, size=min(17, cw * 0.32))
            self.caption(p, QRectF(r.x(), r.bottom() + 3, r.width(), 15), str(labels[k]), 10, pal.faint, mono=True)
            self.hit(r, f"{tag}:{k}", concept)
            out.append(r)
        return out

    def draw(self, p: QPainter) -> None:
        pal = self.pal
        if self.trace.model == "coins":
            T = self.val("table")
            cell = self.val("cell")
            src = self.val("src") or []
            path = self.val("path") or []
            boxes = self._row(p, 260, T, list(range(len(T))), self.tx("ds_amounts"), "subproblem", "cell", cur=cell, src=src,
                              path=path)
            if cell is not None and src:
                a, b = boxes[src[0]], boxes[cell]
                y = a.top() - 8
                pp = QPainterPath(QPointF(a.center().x(), y))
                pp.cubicTo(QPointF(a.center().x(), y - 50), QPointF(b.center().x(), y - 50), QPointF(b.center().x(), y))
                p.setPen(QPen(pal.o, 2.2))
                p.setBrush(Qt.BrushStyle.NoBrush)
                p.drawPath(pp)
                self._arrowhead(p, (b.center().x() + 1, y - 12), (b.center().x(), y), pal.o, 8)
                c = self.val("coin")
                if c is not None:
                    self.chip(p, QRectF((a.center().x() + b.center().x()) / 2 - 26, y - 62, 52, 24), f"+{c}", pal.o,
                              self.ink_on(pal.o), size=12)
            cs = self.val("coins")
            r = QRectF(60, 420, 520, 96)
            self.panel(p, r, self.tx("ds_coins"), "panel:coins", "coin_problem")
            for k, c in enumerate(cs):
                on = c == self.val("coin")
                cr = QRectF(r.x() + 18 + k * 66, r.y() + 34, 52, 52)
                p.setPen(QPen(pal.o if on else pal.line2, 2))
                p.setBrush(self.mix(pal.surface2, pal.o, 0.6) if on else pal.surface2)
                p.drawEllipse(cr)
                p.setPen(pal.text)
                p.setFont(MF(16, QFont.Weight.DemiBold))
                p.drawText(cr, Qt.AlignmentFlag.AlignCenter, str(c))
            pick = self.val("pick") or []
            r2 = QRectF(600, 420, 540, 96)
            self.panel(p, r2, self.tx("ds_used"), "panel:used", "traceback")
            self.caption(p, r2.adjusted(18, 28, -18, -8), " + ".join(map(str, pick)) if pick else "…", 20,
                         pal.i if pick else pal.faint, Qt.AlignmentFlag.AlignLeft | Qt.AlignmentFlag.AlignVCenter, mono=True)
            self.stat(p, QRectF(PX + 40, 24, PW - 40, 68), self.tx("st_amount"), self.val("A"), pal.accent, "stat:A",
                      "coin_problem")
        else:
            a = self.val("a")
            L = self.val("L")
            P = self.val("P")
            i, j = self.val("i", -1), self.val("j", -1)
            path = self.val("path") or []
            self._row(p, 200, a, list(range(len(a))), "a", "lis_problem", "val", cur=i, lit=j, path=path)
            self._row(p, 330, L, list(range(len(L))), "L", "subproblem", "cell", cur=i, src=[j] if j >= 0 else [], path=path)
            self._row(p, 460, ["—" if x < 0 else x for x in P], list(range(len(P))), "prev", "traceback", "prev", cur=i,
                      path=path, h=42)
            best = max(L) if L else 0
            self.stat(p, QRectF(PX + 40, 24, PW - 40, 68), self.tx("st_length"), best, pal.i, "stat:len", "lis_problem")
