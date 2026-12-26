"""Sudoku, the sieve of Eratosthenes, the convex hull, Rabin–Karp and Boyer–Moore."""
from __future__ import annotations

from PySide6.QtCore import QPointF, QRectF, Qt
from PySide6.QtGui import QFont, QPainter, QPainterPath, QPen, QPolygonF

from .algo_base import AlgoCanvas, ease
from .base import DF, MF
from .grid_views import KMPView

PX = 820.0
PW = 340.0


# ====================================================================== sudoku
class SudokuView(AlgoCanvas):
    def draw(self, p: QPainter) -> None:
        pal = self.pal
        n = self.val("n")
        bh, bw = self.val("box")
        g = self.val("grid")
        given = self.val("given")
        cell, digit, hit = self.val("cell"), self.val("digit"), self.val("hit")
        cs = min(58.0, 520 / n)
        x0, y0 = 60 + (720 - cs * n) / 2, 110 + (540 - cs * n) / 2
        self.legend(p, 60, 36, [(pal.text, self.tx("lg_given")), (pal.accent, self.tx("lg_placed")),
                                (pal.f, self.tx("lg_conflict"))])
        for r in range(n):
            for c in range(n):
                rect = QRectF(x0 + c * cs, y0 + r * cs, cs, cs)
                fill = pal.surface if ((r // bh) + (c // bw)) % 2 == 0 else pal.surface2
                if cell is not None and (r == cell[0] or c == cell[1]):
                    fill = self.mix(fill, pal.o, 0.08)
                if hit is not None and [r, c] == hit:
                    fill = self.mix(fill, pal.f, 0.45)
                if cell is not None and [r, c] == cell:
                    fill = self.mix(fill, pal.accent, 0.35)
                p.setPen(QPen(pal.line, 1))
                p.setBrush(fill)
                p.drawRect(rect)
                v = g[r][c]
                show = v
                col = pal.text if given[r][c] else pal.accent
                if cell is not None and [r, c] == cell and v == 0 and digit:
                    show = digit
                    col = pal.f if hit is not None else (pal.faint if self.frame.phase == "su_back" else pal.o)
                if show:
                    p.setPen(col)
                    p.setFont(DF(cs * 0.42) if given[r][c] else MF(cs * 0.4, QFont.Weight.DemiBold))
                    p.drawText(rect, Qt.AlignmentFlag.AlignCenter, str(show))
                self.hit(rect, f"sq:{r}:{c}", "sudoku_rules")
        p.setPen(QPen(pal.line2, 2.6))
        p.setBrush(Qt.BrushStyle.NoBrush)
        for k in range(0, n + 1, bh):
            p.drawLine(QPointF(x0, y0 + k * cs), QPointF(x0 + n * cs, y0 + k * cs))
        for k in range(0, n + 1, bw):
            p.drawLine(QPointF(x0 + k * cs, y0), QPointF(x0 + k * cs, y0 + n * cs))
        if hit is not None and cell is not None:
            a = QPointF(x0 + (cell[1] + 0.5) * cs, y0 + (cell[0] + 0.5) * cs)
            b = QPointF(x0 + (hit[1] + 0.5) * cs, y0 + (hit[0] + 0.5) * cs)
            p.setPen(QPen(self.alpha(pal.f, 0.85), 3, Qt.PenStyle.DashLine, Qt.PenCapStyle.RoundCap))
            p.drawLine(a, b)
        self.stat(p, QRectF(PX, 96, PW / 2 - 5, 68), self.tx("st_tries"), self.val("tries", 0), pal.o, "stat:tries",
                  "search_tree")
        self.stat(p, QRectF(PX + PW / 2 + 5, 96, PW / 2 - 5, 68), self.tx("st_backs"), self.val("backs", 0), pal.f,
                  "stat:backs", "dead_end")
        empty = sum(1 for r in range(n) for c in range(n) if g[r][c] == 0)
        self.stat(p, QRectF(PX, 178, PW, 68), self.tx("st_empty"), empty, pal.muted, "stat:empty", "sudoku_rules")


# ====================================================================== sieve
class SieveView(AlgoCanvas):
    def draw(self, p: QPainter) -> None:
        pal = self.pal
        st = self.val("st")
        n = self.val("n")
        pr, m = self.val("p"), self.val("m")
        cols = 10
        rows = (n + cols - 1) // cols
        cs = min(64.0, 520 / max(rows, 1), 720 / cols)
        x0, y0 = 60 + (720 - cs * cols) / 2, 110
        self.legend(p, 60, 36, [(pal.i, self.tx("lg_prime")), (pal.faint, self.tx("lg_crossed")),
                                (pal.accent, self.tx("lg_current"))])
        for v in range(1, n + 1):
            k = v - 1
            rect = QRectF(x0 + (k % cols) * cs + 2, y0 + (k // cols) * cs + 2, cs - 4, cs - 4)
            s = st[v]
            fill, fg = pal.surface2, pal.text
            if s is True:
                fill, fg = pal.i, self.ink_on(pal.i)
            elif s is False:
                fill, fg = pal.bg, pal.faint
            if pr and v != pr and v % pr == 0 and s is not False and v > pr:
                fill = self.mix(fill, pal.o, 0.18)
            if v == pr:
                fill, fg = pal.accent, self.ink_on(pal.accent)
            if v == m:
                fill, fg = pal.f, self.ink_on(pal.f)
                self.glow(p, rect.center(), cs, pal.f, 0.35)
            p.setPen(QPen(pal.line, 1))
            p.setBrush(fill)
            p.drawRoundedRect(rect, 7, 7)
            p.setPen(fg)
            p.setFont(MF(min(15.0, cs * 0.3), QFont.Weight.DemiBold))
            p.drawText(rect, Qt.AlignmentFlag.AlignCenter, str(v))
            if s is False and v > 1:
                p.setPen(QPen(self.alpha(pal.faint, 0.7), 1.4))
                p.drawLine(rect.topLeft() + QPointF(8, 8), rect.bottomRight() - QPointF(8, 8))
            self.hit(rect, f"num:{v}", "prime" if s is True else "multiple")
        primes = [k for k in range(2, n + 1) if st[k] is True]
        self.stat(p, QRectF(PX, 96, PW / 2 - 5, 68), self.tx("st_primes"), len(primes), pal.i, "stat:primes", "prime")
        self.stat(p, QRectF(PX + PW / 2 + 5, 96, PW / 2 - 5, 68), self.tx("st_crossed"), self.val("crossed", 0), pal.f,
                  "stat:crossed", "sieve_cost")
        r = QRectF(PX, 180, PW, 60 + 30 * ((len(primes) + 5) // 6))
        self.panel(p, r, self.tx("ds_primes"), "panel:primes", "prime")
        for k, v in enumerate(primes):
            self.box(p, QRectF(r.x() + 14 + (k % 6) * 52, r.y() + 34 + (k // 6) * 30, 46, 26), str(v), fill=pal.surface2,
                     size=12)


# ====================================================================== convex hull
class HullView(AlgoCanvas):
    AREA = QRectF(60, 90, 700, 560)

    def _pt(self, q) -> QPointF:
        a = self.AREA
        return QPointF(a.x() + q[0] / 100 * a.width(), a.bottom() - q[1] / 100 * a.height())

    def draw(self, p: QPainter) -> None:
        pal = self.pal
        a = self.AREA
        p.setPen(QPen(pal.line, 1))
        p.setBrush(pal.surface)
        p.drawRoundedRect(a.adjusted(-14, -14, 14, 14), 14, 14)
        pts = self.val("pts")
        stack = self.val("stack") or []
        lower = self.val("lower") or []
        hull = self.val("hull") or []
        tri = self.val("tri")
        cur = self.val("cur")
        if hull:
            poly = QPolygonF([self._pt(q) for q in hull])
            p.setPen(QPen(pal.accent, 3))
            p.setBrush(self.alpha(pal.accent, 0.12))
            p.drawPolygon(poly)
        for chain, col, wd in ((lower, pal.g, 2.4), (stack, pal.i, 3.0)):
            if len(chain) >= 2:
                pp = QPainterPath(self._pt(chain[0]))
                for q in chain[1:]:
                    pp.lineTo(self._pt(q))
                p.setPen(QPen(col, wd, Qt.PenStyle.SolidLine, Qt.PenCapStyle.RoundCap, Qt.PenJoinStyle.RoundJoin))
                p.setBrush(Qt.BrushStyle.NoBrush)
                p.drawPath(pp)
        if tri:
            left = self.frame.phase == "ch_left"
            col = pal.i if left else pal.f
            poly = QPolygonF([self._pt(q) for q in tri])
            p.setPen(QPen(col, 2, Qt.PenStyle.DashLine))
            p.setBrush(self.alpha(col, 0.14))
            p.drawPolygon(poly)
        onstack = {tuple(q) for q in stack} | {tuple(q) for q in hull}
        for q in pts:
            c = self._pt(q)
            on = tuple(q) in onstack
            is_cur = cur is not None and list(q) == cur
            r = 9.0 if (on or is_cur) else 7.0
            col = pal.accent if is_cur else (pal.i if on else pal.muted)
            if is_cur:
                self.glow(p, c, 28, pal.accent, 0.4)
            p.setPen(QPen(pal.bg, 2))
            p.setBrush(col)
            p.drawEllipse(c, r, r)
            self.hit(QRectF(c.x() - 12, c.y() - 12, 24, 24), f"pt:{q[0]}:{q[1]}", "convex_hull")
        self.stat(p, QRectF(PX, 96, PW / 2 - 5, 68), self.tx("st_stack"), len(stack) if not hull else len(hull), pal.i,
                  "stat:stack", "stack")
        self.stat(p, QRectF(PX + PW / 2 + 5, 96, PW / 2 - 5, 68), self.tx("st_pops"), self.val("pops", 0), pal.f, "stat:pops",
                  "orientation")
        r = QRectF(PX, 180, PW, 130)
        self.panel(p, r, self.tx("ds_rule"), "panel:rule", "orientation")
        self.caption(p, r.adjusted(16, 28, -16, -10), "cross(o, a, b) =\n (a−o)ₓ(b−o)ᵧ − (a−o)ᵧ(b−o)ₓ\n> 0 left · ≤ 0 pop", 12,
                     pal.text, Qt.AlignmentFlag.AlignLeft | Qt.AlignmentFlag.AlignVCenter, mono=True)
        ph = self.val("phase")
        self.chip(p, QRectF(PX, 324, PW, 30), self.tx("hull_" + (ph or "lower")), pal.surface2, pal.text, size=12.5)


# ====================================================================== Rabin–Karp
class RabinKarpView(KMPView):
    def draw(self, p: QPainter) -> None:
        pal = self.pal
        T, P = self.val("text"), self.val("pat")
        n, m = len(T), len(P)
        s = self.val("shift", 0)
        cw = min(46.0, 1080 / max(n, 1))
        x0 = 60 + (1080 - cw * n) / 2
        found = self.val("found") or []
        spur = self.val("spurious") or []
        hit = set()
        for f in found:
            hit.update(range(f, f + m))
        jc = self.val("jcmp", -1)
        self.stat(p, QRectF(60, 24, 170, 68), self.tx("st_found"), len(found), pal.i, "stat:found", "string_matching")
        self.stat(p, QRectF(240, 24, 170, 68), self.tx("st_spurious"), len(spur), pal.f, "stat:spur", "hash_collision")
        self.stat(p, QRectF(420, 24, 170, 68), "q", self.val("q"), pal.g, "stat:q", "hash_function")
        self.eyebrow(p, 60, 128, self.tx("ds_text"))
        self._row(p, x0, 156, cw, T, lambda k: "found" if k in hit else ("cmp" if s <= k < s + m else None), "t")
        win = QRectF(x0 + s * cw - 3, 150, m * cw + 6, cw + 12)
        p.setPen(QPen(pal.accent, 2.2))
        p.setBrush(Qt.BrushStyle.NoBrush)
        p.drawRoundedRect(win, 9, 9)
        th, ph = self.val("th"), self.val("ph")
        if th is not None:
            self.chip(p, QRectF(win.center().x() - 70, win.bottom() + 10, 140, 26), f"h = {th}",
                      pal.accent if th == ph else pal.surface2, self.ink_on(pal.accent) if th == ph else pal.text, size=13)
        self.eyebrow(p, 60, 290, self.tx("ds_pattern"))
        self._row(p, x0 + s * cw, 318, cw, P, lambda k: ("swap" if k == jc and self.frame.phase == "rk_spurious" else
                                                       ("cur" if k == jc else None)), "p")
        if ph is not None:
            self.chip(p, QRectF(x0 + s * cw + m * cw / 2 - 70, 318 + cw + 30, 140, 26), f"h(P) = {ph}", pal.g,
                      self.ink_on(pal.g), size=13)
        r = QRectF(PX, 470, PW, 110)
        self.panel(p, r, self.tx("ds_rule"), "panel:rule", "rolling_hash")
        self.caption(p, r.adjusted(16, 28, -16, -10), f"h' = (d·(h − T[s]·d^(m−1)) + T[s+m])\n     mod q   ·   d = {self.val('d')}",
                     12, pal.text, Qt.AlignmentFlag.AlignLeft | Qt.AlignmentFlag.AlignVCenter, mono=True)


# ====================================================================== Boyer–Moore
class BoyerMooreView(KMPView):
    def draw(self, p: QPainter) -> None:
        pal = self.pal
        T, P = self.val("text"), self.val("pat")
        n, m = len(T), len(P)
        s, j = self.val("shift", 0), self.val("j", -1)
        cw = min(46.0, 1080 / max(n, 1))
        x0 = 60 + (1080 - cw * n) / 2
        found = self.val("found") or []
        hit = set()
        for f in found:
            hit.update(range(f, f + m))
        ph = self.frame.phase
        prev = self.prev_frame()
        if prev is not None and prev.values.get("shift", 0) != s and self.progress < 1.0:
            s_draw = prev.values["shift"] + (s - prev.values["shift"]) * ease(self.progress)
        else:
            s_draw = s
        self.stat(p, QRectF(60, 24, 170, 68), self.tx("st_cmp"), self.val("ncmp", 0), pal.o, "stat:cmp", "bad_character")
        self.stat(p, QRectF(240, 24, 170, 68), self.tx("st_found"), len(found), pal.i, "stat:found", "string_matching")
        self.stat(p, QRectF(420, 24, 170, 68), self.tx("st_shift"), f"+{self.val('jump', 0)}", pal.g, "stat:jump",
                  "bad_character")
        self.eyebrow(p, 60, 128, self.tx("ds_text"))
        mism = ph in ("bm_shift", "bm_jump")
        self._row(p, x0, 156, cw, T, lambda k: "found" if k in hit else (
            "swap" if (mism and k == s + j) else ("cur" if (ph == "bm_eq" and k == s + j) else None)), "t")
        self.eyebrow(p, 60, 232, self.tx("ds_pattern"))
        self._row(p, x0 + s_draw * cw, 262, cw, P, lambda k: "swap" if (mism and k == j) else (
            "sorted" if j >= 0 and k > j else ("cur" if k == j else None)), "p")
        if 0 <= j < m:
            self.pointer(p, x0 + (s + j + 0.5) * cw, 262 + cw + 4, "j", self.role("cmp"))
        last = self.val("last") or {}
        r = QRectF(PX - 200, 420, PW + 200, 110)
        self.panel(p, r, self.tx("ds_last"), "panel:last", "bad_character")
        c_now = T[s + j] if (mism and 0 <= s + j < n) else None
        for k, (ch, idx) in enumerate(last.items()):
            on = ch == c_now
            self.box(p, QRectF(r.x() + 16 + k * 52, r.y() + 34, 46, 30), ch, fill=pal.accent if on else pal.surface2, size=13)
            self.caption(p, QRectF(r.x() + 16 + k * 52, r.y() + 68, 46, 20), str(idx), 12, pal.accent if on else pal.muted,
                         mono=True)
