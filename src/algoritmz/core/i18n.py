"""Interface strings and the per-step narration, in Turkish and English.

    UI      menus, settings, labels on the diagrams (i18n_base.py + ui_text.py)
    PHASES  phase key → (title, text) of every step of every algorithm (phases.py)

Anything missing in a language falls back to English; texts may use {placeholders}
filled from the frame's values.
"""
from __future__ import annotations

from .i18n_base import UI_BASE
from .phases import PHASES
from .ui_text import UI_ALGO

# code → (native name, right-to-left?)
LANGS = {"tr": ("Türkçe", False), "en": ("English", False)}


def lang_name(code: str) -> str:
    return LANGS.get(code, (code, False))[0]


def is_rtl(code: str) -> bool:
    return LANGS.get(code, ("", False))[1]


class _Blank(dict):
    def __missing__(self, key):
        return ""


UI: dict[str, dict[str, str]] = {}
for _code in LANGS:
    UI[_code] = dict(UI_BASE[_code])
    UI[_code].update(UI_ALGO[_code])


def has(lang: str, key: str) -> bool:
    return key in UI.get(lang, {}) or key in UI["en"]


def ui(lang: str, key: str, **kw) -> str:
    text = UI.get(lang, {}).get(key)
    if text is None:
        text = UI["en"].get(key, key)
    return text.format_map(_Blank(kw)) if kw else text


def phase(lang: str, key: str, **kw) -> tuple[str, str]:
    pair = PHASES.get(lang, {}).get(key) or PHASES["en"].get(key) or (key, "")
    title, body = pair
    vals = {}
    for k, v in kw.items():
        if isinstance(v, (list, dict)):
            continue
        if k in ("side", "mode", "method") and isinstance(v, str) and has(lang, f"{k}_{v}"):
            v = ui(lang, f"{k}_{v}")
        vals[k] = v
    fm = _Blank(vals)
    return title.format_map(fm), body.format_map(fm)
