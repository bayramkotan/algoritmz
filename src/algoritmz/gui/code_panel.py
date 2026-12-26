"""The code tab: pseudo-code or Python of the current algorithm, the line of the current step lit up."""
from __future__ import annotations

import keyword
import re

from PySide6.QtCore import QRectF, QSize, Qt
from PySide6.QtGui import QColor, QFont, QFontMetricsF, QPainter
from PySide6.QtWidgets import (QApplication, QButtonGroup, QHBoxLayout, QPushButton, QScrollArea, QVBoxLayout,
                               QWidget)

from ..core import code
from ..core.i18n import ui
from . import theme
from .theme import Palette

_TOKEN = re.compile(r"(#.*$)|(\"[^\"]*\"|'[^']*')|(\b\d+\b)|([A-Za-z_][A-Za-z_0-9]*)|(\s+)|(.)")
_PSEUDO_KW = {"procedure", "for", "to", "down", "while", "if", "else", "return", "repeat", "times", "each", "in", "and",
              "or", "not", "stop", "end", "skip", "structure", "of", "with", "then", "table", "version"}
_PY_KW = set(keyword.kwlist) | {"self"}


class CodeCanvas(QWidget):
    """Draws the listing line by line; the current line gets a coloured band and a marker."""

    PAD = 10

    def __init__(self, parent=None) -> None:
        super().__init__(parent)
        self.lines: list[str] = []
        self.cur = -1
        self.kind = "pseudo"
        self.pal = Palette()
        self.size_pt = 9.0

    def font(self) -> QFont:
        f = QFont(theme.MONO_FONT)
        f.setPointSizeF(self.size_pt)
        return f

    def line_h(self) -> float:
        return QFontMetricsF(self.font()).height() * 1.42

    def set_listing(self, lines: list[str], kind: str) -> None:
        self.lines, self.kind, self.cur = lines, kind, -1
        fm = QFontMetricsF(self.font())
        w = max((fm.horizontalAdvance(s) for s in lines), default=200) + 46 + self.PAD * 2
        self.setMinimumSize(QSize(int(w), int(self.line_h() * max(1, len(lines)) + self.PAD * 2)))
        self.update()

    def set_current(self, k: int) -> None:
        if k != self.cur:
            self.cur = k
            self.update()

    def line_rect(self, k: int) -> QRectF:
        lh = self.line_h()
        return QRectF(0, self.PAD + k * lh, self.width(), lh)

    def _colour(self, tok: str, kinds) -> QColor:
        pal = self.pal
        comment, string, number, word = kinds
        if comment:
            return pal.faint
        if string:
            return pal.i
        if number:
            return pal.o
        if word:
            kws = _PY_KW if self.kind == "python" else _PSEUDO_KW
            if tok in kws:
                return pal.g
            if tok in ("True", "False", "None", "nil", "true", "false"):
                return pal.o
        return pal.text

    def paintEvent(self, e) -> None:
        pal = self.pal
        p = QPainter(self)
        p.setRenderHint(QPainter.RenderHint.Antialiasing)
        p.setRenderHint(QPainter.RenderHint.TextAntialiasing)
        f = self.font()
        fm = QFontMetricsF(f)
        lh = self.line_h()
        gutter = 34.0
        for k, line in enumerate(self.lines):
            r = self.line_rect(k)
            if k == self.cur:
                band = QColor(pal.accent)
                band.setAlphaF(0.16)
                p.setPen(Qt.PenStyle.NoPen)
                p.setBrush(band)
                p.drawRoundedRect(r.adjusted(2, 1, -2, -1), 6, 6)
                p.setBrush(pal.accent)
                p.drawRoundedRect(QRectF(r.x() + 2, r.y() + 3, 3, r.height() - 6), 1.5, 1.5)
            p.setFont(f)
            p.setPen(pal.accent if k == self.cur else pal.faint)
            p.drawText(QRectF(0, r.y(), gutter - 8, lh), Qt.AlignmentFlag.AlignRight | Qt.AlignmentFlag.AlignVCenter,
                       str(k + 1))
            x = gutter + self.PAD
            base = r.y() + (lh + fm.ascent() - fm.descent()) / 2
            for m in _TOKEN.finditer(line):
                tok = m.group(0)
                kinds = (m.group(1), m.group(2), m.group(3), m.group(4))
                col = self._colour(tok, kinds)
                if k != self.cur and not kinds[0]:
                    col = QColor(col)
                    col.setAlphaF(0.88)
                p.setPen(col)
                p.drawText(x, base, tok)
                x += fm.horizontalAdvance(tok)
        p.end()


class CodePanel(QWidget):
    def __init__(self, parent=None) -> None:
        super().__init__(parent)
        self.topic, self.lang, self.kind, self.phase = "bubble", "tr", "pseudo", ""
        self.on_kind = None
        self.where: dict[str, int] = {}
        lay = QVBoxLayout(self)
        lay.setContentsMargins(0, 10, 0, 0)
        lay.setSpacing(10)
        row = QHBoxLayout()
        row.addStretch(1)
        self.btns = {}
        grp = QButtonGroup(self)
        for k, name in zip(code.KINDS, ("segL", "segR")):
            b = QPushButton()
            b.setObjectName(name)
            b.setCheckable(True)
            b.setFocusPolicy(Qt.FocusPolicy.NoFocus)
            b.setCursor(Qt.CursorShape.PointingHandCursor)
            b.clicked.connect(lambda _=False, k=k: self.set_kind(k))
            grp.addButton(b)
            row.addWidget(b)
            self.btns[k] = b
        self.b_copy = QPushButton()
        self.b_copy.setObjectName("link")
        self.b_copy.setCursor(Qt.CursorShape.PointingHandCursor)
        self.b_copy.clicked.connect(self.copy)
        row.insertWidget(0, self.b_copy)
        lay.addLayout(row)
        self.canvas = CodeCanvas()
        self.scroll = QScrollArea()
        self.scroll.setObjectName("codeScroll")
        self.scroll.setWidget(self.canvas)
        self.scroll.setWidgetResizable(True)
        self.scroll.setFrameShape(QScrollArea.Shape.NoFrame)
        lay.addWidget(self.scroll, 1)
        self.btns["pseudo"].setChecked(True)

    def set_palette(self, pal: Palette) -> None:
        self.canvas.pal = pal
        self.canvas.update()

    def retranslate(self, lang: str) -> None:
        self.lang = lang
        self.btns["pseudo"].setText(ui(lang, "code_pseudo"))
        self.btns["python"].setText("Python")
        self.b_copy.setText("⧉  " + ui(lang, "code_copy"))

    def load(self, topic: str, kind: str | None = None) -> None:
        self.topic = topic
        if kind:
            self.kind = kind
            self.btns[kind].setChecked(True)
        lines, self.where = code.listing(topic, self.kind)
        self.canvas.set_listing(lines, self.kind)

    def set_kind(self, kind: str) -> None:
        self.load(self.topic, kind)
        self.show_phase(self.phase)
        if self.on_kind:
            self.on_kind(kind)

    def show_phase(self, phase: str) -> None:
        self.phase = phase
        k = self.where.get(phase, -1)
        self.canvas.set_current(k)
        if k >= 0:
            r = self.canvas.line_rect(k)
            self.scroll.ensureVisible(0, int(r.center().y()), 0, int(r.height() * 2.5))

    def copy(self) -> None:
        QApplication.clipboard().setText("\n".join(self.canvas.lines))
