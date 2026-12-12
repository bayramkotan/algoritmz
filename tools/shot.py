"""Render one frame of a lesson to PNG (headless), for checking the diagrams.

    python tools/shot.py bubble 12 out.png [--lang tr] [--theme ember] [key=value ...]
    python tools/shot.py bubble last out.png
"""
from __future__ import annotations

import os
import sys

os.environ.setdefault("QT_QPA_PLATFORM", "offscreen")
sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "src"))

from PySide6.QtWidgets import QApplication  # noqa: E402


def main() -> None:
    args = sys.argv[1:]
    lang, theme_name, params = "en", "ember", {}
    pos = []
    it = iter(args)
    for a in it:
        if a == "--lang":
            lang = next(it)
        elif a == "--theme":
            theme_name = next(it)
        elif "=" in a:
            k, v = a.split("=", 1)
            params[k] = int(v) if v.lstrip("-").isdigit() else v
        else:
            pos.append(a)
    topic, idx, out = pos
    app = QApplication.instance() or QApplication([])
    from algoritmz.core import topics
    from algoritmz.gui.theme import Palette, load_fonts
    from algoritmz.gui.views import VIEW_FOR
    load_fonts()
    tr = topics.build(topic, lang=lang, **params)
    v = VIEW_FOR[topic]()
    v.set_palette(Palette(theme_name))
    v.set_lang(lang)
    v.set_trace(tr)
    i = len(tr) - 1 if idx == "last" else (int(len(tr) * float(idx[:-1]) / 100) if idx.endswith("%") else int(idx))
    v.set_frame(min(i, len(tr) - 1), 1.0)
    v.resize(1500, 850)
    img = v.grab()
    img.save(out)
    i = min(i, len(tr) - 1)
    print(out, f"{i + 1}/{len(tr)}", tr[i].phase)
    del app


if __name__ == "__main__":
    main()
