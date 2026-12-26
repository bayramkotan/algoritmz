"""Sorting and searching: the array as bars, with comparisons, swaps, pointers, the merge
helper row, the heap as a tree and the radix buckets."""
from __future__ import annotations

from PySide6.QtCore import QPointF, QRectF, Qt
from PySide6.QtGui import QColor, QFont, QLinearGradient, QPainter, QPen

from .algo_base import AlgoCanvas, ease
from .base import MF

SWAP_PHASES = {"bu_swap", "se_swap", "qu_swap", "qu_place", "qu_mid", "he_swap", "he_extract", "sh_swap"}
MARK_ROLE = {"i": "cur", "j": "cmp", "j+1": "cmp", "min": "pivot", "max": "pivot", "lo": "key", "hi": "key",
             "mid": "cmp", "p": "pivot", "k": "swap", "j−g": "cmp"}
COST = {"bubble": "O(n²)", "selection": "O(n²)", "insertion": "O(n²)", "merge": "O(n log n)", "quick": "O(n log n)",
        "heap": "O(n log n)", "radix": "O(d·n)", "linear": "O(n)", "binary": "O(log n)", "shell": "≈ O(n^1.5)",
        "counting": "O(n + k)"}
CONCEPT = {"bubble": "bubble_pass", "selection": "selection_min", "insertion": "insertion_key", "merge": "merge_step",
           "quick": "partition", "heap": "heap_property", "radix": "radix_digit", "linear": "search_problem",
           "binary": "halving", "shell": "gap_sequence", "counting": "count_array"}


class BarsView(AlgoCanvas):
    def set_trace(self, trace) -> None:
        super().set_trace(trace)
        vals = [v for fr in trace.frames[:1] for v in fr.values["a"] if v is not None]
        self.vmax = max(vals) if vals else 1

    def value_for(self, element: str):
        if self.frame is None or not element.startswith("bar:"):
            return None, ""
        k = int(element.split(":")[1])
        a = self.val("a") or []
        if 0 <= k < len(a) and a[k] is not None:
            return f"a[{k}] = {a[k]}", ""
        return None, ""

    # ------------------------------------------------------------ layout
    def _layout(self):
        model = self.trace.model
        if model == "merge":
            return 112, 340, (424, 590)       # bars top, bars bottom, aux band
        if model == "heap":
            return 380, 600, None
        if model == "radix":
            return 112, 312, (404, 650)
        if model == "insertion":
            return 196, 560, None
        if model == "counting":
            return 112, 270, (344, 612)
        return 132, 560, None

    def draw(self, p: QPainter) -> None:
        fr, pal, model = self.frame, self.pal, self.trace.model
        a = self.val("a") or []
        n = len(a)
        top, bottom, band = self._layout()
        x0, x1 = 70.0, 1130.0
        gap = 10.0 if n <= 12 else 6.0
        bw = min(74.0, (x1 - x0 - gap * (n - 1)) / max(1, n))
        total = n * bw + (n - 1) * gap
        left = (x0 + x1 - total) / 2

        def xs(k: int) -> float:
            return left + k * (bw + gap)

        self._head(p, model)
        # the range being worked on
        rng = self.val("range") or []
        if len(rng) == 2 and model not in ("heap",):
            r = QRectF(xs(rng[0]) - 7, top - 18, xs(rng[1]) + bw - xs(rng[0]) + 14, bottom - top + 21)
            p.setPen(QPen(self.alpha(pal.accent, 0.45), 1.2, Qt.PenStyle.DashLine))
            p.setBrush(self.alpha(pal.accent, 0.05))
            p.drawRoundedRect(r, 12, 12)
        # target line (searches)
        tgt = self.val("target")
        hmax = bottom - top - 24
        if tgt is not None:
            y = bottom - max(6.0, hmax * min(1.2, tgt / self.vmax))
            p.setPen(QPen(pal.good, 1.4, Qt.PenStyle.DashLine))
            p.drawLine(QPointF(x0 - 30, y), QPointF(x1 + 20, y))
            self.chip(p, QRectF(x0 - 52, y - 12, 44, 24), f"{tgt}", pal.good, self.ink_on(pal.good), size=12)
            self.hit(QRectF(x0 - 52, y - 12, x1 - x0 + 72, 24), "target", "search_problem")

        cmp, swap = set(self.val("cmp") or []), list(self.val("swap") or [])
        srt, pivot = set(self.val("sorted") or []), self.val("pivot", -1)
        heapn = self.val("heap", -1)
        anim = fr.phase in SWAP_PHASES and len(swap) == 2 and swap[0] != swap[1]
        k_e = ease(self.progress)
        for k, v in enumerate(a):
            x = xs(k)
            if anim and k in swap:
                other = swap[1] if k == swap[0] else swap[0]
                x = xs(other) + (xs(k) - xs(other)) * k_e
            role = None
            if k in srt:
                role = "sorted"
            if k == pivot:
                role = "pivot"
            if k in cmp:
                role = "cmp"
            if k in swap:
                role = "swap"
            if fr.phase in ("li_found", "bi_found") and k in srt:
                role = "found"
            self._bar(p, k, x, bw, v, top, bottom, role, heapn >= 0 and k >= heapn and k not in srt)
        # pointers under the bars
        marks = self.val("marks") or {}
        stack: dict[int, int] = {}
        for name, k in marks.items():
            if k is None or not (0 <= k < n):
                continue
            if model == "merge" and name in ("i", "j") and band:
                self.pointer(p, xs(k) + bw / 2, band[1] + 4, name, self.role("aux"))
                continue
            lvl = stack.get(k, 0)
            stack[k] = lvl + 1
            self.pointer(p, xs(k) + bw / 2, bottom + 26 + lvl * 30, name, self.role(MARK_ROLE.get(name, "cur")))
        # the lifted key (insertion sort)
        key = self.val("key")
        if key:
            at = key["at"]
            prev = self.prev_frame()
            x = xs(at)
            if prev is not None and prev.values.get("key") and prev.values["key"]["at"] != at:
                x = xs(prev.values["key"]["at"]) + (xs(at) - xs(prev.values["key"]["at"])) * k_e
            h = 60.0
            r = QRectF(x, 92, bw, h)
            self._block(p, r, str(key["v"]), self.role("key"), lifted=True)
            self.caption(p, QRectF(x - 30, 70, bw + 60, 18), "key", 11, self.role("key"), mono=True)
            self.hit(r, "key", "insertion_key")
        if model == "merge" and band:
            self._aux(p, xs, bw, band)
        if model == "radix" and band:
            self._buckets(p, band)
        if model == "counting" and band:
            self._counts(p, xs, bw, band)
        if model == "shell" and self.val("gap", 0):
            self.chip(p, QRectF(70, 64, 110, 26), f"gap = {self.val('gap')}", self.pal.g, self.ink_on(self.pal.g), size=12.5)
            self.hit(QRectF(70, 64, 110, 26), "gap", "gap_sequence")
        if model == "heap":
            self._tree(p, a, heapn, cmp, swap, srt)

    # ------------------------------------------------------------ pieces
    def _head(self, p: QPainter, model: str) -> None:
        pal = self.pal
        y = 18
        items = [(self.role("cmp"), self.tx("lg_compare")), (self.role("swap"), self.tx("lg_swap" if model not in
                 ("merge", "insertion", "radix", "counting") else "lg_write")), (self.role("sorted"), self.tx(
                 "lg_found" if model in ("linear", "binary") else "lg_sorted"))]
        if model == "quick":
            items.append((self.role("pivot"), self.tx("lg_pivot")))
        if model == "selection":
            items.append((self.role("pivot"), self.tx("lg_min")))
        self.legend(p, 70, y + 18, items)
        w = 150
        x = 1130 - 3 * w - 20
        search = model in ("linear", "binary")
        self.stat(p, QRectF(x, y, w, 68), self.tx("st_cmp"), self.val("ncmp", 0), self.role("cmp"), "stat:cmp",
                  "comparison")
        if search:
            self.stat(p, QRectF(x + w + 10, y, w, 68), self.tx("st_n"), len(self.val("a") or []), pal.muted, "stat:n",
                      "big_o")
        else:
            self.stat(p, QRectF(x + w + 10, y, w, 68), self.tx("st_write" if model in ("merge", "insertion", "radix",
                      "counting") else "st_swap"), self.val("nswp", 0), self.role("swap"), "stat:swap",
                      "shift" if model == "insertion" else "swap")
        self.stat(p, QRectF(x + 2 * (w + 10), y, w, 68), self.tx("st_cost"), COST.get(model, ""), pal.g, "stat:cost",
                  "big_o")

    def _block(self, p: QPainter, r: QRectF, text: str, color: QColor, lifted: bool = False) -> None:
        g = QLinearGradient(r.topLeft(), r.bottomLeft())
        g.setColorAt(0, color.lighter(118))
        g.setColorAt(1, color)
        p.setPen(QPen(self.pal.text, 1.6) if lifted else Qt.PenStyle.NoPen)
        p.setBrush(g)
        p.drawRoundedRect(r, 7, 7)
        p.setPen(self.ink_on(color))
        p.setFont(MF(13 if r.width() > 34 else 10.5, QFont.Weight.DemiBold))
        p.drawText(QRectF(r.x(), r.y() + 4, r.width(), 20), Qt.AlignmentFlag.AlignHCenter | Qt.AlignmentFlag.AlignTop,
                   text)

    def _bar(self, p: QPainter, k: int, x: float, bw: float, v, top: float, bottom: float, role, dim: bool) -> None:
        pal = self.pal
        hmax = bottom - top - 24
        el = f"bar:{k}"
        if v is None:   # an empty slot
            r = QRectF(x, bottom - 40, bw, 40)
            p.setPen(QPen(pal.line2, 1.2, Qt.PenStyle.DashLine))
            p.setBrush(Qt.BrushStyle.NoBrush)
            p.drawRoundedRect(r, 7, 7)
        else:
            h = max(26.0, hmax * min(1.2, v / self.vmax))
            r = QRectF(x, bottom - h, bw, h)
            if role is None:
                col = self.mix(pal.surface2, pal.line2, 0.9)
                if dim:
                    col = self.alpha(col, 0.35)
                g = QLinearGradient(r.topLeft(), r.bottomLeft())
                g.setColorAt(0, col.lighter(130))
                g.setColorAt(1, col)
                p.setPen(Qt.PenStyle.NoPen)
                p.setBrush(g)
                p.drawRoundedRect(r, 7, 7)
                p.setPen(pal.text if not dim else pal.faint)
                p.setFont(MF(13 if bw > 34 else 10.5, QFont.Weight.DemiBold))
                p.drawText(QRectF(r.x(), r.y() + 4, r.width(), 20),
                           Qt.AlignmentFlag.AlignHCenter | Qt.AlignmentFlag.AlignTop, str(v))
            else:
                col = self.role(role)
                if role in ("cmp", "swap", "found"):
                    self.glow(p, QPointF(r.center().x(), r.top() + 10), bw * 0.9, col, 0.35)
                self._block(p, r, str(v), col)
        self.caption(p, QRectF(x - 6, bottom + 4, bw + 12, 16), str(k), 10, self.pal.faint, mono=True)
        self.hit(r, el, CONCEPT.get(self.trace.model, "algorithm"))
        self.hover_ring(p, r.adjusted(-3, -3, 3, 3), el, 9)

    def _aux(self, p: QPainter, xs, bw: float, band) -> None:
        pal = self.pal
        y0, y1 = band
        aux = self.val("aux")
        self.eyebrow(p, 70, y0 - 22, self.tx("aux_row"))
        acmp = set(self.val("auxcmp") or [])
        n = len(self.val("a") or [])
        for k in range(n):
            x = xs(k)
            v = aux[k] if aux else None
            if v is None:
                r = QRectF(x, y1 - 30, bw, 30)
                p.setPen(QPen(self.alpha(pal.line2, 0.6), 1, Qt.PenStyle.DotLine))
                p.setBrush(Qt.BrushStyle.NoBrush)
                p.drawRoundedRect(r, 6, 6)
                continue
            h = max(24.0, (y1 - y0 - 10) * min(1.2, v / self.vmax))
            r = QRectF(x, y1 - h, bw, h)
            self._block(p, r, str(v), self.role("cmp") if k in acmp else self.mix(pal.h, pal.surface2, 0.35))
            self.hit(r, f"aux:{k}", "merge_step")

    def _buckets(self, p: QPainter, band) -> None:
        pal = self.pal
        y0, y1 = band
        aux = self.val("aux") or [[] for _ in range(10)]
        cur = self.val("bucket", -1)
        self.eyebrow(p, 70, y0 - 24, self.tx("buckets"))
        w = (1060 - 9 * 10) / 10
        for b in range(10):
            x = 70 + b * (w + 10)
            r = QRectF(x, y0, w, y1 - y0)
            on = b == cur
            p.setPen(QPen(pal.accent if on else pal.line, 1.6 if on else 1))
            p.setBrush(self.alpha(pal.accent, 0.08) if on else pal.surface)
            p.drawRoundedRect(r, 10, 10)
            self.caption(p, QRectF(x, y1 - 28, w, 24), str(b), 14, pal.accent if on else pal.muted, mono=True)
            for j, v in enumerate(aux[b]):
                rr = QRectF(x + 8, y1 - 64 - j * 34, w - 16, 28)
                last = on and j == len(aux[b]) - 1
                self.box(p, rr, str(v), fill=self.role("cmp") if last else pal.surface2, size=12)
            self.hit(r, f"bucket:{b}", "bucket")

    def _tree(self, p: QPainter, a, heapn: int, cmp, swap, srt) -> None:
        pal = self.pal
        n = len(a)
        self.eyebrow(p, 70, 104, self.tx("heap_tree"))
        levels = max(1, n.bit_length())
        pos = {}
        for k in range(n):
            d = (k + 1).bit_length() - 1
            first = 2 ** d - 1
            slots = 2 ** d
            x = 90 + (k - first + 0.5) * (1020 / slots)
            y = 140 + d * (200 / max(1, levels - 1 if levels > 1 else 1))
            pos[k] = QPointF(x, y)
        for k in range(1, n):
            par = (k - 1) // 2
            inside = k < heapn
            p.setPen(QPen(pal.line2 if inside else self.alpha(pal.line, 0.5), 1.6 if inside else 1,
                          Qt.PenStyle.SolidLine if inside else Qt.PenStyle.DotLine))
            p.drawLine(pos[par], pos[k])
        r0 = 19
        for k in range(n):
            c = pos[k]
            inside = k < heapn
            if k in swap:
                col = self.role("swap")
            elif k in cmp:
                col = self.role("cmp")
            elif k in srt:
                col = self.role("sorted")
            else:
                col = None
            rr = QRectF(c.x() - r0, c.y() - r0, 2 * r0, 2 * r0)
            if col is not None:
                self.glow(p, c, r0 * 1.8, col, 0.3)
            p.setPen(QPen(col if col is not None else (pal.line2 if inside else pal.line), 1.6))
            p.setBrush(col if col is not None else (pal.surface2 if inside else pal.bg))
            p.drawEllipse(rr)
            p.setPen(self.ink_on(col) if col is not None else (pal.text if inside else pal.faint))
            p.setFont(MF(12.5, QFont.Weight.DemiBold))
            p.drawText(rr, Qt.AlignmentFlag.AlignCenter, str(a[k]))
            self.hit(rr, f"node:{k}", "heap_tree")

    def _counts(self, p: QPainter, xs, bw: float, band) -> None:
        """Counting sort: the count array (one box per key) and the output array below it."""
        pal = self.pal
        y0, y1 = band
        counts = self.val("counts") or []
        lo = self.val("clo", 0)
        ci = self.val("cidx", -1)
        k = len(counts)
        self.eyebrow(p, 70, y0 - 22, self.tx("count_row"))
        cw = min(64.0, (1060 - (k - 1) * 6) / max(1, k))
        left = (1200 - (k * cw + (k - 1) * 6)) / 2
        for j, c in enumerate(counts):
            r = QRectF(left + j * (cw + 6), y0, cw, 48)
            on = j == ci
            self.box(p, r, str(c), fill=pal.accent if on else pal.surface2, size=15)
            self.caption(p, QRectF(r.x(), r.bottom() + 2, r.width(), 14), str(j + lo), 10, pal.accent if on else pal.faint,
                         mono=True)
            self.hit(r, f"count:{j}", "count_array")
        out = self.val("out") or []
        oy0 = y0 + 92
        self.eyebrow(p, 70, oy0 - 20, self.tx("out_row"))
        opos = self.val("opos", -1)
        hmax = y1 - oy0 - 10
        top = max([v for v in out if v is not None] + [1])
        for j, v in enumerate(out):
            x = xs(j)
            if v is None:
                r = QRectF(x, y1 - 26, bw, 26)
                p.setPen(QPen(self.alpha(pal.line2, 0.6), 1, Qt.PenStyle.DotLine))
                p.setBrush(Qt.BrushStyle.NoBrush)
                p.drawRoundedRect(r, 6, 6)
                continue
            h = max(24.0, hmax * (0.25 + 0.75 * v / max(1, top)))
            r = QRectF(x, y1 - h, bw, h)
            self._block(p, r, str(v), self.role("swap") if j == opos else self.mix(pal.i, pal.surface2, 0.35))
            self.hit(r, f"out:{j}", "stable_sort")
