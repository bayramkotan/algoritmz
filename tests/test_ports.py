"""tests/golden.json is the contract with the npm and crates.io ports: it must match the app."""
import json
import pathlib
import sys

ROOT = pathlib.Path(__file__).resolve().parents[1]


def test_golden_is_fresh():
    sys.path.insert(0, str(ROOT / "tools"))
    import make_golden
    from algoritmz.core import topics
    gold = json.loads((ROOT / "tests" / "golden.json").read_text(encoding="utf-8"))
    assert sorted(gold["topics"]) == sorted(topics.TOPICS)
    for topic, cases in gold["topics"].items():
        assert [c["params"] for c in cases] == make_golden.CASES[topic]
        for c in cases:
            assert topics.build(topic, **c["params"]).meta["result"] == c["result"], (topic, c["params"])


def test_versions_match():
    from algoritmz import __version__
    pkg = json.loads((ROOT / "package.json").read_text(encoding="utf-8"))
    assert pkg["version"] == __version__
    assert f'version = "{__version__}"' in (ROOT / "pyproject.toml").read_text(encoding="utf-8")
    assert f'version = "{__version__}"' in (ROOT / "Cargo.toml").read_text(encoding="utf-8")
