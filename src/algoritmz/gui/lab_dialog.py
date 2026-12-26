"""Race and complexity lab: sorting algorithms side by side on the same array, and their
comparisons / writes against n as a chart next to the n² and n log n curves."""
from __future__ import annotations

import math

from PySide6.QtCore import QPointF, QRectF, Qt, QTimer
from PySide6.QtGui import QColor, QFont, QPainter, QPainterPath, QPen
from PySide6.QtWidgets import (QCheckBox, QComboBox, QDialog, QGridLayout, QHBoxLayout, QLabel, QPushButton,
                               QSlider, QSpinBox, QTabWidget, QVBoxLayout, QWidget)

from ..core import lab, topics
from ..core.i18n import ui
from . import theme
from .theme import Palette


def _font(size: float, bold: bool = False, mono: bool = False) -> QFont:
    f = QFont(theme.MONO_FONT if mono else theme.UI_FONT)
    f.setPointSizeF(size * theme.UI_SCALE)
    if bold:
        f.setWeight(QFont.Weight.DemiBold)
    return f


# ====================================================================== race
class Lane(QWidget):
    """One runner: the bars of its own trace at the current frame, its counters and its place."""

    def __init__(self, parent=None) -> None:
        super().__init__(parent)
        self.pal = Palette()
        self.trace = None
        self.i = 0
        self.title = ""
        self.place = 0
        self.colour = QColor("#FF7A59")
        self.setMinimumSize(260, 190)

    def load(self, trace, title: str, colour: QColor) -> None:
        self.trace, self.title, self.colour, self.i, self.place = trace, title, colour, 0, 0
        self.update()

    @property
    def done(self) -> bool:
        return self.trace is None or self.i >= len(self.trace) - 1

    def step(self) -> None:
        if not self.done:
            self.i += 1
            self.update()

    def paintEvent(self, e) -> None:
        pal = self.pal
        p = QPainter(self)
        p.setRenderHint(QPainter.RenderHint.Antialiasing)
        r = QRectF(self.rect()).adjusted(2, 2, -2, -2)
        p.setPen(QPen(self.colour if self.done and self.trace else pal.line, 1.4))
        p.setBrush(pal.surface)
        p.drawRoundedRect(r, 12, 12)
        if self.trace is None:
            p.end()
            return
        fr = self.trace[self.i]
        v = fr.values
        p.setPen(pal.text)
        p.setFont(_font(10.5, True))
        p.drawText(QRectF(r.x() + 14, r.y() + 8, r.width() - 120, 22), Qt.AlignmentFlag.AlignVCenter, self.title)
        p.setFont(_font(9, mono=True))
        p.setPen(pal.muted)
        p.drawText(QRectF(r.right() - 160, r.y() + 8, 146, 22),
                   Qt.AlignmentFlag.AlignRight | Qt.AlignmentFlag.AlignVCenter,
                   f"{self.i + 1} / {len(self.trace)}")
        a = v.get("a") or []
        cmp, swap, srt = set(v.get("cmp") or []), set(v.get("swap") or []), set(v.get("sorted") or [])
        vals = [x for x in a if x is not None]
        top = max(vals) if vals else 1
        n = max(1, len(a))
        area = QRectF(r.x() + 14, r.y() + 38, r.width() - 28, r.height() - 82)
        w = area.width() / n
        for k, x in enumerate(a):
            if x is None:
                continue
            h = max(3.0, area.height() * x / top)
            c = pal.line2
            if self.done:
                c = self.colour
            elif k in swap:
                c = pal.f
            elif k in cmp:
                c = pal.o
            elif k in srt:
                c = pal.i
            p.setPen(Qt.PenStyle.NoPen)
            p.setBrush(c)
            p.drawRoundedRect(QRectF(area.x() + k * w + 1.5, area.bottom() - h, max(2.0, w - 3), h), 3, 3)
        p.setFont(_font(9))
        p.setPen(pal.muted)
        y = r.bottom() - 34
        p.drawText(QRectF(r.x() + 14, y, 200, 26), Qt.AlignmentFlag.AlignVCenter,
                   f"{v.get('ncmp', 0)}  {self._lbl('cmp')}   ·   {v.get('nswp', 0)}  {self._lbl('swp')}")
        if self.place:
            chip = QRectF(r.right() - 58, y + 2, 44, 22)
            p.setBrush(self.colour)
            p.setPen(Qt.PenStyle.NoPen)
            p.drawRoundedRect(chip, 11, 11)
            p.setPen(QColor("#111"))
            p.setFont(_font(9.5, True))
            p.drawText(chip, Qt.AlignmentFlag.AlignCenter, f"#{self.place}")
        p.end()

    def _lbl(self, k: str) -> str:
        return getattr(self, "labels", {}).get(k, k)


class RacePage(QWidget):
    def __init__(self, lang: str, pal: Palette, parent=None) -> None:
        super().__init__(parent)
        self.lang, self.pal = lang, pal
        L = lang
        root = QHBoxLayout(self)
        side = QVBoxLayout()
        side.setSpacing(8)
        self.checks = {}
        side.addWidget(self._eyebrow(ui(L, "lab_runners")))
        for k in lab.RACE:
            cb = QCheckBox(ui(L, k))
            cb.setChecked(k in ("bubble", "insertion", "merge", "quick"))
            cb.toggled.connect(self._limit)
            side.addWidget(cb)
            self.checks[k] = cb
        side.addSpacing(10)
        side.addWidget(self._eyebrow(ui(L, "lab_array")))
        grid = QGridLayout()
        self.size = QSpinBox()
        self.size.setRange(4, 20)
        self.size.setValue(14)
        self.order = QComboBox()
        for o in ("random", "sorted", "reversed", "nearly", "few"):
            self.order.addItem(ui(L, "c_order_" + o), o)
        self.seed = QSpinBox()
        self.seed.setRange(0, 9999)
        self.seed.setValue(7)
        for row, (lbl, w) in enumerate(((ui(L, "p_size"), self.size), (ui(L, "p_order"), self.order),
                                        (ui(L, "p_seed"), self.seed))):
            grid.addWidget(QLabel(lbl), row, 0)
            grid.addWidget(w, row, 1)
        side.addLayout(grid)
        side.addSpacing(10)
        self.speed = QSlider(Qt.Orientation.Horizontal)
        self.speed.setRange(1, 10)
        self.speed.setValue(5)
        self.speed.valueChanged.connect(self._retime)
        side.addWidget(QLabel(ui(L, "speed")))
        side.addWidget(self.speed)
        brow = QHBoxLayout()
        self.b_go = QPushButton(ui(L, "lab_start"))
        self.b_go.setObjectName("primary")
        self.b_go.clicked.connect(self.toggle)
        self.b_reset = QPushButton(ui(L, "lab_reset"))
        self.b_reset.clicked.connect(self.reset)
        brow.addWidget(self.b_go)
        brow.addWidget(self.b_reset)
        side.addLayout(brow)
        self.note = QLabel(ui(L, "lab_race_note"))
        self.note.setWordWrap(True)
        self.note.setObjectName("hint")
        side.addWidget(self.note)
        side.addStretch(1)
        wrap = QWidget()
        wrap.setLayout(side)
        wrap.setFixedWidth(250)
        root.addWidget(wrap)
        self.lanes_box = QGridLayout()
        self.lanes_box.setSpacing(12)
        lanes_w = QWidget()
        lanes_w.setLayout(self.lanes_box)
        root.addWidget(lanes_w, 1)
        self.lanes: list[Lane] = []
        self.timer = QTimer(self)
        self.timer.timeout.connect(self.tick)
        self.finished = 0
        for w in (self.size, self.seed):
            w.valueChanged.connect(self.reset)
        self.order.currentIndexChanged.connect(self.reset)
        self._retime()
        self.reset()

    def _eyebrow(self, t: str) -> QLabel:
        lab_ = QLabel(t.upper())
        lab_.setObjectName("eyebrow")
        return lab_

    def _limit(self) -> None:
        on = [k for k, c in self.checks.items() if c.isChecked()]
        for c in self.checks.values():
            c.setEnabled(c.isChecked() or len(on) < 4)
        if len(on) < 2:
            for c in self.checks.values():
                if not c.isChecked():
                    c.setEnabled(True)
        self.reset()

    def _retime(self) -> None:
        self.timer.setInterval(int(420 / self.speed.value()))

    def chosen(self) -> list[str]:
        return [k for k, c in self.checks.items() if c.isChecked()][:4]

    def reset(self) -> None:
        self.timer.stop()
        self.b_go.setText(ui(self.lang, "lab_start"))
        from ..core.sorting import make_array
        arr = make_array(self.size.value(), self.order.currentData(), self.seed.value())
        text = ", ".join(map(str, arr))
        while self.lanes_box.count():
            item = self.lanes_box.takeAt(0)
            if item.widget():
                item.widget().deleteLater()
        self.lanes = []
        names = self.chosen()
        for k, name in enumerate(names):
            lane = Lane()
            lane.pal = self.pal
            lane.labels = {"cmp": ui(self.lang, "lab_cmp_short"), "swp": ui(self.lang, "lab_swp_short")}
            lane.load(topics.build(name, lang=self.lang, array=text), ui(self.lang, name), self.pal.cat(k + 2))
            self.lanes_box.addWidget(lane, k // 2, k % 2)
            self.lanes.append(lane)
        self.finished = 0

    def toggle(self) -> None:
        if self.timer.isActive():
            self.timer.stop()
            self.b_go.setText(ui(self.lang, "lab_start"))
        else:
            if all(ln.done for ln in self.lanes):
                self.reset()
            self.timer.start()
            self.b_go.setText(ui(self.lang, "lab_pause"))

    def tick(self) -> None:
        just = []
        for ln in self.lanes:
            if not ln.done:
                ln.step()
                if ln.done:
                    just.append(ln)
        if just:
            self.finished += 1
            for ln in just:
                ln.place = self.finished
                ln.update()
        if all(ln.done for ln in self.lanes):
            self.timer.stop()
            self.b_go.setText(ui(self.lang, "lab_again"))


# ====================================================================== complexity
class Chart(QWidget):
    def __init__(self, parent=None) -> None:
        super().__init__(parent)
        self.pal = Palette()
        self.ns: list[int] = []
        self.series: list[tuple[str, list[float], QColor]] = []
        self.refs: list[tuple[str, list[float]]] = []
        self.log = False
        self.ylabel = ""
        self.hover = -1
        self.setMouseTracking(True)
        self.setMinimumSize(560, 380)

    def set_data(self, ns, series, refs, ylabel: str, log: bool) -> None:
        self.ns, self.series, self.refs, self.ylabel, self.log = ns, series, refs, ylabel, log
        self.update()

    def _plot(self) -> QRectF:
        return QRectF(self.rect()).adjusted(70, 24, -200, -44)

    def mouseMoveEvent(self, e) -> None:
        r = self._plot()
        if self.ns and r.left() <= e.position().x() <= r.right():
            t = (e.position().x() - r.left()) / r.width()
            self.hover = round(t * (len(self.ns) - 1))
        else:
            self.hover = -1
        self.update()

    def leaveEvent(self, e) -> None:
        self.hover = -1
        self.update()

    def paintEvent(self, e) -> None:
        pal = self.pal
        p = QPainter(self)
        p.setRenderHint(QPainter.RenderHint.Antialiasing)
        p.fillRect(self.rect(), pal.surface)
        if not self.ns:
            p.end()
            return
        r = self._plot()
        allv = [v for _, ys, _ in self.series for v in ys] + [v for _, ys in self.refs for v in ys]
        top = max([1.0] + allv)
        f = (lambda v: math.log10(max(v, 1))) if self.log else (lambda v: v)
        ymax = f(top) or 1.0
        n0, n1 = self.ns[0], self.ns[-1]

        def pt(n, v):
            x = r.left() + (n - n0) / max(1, n1 - n0) * r.width()
            y = r.bottom() - f(v) / ymax * r.height()
            return QPointF(x, y)

        p.setFont(_font(8.5, mono=True))
        for k in range(5):
            y = r.bottom() - r.height() * k / 4
            p.setPen(QPen(pal.line, 1))
            p.drawLine(QPointF(r.left(), y), QPointF(r.right(), y))
            val = (10 ** (ymax * k / 4)) if self.log else top * k / 4
            p.setPen(pal.faint)
            p.drawText(QRectF(0, y - 9, r.left() - 8, 18), Qt.AlignmentFlag.AlignRight | Qt.AlignmentFlag.AlignVCenter,
                       f"{val:,.0f}")
        for k in range(5):
            n = n0 + (n1 - n0) * k / 4
            x = r.left() + r.width() * k / 4
            p.drawText(QRectF(x - 30, r.bottom() + 6, 60, 18), Qt.AlignmentFlag.AlignCenter, f"{n:.0f}")
        p.drawText(QRectF(r.left(), r.bottom() + 22, r.width(), 18), Qt.AlignmentFlag.AlignCenter, "n")
        p.save()
        p.translate(14, r.center().y())
        p.rotate(-90)
        p.drawText(QRectF(-r.height() / 2, -8, r.height(), 18), Qt.AlignmentFlag.AlignCenter, self.ylabel)
        p.restore()
        for name, ys in self.refs:
            path = QPainterPath(pt(self.ns[0], ys[0]))
            for n, v in zip(self.ns[1:], ys[1:]):
                path.lineTo(pt(n, v))
            p.setPen(QPen(pal.faint, 1.4, Qt.PenStyle.DashLine))
            p.setBrush(Qt.BrushStyle.NoBrush)
            p.drawPath(path)
            end = pt(self.ns[-1], ys[-1])
            p.drawText(QRectF(end.x() + 6, end.y() - 9, 54, 18), Qt.AlignmentFlag.AlignVCenter, name)
        for name, ys, col in self.series:
            path = QPainterPath(pt(self.ns[0], ys[0]))
            for n, v in zip(self.ns[1:], ys[1:]):
                path.lineTo(pt(n, v))
            p.setPen(QPen(col, 2.4, Qt.PenStyle.SolidLine, Qt.PenCapStyle.RoundCap, Qt.PenJoinStyle.RoundJoin))
            p.drawPath(path)
        # legend
        p.setFont(_font(9))
        for k, (name, ys, col) in enumerate(self.series):
            y = r.top() + k * 38
            p.setPen(Qt.PenStyle.NoPen)
            p.setBrush(col)
            p.drawRoundedRect(QRectF(r.right() + 60, y + 5, 10, 10), 3, 3)
            p.setPen(pal.text)
            p.setFont(_font(9))
            p.drawText(QRectF(r.right() + 76, y, 130, 20), Qt.AlignmentFlag.AlignVCenter,
                       p.fontMetrics().elidedText(name, Qt.TextElideMode.ElideRight, 124))
            p.setPen(pal.muted)
            p.setFont(_font(8.5, mono=True))
            v = ys[self.hover] if self.hover >= 0 else ys[-1]
            p.drawText(QRectF(r.right() + 76, y + 17, 130, 18), Qt.AlignmentFlag.AlignVCenter, f"{v:,.0f}")
        if self.hover >= 0:
            x = pt(self.ns[self.hover], 0).x()
            p.setPen(QPen(pal.line2, 1, Qt.PenStyle.DotLine))
            p.drawLine(QPointF(x, r.top()), QPointF(x, r.bottom()))
            p.setPen(pal.accent)
            p.drawText(QRectF(x - 40, r.top() - 20, 80, 18), Qt.AlignmentFlag.AlignCenter, f"n = {self.ns[self.hover]}")
            for _name, ys, col in self.series:
                p.setPen(QPen(pal.bg, 2))
                p.setBrush(col)
                p.drawEllipse(pt(self.ns[self.hover], ys[self.hover]), 4.5, 4.5)
        p.end()


class CurvePage(QWidget):
    def __init__(self, lang: str, pal: Palette, parent=None) -> None:
        super().__init__(parent)
        self.lang, self.pal = lang, pal
        L = lang
        root = QHBoxLayout(self)
        side = QVBoxLayout()
        side.setSpacing(8)
        self.checks = {}
        for k in lab.CURVES:
            cb = QCheckBox(ui(L, k))
            cb.setChecked(k in ("bubble", "insertion", "merge", "quick", "heap"))
            cb.toggled.connect(self.redraw)
            side.addWidget(cb)
            self.checks[k] = cb
        side.addSpacing(10)
        grid = QGridLayout()
        self.metric = QComboBox()
        for m in lab.METRICS:
            self.metric.addItem(ui(L, "lab_m_" + m), m)
        self.order = QComboBox()
        for o in lab.ORDERS:
            self.order.addItem(ui(L, "c_order_" + o), o)
        self.nmax = QSpinBox()
        self.nmax.setRange(20, 400)
        self.nmax.setSingleStep(20)
        self.nmax.setValue(200)
        self.log = QCheckBox(ui(L, "lab_log"))
        for row, (lbl, w) in enumerate(((ui(L, "lab_metric"), self.metric), (ui(L, "p_order"), self.order),
                                        (ui(L, "lab_nmax"), self.nmax))):
            grid.addWidget(QLabel(lbl), row, 0)
            grid.addWidget(w, row, 1)
        side.addLayout(grid)
        side.addWidget(self.log)
        self.note = QLabel(ui(L, "lab_curve_note"))
        self.note.setWordWrap(True)
        self.note.setObjectName("hint")
        side.addWidget(self.note)
        side.addStretch(1)
        wrap = QWidget()
        wrap.setLayout(side)
        wrap.setFixedWidth(250)
        root.addWidget(wrap)
        self.chart = Chart()
        self.chart.pal = pal
        root.addWidget(self.chart, 1)
        for w in (self.metric, self.order):
            w.currentIndexChanged.connect(self.redraw)
        self.nmax.valueChanged.connect(self.redraw)
        self.log.toggled.connect(self.redraw)
        self.redraw()

    def redraw(self) -> None:
        nmax = self.nmax.value()
        step = max(2, nmax // 20)
        ns = list(range(step, nmax + 1, step))
        m, o = self.metric.currentData(), self.order.currentData()
        series = []
        for k, (name, cb) in enumerate(self.checks.items()):
            if cb.isChecked():
                series.append((ui(self.lang, name), [float(v) for v in lab.curve(name, ns, o, 7, m)],
                               self.pal.cat(k)))
        refs = [("n²/2", lab.reference("n2", ns)), ("n log n", lab.reference("nlogn", ns))]
        self.chart.set_data(ns, series, refs, ui(self.lang, "lab_m_" + m), self.log.isChecked())


class LabDialog(QDialog):
    def __init__(self, lang: str, pal: Palette, parent=None) -> None:
        super().__init__(parent)
        self.setWindowTitle(ui(lang, "lab_title"))
        self.resize(1120, 680)
        lay = QVBoxLayout(self)
        tabs = QTabWidget()
        self.race = RacePage(lang, pal)
        self.curves = CurvePage(lang, pal)
        tabs.addTab(self.race, ui(lang, "lab_race"))
        tabs.addTab(self.curves, ui(lang, "lab_curves"))
        lay.addWidget(tabs)
        self.tabs = tabs
