"""Small hand-drawn widgets: transport icons, the logo, topic cards, the step timeline."""
from __future__ import annotations

import math

from PySide6.QtCore import QPointF, QRectF, QSize, Qt, Signal
from PySide6.QtGui import QColor, QFont, QIcon, QPainter, QPainterPath, QPen, QPixmap
from PySide6.QtWidgets import QAbstractButton, QWidget

from . import theme
from .theme import Palette


# ------------------------------------------------------------------ icons
def icon(kind: str, color: QColor, size: int = 22) -> QIcon:
    dpr = 2
    pm = QPixmap(size * dpr, size * dpr)
    pm.setDevicePixelRatio(dpr)
    pm.fill(Qt.GlobalColor.transparent)
    p = QPainter(pm)
    p.setRenderHint(QPainter.RenderHint.Antialiasing)
    p.setPen(Qt.PenStyle.NoPen)
    p.setBrush(color)
    s = size

    def tri(x0, pointing_right=True, w=None):
        w = w or s * 0.42
        path = QPainterPath()
        if pointing_right:
            path.moveTo(x0, s * 0.24)
            path.lineTo(x0 + w, s * 0.5)
            path.lineTo(x0, s * 0.76)
        else:
            path.moveTo(x0 + w, s * 0.24)
            path.lineTo(x0, s * 0.5)
            path.lineTo(x0 + w, s * 0.76)
        path.closeSubpath()
        p.drawPath(path)

    def bar(x0, w=None):
        p.drawRoundedRect(QRectF(x0, s * 0.24, w or s * 0.12, s * 0.52), 1.2, 1.2)

    if kind == "play":
        tri(s * 0.34, True, s * 0.42)
    elif kind == "pause":
        bar(s * 0.30, s * 0.14)
        bar(s * 0.56, s * 0.14)
    elif kind == "next":
        tri(s * 0.26, True, s * 0.36)
        bar(s * 0.64)
    elif kind == "prev":
        bar(s * 0.24)
        tri(s * 0.38, False, s * 0.36)
    elif kind == "first":
        bar(s * 0.16)
        tri(s * 0.30, False, s * 0.28)
        tri(s * 0.54, False, s * 0.28)
    elif kind == "last":
        tri(s * 0.18, True, s * 0.28)
        tri(s * 0.42, True, s * 0.28)
        bar(s * 0.72)
    elif kind == "loop":
        p.setBrush(Qt.BrushStyle.NoBrush)
        p.setPen(QPen(color, s * 0.09, Qt.PenStyle.SolidLine, Qt.PenCapStyle.RoundCap))
        r = QRectF(s * 0.2, s * 0.28, s * 0.6, s * 0.44)
        p.drawArc(r, 30 * 16, 300 * 16)
        p.setPen(Qt.PenStyle.NoPen)
        p.setBrush(color)
        path = QPainterPath()
        path.moveTo(s * 0.70, s * 0.18)
        path.lineTo(s * 0.86, s * 0.34)
        path.lineTo(s * 0.64, s * 0.40)
        path.closeSubpath()
        p.drawPath(path)
    p.end()
    return QIcon(pm)


# ------------------------------------------------------------------ logo
MARK = (0.34, 0.52, 0.70, 0.92)


def draw_mark(p: QPainter, rect: QRectF, pal: Palette) -> None:
    """The algoritmz mark: four bars sorted by height on a rounded tile, the tallest one lit."""
    p.setPen(Qt.PenStyle.NoPen)
    p.setBrush(pal.raised)
    p.drawRoundedRect(rect, rect.width() * 0.26, rect.width() * 0.26)
    pad = rect.width() * 0.2
    gap = rect.width() * 0.055
    bw = (rect.width() - 2 * pad - 3 * gap) / 4
    base = rect.bottom() - pad
    for k, h in enumerate(MARK):
        col = QColor(pal.accent)
        col.setAlphaF(0.28 + 0.24 * k if k < 3 else 1.0)
        p.setBrush(col)
        hh = (rect.height() - 2 * pad) * h
        p.drawRoundedRect(QRectF(rect.x() + pad + k * (bw + gap), base - hh, bw, hh), bw * 0.3, bw * 0.3)


class Logo(QWidget):
    def __init__(self, parent=None) -> None:
        super().__init__(parent)
        self.pal = Palette()
        self.tagline = ""
        self.setFixedHeight(58)

    def paintEvent(self, e) -> None:
        p = QPainter(self)
        p.setRenderHint(QPainter.RenderHint.Antialiasing)
        pal = self.pal
        draw_mark(p, QRectF(4, 9, 40, 40), pal)
        f = QFont(theme.DISPLAY_FONT)
        f.setPixelSize(24)
        f.setWeight(QFont.Weight.DemiBold)
        p.setFont(f)
        p.setPen(pal.text)
        p.drawText(QRectF(56, 4, 220, 32), Qt.AlignmentFlag.AlignLeft | Qt.AlignmentFlag.AlignVCenter, "algoritmz")
        f2 = QFont(theme.UI_FONT)
        f2.setPixelSize(11)
        p.setFont(f2)
        p.setPen(pal.muted)
        p.drawText(QRectF(57, 34, self.width() - 60, 18), Qt.AlignmentFlag.AlignLeft, self.tagline)
        p.end()


# ------------------------------------------------------------------ topic glyphs
def draw_glyph(p: QPainter, key: str, r: QRectF, fg: QColor, accent: QColor) -> None:
    """A tiny picture of each topic for its card."""
    s = r.width()
    x0, y0 = r.x(), r.y()

    def P(u, v):
        return QPointF(x0 + u * s, y0 + v * s)

    def R(u, v, w, h):
        return QRectF(x0 + u * s, y0 + v * s, w * s, h * s)

    def bars(hs, lit=(), lift=None):
        n = len(hs)
        w = 0.62 / n
        p.setPen(Qt.PenStyle.NoPen)
        for k, h in enumerate(hs):
            p.setBrush(accent if k in lit else fg)
            dy = -0.12 if k == lift else 0.0
            p.drawRoundedRect(R(0.19 + k * (w + 0.02), 0.8 - h + dy, w - 0.01, h), s * 0.02, s * 0.02)

    def pen(c, w=0.045):
        p.setPen(QPen(c, s * w, Qt.PenStyle.SolidLine, Qt.PenCapStyle.RoundCap, Qt.PenJoinStyle.RoundJoin))
        p.setBrush(Qt.BrushStyle.NoBrush)

    def dot(u, v, rad, c):
        p.setPen(Qt.PenStyle.NoPen)
        p.setBrush(c)
        p.drawEllipse(P(u, v), s * rad, s * rad)

    def arrow(a, b, c):
        pen(c, 0.04)
        p.drawLine(P(*a), P(*b))
        ang = math.atan2(b[1] - a[1], b[0] - a[0])
        for d in (-0.5, 0.5):
            p.drawLine(P(*b), P(b[0] - 0.09 * math.cos(ang + d), b[1] - 0.09 * math.sin(ang + d)))

    if key == "bubble":
        bars((0.3, 0.5, 0.42, 0.62), lit=(1, 2))
        pen(accent, 0.035)
        p.drawArc(R(0.36, 0.12, 0.3, 0.2), 30 * 16, 120 * 16)
    elif key == "selection":
        bars((0.5, 0.62, 0.22, 0.4), lit=(2,))
        arrow((0.62, 0.14), (0.28, 0.14), accent)
    elif key == "insertion":
        bars((0.22, 0.36, 0.5, 0.3), lit=(3,), lift=3)
    elif key == "merge":
        bars((0.3, 0.55, 0.25, 0.6), lit=(0, 1))
        pen(accent, 0.035)
        p.drawLine(P(0.5, 0.14), P(0.5, 0.86))
    elif key == "quick":
        bars((0.25, 0.32, 0.45, 0.6, 0.7), lit=(2,))
    elif key == "heap":
        pen(fg, 0.035)
        for a, b in (((0.5, 0.24), (0.3, 0.52)), ((0.5, 0.24), (0.7, 0.52)), ((0.3, 0.52), (0.2, 0.78)),
                     ((0.3, 0.52), (0.4, 0.78))):
            p.drawLine(P(*a), P(*b))
        dot(0.5, 0.24, 0.085, accent)
        for u, v in ((0.3, 0.52), (0.7, 0.52), (0.2, 0.78), (0.4, 0.78)):
            dot(u, v, 0.065, fg)
    elif key == "radix":
        p.setPen(Qt.PenStyle.NoPen)
        for k in range(4):
            p.setBrush(fg)
            p.drawRoundedRect(R(0.18 + k * 0.17, 0.5, 0.13, 0.3), s * 0.02, s * 0.02)
        p.setBrush(accent)
        for k, h in enumerate((0.1, 0.1)):
            p.drawRoundedRect(R(0.35, 0.37 - k * 0.12, 0.13, h), s * 0.02, s * 0.02)
    elif key == "linear":
        p.setPen(Qt.PenStyle.NoPen)
        for k in range(5):
            p.setBrush(accent if k == 3 else fg)
            p.drawRoundedRect(R(0.14 + k * 0.15, 0.42, 0.12, 0.16), s * 0.02, s * 0.02)
        arrow((0.14, 0.72), (0.66, 0.72), accent)
    elif key == "binary":
        p.setPen(Qt.PenStyle.NoPen)
        for k in range(5):
            p.setBrush(accent if k == 2 else fg)
            p.drawRoundedRect(R(0.14 + k * 0.15, 0.42, 0.12, 0.16), s * 0.02, s * 0.02)
        pen(accent, 0.035)
        p.drawLine(P(0.14, 0.3), P(0.86, 0.3))
        p.drawLine(P(0.5, 0.3), P(0.5, 0.22))
    elif key == "stackqueue":
        p.setPen(Qt.PenStyle.NoPen)
        for k in range(3):
            p.setBrush(accent if k == 2 else fg)
            p.drawRoundedRect(R(0.26, 0.7 - k * 0.2, 0.48, 0.15), s * 0.03, s * 0.03)
    elif key == "linkedlist":
        for k in range(3):
            p.setPen(Qt.PenStyle.NoPen)
            p.setBrush(accent if k == 0 else fg)
            p.drawRoundedRect(R(0.08 + k * 0.3, 0.4, 0.2, 0.2), s * 0.03, s * 0.03)
            if k < 2:
                arrow((0.29 + k * 0.3, 0.5), (0.37 + k * 0.3, 0.5), fg)
    elif key == "bst":
        pen(fg, 0.035)
        for a, b in (((0.5, 0.22), (0.3, 0.5)), ((0.5, 0.22), (0.7, 0.5)), ((0.7, 0.5), (0.6, 0.78)),
                     ((0.7, 0.5), (0.82, 0.78))):
            p.drawLine(P(*a), P(*b))
        for u, v in ((0.5, 0.22), (0.3, 0.5), (0.7, 0.5), (0.82, 0.78)):
            dot(u, v, 0.07, fg)
        dot(0.6, 0.78, 0.08, accent)
    elif key == "hashtable":
        p.setPen(Qt.PenStyle.NoPen)
        for k in range(3):
            p.setBrush(fg)
            p.drawRoundedRect(R(0.16, 0.22 + k * 0.2, 0.16, 0.14), s * 0.02, s * 0.02)
        p.setBrush(accent)
        p.drawRoundedRect(R(0.44, 0.42, 0.18, 0.14), s * 0.02, s * 0.02)
        p.drawRoundedRect(R(0.66, 0.42, 0.18, 0.14), s * 0.02, s * 0.02)
        p.setBrush(fg)
        p.drawRoundedRect(R(0.44, 0.22, 0.18, 0.14), s * 0.02, s * 0.02)
    elif key in ("bfs", "dfs", "dijkstra", "mst", "topo"):
        pts = {"a": (0.2, 0.5), "b": (0.45, 0.24), "c": (0.45, 0.76), "d": (0.76, 0.32), "e": (0.78, 0.72)}
        edges = [("a", "b"), ("a", "c"), ("b", "d"), ("c", "e"), ("b", "c"), ("d", "e")]
        lit = {"bfs": [("a", "b"), ("a", "c")], "dfs": [("a", "b"), ("b", "d"), ("d", "e")],
               "dijkstra": [("a", "c"), ("c", "e")], "mst": [("a", "b"), ("b", "c"), ("c", "e"), ("b", "d")],
               "topo": []}[key]
        for u, v in edges:
            on = (u, v) in lit
            if key == "topo":
                arrow(pts[u], ((pts[u][0] + pts[v][0] * 3) / 4, (pts[u][1] + pts[v][1] * 3) / 4), fg)
            else:
                pen(accent if on else fg, 0.04 if on else 0.025)
                p.drawLine(P(*pts[u]), P(*pts[v]))
        for k, (u, v) in pts.items():
            dot(u, v, 0.07, accent if (k == "a") else fg)
    elif key == "astar":
        p.setPen(Qt.PenStyle.NoPen)
        for i in range(4):
            for j in range(4):
                p.setBrush(fg if (i, j) not in ((1, 1), (1, 2)) else QColor(0, 0, 0, 0))
                c = QColor(fg)
                c.setAlphaF(0.35)
                p.setBrush(c if (i, j) not in ((1, 1), (1, 2)) else fg)
                p.drawRoundedRect(R(0.16 + i * 0.18, 0.16 + j * 0.18, 0.14, 0.14), s * 0.02, s * 0.02)
        pen(accent, 0.05)
        path = QPainterPath(P(0.23, 0.77))
        path.lineTo(P(0.23, 0.23))
        path.lineTo(P(0.77, 0.23))
        path.lineTo(P(0.77, 0.77))
        p.drawPath(path)
    elif key == "fib":
        pen(fg, 0.035)
        p.drawLine(P(0.5, 0.26), P(0.3, 0.52))
        p.drawLine(P(0.5, 0.26), P(0.7, 0.52))
        p.drawLine(P(0.3, 0.52), P(0.2, 0.78))
        p.drawLine(P(0.3, 0.52), P(0.4, 0.78))
        dot(0.5, 0.26, 0.07, accent)
        dot(0.3, 0.52, 0.065, fg)
        dot(0.7, 0.52, 0.065, accent)
        dot(0.2, 0.78, 0.055, fg)
        dot(0.4, 0.78, 0.055, fg)
    elif key == "knapsack":
        pen(fg, 0.045)
        p.drawRoundedRect(R(0.2, 0.34, 0.6, 0.46), s * 0.1, s * 0.1)
        p.drawArc(R(0.36, 0.18, 0.28, 0.3), 0, 180 * 16)
        p.setPen(Qt.PenStyle.NoPen)
        p.setBrush(accent)
        p.drawRoundedRect(R(0.36, 0.5, 0.28, 0.14), s * 0.03, s * 0.03)
    elif key in ("lcs", "editdist", "kmp"):
        p.setPen(Qt.PenStyle.NoPen)
        top = [0, 1, 2, 3, 4]
        lit_t = {"lcs": (1, 3), "editdist": (2,), "kmp": (1, 2, 3)}[key]
        for k in top:
            p.setBrush(accent if k in lit_t else fg)
            p.drawRoundedRect(R(0.12 + k * 0.155, 0.3, 0.12, 0.14), s * 0.02, s * 0.02)
        off = 0.155 if key == "kmp" else 0.0
        for k in range(5 if key != "kmp" else 3):
            p.setBrush(accent if (key == "kmp" or (key == "lcs" and k in (0, 2))) else fg)
            p.drawRoundedRect(R(0.12 + off + k * 0.155, 0.58, 0.12, 0.14), s * 0.02, s * 0.02)
        if key == "lcs":
            pen(accent, 0.03)
            p.drawLine(P(0.335, 0.45), P(0.18, 0.57))
            p.drawLine(P(0.645, 0.45), P(0.49, 0.57))
    elif key == "hanoi":
        p.setPen(Qt.PenStyle.NoPen)
        p.setBrush(fg)
        p.drawRoundedRect(R(0.1, 0.78, 0.8, 0.05), s * 0.02, s * 0.02)
        for u in (0.25, 0.5, 0.75):
            p.drawRoundedRect(R(u - 0.02, 0.36, 0.04, 0.44), s * 0.02, s * 0.02)
        p.setBrush(accent)
        p.drawRoundedRect(R(0.13, 0.66, 0.24, 0.1), s * 0.03, s * 0.03)
        p.drawRoundedRect(R(0.17, 0.55, 0.16, 0.1), s * 0.03, s * 0.03)
        p.setBrush(fg)
        p.drawRoundedRect(R(0.66, 0.66, 0.18, 0.1), s * 0.03, s * 0.03)
    elif key == "nqueens":
        p.setPen(Qt.PenStyle.NoPen)
        for i in range(4):
            for j in range(4):
                c = QColor(fg)
                c.setAlphaF(0.22 if (i + j) % 2 else 0.45)
                p.setBrush(c)
                p.drawRect(R(0.16 + i * 0.17, 0.16 + j * 0.17, 0.17, 0.17))
        for i, j in ((1, 0), (3, 1), (0, 2), (2, 3)):
            dot(0.16 + (i + 0.5) * 0.17, 0.16 + (j + 0.5) * 0.17, 0.05, accent)

    elif key == "shell":
        bars((0.55, 0.3, 0.45, 0.62, 0.25), lit=(0, 3))
        pen(accent, 0.035)
        p.drawArc(R(0.24, 0.1, 0.44, 0.22), 20 * 16, 140 * 16)
    elif key == "counting":
        p.setPen(Qt.PenStyle.NoPen)
        for k, h in enumerate((0.2, 0.4, 0.1, 0.3)):
            p.setBrush(fg)
            p.drawRoundedRect(R(0.16 + k * 0.18, 0.46 - h, 0.13, h), s * 0.02, s * 0.02)
        for k in range(4):
            p.setBrush(accent if k < 3 else fg)
            p.drawRoundedRect(R(0.16 + k * 0.18, 0.6, 0.13, 0.18), s * 0.02, s * 0.02)
    elif key in ("avl", "trie"):
        pts = ([(0.5, 0.22), (0.3, 0.5), (0.7, 0.5), (0.2, 0.78), (0.42, 0.78)] if key == "avl" else
               [(0.5, 0.2), (0.3, 0.46), (0.7, 0.46), (0.22, 0.74), (0.4, 0.74), (0.7, 0.74)])
        links = ((0, 1), (0, 2), (1, 3), (1, 4)) if key == "avl" else ((0, 1), (0, 2), (1, 3), (1, 4), (2, 5))
        pen(fg, 0.035)
        for a, b in links:
            p.drawLine(P(*pts[a]), P(*pts[b]))
        for k, (u, v) in enumerate(pts):
            dot(u, v, 0.07, accent if (key == "avl" and k == 0) or (key == "trie" and k in (4, 5)) else fg)
        if key == "avl":
            pen(accent, 0.035)
            p.drawArc(R(0.6, 0.12, 0.26, 0.26), 90 * 16, -200 * 16)
    elif key == "unionfind":
        pen(fg, 0.035)
        for a, b in (((0.3, 0.3), (0.2, 0.62)), ((0.3, 0.3), (0.42, 0.62)), ((0.72, 0.36), (0.72, 0.66))):
            p.drawLine(P(*a), P(*b))
        pen(accent, 0.035)
        p.drawLine(P(0.42, 0.3), P(0.62, 0.34))
        for u, v, c in ((0.3, 0.3, accent), (0.2, 0.62, fg), (0.42, 0.62, fg), (0.72, 0.36, accent), (0.72, 0.66, fg)):
            dot(u, v, 0.07, c)
    elif key in ("bellman", "floyd", "prim"):
        pts = {"a": (0.2, 0.5), "b": (0.45, 0.24), "c": (0.45, 0.76), "d": (0.78, 0.5)}
        edges = [("a", "b"), ("a", "c"), ("b", "d"), ("c", "d"), ("b", "c")]
        lit = {"bellman": [("a", "c"), ("c", "d")], "floyd": [("a", "b"), ("b", "d")],
               "prim": [("a", "b"), ("b", "c"), ("c", "d")]}[key]
        for u, v in edges:
            on = (u, v) in lit
            pen(accent if on else fg, 0.04 if on else 0.025)
            p.drawLine(P(*pts[u]), P(*pts[v]))
        for k, (u, v) in pts.items():
            dot(u, v, 0.07, accent if k == ("b" if key == "floyd" else "a") else fg)
    elif key in ("coins", "lis"):
        p.setPen(Qt.PenStyle.NoPen)
        for k in range(5):
            p.setBrush(accent if (key == "coins" and k == 4) or (key == "lis" and k in (0, 2, 3)) else fg)
            if key == "coins":
                p.drawRoundedRect(R(0.1 + k * 0.16, 0.6, 0.13, 0.14), s * 0.02, s * 0.02)
            else:
                h = (0.2, 0.5, 0.35, 0.55, 0.3)[k]
                p.drawRoundedRect(R(0.14 + k * 0.15, 0.8 - h, 0.11, h), s * 0.02, s * 0.02)
        if key == "coins":
            pen(accent, 0.04)
            p.drawEllipse(P(0.36, 0.34), s * 0.11, s * 0.11)
            p.drawEllipse(P(0.62, 0.34), s * 0.11, s * 0.11)
    elif key == "matrixchain":
        p.setPen(Qt.PenStyle.NoPen)
        for i in range(4):
            for j in range(i, 4):
                p.setBrush(accent if j == 3 and i == 0 else fg)
                p.drawRoundedRect(R(0.16 + j * 0.17, 0.16 + i * 0.17, 0.14, 0.14), s * 0.02, s * 0.02)
    elif key == "sudoku":
        p.setPen(Qt.PenStyle.NoPen)
        for i in range(4):
            for j in range(4):
                c = QColor(fg)
                c.setAlphaF(0.45 if ((i // 2) + (j // 2)) % 2 == 0 else 0.25)
                p.setBrush(accent if (i, j) in ((1, 2), (3, 0)) else c)
                p.drawRoundedRect(R(0.15 + i * 0.18, 0.15 + j * 0.18, 0.15, 0.15), s * 0.02, s * 0.02)
    elif key in ("rabinkarp", "boyermoore"):
        p.setPen(Qt.PenStyle.NoPen)
        for k in range(5):
            p.setBrush(accent if (key == "rabinkarp" and k in (2, 3)) or (key == "boyermoore" and k == 4) else fg)
            p.drawRoundedRect(R(0.12 + k * 0.155, 0.3, 0.12, 0.14), s * 0.02, s * 0.02)
        if key == "rabinkarp":
            pen(accent, 0.035)
            p.drawRoundedRect(R(0.4, 0.26, 0.33, 0.22), s * 0.04, s * 0.04)
            p.drawText(R(0.3, 0.56, 0.5, 0.26), Qt.AlignmentFlag.AlignCenter, "#")
        else:
            arrow((0.8, 0.66), (0.3, 0.66), accent)
    elif key == "sieve":
        p.setPen(Qt.PenStyle.NoPen)
        for i in range(4):
            for j in range(4):
                v = j * 4 + i + 1
                prime = v in (2, 3, 5, 7, 11, 13)
                c = QColor(fg)
                c.setAlphaF(1.0 if prime else 0.25)
                p.setBrush(accent if prime else c)
                p.drawRoundedRect(R(0.15 + i * 0.18, 0.15 + j * 0.18, 0.15, 0.15), s * 0.02, s * 0.02)
    elif key == "hull":
        pen(accent, 0.04)
        poly = [(0.2, 0.6), (0.4, 0.22), (0.78, 0.34), (0.74, 0.76), (0.36, 0.8)]
        path = QPainterPath(P(*poly[0]))
        for q in poly[1:]:
            path.lineTo(P(*q))
        path.closeSubpath()
        p.drawPath(path)
        for u, v in poly:
            dot(u, v, 0.055, accent)
        for u, v in ((0.46, 0.5), (0.58, 0.6), (0.52, 0.38)):
            dot(u, v, 0.045, fg)


class TopicCard(QAbstractButton):
    def __init__(self, key: str, title: str, sub: str, parent=None) -> None:
        super().__init__(parent)
        self.key = key
        self.title = title
        self.sub = sub
        self.pal = Palette()
        self.setCheckable(True)
        self.setCursor(Qt.CursorShape.PointingHandCursor)
        self.setFixedHeight(52)
        self._hover = False

    def enterEvent(self, e):
        self._hover = True
        self.update()

    def leaveEvent(self, e):
        self._hover = False
        self.update()

    def sizeHint(self):
        return QSize(220, 52)

    def paintEvent(self, e) -> None:
        p = QPainter(self)
        p.setRenderHint(QPainter.RenderHint.Antialiasing)
        pal = self.pal
        r = QRectF(self.rect()).adjusted(1, 1, -1, -1)
        on = self.isChecked()
        if on or self._hover:
            p.setPen(QPen(pal.accent if on else pal.line, 1.3 if on else 1))
            p.setBrush(pal.raised if on else pal.surface2)
            p.drawRoundedRect(r, 11, 11)
        if on:
            p.setPen(Qt.PenStyle.NoPen)
            p.setBrush(pal.accent)
            p.drawRoundedRect(QRectF(r.x() + 1, r.y() + 14, 3, r.height() - 28), 1.5, 1.5)
        tile = QRectF(r.x() + 9, r.y() + 7, 36, 36)
        p.setPen(Qt.PenStyle.NoPen)
        p.setBrush(pal.bg)
        p.drawRoundedRect(tile, 9, 9)
        draw_glyph(p, self.key, tile, pal.muted if not on else pal.text, pal.accent)
        f = QFont(theme.UI_FONT)
        f.setPixelSize(14)
        f.setWeight(QFont.Weight.DemiBold)
        p.setFont(f)
        p.setPen(pal.text)
        p.drawText(QRectF(tile.right() + 12, r.y() + 6, r.width() - 64, 20), Qt.AlignmentFlag.AlignLeft, self.title)
        f.setPixelSize(11)
        f.setWeight(QFont.Weight.Normal)
        p.setFont(f)
        p.setPen(pal.muted)
        p.drawText(QRectF(tile.right() + 12, r.y() + 26, r.width() - 64, 18), Qt.AlignmentFlag.AlignLeft, self.sub)
        p.end()


# ------------------------------------------------------------------ timeline
class Timeline(QWidget):
    """Every frame as a tick, grouped by step / round / word; drag or click to scrub."""

    seek = Signal(int)

    def __init__(self, parent=None) -> None:
        super().__init__(parent)
        self.pal = Palette()
        self.trace = None
        self.index = 0
        self.progress = 1.0
        self.titles: list[str] = []
        self.setFixedHeight(46)
        self.setMouseTracking(True)
        self.setCursor(Qt.CursorShape.PointingHandCursor)
        self._hover = -1

    def set_trace(self, trace, titles: list[str]) -> None:
        self.trace = trace
        self.titles = titles
        self.update()

    def set_index(self, i: int, progress: float = 1.0) -> None:
        self.index = i
        self.progress = progress
        self.update()

    def _x(self, i: int) -> float:
        n = max(1, len(self.trace) - 1)
        return 12 + (self.width() - 24) * i / n

    def _i(self, x: float) -> int:
        n = max(1, len(self.trace) - 1)
        return int(round((x - 12) / max(1, self.width() - 24) * n))

    def mousePressEvent(self, e):
        if self.trace:
            self.seek.emit(max(0, min(len(self.trace) - 1, self._i(e.position().x()))))

    def mouseMoveEvent(self, e):
        if not self.trace:
            return
        i = max(0, min(len(self.trace) - 1, self._i(e.position().x())))
        if e.buttons() & Qt.MouseButton.LeftButton:
            self.seek.emit(i)
        if i != self._hover:
            self._hover = i
            self.setToolTip(f"{i + 1} · {self.titles[i]}" if i < len(self.titles) else "")
            self.update()

    def leaveEvent(self, e):
        self._hover = -1
        self.update()

    def group_label(self, t: int) -> str:
        return f"{t + 1}"

    def paintEvent(self, e) -> None:
        if not self.trace:
            return
        p = QPainter(self)
        p.setRenderHint(QPainter.RenderHint.Antialiasing)
        pal = self.pal
        n = len(self.trace)
        y = 20.0
        groups: dict[int, list[int]] = {}
        for i, fr in enumerate(self.trace.frames):
            groups.setdefault(fr.t, []).append(i)
        f = QFont(theme.MONO_FONT)
        f.setPixelSize(10)
        p.setFont(f)
        cur_t = self.trace[self.index].t
        last_end = -1e9
        for t, idx in groups.items():
            if t < 0 or len(idx) < 2:
                continue
            x0, x1 = self._x(idx[0]) - 3, self._x(idx[-1]) + 3
            cur = t == cur_t
            p.setPen(Qt.PenStyle.NoPen)
            c = QColor(pal.accent if cur else pal.line)
            c.setAlphaF(0.20 if cur else 0.55)
            p.setBrush(c)
            p.drawRoundedRect(QRectF(x0, y - 8, x1 - x0, 16), 8, 8)
            lab = self.group_label(t)
            w = p.fontMetrics().horizontalAdvance(lab) + 6
            if x0 >= last_end or cur:
                p.setPen(pal.accent if cur else pal.muted)
                p.drawText(QRectF(x0, y + 9, max(w, x1 - x0), 14), Qt.AlignmentFlag.AlignLeft, lab)
                last_end = x0 + w
        for i in range(n):
            x = self._x(i)
            done = i <= self.index
            p.setPen(Qt.PenStyle.NoPen)
            p.setBrush(pal.accent if done else pal.line2)
            r = 2.6 if i != self._hover else 4.2
            p.drawEllipse(QPointF(x, y), r, r)
        x = self._x(self.index)
        p.setPen(QPen(pal.text, 2))
        p.setBrush(pal.accent)
        p.drawEllipse(QPointF(x, y), 7, 7)
        p.end()
