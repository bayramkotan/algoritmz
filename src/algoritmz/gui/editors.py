"""Your own data: an array of bars to drag, a graph to draw, a grid of walls for A*.

Each editor is a small dialog with a canvas and CSV / JSON import and export. On OK the main
window stores the result as the lesson's setting and runs the algorithm again.
"""
from __future__ import annotations

import csv
import io
import json
import math

from PySide6.QtCore import QPointF, QRectF, Qt, Signal
from PySide6.QtGui import QFont, QPainter, QPen
from PySide6.QtWidgets import (QDialog, QDialogButtonBox, QFileDialog, QHBoxLayout, QLabel, QLineEdit, QMessageBox,
                               QPushButton, QSpinBox, QVBoxLayout, QWidget)

from ..core import graphs
from ..core.i18n import ui
from . import theme
from .theme import Palette

LETTERS = "ABCDEFGHIJKL"


def _buttons(lang: str, ok, cancel) -> QDialogButtonBox:
    bb = QDialogButtonBox(QDialogButtonBox.StandardButton.Ok | QDialogButtonBox.StandardButton.Cancel)
    bb.button(QDialogButtonBox.StandardButton.Ok).setText(ui(lang, "ed_ok"))
    bb.button(QDialogButtonBox.StandardButton.Ok).setObjectName("primary")
    bb.button(QDialogButtonBox.StandardButton.Cancel).setText(ui(lang, "cancel"))
    bb.accepted.connect(ok)
    bb.rejected.connect(cancel)
    return bb


def _font(size: float, bold: bool = False, mono: bool = False) -> QFont:
    f = QFont(theme.MONO_FONT if mono else theme.UI_FONT)
    f.setPointSizeF(size * theme.UI_SCALE)
    if bold:
        f.setWeight(QFont.Weight.DemiBold)
    return f


# ====================================================================== array
def parse_values(text: str) -> list[int]:
    """Numbers from CSV or free text: commas, semicolons, spaces and new lines all separate."""
    out = []
    for row in csv.reader(io.StringIO(text.replace(";", ",").replace("\t", ","))):
        for cell in row:
            for part in cell.split():
                try:
                    out.append(int(float(part)))
                except ValueError:
                    continue
    return out


class BarCanvas(QWidget):
    changed = Signal()

    def __init__(self, values: list[int], lo: int, hi: int, n_max: int, parent=None) -> None:
        super().__init__(parent)
        self.vals, self.lo, self.hi, self.n_max = list(values), lo, hi, n_max
        self.pal = Palette()
        self.drag = -1
        self.hover = -1
        self.setMouseTracking(True)
        self.setMinimumSize(720, 340)

    def _area(self) -> QRectF:
        return QRectF(self.rect()).adjusted(24, 34, -24, -40)

    def _slots(self) -> int:
        return len(self.vals) + (1 if len(self.vals) < self.n_max else 0)

    def _bar_rect(self, k: int) -> QRectF:
        a = self._area()
        w = a.width() / max(1, self._slots())
        return QRectF(a.x() + k * w + 3, a.y(), w - 6, a.height())

    def _value_at(self, y: float) -> int:
        a = self._area()
        t = (a.bottom() - y) / a.height()
        return int(round(self.lo + max(0.0, min(1.0, t)) * (self.hi - self.lo)))

    def _slot_at(self, x: float) -> int:
        for k in range(self._slots()):
            r = self._bar_rect(k)
            if r.left() - 3 <= x <= r.right() + 3:
                return k
        return -1

    def mousePressEvent(self, e) -> None:
        k = self._slot_at(e.position().x())
        if k < 0:
            return
        if e.button() == Qt.MouseButton.RightButton:
            if k < len(self.vals) and len(self.vals) > 2:
                self.vals.pop(k)
                self.changed.emit()
                self.update()
            return
        if k == len(self.vals):
            self.vals.append(self._value_at(e.position().y()))
            self.changed.emit()
        self.drag = k
        self.mouseMoveEvent(e)

    def mouseMoveEvent(self, e) -> None:
        if self.drag >= 0:
            self.vals[self.drag] = self._value_at(e.position().y())
            self.changed.emit()
        self.hover = self._slot_at(e.position().x())
        self.update()

    def mouseReleaseEvent(self, e) -> None:
        self.drag = -1

    def leaveEvent(self, e) -> None:
        self.hover = -1
        self.update()

    def paintEvent(self, e) -> None:
        pal = self.pal
        p = QPainter(self)
        p.setRenderHint(QPainter.RenderHint.Antialiasing)
        p.fillRect(self.rect(), pal.surface)
        a = self._area()
        span = max(1, self.hi - self.lo)
        for k in range(self._slots()):
            r = self._bar_rect(k)
            if k == len(self.vals):
                p.setPen(QPen(pal.line2, 1.4, Qt.PenStyle.DashLine))
                p.setBrush(Qt.BrushStyle.NoBrush)
                p.drawRoundedRect(QRectF(r.x(), a.bottom() - 46, r.width(), 46), 6, 6)
                p.setPen(pal.muted)
                p.setFont(_font(14, True))
                p.drawText(QRectF(r.x(), a.bottom() - 46, r.width(), 46), Qt.AlignmentFlag.AlignCenter, "+")
                continue
            v = self.vals[k]
            h = max(4.0, a.height() * (v - self.lo) / span)
            bar = QRectF(r.x(), a.bottom() - h, r.width(), h)
            on = k in (self.drag, self.hover)
            p.setPen(Qt.PenStyle.NoPen)
            p.setBrush(pal.accent if on else pal.raised)
            p.drawRoundedRect(bar, 6, 6)
            p.setPen(pal.accent_text if on else pal.text)
            p.setFont(_font(9.5, True, mono=True))
            p.drawText(QRectF(r.x(), bar.top() - 22 if h < 30 else bar.top() + 4, r.width(), 18),
                       Qt.AlignmentFlag.AlignCenter, str(v))
            p.setPen(pal.faint)
            p.setFont(_font(8.5, mono=True))
            p.drawText(QRectF(r.x(), a.bottom() + 6, r.width(), 16), Qt.AlignmentFlag.AlignCenter, str(k))
        p.end()


class ArrayEditor(QDialog):
    def __init__(self, lang: str, pal: Palette, values: list[int], lo: int = 0, hi: int = 99, n_max: int = 20,
                 parent=None) -> None:
        super().__init__(parent)
        self.lang = lang
        self.setWindowTitle(ui(lang, "ed_array_title"))
        lay = QVBoxLayout(self)
        hint = QLabel(ui(lang, "ed_array_hint"))
        hint.setWordWrap(True)
        hint.setObjectName("hint")
        lay.addWidget(hint)
        self.canvas = BarCanvas(values, lo, hi, n_max)
        self.canvas.pal = pal
        lay.addWidget(self.canvas, 1)
        self.text = QLineEdit()
        self.text.editingFinished.connect(self._from_text)
        lay.addWidget(self.text)
        self.canvas.changed.connect(self._to_text)
        self._to_text()
        row = QHBoxLayout()
        for key, fn in (("ed_import_csv", self._import), ("ed_export_csv", self._export)):
            b = QPushButton(ui(lang, key))
            b.clicked.connect(fn)
            row.addWidget(b)
        row.addStretch(1)
        bb = _buttons(lang, self.accept, self.reject)
        row.addWidget(bb)
        lay.addLayout(row)
        self.resize(820, 520)

    def values(self) -> list[int]:
        return list(self.canvas.vals)

    def _to_text(self) -> None:
        self.text.setText(", ".join(map(str, self.canvas.vals)))

    def _from_text(self) -> None:
        c = self.canvas
        vals = [max(c.lo, min(c.hi, v)) for v in parse_values(self.text.text())][:c.n_max]
        if len(vals) >= 2:
            c.vals = vals
            c.update()
        self._to_text()

    def _import(self) -> None:
        path, _ = QFileDialog.getOpenFileName(self, ui(self.lang, "ed_import_csv"), "", "CSV (*.csv *.txt);;*")
        if path:
            with open(path, encoding="utf-8") as f:
                self.text.setText(f.read())
            self._from_text()

    def _export(self) -> None:
        path, _ = QFileDialog.getSaveFileName(self, ui(self.lang, "ed_export_csv"), "array.csv", "CSV (*.csv)")
        if path:
            with open(path, "w", encoding="utf-8", newline="") as f:
                csv.writer(f).writerow(self.canvas.vals)


# ====================================================================== graph
class GraphCanvas(QWidget):
    changed = Signal()

    R = 20.0

    def __init__(self, g: dict, directed: bool, negative: bool, parent=None) -> None:
        super().__init__(parent)
        self.pos = {k: list(v) for k, v in g["pos"].items()}
        self.edges = [list(e) for e in g["edges"]]
        self.directed, self.negative = directed, negative
        self.pal = Palette()
        self.sel_node = None
        self.sel_edge = -1
        self.dragging = None
        self.moved = False
        self.setMouseTracking(True)
        self.setFocusPolicy(Qt.FocusPolicy.StrongFocus)
        self.setMinimumSize(720, 440)

    # geometry
    def _area(self) -> QRectF:
        return QRectF(self.rect()).adjusted(40, 40, -40, -40)

    def _pt(self, name: str) -> QPointF:
        a = self._area()
        x, y = self.pos[name]
        return QPointF(a.x() + x * a.width(), a.y() + y * a.height())

    def _norm(self, p: QPointF) -> list[float]:
        a = self._area()
        return [round(min(1, max(0, (p.x() - a.x()) / a.width())), 3), round(min(1, max(0, (p.y() - a.y()) / a.height())), 3)]

    def _node_at(self, p: QPointF):
        for k in self.pos:
            c = self._pt(k)
            if math.hypot(c.x() - p.x(), c.y() - p.y()) <= self.R + 4:
                return k
        return None

    def _edge_at(self, p: QPointF) -> int:
        best, idx = 10.0, -1
        for k, (u, v, _w) in enumerate(self.edges):
            a, b = self._pt(u), self._pt(v)
            dx, dy = b.x() - a.x(), b.y() - a.y()
            L2 = dx * dx + dy * dy or 1
            t = max(0, min(1, ((p.x() - a.x()) * dx + (p.y() - a.y()) * dy) / L2))
            d = math.hypot(a.x() + t * dx - p.x(), a.y() + t * dy - p.y())
            if d < best:
                best, idx = d, k
        return idx

    def _free_name(self):
        for ch in LETTERS:
            if ch not in self.pos:
                return ch
        return None

    # interaction
    def mousePressEvent(self, e) -> None:
        p = e.position()
        node = self._node_at(p)
        if e.button() == Qt.MouseButton.RightButton:
            if node:
                self.delete_node(node)
            else:
                k = self._edge_at(p)
                if k >= 0:
                    self.edges.pop(k)
                    self.sel_edge = -1
                    self.changed.emit()
            self.update()
            return
        if node:
            if self.sel_node and self.sel_node != node:
                self.connect(self.sel_node, node)
                self.sel_node = None
            else:
                self.dragging, self.moved = node, False
            self.update()
            return
        k = self._edge_at(p)
        if k >= 0:
            self.sel_edge, self.sel_node = k, None
            self.changed.emit()
            self.update()
            return
        self.sel_node, self.sel_edge = None, -1
        name = self._free_name()
        if name:
            self.pos[name] = self._norm(p)
            self.changed.emit()
        self.update()

    def mouseMoveEvent(self, e) -> None:
        if self.dragging:
            self.pos[self.dragging] = self._norm(e.position())
            self.moved = True
            self.update()

    def mouseReleaseEvent(self, e) -> None:
        if self.dragging and not self.moved:
            self.sel_node = self.dragging
            self.sel_edge = -1
            self.changed.emit()
        elif self.dragging:
            self.changed.emit()
        self.dragging = None
        self.update()

    def wheelEvent(self, e) -> None:
        if self.sel_edge >= 0:
            self.set_weight(self.edges[self.sel_edge][2] + (1 if e.angleDelta().y() > 0 else -1))

    def keyPressEvent(self, e) -> None:
        if e.key() in (Qt.Key.Key_Delete, Qt.Key.Key_Backspace):
            if self.sel_node:
                self.delete_node(self.sel_node)
            elif self.sel_edge >= 0:
                self.edges.pop(self.sel_edge)
                self.sel_edge = -1
                self.changed.emit()
            self.update()
        elif e.key() == Qt.Key.Key_Escape:
            self.sel_node, self.sel_edge = None, -1
            self.update()
        else:
            super().keyPressEvent(e)

    def connect(self, u: str, v: str) -> None:
        for k, (a, b, _w) in enumerate(self.edges):
            if (a, b) == (u, v) or (not self.directed and (a, b) == (v, u)):
                self.sel_edge = k
                self.changed.emit()
                return
        self.edges.append([u, v, 1])
        self.sel_edge = len(self.edges) - 1
        self.changed.emit()

    def delete_node(self, name: str) -> None:
        self.pos.pop(name, None)
        self.edges = [e for e in self.edges if name not in (e[0], e[1])]
        self.sel_node, self.sel_edge = None, -1
        self.changed.emit()

    def set_weight(self, w: int) -> None:
        if self.sel_edge >= 0:
            self.edges[self.sel_edge][2] = max(-99 if self.negative else 1, min(99, int(w)))
            self.changed.emit()
            self.update()

    def data(self) -> dict:
        return {"pos": {k: list(v) for k, v in sorted(self.pos.items())}, "edges": [list(e) for e in self.edges]}

    def paintEvent(self, e) -> None:
        pal = self.pal
        p = QPainter(self)
        p.setRenderHint(QPainter.RenderHint.Antialiasing)
        p.fillRect(self.rect(), pal.surface)
        pairs = {(u, v) for u, v, _w in self.edges}
        for k, (u, v, w) in enumerate(self.edges):
            a, b = self._pt(u), self._pt(v)
            dx, dy = b.x() - a.x(), b.y() - a.y()
            L = math.hypot(dx, dy) or 1
            ux, uy = dx / L, dy / L
            off = 8.0 if self.directed and (v, u) in pairs else 0.0
            nx, ny = -uy * off, ux * off
            a2 = QPointF(a.x() + ux * self.R + nx, a.y() + uy * self.R + ny)
            b2 = QPointF(b.x() - ux * self.R + nx, b.y() - uy * self.R + ny)
            on = k == self.sel_edge
            col = pal.accent if on else (pal.f if w < 0 else pal.line2)
            p.setPen(QPen(col, 3 if on else 2, Qt.PenStyle.SolidLine, Qt.PenCapStyle.RoundCap))
            p.drawLine(a2, b2)
            if self.directed:
                for d in (-0.45, 0.45):
                    ang = math.atan2(uy, ux) + math.pi + d
                    p.drawLine(b2, QPointF(b2.x() + 11 * math.cos(ang), b2.y() + 11 * math.sin(ang)))
            mid = QPointF((a2.x() + b2.x()) / 2 + nx * 1.6, (a2.y() + b2.y()) / 2 + ny * 1.6)
            chip = QRectF(mid.x() - 16, mid.y() - 11, 32, 22)
            p.setPen(QPen(col, 1.2))
            p.setBrush(pal.bg)
            p.drawRoundedRect(chip, 8, 8)
            p.setPen(pal.text)
            p.setFont(_font(9, True, mono=True))
            p.drawText(chip, Qt.AlignmentFlag.AlignCenter, str(w))
        for name in self.pos:
            c = self._pt(name)
            on = name == self.sel_node
            p.setPen(QPen(pal.accent if on else pal.line2, 2.5 if on else 1.5))
            p.setBrush(pal.raised)
            p.drawEllipse(c, self.R, self.R)
            p.setPen(pal.text)
            p.setFont(_font(11, True))
            p.drawText(QRectF(c.x() - self.R, c.y() - self.R, 2 * self.R, 2 * self.R), Qt.AlignmentFlag.AlignCenter, name)
        p.end()


class GraphEditor(QDialog):
    def __init__(self, lang: str, pal: Palette, g: dict, directed: bool, negative: bool, builtin: dict,
                 parent=None) -> None:
        super().__init__(parent)
        self.lang, self.builtin, self.cleared = lang, builtin, False
        self.setWindowTitle(ui(lang, "ed_graph_title"))
        lay = QVBoxLayout(self)
        hint = QLabel(ui(lang, "ed_graph_hint"))
        hint.setWordWrap(True)
        hint.setObjectName("hint")
        lay.addWidget(hint)
        self.canvas = GraphCanvas(g, directed, negative)
        self.canvas.pal = pal
        lay.addWidget(self.canvas, 1)
        row = QHBoxLayout()
        self.w_label = QLabel(ui(lang, "ed_weight"))
        self.weight = QSpinBox()
        self.weight.setRange(-99 if negative else 1, 99)
        self.weight.valueChanged.connect(lambda v: self.canvas.sel_edge >= 0 and self.canvas.set_weight(v))
        self.canvas.changed.connect(self._sync)
        row.addWidget(self.w_label)
        row.addWidget(self.weight)
        row.addSpacing(16)
        for key, fn in (("ed_import_json", self._import), ("ed_export_json", self._export), ("ed_builtin", self._builtin)):
            b = QPushButton(ui(lang, key))
            b.clicked.connect(fn)
            row.addWidget(b)
        row.addStretch(1)
        bb = _buttons(lang, self._ok, self.reject)
        row.addWidget(bb)
        lay.addLayout(row)
        self._sync()
        self.resize(860, 620)

    def _sync(self) -> None:
        c = self.canvas
        on = c.sel_edge >= 0
        self.weight.setEnabled(on)
        if on:
            self.weight.blockSignals(True)
            self.weight.setValue(c.edges[c.sel_edge][2])
            self.weight.blockSignals(False)

    def data(self) -> dict | None:
        return None if self.cleared else graphs.clean_graph(self.canvas.data(), self.canvas.negative)

    def _ok(self) -> None:
        if not self.cleared and self.data() is None:
            QMessageBox.warning(self, self.windowTitle(), ui(self.lang, "ed_graph_small"))
            return
        self.accept()

    def _builtin(self) -> None:
        self.cleared = True
        self.accept()

    def _import(self) -> None:
        path, _ = QFileDialog.getOpenFileName(self, ui(self.lang, "ed_import_json"), "", "JSON (*.json);;*")
        if not path:
            return
        try:
            with open(path, encoding="utf-8") as f:
                g = graphs.clean_graph(json.load(f), self.canvas.negative)
        except (OSError, ValueError):
            g = None
        if g is None:
            QMessageBox.warning(self, self.windowTitle(), ui(self.lang, "ed_bad_file"))
            return
        self.canvas.pos, self.canvas.edges = g["pos"], g["edges"]
        self.canvas.sel_node, self.canvas.sel_edge = None, -1
        self.canvas.update()

    def _export(self) -> None:
        path, _ = QFileDialog.getSaveFileName(self, ui(self.lang, "ed_export_json"), "graph.json", "JSON (*.json)")
        if path:
            with open(path, "w", encoding="utf-8") as f:
                json.dump(self.canvas.data(), f, ensure_ascii=False, indent=1)


# ====================================================================== A* grid
class GridCanvas(QWidget):
    def __init__(self, walls, start, goal, parent=None) -> None:
        super().__init__(parent)
        self.walls = {tuple(w) for w in walls}
        self.start, self.goal = tuple(start), tuple(goal)
        self.pal = Palette()
        self.mode = None     # "add", "erase", "start", "goal"
        self.setMinimumSize(720, 470)

    def _cs(self) -> float:
        return min((self.width() - 40) / graphs.COLS, (self.height() - 40) / graphs.ROWS)

    def _origin(self) -> QPointF:
        cs = self._cs()
        return QPointF((self.width() - cs * graphs.COLS) / 2, (self.height() - cs * graphs.ROWS) / 2)

    def _cell(self, p: QPointF):
        o, cs = self._origin(), self._cs()
        x, y = int((p.x() - o.x()) // cs), int((p.y() - o.y()) // cs)
        return (x, y) if 0 <= x < graphs.COLS and 0 <= y < graphs.ROWS else None

    def mousePressEvent(self, e) -> None:
        c = self._cell(e.position())
        if c is None:
            return
        if c == self.start:
            self.mode = "start"
        elif c == self.goal:
            self.mode = "goal"
        else:
            self.mode = "erase" if c in self.walls else "add"
            self._apply(c)
        self.update()

    def mouseMoveEvent(self, e) -> None:
        c = self._cell(e.position())
        if c is None or self.mode is None:
            return
        if self.mode == "start" and c != self.goal:
            self.start = c
            self.walls.discard(c)
        elif self.mode == "goal" and c != self.start:
            self.goal = c
            self.walls.discard(c)
        elif self.mode in ("add", "erase"):
            self._apply(c)
        self.update()

    def mouseReleaseEvent(self, e) -> None:
        self.mode = None

    def _apply(self, c) -> None:
        if c in (self.start, self.goal):
            return
        if self.mode == "add":
            self.walls.add(c)
        else:
            self.walls.discard(c)

    def data(self) -> dict:
        return {"walls": [list(w) for w in sorted(self.walls)], "start": list(self.start), "goal": list(self.goal)}

    def paintEvent(self, e) -> None:
        pal = self.pal
        p = QPainter(self)
        p.setRenderHint(QPainter.RenderHint.Antialiasing)
        p.fillRect(self.rect(), pal.surface)
        o, cs = self._origin(), self._cs()
        for x in range(graphs.COLS):
            for y in range(graphs.ROWS):
                r = QRectF(o.x() + x * cs + 2, o.y() + y * cs + 2, cs - 4, cs - 4)
                c = (x, y)
                fill = pal.line2 if c in self.walls else pal.surface2
                p.setPen(Qt.PenStyle.NoPen)
                p.setBrush(fill)
                p.drawRoundedRect(r, 5, 5)
                if c in (self.start, self.goal):
                    col = pal.i if c == self.start else pal.accent
                    p.setBrush(col)
                    p.drawRoundedRect(r.adjusted(4, 4, -4, -4), 6, 6)
                    p.setPen(self.pal.bg)
                    p.setFont(_font(12, True))
                    p.drawText(r, Qt.AlignmentFlag.AlignCenter, "S" if c == self.start else "G")
        p.end()


class GridEditor(QDialog):
    def __init__(self, lang: str, pal: Palette, grid: dict, parent=None) -> None:
        super().__init__(parent)
        self.lang, self.cleared = lang, False
        self.setWindowTitle(ui(lang, "ed_grid_title"))
        lay = QVBoxLayout(self)
        hint = QLabel(ui(lang, "ed_grid_hint"))
        hint.setWordWrap(True)
        hint.setObjectName("hint")
        lay.addWidget(hint)
        self.canvas = GridCanvas(grid["walls"], grid["start"], grid["goal"])
        self.canvas.pal = pal
        lay.addWidget(self.canvas, 1)
        row = QHBoxLayout()
        for key, fn in (("ed_clear", self._clear), ("ed_import_json", self._import), ("ed_export_json", self._export),
                        ("ed_builtin", self._builtin)):
            b = QPushButton(ui(lang, key))
            b.clicked.connect(fn)
            row.addWidget(b)
        row.addStretch(1)
        bb = _buttons(lang, self.accept, self.reject)
        row.addWidget(bb)
        lay.addLayout(row)
        self.resize(860, 640)

    def data(self) -> dict | None:
        return None if self.cleared else self.canvas.data()

    def _clear(self) -> None:
        self.canvas.walls.clear()
        self.canvas.update()

    def _builtin(self) -> None:
        self.cleared = True
        self.accept()

    def _import(self) -> None:
        path, _ = QFileDialog.getOpenFileName(self, ui(self.lang, "ed_import_json"), "", "JSON (*.json);;*")
        if not path:
            return
        try:
            with open(path, encoding="utf-8") as f:
                d = json.load(f)
            walls = [(int(x), int(y)) for x, y in d.get("walls", [])]
            start, goal = tuple(d["start"]), tuple(d["goal"])
        except (OSError, ValueError, KeyError, TypeError):
            QMessageBox.warning(self, self.windowTitle(), ui(self.lang, "ed_bad_file"))
            return
        self.canvas.walls, self.canvas.start, self.canvas.goal = set(walls), start, goal
        self.canvas.update()

    def _export(self) -> None:
        path, _ = QFileDialog.getSaveFileName(self, ui(self.lang, "ed_export_json"), "grid.json", "JSON (*.json)")
        if path:
            with open(path, "w", encoding="utf-8") as f:
                json.dump(self.canvas.data(), f, indent=1)
