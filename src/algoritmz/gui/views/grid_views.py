"""A* on a grid, the N-queens board, the Towers of Hanoi and KMP string matching."""
from __future__ import annotations

from PySide6.QtCore import QPointF, QRectF, Qt
from PySide6.QtGui import QFont, QLinearGradient, QPainter, QPainterPath, QPen

from .algo_base import AlgoCanvas, ease
from .base import DF, MF

PX = 820.0
PW = 340.0


# ====================================================================== A*
class AStarView(AlgoCanvas):
    def draw(self, p: QPainter) -> None:
        pal = self.pal
        cols, rows = self.val("cols"), self.val("rows")
        cs = min(760 / cols, 500 / rows)
        gx, gy = 40 + (760 - cs * cols) / 2, 120
        walls = set(self.val("walls") or [])
        openm = self.val("open") or {}
        closed = set(self.val("closed") or [])
        nb = set(self.val("nb") or [])
        cur = self.val("cur")
        path = self.val("path") or []
        self.legend(p, 40, 36, [(pal.accent, self.tx("lg_current")), (pal.o, self.tx("lg_open")),
                                (self.mix(pal.surface2, pal.r, 0.6), self.tx("lg_closed")), (pal.line2, self.tx("lg_wall"))])
        for y in range(rows):
            for x in range(cols):
                key = f"{x},{y}"
                r = QRectF(gx + x * cs + 2, gy + y * cs + 2, cs - 4, cs - 4)
                fill, fg = pal.surface, pal.faint
                if key in walls:
                    fill = pal.line2
                elif key == cur:
                    fill, fg = pal.accent, self.ink_on(pal.accent)
                elif key in openm:
                    fill, fg = self.mix(pal.surface2, pal.o, 0.45 if key in nb else 0.22), pal.text
                elif key in closed:
                    fill, fg = self.mix(pal.surface2, pal.r, 0.35), pal.text
                p.setPen(QPen(pal.o, 2) if key in nb else Qt.PenStyle.NoPen)
                p.setBrush(fill)
                p.drawRoundedRect(r, 6, 6)
                label = ""
                if key == self.val("start"):
                    label = "S"
                elif key == self.val("goal"):
                    label = "G"
                if label:
                    p.setPen(fg if key in (cur,) else pal.text)
                    p.setFont(DF(17))
                    p.drawText(r, Qt.AlignmentFlag.AlignCenter, label)
                elif key in openm:
                    g, h = openm[key]
                    p.setPen(fg)
                    p.setFont(MF(12, QFont.Weight.DemiBold))
                    p.drawText(r, Qt.AlignmentFlag.AlignCenter, str(g + h))
                    p.setFont(MF(8.5))
                    p.setPen(pal.muted)
                    p.drawText(r.adjusted(4, 2, -4, -2), Qt.AlignmentFlag.AlignLeft | Qt.AlignmentFlag.AlignTop, str(g))
                    p.drawText(r.adjusted(4, 2, -4, -2), Qt.AlignmentFlag.AlignRight | Qt.AlignmentFlag.AlignTop, str(h))
                concept = "astar_idea" if key in walls else ("f_score" if key in openm else "heuristic")
                self.hit(r, f"cell:{key}", concept)
        if path:
            pts = []
            for key in path:
                x, y = map(int, key.split(","))
                pts.append(QPointF(gx + (x + 0.5) * cs, gy + (y + 0.5) * cs))
            k = ease(self.progress) if self.frame.phase == "as_done" else 1.0
            n = max(2, int(round(len(pts) * k)))
            pp = QPainterPath(pts[0])
            for q in pts[1:n]:
                pp.lineTo(q)
            p.setPen(QPen(self.alpha(pal.accent, 0.25), 14, Qt.PenStyle.SolidLine, Qt.PenCapStyle.RoundCap,
                          Qt.PenJoinStyle.RoundJoin))
            p.setBrush(Qt.BrushStyle.NoBrush)
            p.drawPath(pp)
            p.setPen(QPen(pal.accent, 4, Qt.PenStyle.SolidLine, Qt.PenCapStyle.RoundCap, Qt.PenJoinStyle.RoundJoin))
            p.drawPath(pp)
        # right panel
        ex = self.frame.extra
        self.stat(p, QRectF(PX, 96, PW / 2 - 5, 68), self.tx("st_expanded"), len(closed), pal.r, "stat:closed", "heuristic")
        self.stat(p, QRectF(PX + PW / 2 + 5, 96, PW / 2 - 5, 68), self.tx("st_open"), len(openm), pal.o, "stat:open",
                  "priority_queue")
        r = QRectF(PX, 180, PW, 210)
        self.panel(p, r, self.tx("ds_fgh"), "panel:f", "f_score")
        if "f" in ex:
            rows_ = [("g", ex["g"], self.tx("fgh_g")), ("h", ex["h"], self.tx("fgh_h")), ("f", ex["f"], "g + h")]
            for k, (sym, v, lab) in enumerate(rows_):
                yy = r.y() + 40 + k * 54
                self.box(p, QRectF(r.x() + 16, yy, 54, 44), sym, fill=pal.accent if sym == "f" else pal.surface2, size=17)
                self.box(p, QRectF(r.x() + 78, yy, 64, 44), str(v), fill=pal.bg, size=17)
                self.caption(p, QRectF(r.x() + 154, yy, r.width() - 166, 44), lab, 11.5, pal.muted,
                             Qt.AlignmentFlag.AlignLeft | Qt.AlignmentFlag.AlignVCenter)
        else:
            self.caption(p, r.adjusted(16, 30, -16, -16), self.tx("fgh_note"), 12, pal.muted,
                         Qt.AlignmentFlag.AlignLeft | Qt.AlignmentFlag.AlignTop | Qt.TextFlag.TextWordWrap)
        r2 = QRectF(PX, 404, PW, 120)
        self.panel(p, r2, self.tx("ds_heuristic"), "panel:h", "heuristic")
        self.caption(p, r2.adjusted(16, 30, -16, -12), self.tx("h_" + ("zero" if self.trace.meta.get("h0") else "note")),
                     12, pal.muted, Qt.AlignmentFlag.AlignLeft | Qt.AlignmentFlag.AlignTop | Qt.TextFlag.TextWordWrap)
        if path:
            self.stat(p, QRectF(PX, 538, PW, 68), self.tx("st_path"), len(path) - 1, pal.accent, "stat:path",
                      "shortest_path")


# ====================================================================== N queens
class QueensView(AlgoCanvas):
    def draw(self, p: QPainter) -> None:
        pal = self.pal
        n = self.val("n")
        board = self.val("board") or []
        row, col, hit = self.val("row", -1), self.val("col", -1), self.val("hit")
        cs = min(500 / n, 84)
        bx, by = 60 + (720 - cs * n) / 2, 120 + (520 - cs * n) / 2
        self.legend(p, 60, 36, [(pal.accent, self.tx("lg_queen")), (pal.f, self.tx("lg_conflict")),
                                (pal.o, self.tx("lg_try"))])
        for r in range(n):
            for c in range(n):
                rect = QRectF(bx + c * cs, by + r * cs, cs, cs)
                dark = (r + c) % 2 == 1
                fill = pal.surface2 if dark else pal.surface
                if r == row:
                    fill = self.mix(fill, pal.o, 0.12)
                p.setPen(Qt.PenStyle.NoPen)
                p.setBrush(fill)
                p.drawRect(rect)
                self.hit(rect, f"sq:{r}:{c}", "constraint")
        p.setPen(QPen(pal.line2, 1.5))
        p.setBrush(Qt.BrushStyle.NoBrush)
        p.drawRoundedRect(QRectF(bx - 2, by - 2, cs * n + 4, cs * n + 4), 6, 6)
        p.setFont(MF(11))
        for k in range(n):
            self.caption(p, QRectF(bx - 34, by + k * cs, 26, cs), str(k + 1), 11, pal.faint, mono=True)
            self.caption(p, QRectF(bx + k * cs, by + n * cs + 6, cs, 18), str(k + 1), 11, pal.faint, mono=True)
        if hit is not None and row >= 0:
            a = QPointF(bx + (col + 0.5) * cs, by + (row + 0.5) * cs)
            b = QPointF(bx + (hit[1] + 0.5) * cs, by + (hit[0] + 0.5) * cs)
            p.setPen(QPen(self.alpha(pal.f, 0.85), 4, Qt.PenStyle.DashLine, Qt.PenCapStyle.RoundCap))
            p.drawLine(a, b)
        for r, c in enumerate(board):
            if c >= 0:
                self._queen(p, QRectF(bx + c * cs, by + r * cs, cs, cs),
                            pal.f if (hit is not None and [r, c] == hit) else pal.accent)
        if row >= 0 and col >= 0 and (row >= len(board) or board[row] != col):
            col_ = pal.f if hit is not None else pal.o
            if self.frame.phase == "nq_back":
                col_ = pal.faint
            self._queen(p, QRectF(bx + col * cs, by + row * cs, cs, cs), col_, ghost=True)
        self.stat(p, QRectF(PX, 96, PW / 2 - 5, 68), self.tx("st_tries"), self.val("tries", 0), pal.o, "stat:tries",
                  "search_tree")
        self.stat(p, QRectF(PX + PW / 2 + 5, 96, PW / 2 - 5, 68), self.tx("st_backs"), self.val("backs", 0), pal.f,
                  "stat:backs", "dead_end")
        r = QRectF(PX, 180, PW, 60 + n * 38)
        self.panel(p, r, self.tx("ds_rows"), "panel:rows", "backtracking")
        for k in range(n):
            yy = r.y() + 36 + k * 38
            c = board[k] if k < len(board) else -1
            self.caption(p, QRectF(r.x() + 16, yy, 80, 30), f"{self.tx('row')} {k + 1}", 12, pal.muted,
                         Qt.AlignmentFlag.AlignLeft | Qt.AlignmentFlag.AlignVCenter)
            on = k == row
            self.box(p, QRectF(r.x() + 110, yy, 90, 30), "—" if c < 0 else f"{self.tx('col')} {c + 1}",
                     fill=pal.accent if (on and c >= 0) else (pal.surface2 if c < 0 else self.mix(pal.surface2, pal.accent, 0.3)),
                     size=12)

    def _queen(self, p: QPainter, cell: QRectF, color, ghost: bool = False) -> None:
        c = cell.center()
        s = cell.width() * 0.32
        if not ghost:
            self.glow(p, c, s * 2.2, color, 0.3)
        path = QPainterPath()
        path.moveTo(c.x() - s, c.y() + s * 0.7)
        path.lineTo(c.x() - s * 1.05, c.y() - s * 0.45)
        path.lineTo(c.x() - s * 0.45, c.y() + s * 0.05)
        path.lineTo(c.x(), c.y() - s * 0.8)
        path.lineTo(c.x() + s * 0.45, c.y() + s * 0.05)
        path.lineTo(c.x() + s * 1.05, c.y() - s * 0.45)
        path.lineTo(c.x() + s, c.y() + s * 0.7)
        path.closeSubpath()
        p.setPen(QPen(color, 2.2) if ghost else Qt.PenStyle.NoPen)
        p.setBrush(self.alpha(color, 0.25) if ghost else color)
        p.drawPath(path)
        for dx in (-1.05, 0.0, 1.05):
            p.setPen(Qt.PenStyle.NoPen)
            p.setBrush(color)
            p.drawEllipse(QPointF(c.x() + dx * s, c.y() - (s * 0.8 if dx == 0 else s * 0.45) - s * 0.12), s * 0.14, s * 0.14)
        p.setBrush(color if not ghost else self.alpha(color, 0.5))
        p.drawRoundedRect(QRectF(c.x() - s, c.y() + s * 0.78, 2 * s, s * 0.26), 2, 2)


# ====================================================================== Towers of Hanoi
class HanoiView(AlgoCanvas):
    PEGS = (190.0, 430.0, 670.0)
    BASE = 580.0
    DH = 40.0

    def _disk_rect(self, peg: int, level: int, disk: int, n: int) -> QRectF:
        w = 70 + (disk - 1) * (150 / max(1, n - 1)) if n > 1 else 120
        return QRectF(self.PEGS[peg] - w / 2, self.BASE - (level + 1) * self.DH, w, self.DH - 5)

    def draw(self, p: QPainter) -> None:
        pal = self.pal
        n = self.val("n")
        pegs = self.val("pegs") or [[], [], []]
        move = self.val("move")
        self.DH = min(56.0, 330.0 / (n + 1))
        names = "ABC"
        p.setPen(Qt.PenStyle.NoPen)
        p.setBrush(pal.line2)
        p.drawRoundedRect(QRectF(60, self.BASE, 740, 12), 6, 6)
        for k, x in enumerate(self.PEGS):
            p.setPen(Qt.PenStyle.NoPen)
            p.setBrush(pal.line2)
            p.drawRoundedRect(QRectF(x - 5, self.BASE - (n + 1.6) * self.DH, 10, (n + 1.6) * self.DH), 5, 5)
            on = move is not None and move[1] == k
            self.caption(p, QRectF(x - 40, self.BASE + 18, 80, 26), names[k], 16, pal.accent if on else pal.muted)
            self.hit(QRectF(x - 110, self.BASE - (n + 1.6) * self.DH, 220, (n + 2.4) * self.DH), f"peg:{k}", "hanoi_rule")
        hues = (pal.accent, pal.o, pal.i, pal.h, pal.g, pal.z)
        moving = move[2] if move else None
        for k, peg in enumerate(pegs):
            for lvl, disk in enumerate(peg):
                r = self._disk_rect(k, lvl, disk, n)
                if disk == moving and self.progress < 1.0:
                    prev = self.prev_frame()
                    if prev is not None:
                        src = move[0]
                        lvl0 = len(prev.values["pegs"][src]) - 1
                        r0 = self._disk_rect(src, lvl0, disk, n)
                        top = self.BASE - (n + 2.4) * self.DH
                        t = ease(self.progress)
                        # up, across, down
                        if t < 0.33:
                            q = t / 0.33
                            r = r0.translated(0, (top - r0.y()) * q)
                        elif t < 0.66:
                            q = (t - 0.33) / 0.33
                            r = QRectF(r0.x() + (r.x() - r0.x()) * q, top, r.width(), r.height())
                        else:
                            q = (t - 0.66) / 0.34
                            r = QRectF(r.x(), top + (r.y() - top) * q, r.width(), r.height())
                col = hues[(disk - 1) % len(hues)]
                g = QLinearGradient(r.topLeft(), r.bottomLeft())
                g.setColorAt(0, col.lighter(115))
                g.setColorAt(1, col)
                if disk == moving:
                    self.glow(p, r.center(), r.width() * 0.6, col, 0.3)
                p.setPen(QPen(pal.text, 1.8) if disk == moving else Qt.PenStyle.NoPen)
                p.setBrush(g)
                p.drawRoundedRect(r, 10, 10)
                p.setPen(self.ink_on(col))
                p.setFont(MF(13, QFont.Weight.DemiBold))
                p.drawText(r, Qt.AlignmentFlag.AlignCenter, str(disk))
        self.stat(p, QRectF(PX, 96, PW / 2 - 5, 68), self.tx("st_moves"), self.val("moves", 0), pal.accent, "stat:moves",
                  "exponential")
        self.stat(p, QRectF(PX + PW / 2 + 5, 96, PW / 2 - 5, 68), "2ⁿ − 1", 2 ** n - 1, pal.g, "stat:min", "exponential")
        stack = self.val("stack") or []
        r = QRectF(PX, 180, PW, 52 + max(1, len(stack)) * 36)
        self.panel(p, r, self.tx("ds_calls"), "panel:calls", "call_stack")
        for k, s in enumerate(reversed(stack)):
            disks, arrow = s.split(":")
            self.box(p, QRectF(r.x() + 16, r.y() + 36 + k * 36, r.width() - 32, 30), f"hanoi({disks}, {arrow})",
                     fill=pal.accent if k == 0 else pal.surface2, size=12.5, radius=7)
        if not stack:
            self.caption(p, QRectF(r.x(), r.y() + 34, r.width(), 30), "∅", 14, pal.faint)


# ====================================================================== KMP
class KMPView(AlgoCanvas):
    def draw(self, p: QPainter) -> None:
        pal = self.pal
        text, pat = self.val("text"), self.val("pat")
        lps = self.val("lps") or []
        i, j, shift = self.val("i", -1), self.val("j", -1), self.val("shift", 0)
        building = self.val("phase") == "lps"
        n, m = len(text), len(pat)
        cw = min(46.0, 1080 / max(n, 1))
        x0 = 60 + (1080 - cw * n) / 2
        found = self.val("found") or []
        hit = set()
        for s in found:
            hit.update(range(s, s + m))
        ph = self.frame.phase
        self.stat(p, QRectF(60, 24, 170, 68), self.tx("st_cmp"), self.val("ncmp", 0), pal.o, "stat:cmp", "kmp_skip")
        self.stat(p, QRectF(240, 24, 170, 68), self.tx("st_found"), len(found), pal.i, "stat:found", "string_matching")
        if building:
            self.eyebrow(p, 60, 128, self.tx("ds_build_pi"))
            px0 = 60 + (1080 - cw * m) / 2
            self._row(p, px0, 170, cw, pat, lambda k: "cur" if k == i else ("cmp" if k == j else None), "p")
            self._pi(p, px0, 250, cw, lps, i)
            if i >= 0:
                self.pointer(p, px0 + (i + 0.5) * cw, 170 + cw + 4, "q", self.role("cur"))
            if j >= 0 and ph != "km_lps_zero":
                self.pointer(p, px0 + (j + 0.5) * cw, 170 - 30, "k", self.role("cmp"))
            self.caption(p, QRectF(60, 420, 1080, 60), self.tx("pi_note"), 12.5, pal.muted)
            return
        self.eyebrow(p, 60, 128, self.tx("ds_text"))
        self._row(p, x0, 156, cw, text,
                  lambda k: "found" if k in hit else ("cur" if k == i and ph in ("km_eq",) else
                                                      ("swap" if k == i and ph in ("km_skip", "km_next") else None)), "t")
        if i >= 0:
            self.pointer(p, x0 + (i + 0.5) * cw, 156 - 30, "i", self.role("cur"))
        sx = x0 + shift * cw
        self.eyebrow(p, 60, 232, self.tx("ds_pattern"))
        self._row(p, sx, 262, cw, pat,
                  lambda k: ("cur" if k == j and ph == "km_eq" else ("swap" if k == j and ph in ("km_skip", "km_next")
                                                                     else ("sorted" if k < j else None))), "p")
        if 0 <= j < m:
            self.pointer(p, sx + (j + 0.5) * cw, 262 + cw + 4, "j", self.role("cmp"))
        self.eyebrow(p, 60, 372, "π")
        self._pi(p, sx, 400, cw, lps, j - 1 if ph == "km_skip" else -1)

    def _row(self, p: QPainter, x0: float, y: float, cw: float, s: str, role_of, tag: str) -> None:
        pal = self.pal
        for k, ch in enumerate(s):
            r = QRectF(x0 + k * cw + 2, y, cw - 4, cw)
            role = role_of(k)
            fill = self.role(role) if role else pal.surface2
            if role in ("cur", "swap"):
                self.glow(p, r.center(), cw, fill, 0.35)
            self.box(p, r, ch, fill=fill, size=min(17, cw * 0.42), radius=7)
            self.caption(p, QRectF(r.x(), y + cw + (26 if tag == "p" else 2), r.width(), 14), str(k), 9.5, pal.faint,
                         mono=True)
            self.hit(r, f"{tag}:{k}", "string_matching" if tag == "t" else "prefix_function")

    def _pi(self, p: QPainter, x0: float, y: float, cw: float, lps, hl: int) -> None:
        pal = self.pal
        for k, v in enumerate(lps):
            r = QRectF(x0 + k * cw + 2, y, cw - 4, cw * 0.86)
            on = k == hl
            fill = pal.g if on else pal.bg
            p.setPen(QPen(pal.g if on else pal.line2, 1.2))
            p.setBrush(fill)
            p.drawRoundedRect(r, 6, 6)
            p.setPen(self.ink_on(fill) if on else (pal.text if v is not None else pal.faint))
            p.setFont(MF(min(15, cw * 0.38), QFont.Weight.DemiBold))
            p.drawText(r, Qt.AlignmentFlag.AlignCenter, "·" if v is None else str(v))
            self.hit(r, f"lps:{k}", "prefix_function")
