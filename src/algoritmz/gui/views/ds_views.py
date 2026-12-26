"""Data structures: stack and queue, linked list, binary search tree, hash table."""
from __future__ import annotations

from PySide6.QtCore import QPointF, QRectF, Qt
from PySide6.QtGui import QFont, QPainter, QPainterPath, QPen

from .algo_base import AlgoCanvas, ease
from .base import MF

PX = 820.0
PW = 340.0


# ====================================================================== stack and queue
class StackQueueView(AlgoCanvas):
    def draw(self, p: QPainter) -> None:
        pal = self.pal
        items = self.val("items") or []
        mode = self.val("mode")
        hl = self.val("hl", -1)
        op, val = self.val("op"), self.val("val")
        ph = self.frame.phase
        k_e = ease(self.progress)
        if mode == "stack":
            bx, bw, bh = 250.0, 260.0, 50.0
            base = 600.0
            cap = max(6, len(items) + 1)
            # the container: open at the top
            path = QPainterPath(QPointF(bx - 16, base - cap * (bh + 8) - 10))
            path.lineTo(QPointF(bx - 16, base + 12))
            path.lineTo(QPointF(bx + bw + 16, base + 12))
            path.lineTo(QPointF(bx + bw + 16, base - cap * (bh + 8) - 10))
            p.setPen(QPen(pal.line2, 3, Qt.PenStyle.SolidLine, Qt.PenCapStyle.RoundCap, Qt.PenJoinStyle.RoundJoin))
            p.setBrush(Qt.BrushStyle.NoBrush)
            p.drawPath(path)
            for k, v in enumerate(items):
                r = QRectF(bx, base - (k + 1) * (bh + 8), bw, bh)
                if k == hl and ph == "sq_push":
                    r.translate(0, -(1 - k_e) * 140)
                on = k == hl
                self.box(p, r, str(v), fill=pal.accent if on else pal.surface2, size=18, radius=10)
                self.hit(r, f"item:{k}", "push_pop")
            if items:
                top = QRectF(bx + bw + 30, base - len(items) * (bh + 8), 70, bh)
                self.caption(p, top, "← top", 13, pal.accent, Qt.AlignmentFlag.AlignLeft | Qt.AlignmentFlag.AlignVCenter)
            if ph == "sq_pop" and val is not None:
                r = QRectF(bx, base - (len(items) + 1) * (bh + 8) - k_e * 120, bw, bh)
                self.box(p, r, str(val), fill=self.alpha(pal.f, 1 - 0.5 * k_e), size=18, radius=10)
            self.caption(p, QRectF(bx, base + 24, bw, 24), "LIFO", 14, pal.muted)
        else:
            bw, bh = 86.0, 70.0
            y = 300.0
            x0 = 120.0
            cap = max(8, len(items) + 1)
            p.setPen(QPen(pal.line2, 3, Qt.PenStyle.SolidLine, Qt.PenCapStyle.RoundCap))
            p.drawLine(QPointF(x0 - 14, y - 14), QPointF(x0 + cap * (bw + 8) + 6, y - 14))
            p.drawLine(QPointF(x0 - 14, y + bh + 14), QPointF(x0 + cap * (bw + 8) + 6, y + bh + 14))
            for k, v in enumerate(items):
                r = QRectF(x0 + k * (bw + 8), y, bw, bh)
                if ph == "sq_pop":
                    r.translate((1 - k_e) * (bw + 8), 0)
                if k == hl and ph == "sq_push":
                    r.translate((1 - k_e) * 160, 0)
                on = k == hl
                self.box(p, r, str(v), fill=pal.accent if on else pal.surface2, size=18, radius=10)
                self.hit(r, f"item:{k}", "push_pop")
            if ph == "sq_pop" and val is not None:
                r = QRectF(x0 - (bw + 8) - k_e * 60, y, bw, bh)
                self.box(p, r, str(val), fill=self.alpha(pal.f, 1 - 0.5 * k_e), size=18, radius=10)
            self.caption(p, QRectF(x0 - 20, y + bh + 24, 120, 22), "↑ front", 13, pal.accent)
            if items:
                self.caption(p, QRectF(x0 + (len(items) - 1) * (bw + 8) - 20, y - 46, bw + 40, 22), "back ↓", 13, pal.o)
            self.caption(p, QRectF(x0, y + bh + 60, 400, 24), "FIFO", 14, pal.muted, Qt.AlignmentFlag.AlignLeft)
        # right: the operation and what came out
        self.stat(p, QRectF(PX, 96, PW / 2 - 5, 68), self.tx("st_size"), len(items), pal.accent, "stat:size", "push_pop")
        self.stat(p, QRectF(PX + PW / 2 + 5, 96, PW / 2 - 5, 68), self.tx("st_op"),
                  {"push": "push" if mode == "stack" else "enqueue", "pop": "pop" if mode == "stack" else "dequeue",
                   "peek": "peek"}.get(op or "", "—"), pal.o, "stat:op", "push_pop")
        out = self.val("out") or []
        r = QRectF(PX, 180, PW, 60 + max(1, (len(out) + 4) // 5) * 42)
        self.panel(p, r, self.tx("ds_out"), "panel:out", "lifo" if mode == "stack" else "fifo")
        for k, v in enumerate(out):
            self.box(p, QRectF(r.x() + 16 + (k % 5) * 62, r.y() + 36 + (k // 5) * 42, 54, 34), str(v),
                     fill=pal.surface2, size=14)
        if not out:
            self.caption(p, QRectF(r.x(), r.y() + 34, r.width(), 30), "∅", 14, pal.faint)
        if ph == "sq_empty":
            r2 = QRectF(PX, r.bottom() + 14, PW, 70)
            p.setPen(QPen(pal.f, 1.4))
            p.setBrush(self.alpha(pal.f, 0.12))
            p.drawRoundedRect(r2, 12, 12)
            self.caption(p, r2, self.tx("underflow"), 14, pal.f)
            self.hit(r2, "underflow", "underflow")


# ====================================================================== linked list
class LinkedListView(AlgoCanvas):
    def draw(self, p: QPainter) -> None:
        pal = self.pal
        nodes = self.val("nodes") or {}
        nxt = self.val("next") or {}
        slots = [s for s in (self.val("slots") or []) if str(s) in nodes]
        head = self.val("head")
        cur, prev, new, gone = self.val("cur"), self.val("prev"), self.val("new"), self.val("gone")
        n = len(slots)
        bw, bh = 108.0, 62.0
        gap = max(26.0, min(70.0, (1040 - n * bw) / max(1, n)))
        per_row = max(1, int((1080 + gap) // (bw + gap)))
        y0 = 280.0
        pos = {}
        for k, s in enumerate(slots):
            row, colm = divmod(k, per_row)
            pos[s] = QRectF(60 + colm * (bw + gap), y0 + row * 170, bw, bh)
        if new in pos and self.frame.phase in ("ll_prepend", "ll_append", "ll_insert"):
            pos[new] = pos[new].translated(0, -(1 - ease(self.progress)) * 90)
        # arrows
        for s, r in pos.items():
            t = nxt.get(str(s))
            start = QPointF(r.right() - 16, r.center().y())
            if t is None:
                self.caption(p, QRectF(r.right() + 4, r.y() - 26, 60, 20), "null", 11, pal.faint,
                             Qt.AlignmentFlag.AlignLeft, mono=True)
                continue
            if t not in pos:
                continue
            tr = pos[t]
            if abs(tr.center().y() - r.center().y()) < 4 and tr.x() > r.x():
                end = QPointF(tr.left() - 3, tr.center().y())
                pts = [(start.x(), start.y()), (end.x(), end.y())]
            else:
                bend = min(r.y(), tr.y()) - 46 if tr.x() < r.x() else max(r.bottom(), tr.bottom()) + 46
                pts = [(start.x(), start.y()), (start.x() + 8, bend), (tr.center().x(), bend),
                       (tr.center().x(), tr.top() - 3 if bend < tr.y() else tr.bottom() + 3)]
            key = f"edge:{s}"
            on = s == cur and self.frame.phase in ("ll_rev",)
            self.wire(p, pts, key, pal.accent if on else None, 2.4, True, "pointer")
        # head pointer
        if head is not None and head in pos:
            hr = pos[head]
            self.chip(p, QRectF(hr.x(), hr.y() - 92, 70, 26), "head", pal.accent, self.ink_on(pal.accent), size=12)
            p.setPen(QPen(pal.accent, 2))
            p.drawLine(QPointF(hr.x() + 35, hr.y() - 66), QPointF(hr.x() + 35, hr.y() - 6))
            self._arrowhead(p, (hr.x() + 35, hr.y() - 30), (hr.x() + 35, hr.y() - 4), pal.accent, 8)
        elif head is None:
            self.chip(p, QRectF(60, y0 - 92, 130, 26), "head = null", pal.surface2, pal.muted, size=12)
        for s, r in pos.items():
            fill, border = pal.surface2, pal.line2
            if s == new:
                fill, border = self.mix(pal.surface2, pal.i, 0.55), pal.i
            if s == cur:
                fill, border = pal.accent, pal.accent
            if s == gone:
                fill, border = self.mix(pal.surface2, pal.f, 0.6), pal.f
            if s == cur:
                self.glow(p, r.center(), bw * 0.8, pal.accent, 0.35)
            p.setPen(QPen(border, 1.8))
            p.setBrush(fill)
            p.drawRoundedRect(r, 10, 10)
            p.setPen(QPen(self.alpha(self.ink_on(fill), 0.35), 1))
            p.drawLine(QPointF(r.right() - 32, r.y() + 8), QPointF(r.right() - 32, r.bottom() - 8))
            p.setPen(self.ink_on(fill))
            p.setFont(MF(18, QFont.Weight.DemiBold))
            p.drawText(QRectF(r.x(), r.y(), r.width() - 32, r.height()), Qt.AlignmentFlag.AlignCenter, str(nodes[str(s)]))
            p.setBrush(self.ink_on(fill))
            p.setPen(Qt.PenStyle.NoPen)
            p.drawEllipse(QPointF(r.right() - 16, r.center().y()), 3.5, 3.5)
            self.hit(r, f"node:{s}", "linked_list")
            for name, who, col in (("cur", cur, pal.accent), ("prev", prev, pal.o)):
                if who == s:
                    self.pointer(p, r.center().x(), r.bottom() + 8, name, col)
        self.stat(p, QRectF(60, 24, 170, 68), self.tx("st_length"), len(nodes), pal.accent, "stat:len", "linked_list")
        vals = []
        x = head
        guard = 0
        while x is not None and str(x) in nodes and guard <= len(nodes):
            vals.append(str(nodes[str(x)]))
            x = nxt.get(str(x))
            guard += 1
        r = QRectF(250, 24, 910, 68)
        self.panel(p, r, self.tx("ds_list"), "panel:list", "traversal")
        self.caption(p, r.adjusted(16, 24, -16, -6), " → ".join(vals + ["null"]), 15, pal.text,
                     Qt.AlignmentFlag.AlignLeft | Qt.AlignmentFlag.AlignVCenter, mono=True)


# ====================================================================== binary search tree
class BSTView(AlgoCanvas):
    def draw(self, p: QPainter) -> None:
        pal = self.pal
        raw = self.val("tree") or {}
        tree = {int(k): v for k, v in raw.items()}
        hl = set(self.val("hl") or [])
        root = self.val("root")
        cur, new, gone, succ = self.val("cur"), self.val("new"), self.val("gone"), self.val("succ")
        path = set(self.val("path") or [])
        pos: dict[int, tuple[int, int]] = {}
        order = [0]

        def lay(x, d) -> None:
            if x is None:
                return
            lay(tree[x]["l"], d + 1)
            pos[x] = (order[0], d)
            order[0] += 1
            lay(tree[x]["r"], d + 1)

        lay(root, 0)
        n = max(1, order[0])
        depth = max([d for _, d in pos.values()] + [0]) + 1
        w = min(96.0, 1060 / n)
        x0 = 70 + (1060 - w * n) / 2
        h = min(92.0, 400 / max(1, depth))
        y0 = 150.0

        def pt(x) -> QPointF:
            i, d = pos[x]
            return QPointF(x0 + (i + 0.5) * w, y0 + d * h)

        for x in pos:
            for side in ("l", "r"):
                c = tree[x][side]
                if c is not None and c in pos:
                    on = x in path and c in path
                    p.setPen(QPen(pal.accent if on else pal.line2, 3 if on else 1.8))
                    p.drawLine(pt(x), pt(c))
        rr = min(24.0, w * 0.42)
        for x in pos:
            q = pt(x)
            r = QRectF(q.x() - rr, q.y() - rr, 2 * rr, 2 * rr)
            fill, border = pal.surface2, pal.line2
            if x in path:
                fill, border = self.mix(pal.surface2, pal.o, 0.3), pal.o
            if x == new:
                fill, border = pal.i, pal.i
            if x == succ:
                fill, border = pal.g, pal.g
            if x == gone:
                fill, border = self.mix(pal.surface2, pal.f, 0.7), pal.f
            if x in hl:
                fill, border = pal.g, pal.g
                self.glow(p, q, rr * 2.4, pal.g, 0.45)
            if x == cur:
                fill, border = pal.accent, pal.accent
                self.glow(p, q, rr * 2.2, pal.accent, 0.4)
            p.setPen(QPen(border, 2))
            p.setBrush(fill)
            p.drawEllipse(r)
            p.setPen(self.ink_on(fill) if fill not in (pal.surface2,) else pal.text)
            p.setFont(MF(min(14.0, rr * 0.62), QFont.Weight.DemiBold))
            p.drawText(r, Qt.AlignmentFlag.AlignCenter, str(x))
            self.hit(r, f"node:{x}", "bst_property" if "b" not in tree[x] else "avl_balance")
            if "b" in tree[x]:
                b = tree[x]["b"]
                txt = f"{b:+d}" if b else "0"
                p.setFont(MF(10, QFont.Weight.DemiBold))
                bw_ = max(24.0, p.fontMetrics().horizontalAdvance(txt) + 10)
                br = QRectF(q.x() + rr * 0.6, q.y() - rr - 10, bw_, 18)
                col = pal.f if abs(b) > 1 else (pal.o if b else pal.raised)
                p.setPen(QPen(pal.line2, 1))
                p.setBrush(col)
                p.drawRoundedRect(br, 9, 9)
                p.setPen(self.ink_on(col) if col != pal.raised else pal.muted)
                p.drawText(br, Qt.AlignmentFlag.AlignCenter, txt)
        if root is not None and root in pos:
            q = pt(root)
            self.caption(p, QRectF(q.x() - 40, q.y() - rr - 26, 80, 18), "root", 11, pal.faint, mono=True)
        # the key being inserted / searched, floating next to the node it is compared with
        ex = self.frame.extra
        if self.frame.phase in ("bs_cmp", "bs_find", "av_cmp") and cur in pos:
            q = pt(cur)
            side = ex.get("side", "l")
            r = QRectF(q.x() + (rr + 10 if side == "r" else -rr - 66), q.y() - rr - 34, 56, 30)
            self.chip(p, r, str(ex.get("v")), pal.r, self.ink_on(pal.r), size=13)
        keys = self.val("keys") or []
        done = self.val("done", 0)
        self.eyebrow(p, 70, 24, self.tx("ds_keys"))
        for k, v in enumerate(keys):
            r = QRectF(70 + k * 54, 48, 48, 32)
            self.box(p, r, str(v), fill=pal.i if k < done else pal.surface2, size=12.5, radius=7)
        def height(x):
            return 0 if x is None or x not in tree else 1 + max(height(tree[x]["l"]), height(tree[x]["r"]))
        self.stat(p, QRectF(990, 24, 170, 68), self.tx("st_height"), height(root), pal.g, "stat:height", "tree_height")


# ====================================================================== hash table
class HashView(AlgoCanvas):
    def draw(self, p: QPainter) -> None:
        pal = self.pal
        table = self.val("table")
        m = self.val("m")
        method = self.val("method")
        cur = self.val("bucket", -1)
        probe = set(self.val("probe") or [])
        key = self.val("key")
        rh = min(56.0, 470 / m)
        y0 = 150.0
        for b in range(m):
            y = y0 + b * rh
            ir = QRectF(110, y + 3, 56, rh - 6)
            on = b == cur
            self.box(p, ir, str(b), fill=pal.accent if on else (self.mix(pal.surface2, pal.f, 0.4) if b in probe
                                                                  else pal.surface2), size=13)
            self.hit(ir, f"bucket:{b}", "hash_table")
            if method == "probe":
                v = table[b]
                sr = QRectF(186, y + 3, 110, rh - 6)
                fill = pal.surface if v is None else (pal.i if (on and v == key) else self.mix(pal.surface2, pal.h, 0.3))
                p.setPen(QPen(pal.line2, 1, Qt.PenStyle.DashLine if v is None else Qt.PenStyle.SolidLine))
                p.setBrush(fill)
                p.drawRoundedRect(sr, 8, 8)
                if v is not None:
                    p.setPen(self.ink_on(fill))
                    p.setFont(MF(14, QFont.Weight.DemiBold))
                    p.drawText(sr, Qt.AlignmentFlag.AlignCenter, str(v))
                self.hit(sr, f"slot:{b}", "linear_probing")
            else:
                chain = table[b]
                x = 186.0
                if not chain:
                    self.caption(p, QRectF(x, y, 60, rh), "∅", 13, pal.faint, Qt.AlignmentFlag.AlignLeft |
                                 Qt.AlignmentFlag.AlignVCenter)
                for k, v in enumerate(chain):
                    r = QRectF(x, y + 5, 78, rh - 10)
                    if k:
                        p.setPen(QPen(pal.line2, 2))
                        p.drawLine(QPointF(x - 22, r.center().y()), QPointF(x - 4, r.center().y()))
                        self._arrowhead(p, (x - 22, r.center().y()), (x - 2, r.center().y()), pal.line2, 7)
                    last = on and v == key
                    self.box(p, r, str(v), fill=pal.i if last else self.mix(pal.surface2, pal.h, 0.3), size=14)
                    self.hit(r, f"node:{b}:{k}", "chaining")
                    x += 100
        # the key and its hash
        if key is not None:
            r = QRectF(560, 150, 240, 150)
            self.panel(p, r, self.tx("ds_key"), "panel:key", "hash_function")
            self.box(p, QRectF(r.x() + 16, r.y() + 36, 90, 50), str(key), fill=pal.r, size=20)
            self.caption(p, QRectF(r.x() + 116, r.y() + 36, 110, 50), f"mod {m}", 15, pal.muted, mono=True)
            self.caption(p, QRectF(r.x() + 16, r.y() + 96, r.width() - 32, 40), f"h = {key % m}", 20, pal.accent, mono=True)
            if 0 <= cur < m:
                a = QPointF(r.x(), r.y() + 61)
                b_ = QPointF(118 + 56, y0 + cur * rh + rh / 2)
                pts = [(a.x(), a.y()), (a.x() - 40, a.y()), (a.x() - 40, b_.y()), (b_.x() + 8, b_.y())]
                p.setPen(QPen(pal.accent, 2, Qt.PenStyle.DashLine))
                p.setBrush(Qt.BrushStyle.NoBrush)
                pp = QPainterPath(QPointF(*pts[0]))
                for q in pts[1:]:
                    pp.lineTo(QPointF(*q))
                p.drawPath(pp)
                self._arrowhead(p, pts[-2], pts[-1], pal.accent, 9)
        keys = self.val("keys") or []
        done = self.val("done", 0)
        self.eyebrow(p, 110, 24, self.tx("ds_keys"))
        for k, v in enumerate(keys):
            self.box(p, QRectF(110 + k * 54, 48, 48, 32), str(v), fill=pal.i if k < done else pal.surface2, size=12.5,
                     radius=7)
        n = sum(len(c) for c in table) if method == "chain" else sum(1 for c in table if c is not None)
        self.stat(p, QRectF(PX + 40, 330, PW - 40, 68), self.tx("st_load"), f"{n}/{m} = {n / m:.2f}", pal.g, "stat:load",
                  "load_factor")
        self.stat(p, QRectF(PX + 40, 412, PW - 40, 68), self.tx("st_method"),
                  self.tx("c_method_" + method), pal.h, "stat:method", "chaining" if method == "chain" else "linear_probing")


# ====================================================================== trie
class TrieView(AlgoCanvas):
    def draw(self, p: QPainter) -> None:
        pal = self.pal
        nodes = {int(k): v for k, v in (self.val("nodes") or {}).items()}
        cur, new = self.val("cur"), self.val("new")
        path = set(self.val("path") or [])
        # final shape of the trie, so nodes never jump while it grows
        final = {int(k): v for k, v in (self.trace[-1].values.get("nodes") or {}).items()}
        pos: dict[int, tuple[float, int]] = {}
        leaf = [0]

        def lay(i: int, d: int) -> float:
            kids = [final[i]["kids"][c] for c in sorted(final[i]["kids"])]
            if not kids:
                x = leaf[0]
                leaf[0] += 1
            else:
                xs = [lay(c, d + 1) for c in kids]
                x = sum(xs) / len(xs)
            pos[i] = (x, d)
            return x

        lay(0, 0)
        nleaf = max(1, leaf[0])
        depth = max(d for _, d in pos.values()) + 1
        w = min(90.0, 1080 / nleaf)
        x0 = 60 + (1080 - w * nleaf) / 2
        h = min(84.0, 430 / max(1, depth - 1 if depth > 1 else 1))
        y0 = 150.0

        def pt(i: int) -> QPointF:
            x, d = pos[i]
            return QPointF(x0 + (x + 0.5) * w, y0 + d * h)

        for i, nd in nodes.items():
            if nd["p"] is not None and i in pos:
                on = i in path and nd["p"] in path
                p.setPen(QPen(pal.accent if on else pal.line2, 3 if on else 1.8))
                p.drawLine(pt(nd["p"]), pt(i))
        rr = min(22.0, w * 0.4)
        for i, nd in nodes.items():
            if i not in pos:
                continue
            q = pt(i)
            r = QRectF(q.x() - rr, q.y() - rr, 2 * rr, 2 * rr)
            fill, border = pal.surface2, pal.line2
            if i in path:
                fill, border = self.mix(pal.surface2, pal.o, 0.3), pal.o
            if i == new:
                fill, border = pal.i, pal.i
            if i == cur:
                fill, border = pal.accent, pal.accent
                self.glow(p, q, rr * 2.2, pal.accent, 0.4)
            p.setPen(QPen(border, 2.6 if nd["end"] else 1.6))
            p.setBrush(fill)
            p.drawEllipse(r)
            if nd["end"]:
                p.setPen(QPen(pal.i if i != cur else self.ink_on(fill), 1.6))
                p.setBrush(Qt.BrushStyle.NoBrush)
                p.drawEllipse(r.adjusted(-5, -5, 5, 5))
            p.setPen(self.ink_on(fill) if fill != pal.surface2 else pal.text)
            p.setFont(MF(min(15.0, rr * 0.75), QFont.Weight.DemiBold))
            p.drawText(r, Qt.AlignmentFlag.AlignCenter, nd["ch"] or "·")
            self.hit(r, f"node:{i}", "trie_idea" if i else "tree")
        # the word being inserted or searched, letter by letter
        word, posi = self.val("word") or "", self.val("pos", -1)
        if word:
            self.eyebrow(p, 70, 24, self.tx("ds_word_find" if self.val("mode") == "find" else "ds_word"))
            for k, ch in enumerate(word):
                r = QRectF(70 + k * 40, 48, 36, 36)
                fill = pal.accent if k == posi else (pal.i if k < posi else pal.surface2)
                self.box(p, r, ch, fill=fill, size=15)
        words = self.val("words") or []
        done = self.val("done", 0)
        res = self.val("res") or []
        r = QRectF(PX + 40, 24, PW - 40, 30 + 26 * ((len(words) + 2) // 3))
        self.panel(p, r, self.tx("ds_words"), "panel:words", "trie_idea")
        p.setFont(MF(12))
        for k, wd in enumerate(words):
            p.setPen(pal.i if k < done else pal.muted)
            p.drawText(QRectF(r.x() + 14 + (k % 3) * 96, r.y() + 28 + (k // 3) * 26, 92, 22), Qt.AlignmentFlag.AlignLeft, wd)
        finds = self.val("finds") or []
        r2 = QRectF(PX + 40, r.bottom() + 10, PW - 40, 30 + 26 * len(finds))
        self.panel(p, r2, self.tx("ds_search"), "panel:find", "trie_search")
        for k, wd in enumerate(finds):
            mark = {"word": "✓", "prefix": "…", "none": "✗"}.get(res[k] if k < len(res) else "", "")
            col = {"✓": pal.i, "…": pal.o, "✗": pal.f}.get(mark, pal.muted)
            self.caption(p, QRectF(r2.x() + 14, r2.y() + 28 + k * 26, 200, 22), wd, 12, pal.text,
                         Qt.AlignmentFlag.AlignLeft | Qt.AlignmentFlag.AlignVCenter, mono=True)
            self.caption(p, QRectF(r2.right() - 50, r2.y() + 28 + k * 26, 30, 22), mark, 14, col)


# ====================================================================== union-find
class UnionFindView(AlgoCanvas):
    def draw(self, p: QPainter) -> None:
        pal = self.pal
        parent = self.val("parent") or []
        rank = self.val("rank") or []
        n = len(parent)
        cur = self.val("cur")
        path = set(self.val("path") or [])
        roots = set(self.val("roots") or [])
        edge = self.val("edge")
        # forest layout: every root and its tree, side by side
        kids: dict[int, list[int]] = {i: [] for i in range(n)}
        for i, q in enumerate(parent):
            if q != i:
                kids[q].append(i)
        pos: dict[int, tuple[float, int]] = {}
        leaf = [0]

        def lay(i: int, d: int) -> float:
            if not kids[i]:
                x = leaf[0]
                leaf[0] += 1
            else:
                xs = [lay(c, d + 1) for c in sorted(kids[i])]
                x = sum(xs) / len(xs)
            pos[i] = (x, d)
            return x

        for i in range(n):
            if parent[i] == i:
                lay(i, 0)
                leaf[0] += 0.4
        width = max(1.0, leaf[0])
        w = min(110.0, 1060 / width)
        x0 = 70 + (1060 - w * width) / 2
        y0 = 150.0

        def pt(i: int) -> QPointF:
            x, d = pos[i]
            return QPointF(x0 + (x + 0.5) * w, y0 + d * 92)

        for i, q in enumerate(parent):
            if q != i:
                on = edge is not None and edge == [i, q]
                a, b = pt(i), pt(q)
                p.setPen(QPen(pal.accent if on else pal.line2, 3 if on else 1.8))
                p.drawLine(a, b)
                self._arrowhead(p, (a.x(), a.y()), (b.x() + (a.x() - b.x()) * 0.32, b.y() + (a.y() - b.y()) * 0.32),
                                pal.accent if on else pal.line2, 9)
        rr = 24.0
        for i in range(n):
            q = pt(i)
            r = QRectF(q.x() - rr, q.y() - rr, 2 * rr, 2 * rr)
            fill, border = pal.surface2, pal.line2
            if parent[i] == i:
                border = pal.g
            if i in path:
                fill, border = self.mix(pal.surface2, pal.o, 0.3), pal.o
            if i in roots:
                fill, border = pal.i, pal.i
            if i == cur:
                fill, border = pal.accent, pal.accent
                self.glow(p, q, rr * 2.2, pal.accent, 0.4)
            p.setPen(QPen(border, 2.2))
            p.setBrush(fill)
            p.drawEllipse(r)
            p.setPen(self.ink_on(fill) if fill != pal.surface2 else pal.text)
            p.setFont(MF(15, QFont.Weight.DemiBold))
            p.drawText(r, Qt.AlignmentFlag.AlignCenter, str(i))
            self.hit(r, f"node:{i}", "disjoint_sets")
            if parent[i] == i and rank:
                self.caption(p, QRectF(q.x() - 40, q.y() - rr - 22, 80, 16), f"rank {rank[i]}", 10, pal.faint, mono=True)
        # the parent array
        self.eyebrow(p, 70, 560, "parent[ ]")
        cw = min(64.0, 1060 / max(1, n))
        for i in range(n):
            r = QRectF(70 + i * cw + 2, 584, cw - 4, 40)
            on = i in path or i == cur
            self.box(p, r, str(parent[i]), fill=pal.accent if on else pal.surface2, size=14)
            self.caption(p, QRectF(r.x(), r.bottom() + 2, r.width(), 14), str(i), 10, pal.faint, mono=True)
            self.hit(r, f"slot:{i}", "union_find")
        sets = sum(1 for i in range(n) if parent[i] == i)
        self.stat(p, QRectF(PX + 40, 24, PW - 40, 68), self.tx("st_sets"), sets, pal.g, "stat:sets", "disjoint_sets")
