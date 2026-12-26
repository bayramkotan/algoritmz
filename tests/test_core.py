"""Every algorithm gives the right answer, every step has a narration and a concept."""
import re

import pytest

from algoritmz.core import glossary, lessons, topics
from algoritmz.core.i18n import PHASES, UI, phase, ui
from algoritmz.core.sorting import ORDERS, ArrayError, make_array, parse_array
from algoritmz.core.structures import OpsError, parse_ops

SORTS = ["bubble", "selection", "insertion", "merge", "quick", "heap", "radix"]


def variants(topic):
    out = [{}]
    for k, (kind, spec, _d) in topics.PARAMS[topic].items():
        if kind == "choice":
            out += [{k: v} for v in spec]
    return out


@pytest.mark.parametrize("topic", SORTS)
@pytest.mark.parametrize("order", ORDERS)
def test_sorts_sort(topic, order):
    for size in (4, 5, 7, 16, 20):
        for seed in (0, 1, 42):
            a = make_array(size, order, seed)
            r = topics.build(topic, size=size, order=order, seed=seed).meta["result"]
            assert r["final"] == sorted(a)


def test_comparison_counts_are_textbook():
    n = 10
    assert topics.build("selection", size=n).meta["result"]["cmp"] == n * (n - 1) // 2
    assert topics.build("bubble", size=n, order="sorted").meta["result"]["cmp"] == n - 1
    assert topics.build("bubble", size=n, order="reversed").meta["result"]["cmp"] == n * (n - 1) // 2
    assert topics.build("insertion", size=n, order="sorted").meta["result"]["cmp"] == n - 1
    assert topics.build("radix").meta["result"]["cmp"] == 0


def test_searches():
    for seed in range(20):
        a = make_array(12, "random", seed)
        r = topics.build("linear", seed=seed).meta["result"]
        assert a[r["index"]] == r["target"] and r["index"] == a.index(r["target"])
        r = topics.build("binary", seed=seed).meta["result"]
        assert r["array"][r["index"]] == r["target"] and r["cmp"] <= 4
    assert topics.build("binary", target=999).meta["result"]["index"] == -1


def test_structures():
    assert topics.build("stackqueue").meta["result"]["out"] == [3, 1, 7, 8, 5]
    assert topics.build("stackqueue", mode="queue").meta["result"]["out"] == [5, 8, 3, 7, 1]
    assert topics.build("linkedlist").meta["result"]["values"] == [9, 5, 4, 2]
    for seed in range(30):
        r = topics.build("bst", seed=seed).meta["result"]
        assert r["inorder"] == sorted(r["inorder"])
    r = topics.build("bst", array="10, 20, 30, 40, 50").meta["result"]
    assert r["height"] == 4          # a line; deleting one key leaves 4 levels
    r = topics.build("hashtable", method="probe").meta["result"]
    assert all(v is not None for v in r["table"])     # 7 keys in 7 buckets: every slot filled by probing


def test_graphs():
    assert topics.build("dijkstra").meta["result"]["path"] == ["A", "C", "B", "D", "H", "F", "G"]
    assert topics.build("mst").meta["result"]["total"] == 17
    assert topics.build("topo", graph="cycle").frames[-1].phase == "to_cycle"
    a = topics.build("astar", maze="maze", heuristic="manhattan").meta["result"]
    b = topics.build("astar", maze="maze", heuristic="zero").meta["result"]
    assert a["length"] == b["length"] and a["expanded"] < b["expanded"]
    order = topics.build("bfs").meta["result"]["order"]
    assert order[0] == "A" and len(order) == 9


def test_dp_and_recursion():
    assert topics.build("fib", n=10, method="table").meta["result"]["value"] == 55
    assert topics.build("fib", n=7, method="naive").meta["result"]["calls"] == 41
    assert topics.build("knapsack").meta["result"] == {"value": 9, "take": [2, 3]}
    assert topics.build("lcs").meta["result"]["length"] == 4
    assert topics.build("editdist").meta["result"]["distance"] == 3
    assert topics.build("hanoi", disks=5).meta["result"]["moves"] == 31
    for n in range(4, 8):
        b = topics.build("nqueens", board=n).meta["result"]["board"]
        assert all(b[i] != b[j] and abs(b[i] - b[j]) != j - i for i in range(n) for j in range(i + 1, n))
    assert topics.build("kmp").meta["result"]["found"] == [10]


def test_bad_input():
    for text, key in (("a, b", "arr_bad"), ("5", "arr_len"), ("5, 1000", "arr_range")):
        with pytest.raises(ArrayError, match=key):
            parse_array(text)
    with pytest.raises(OpsError):
        parse_ops("jump 3", {"push"})
    with pytest.raises(topics.INPUT_ERRORS):
        topics.build("bubble", array="x y")
    assert parse_array("5; 3 , 8") == [5, 3, 8]


@pytest.mark.parametrize("topic", topics.TOPICS)
def test_every_frame_is_narrated(topic):
    for v in variants(topic):
        tr = topics.build(topic, **v)
        assert len(tr) >= 3
        for fr in tr.frames:
            assert fr.concept in glossary.G, (topic, fr.phase, fr.concept)
            for lang in ("tr", "en"):
                assert fr.phase in PHASES[lang], (lang, fr.phase)
                title, body = phase(lang, fr.phase, **fr.extra)
                text = PHASES[lang][fr.phase][0] + PHASES[lang][fr.phase][1]
                for key in re.findall(r"\{(\w+)\}", text):
                    assert key in fr.extra, (topic, fr.phase, key)
                assert title and body


def test_ui_and_glossary_complete():
    assert set(UI["tr"]) == set(UI["en"])
    assert set(PHASES["tr"]) == set(PHASES["en"])
    for t in topics.TOPICS:
        for lang in ("tr", "en"):
            assert ui(lang, t) != t and ui(lang, t + "_sub") != t + "_sub"
        for c in topics.CONCEPTS[t]:
            assert c in glossary.G
    for k in glossary.keys():
        for lang in ("tr", "en"):
            g = glossary.get(k, lang)
            assert all(g[f] for f in ("title", "simple", "detail", "math")), k
        for r in glossary.related(k):
            assert r in glossary.G, (k, r)
    for ch, keys in topics.CHAPTERS:
        for lang in ("tr", "en"):
            assert ui(lang, "ch_" + ch) != "ch_" + ch and ui(lang, "mch_" + ch) != "mch_" + ch


@pytest.mark.parametrize("topic", topics.TOPICS)
def test_lessons_point_at_real_steps(topic):
    phases = {fr.phase for fr in topics.build(topic).frames}
    for lang in ("tr", "en"):
        steps, quiz = lessons.lesson(topic, lang)
        assert steps and quiz and 0 <= quiz["answer"] < len(quiz["options"]) == 4
        for st in steps:
            assert st["phase"] in phases, (topic, st["phase"])


def test_param_labels_and_choices():
    from algoritmz.core.i18n import has
    for t in topics.TOPICS:
        for k, (kind, spec, _d) in topics.PARAMS[t].items():
            if kind == "custom":          # drawn in the editor, no row in the settings pane
                continue
            for lang in ("tr", "en"):
                assert has(lang, f"p_{k}_{t}") or has(lang, f"p_{k}"), (t, k)
                if kind == "choice" and k not in ("start", "target"):
                    for v in spec:
                        assert has(lang, f"c_{k}_{v}"), (t, k, v)
