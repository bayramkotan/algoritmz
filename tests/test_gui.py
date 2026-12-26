"""Every frame of every lesson paints headless in both languages; the window and its dialogs open."""
import pytest
from PySide6.QtGui import QImage, QPainter
from PySide6.QtWidgets import QApplication

from algoritmz.core import glossary, topics
from algoritmz.gui.theme import Palette
from algoritmz.gui.views import VIEW_FOR


@pytest.fixture(scope="module")
def app():
    a = QApplication.instance() or QApplication([])
    from algoritmz.gui.theme import load_fonts
    load_fonts()
    return a


def variants(topic):
    out = [{}]
    for k, (kind, spec, _d) in topics.PARAMS[topic].items():
        if kind == "choice":
            out += [{k: v} for v in spec]
    return out


@pytest.mark.parametrize("topic", topics.TOPICS)
def test_every_frame_paints(app, topic):
    view = VIEW_FOR[topic]()
    img = QImage(600, 340, QImage.Format.Format_ARGB32)
    for k, v in enumerate(variants(topic)):
        tr = topics.build(topic, **v)
        lang = "tr" if k % 2 else "en"
        view.set_lang(lang)
        view.set_palette(Palette("paper" if k % 3 == 1 else "ember"))
        view.set_trace(tr)
        for i in range(len(tr)):
            view.set_frame(i, 0.5 if i % 2 else 1.0)
            p = QPainter(img)
            view.paint_into(p, 600, 340)
            p.end()
            for _path, el, concept in view._hits:
                assert concept in glossary.G, (topic, el, concept)


def test_window_opens_and_switches(app, tmp_path):
    from algoritmz.gui.main_window import MainWindow
    from algoritmz.settings import Settings
    s = Settings(tmp_path / "s.json")
    s["lang"] = "tr"
    w = MainWindow(s)
    w.show()
    for t in topics.TOPICS:
        w.select_topic(t)
        assert w.trace is not None and w.views[t].trace is w.trace
        w.player.last()
        app.processEvents()
    w.set_lang("en")
    w.select_topic("bubble")
    w._set_param("array", "9, 8, 7")
    assert w.trace.meta["result"]["final"] == [7, 8, 9]
    w._set_param("array", "not numbers")           # bad input: message, default array again
    assert len(w.trace.meta["result"]["final"]) == 10
    w.reset_params()
    for lvl in ("simple", "detail", "math"):
        w.set_level(lvl)
    w.lesson._move(1)
    w.close()


def test_settings_dialog(app, tmp_path):
    from algoritmz.gui.dialogs import SettingsDialog
    from algoritmz.settings import Settings
    s = Settings(tmp_path / "s.json")
    d = SettingsDialog(s, "en")
    d.show()
    d.close()


def test_exports(app, tmp_path):
    from algoritmz.gui import export as ex
    view = VIEW_FOR["quick"]()
    view.set_trace(topics.build("quick"))
    view.set_frame(5, 1.0)
    ex.save_png(view, 5, str(tmp_path / "a.png"), 1)
    ex.save_svg(view, 5, str(tmp_path / "a.svg"), "quick")
    pages = ex.save_pdf(view, str(tmp_path / "a.pdf"), topic="quick", lang="tr", params=topics.defaults("quick"),
                        custom=False)
    assert pages >= 3 and (tmp_path / "a.pdf").stat().st_size > 1000


def test_every_language_opens(app, tmp_path):
    from algoritmz.core.i18n import LANGS
    from algoritmz.gui.main_window import MainWindow
    from algoritmz.settings import Settings
    s = Settings(tmp_path / "s.json")
    s["lang"] = "en"
    w = MainWindow(s)
    w.show()
    for code in LANGS:
        w.set_lang(code)
        w.select_topic("quick")
        w.player.seek(5, animate=False)
        app.processEvents()
    w.close()


def test_code_panel_lab_and_editors(app, tmp_path):
    from algoritmz.gui.editors import ArrayEditor, GraphEditor, GridEditor
    from algoritmz.gui.lab_dialog import LabDialog
    from algoritmz.gui.main_window import MainWindow
    from algoritmz.settings import Settings
    s = Settings(tmp_path / "s.json")
    s["lang"] = "tr"
    w = MainWindow(s)
    w.show()
    w.select_topic("bubble")
    w.player.seek(3, animate=False)
    w._on_index(3)
    assert w.code.canvas.cur >= 0
    w.code.set_kind("python")
    assert w.code.canvas.cur >= 0
    for _ in range(4):
        w.lesson._q_move(1)
    d = LabDialog("tr", w.pal, w)
    d.race.toggle()
    for _ in range(400):
        d.race.tick()
    assert all(ln.done for ln in d.race.lanes) and sorted(ln.place for ln in d.race.lanes)[0] == 1
    d.curves.metric.setCurrentIndex(2)
    d.curves.log.setChecked(True)
    d.close()
    e = ArrayEditor("tr", w.pal, [5, 3, 8], 0, 99, 20, w)
    e.text.setText("9; 1, 4\n7")
    e._from_text()
    assert e.values() == [9, 1, 4, 7]
    e.close()
    w.select_topic("dijkstra")
    g = w.trace.meta["graph"]
    ge = GraphEditor("tr", w.pal, {"pos": dict(g["pos"]), "edges": [list(x) for x in g["edges"]]}, False, False, {}, w)
    ge.canvas.connect("A", "G")
    ge.canvas.set_weight(1)
    w._set_param("custom", ge.data())
    assert w.trace.meta["result"]["dist"]["G"] == 1
    w._set_param("graph", "tree")                  # a built-in graph replaces your own
    assert "custom" not in s["params"]["dijkstra"]
    ge.close()
    gr = GridEditor("tr", w.pal, {"walls": [], "start": [0, 0], "goal": [3, 0]}, w)
    w.select_topic("astar")
    w._set_param("grid", gr.data())
    assert w.trace.meta["result"]["length"] == 3
    gr.close()
    w.close()
