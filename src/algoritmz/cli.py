"""Command line: ``algoritmz`` / ``alz``.

No arguments opens the window. Subcommands work in a terminal:

    alz topics                              list the lessons
    alz run bubble --array "5,1,4,2,8"      print every step of a run
    alz run quick --order sorted --pivot middle
    alz run dijkstra --graph city --start A --target G
    alz run lcs --a ABCBDAB --b BDCABA
    alz concepts                            list every concept key
    alz explain pivot --level math
    alz update                              upgrade algoritmz with this Python's pip
    alz -v | -V | --version
"""
from __future__ import annotations

import argparse
import re
import subprocess
import sys

from . import __version__

VERSION_FLAGS = {"-v", "-V", "--version", "--Version", "-version", "--v", "--V"}


def _plain(s: str) -> str:
    s = s.replace("<br>", "\n").replace("<sub>", "").replace("</sub>", "").replace("<sup>", "^").replace("</sup>", "")
    s = re.sub(r"<[^>]+>", "", s)
    return s.replace("&lt;", "<").replace("&gt;", ">").replace("&nbsp;", " ")


def main(argv: list[str] | None = None) -> int:
    argv = list(sys.argv[1:] if argv is None else argv)
    if any(a in VERSION_FLAGS for a in argv):
        print(f"algoritmz {__version__}")
        return 0
    if not argv or argv[0] == "gui":
        from .gui.app import run
        return run()

    from .core import glossary, topics
    from .core.i18n import LANGS, phase, ui
    from .settings import system_lang

    ap = argparse.ArgumentParser(prog="algoritmz", description="Learn algorithms step by step: sorting, searching, "
                                 "data structures, graphs, dynamic programming, recursion")
    ap.add_argument("--lang", choices=list(LANGS), default=None, help="interface language: tr, en, az, de, fr, es, ru, ar, fa or zh")
    sub = ap.add_subparsers(dest="cmd")
    sub.add_parser("topics")
    r = sub.add_parser("run")
    r.add_argument("topic", choices=topics.TOPICS)
    for key in sorted({k for p in topics.PARAMS.values() for k in p}):
        r.add_argument("--" + key.replace("_", "-"), dest=key, default=None)
    sub.add_parser("concepts")
    e = sub.add_parser("explain")
    e.add_argument("concept")
    e.add_argument("--level", choices=glossary.LEVELS, default="detail")
    sub.add_parser("update")
    # --lang may stand anywhere on the line
    lang_arg = None
    rest = []
    it = iter(argv)
    for a in it:
        if a == "--lang":
            lang_arg = next(it, None)
        elif a.startswith("--lang="):
            lang_arg = a.split("=", 1)[1]
        else:
            rest.append(a)
    args = ap.parse_args(rest)
    lang = lang_arg if lang_arg in LANGS else system_lang()

    if args.cmd == "topics":
        for ch, keys in topics.CHAPTERS:
            print(ui(lang, "ch_" + ch))
            for k in keys:
                print(f"  {k:11s} {ui(lang, k)} — {ui(lang, k + '_sub')}")
        return 0
    if args.cmd == "run":
        params = {}
        for key, (kind, _, _) in topics.PARAMS[args.topic].items():
            v = getattr(args, key, None)
            if v is None:
                continue
            params[key] = int(v) if kind == "int" else v
        try:
            tr = topics.build(args.topic, lang=lang, **params)
        except topics.INPUT_ERRORS as ex:
            print(ui(lang, str(ex)), file=sys.stderr)
            return 2
        for k, fr in enumerate(tr.frames, 1):
            title = _plain(phase(lang, fr.phase, **fr.extra)[0])
            print(f"{k:4d}  {title:38s} {fr.formula}")
        return 0
    if args.cmd == "concepts":
        for k in glossary.keys():
            print(f"{k:22s} {_plain(glossary.get(k, lang)['title'])}")
        return 0
    if args.cmd == "explain":
        try:
            g = glossary.get(args.concept, lang)
        except KeyError:
            print(f"unknown concept: {args.concept}  (see: algoritmz concepts)", file=sys.stderr)
            return 2
        print(_plain(g["title"]))
        print()
        print(_plain(g[args.level]))
        return 0
    if args.cmd == "update":
        return subprocess.call([sys.executable, "-m", "pip", "install", "-U", "algoritmz"])
    ap.print_help()
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
