"""Draw the algoritmz app icon (four bars sorted by height, the tallest lit, on a graphite tile)
into src/algoritmz/assets/icon.png. PyInstaller turns it into .ico / .icns.

    python tools/make_icon.py
"""
from __future__ import annotations

import os
import pathlib

os.environ.setdefault("QT_QPA_PLATFORM", "offscreen")

from PySide6.QtCore import QRectF, Qt  # noqa: E402
from PySide6.QtGui import QColor, QGuiApplication, QImage, QLinearGradient, QPainter, QPen, QRadialGradient  # noqa: E402

ROOT = pathlib.Path(__file__).resolve().parents[1]
CORAL = QColor("#FF7A59")
BARS = (0.34, 0.52, 0.70, 0.92)


def draw(size: int = 512) -> QImage:
    img = QImage(size, size, QImage.Format.Format_ARGB32)
    img.fill(Qt.GlobalColor.transparent)
    p = QPainter(img)
    p.setRenderHint(QPainter.RenderHint.Antialiasing)
    s = size / 512.0
    tile = QRectF(24 * s, 24 * s, 464 * s, 464 * s)
    g = QLinearGradient(tile.topLeft(), tile.bottomRight())
    g.setColorAt(0, QColor("#26262E"))
    g.setColorAt(1, QColor("#0E0E12"))
    p.setPen(QPen(QColor("#34343F"), 4 * s))
    p.setBrush(g)
    p.drawRoundedRect(tile, 112 * s, 112 * s)
    pad, gap = 108 * s, 22 * s
    inner = 464 * s - 2 * (pad - 24 * s)
    bw = (inner - 3 * gap) / 4
    base = 24 * s + 464 * s - (pad - 24 * s)
    for k, h in enumerate(BARS):
        hh = inner * h
        r = QRectF(pad + k * (bw + gap), base - hh, bw, hh)
        if k == 3:
            halo = QRadialGradient(r.center().x(), r.top() + bw, bw * 2.2)
            c = QColor(CORAL)
            c.setAlpha(80)
            halo.setColorAt(0, c)
            c.setAlpha(0)
            halo.setColorAt(1, c)
            p.setPen(Qt.PenStyle.NoPen)
            p.setBrush(halo)
            p.drawEllipse(r.center().x() - bw * 2.2, r.top() + bw - bw * 2.2, bw * 4.4, bw * 4.4)
        col = QColor(CORAL)
        col.setAlphaF(0.30 + 0.22 * k if k < 3 else 1.0)
        p.setPen(Qt.PenStyle.NoPen)
        p.setBrush(col)
        p.drawRoundedRect(r, bw * 0.3, bw * 0.3)
    p.end()
    return img


if __name__ == "__main__":
    app = QGuiApplication([])
    out = ROOT / "src" / "algoritmz" / "assets" / "icon.png"
    draw().save(str(out))
    print(out)
