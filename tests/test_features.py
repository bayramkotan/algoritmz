"""Code panel listings, question bank, lab counters, your own data and the interface languages."""
import json
import pathlib

import pytest

from algoritmz.core import code, graphs, i18n, lab, lessons, topics
from algoritmz.core.phases import PHASES

ROOT = pathlib.Path(__file__).resolve().parents[1]


@pytest.mark.parametrize("topic", topics.TOPICS)
def test_code_listings_cover_every_step(topic):
    pre = code.PREFIX[topic]
    phases = [k for k in PHASES["en"] if k.startswith(pre + "_")]
    for kind in code.KINDS:
        lines, where = code.listing(topic, kind)
        assert lines and all(0 <= k < len(lines) for k in where.values())
        assert sorted(where) == sorted(phases), (topic, kind)


@pytest.mark.parametrize("topic", topics.TOPICS)
def test_every_lesson_has_explained_questions(topic):
    for lang in ("tr", "en", "de"):
        qs = lessons.quizzes(topic, lang)
        assert 3 <= len(qs) <= 5
        for q in qs:
            assert len(q["options"]) == 4 and 0 <= q["answer"] < 4 and q["why"] and q["q"]
            assert len(set(q["options"])) == 4, (topic, q["q"])


def test_lab_counters_match_the_lessons():
    gold = json.loads((ROOT / "tests" / "golden.json").read_text(encoding="utf-8"))
    for t in lab.CURVES:
        for c in gold["topics"][t]:
            if c["params"].get("pivot") == "middle":
                continue
            tr = topics.build(t, **c["params"])
            r = tr.meta["result"]
            assert lab.count(t, tr.frames[0].values["a"]) == (r["cmp"], r["swp"]), (t, c["params"])
    big = lab.lab_array(300, "sorted")
    assert lab.count("quick", big)[0] == 300 * 299 // 2
    assert lab.curve("merge", [16, 32], "random") == sorted(lab.curve("merge", [16, 32], "random"))


def test_custom_graph_and_grid():
    g = {"pos": {"A": [0, 0], "B": [1, 0], "C": [0.5, 1]}, "edges": [["A", "B", 4], ["B", "C", -2], ["A", "A", 1],
                                                                   ["A", "Z", 3]]}
    clean = graphs.clean_graph(g)
    assert clean["edges"] == [["A", "B", 4], ["B", "C", 1]]
    assert graphs.clean_graph(g, negative=True)["edges"][1] == ["B", "C", -2]
    assert graphs.clean_graph({"pos": {"A": [0, 0]}, "edges": []}) is None
    for t in topics.GRAPH_TOPICS:
        r = topics.build(t, custom=g).meta["result"]
        assert r
    assert topics.build("dijkstra", custom=g, start="A", target="C").meta["result"]["dist"]["C"] == 5
    assert topics.build("bellman", custom=g, start="A").meta["result"]["dist"]["C"] == 2
    grid = {"walls": [[5, y] for y in range(9) if y != 0], "start": [0, 8], "goal": [13, 8]}
    r = topics.build("astar", grid=grid).meta["result"]
    assert r["length"] > 13
    blocked = {"walls": [[5, y] for y in range(9)], "start": [0, 0], "goal": [13, 0]}
    assert topics.build("astar", grid=blocked).meta["result"]["length"] == -1


def test_interface_languages():
    head = (ROOT / "src" / "algoritmz" / "core" / "locales.tsv").read_text(encoding="utf-8").splitlines()
    cols = head[0].split("\t")
    assert cols[1:] == i18n.EXTRA
    for row in head[1:]:
        cells = row.split("\t")
        assert len(cells) == len(cols) and all(cells), row[:40]
        assert cells[0] in i18n.UI["en"], cells[0]
    for code_ in i18n.LANGS:
        for t in topics.TOPICS:
            assert i18n.ui(code_, t) != t
            assert i18n.ui(code_, t + "_sub") != t + "_sub"
    assert i18n.is_rtl("ar") and i18n.is_rtl("fa") and not i18n.is_rtl("de")
