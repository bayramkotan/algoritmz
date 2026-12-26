"""Shared drawing for the algorithm views: role colours, stat cards, legends, pointer chips."""
from __future__ import annotations

from PySide6.QtCore import QPointF, QRectF, Qt
from PySide6.QtGui import QColor, QFont, QPainter, QPen

from ...core.i18n import ui
from .base import _spaced, DF, MF, Canvas, F


def ease(t: float) -> float:
    t = max(0.0, min(1.0, t))
    return 1 - (1 - t) ** 3


class AlgoCanvas(Canvas):
    """Canvas with the colour roles every algorithm view uses."""

    def tx(self, key: str, **kw) -> str:
        return ui(self.lang, key, **kw)

    def role(self, name: str) -> QColor:
        pal = self.pal
        return QColor({"cmp": pal.o, "swap": pal.f, "sorted": pal.i, "pivot": pal.g, "cur": pal.accent,
                       "seen": pal.o, "done": pal.i, "path": pal.accent, "found": pal.good, "key": pal.r,
                       "aux": pal.h, "new": pal.i, "gone": pal.f, "succ": pal.g, "open": pal.o,
                       "closed": pal.r}.get(name, pal.accent))

    @staticmethod
    def alpha(c: QColor, a: float) -> QColor:
        c = QColor(c)
        c.setAlphaF(max(0.0, min(1.0, a)))
        return c

    def eyebrow(self, p: QPainter, x: float, y: float, text: str, w: float = 400, color: QColor | None = None) -> None:
        p.setPen(color or self.pal.faint)
        f = F(10, QFont.Weight.DemiBold)
        f.setLetterSpacing(QFont.SpacingType.AbsoluteSpacing, 1.4 if _spaced(text) else 0)
        p.setFont(f)
        p.drawText(QRectF(x, y, w, 18), Qt.AlignmentFlag.AlignLeft | Qt.AlignmentFlag.AlignVCenter, text)

    def stat(self, p: QPainter, rect: QRectF, label: str, value, color: QColor | None = None, element: str = "",
             concept: str = "") -> None:
        """A small card: eyebrow label and a big number."""
        p.setPen(QPen(self.pal.line, 1))
        p.setBrush(self.pal.surface)
        p.drawRoundedRect(rect, 12, 12)
        p.setPen(Qt.PenStyle.NoPen)
        p.setBrush(color or self.pal.accent)
        p.drawRoundedRect(QRectF(rect.x() + 12, rect.y() + 14, 3, rect.height() - 28), 1.5, 1.5)
        self.eyebrow(p, rect.x() + 24, rect.y() + 8, label.upper(), rect.width() - 30)
        p.setPen(self.pal.text)
        p.setFont(DF(22))
        p.drawText(QRectF(rect.x() + 24, rect.y() + 26, rect.width() - 30, rect.height() - 30),
                   Qt.AlignmentFlag.AlignLeft | Qt.AlignmentFlag.AlignVCenter, str(value))
        if element and concept:
            self.hit(rect, element, concept)
            self.hover_ring(p, rect, element)

    def legend(self, p: QPainter, x: float, y: float, items) -> float:
        """Coloured dots with labels in one row; returns the x after the last item."""
        p.setFont(F(11))
        fm = p.fontMetrics()
        for color, text in items:
            p.setPen(Qt.PenStyle.NoPen)
            p.setBrush(color)
            p.drawRoundedRect(QRectF(x, y + 4, 12, 12), 3.5, 3.5)
            p.setPen(self.pal.muted)
            w = fm.horizontalAdvance(text)
            p.drawText(QRectF(x + 18, y, w + 4, 20), Qt.AlignmentFlag.AlignLeft | Qt.AlignmentFlag.AlignVCenter, text)
            x += 18 + w + 22
        return x

    def pointer(self, p: QPainter, cx: float, y: float, text: str, color: QColor) -> QRectF:
        """A pointer chip under an element: a small triangle and a label (i, j, lo, mid …)."""
        p.setFont(MF(11.5, QFont.Weight.DemiBold))
        w = max(26, p.fontMetrics().horizontalAdvance(text) + 14)
        r = QRectF(cx - w / 2, y + 7, w, 20)
        p.setPen(Qt.PenStyle.NoPen)
        p.setBrush(color)
        tri = [QPointF(cx, y), QPointF(cx - 5, y + 7), QPointF(cx + 5, y + 7)]
        p.drawPolygon(tri)
        p.drawRoundedRect(r, 6, 6)
        p.setPen(self.ink_on(color))
        p.drawText(r, Qt.AlignmentFlag.AlignCenter, text)
        return r

    def box(self, p: QPainter, rect: QRectF, text: str, *, fill: QColor | None = None, border: QColor | None = None,
            fg: QColor | None = None, size: float = 15, radius: float = 9, bw: float = 1.4, mono: bool = True,
            weight=QFont.Weight.DemiBold) -> None:
        p.setPen(QPen(border, bw) if border is not None else QPen(self.pal.line2, 1))
        p.setBrush(fill if fill is not None else self.pal.surface2)
        p.drawRoundedRect(rect, radius, radius)
        if text != "":
            p.setPen(fg or (self.ink_on(fill) if fill is not None else self.pal.text))
            p.setFont(MF(size, weight) if mono else F(size, weight))
            p.drawText(rect, Qt.AlignmentFlag.AlignCenter, str(text))

    def caption(self, p: QPainter, rect: QRectF, text: str, size: float = 11.5, color: QColor | None = None,
                align=Qt.AlignmentFlag.AlignCenter, mono: bool = False) -> None:
        p.setPen(color or self.pal.muted)
        p.setFont(MF(size) if mono else F(size))
        p.drawText(rect, align, text)

    def prev_frame(self):
        if self.trace is None or self.index <= 0:
            return None
        return self.trace[self.index - 1]
