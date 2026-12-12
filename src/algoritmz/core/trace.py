"""Frames and traces: an algorithm run recorded step by step.

Every algorithm in algoritmz runs once, for real, and writes down each small
operation (a comparison, a swap, a visit, a table cell) as a Frame. The GUI
player only moves through these frames, so playing, pausing, stepping back and
scrubbing never recompute anything, and every number on screen is the number
the algorithm actually produced.
"""
from __future__ import annotations

import copy
from dataclasses import dataclass, field
from typing import Any


@dataclass
class Frame:
    """One small step of a run.

    phase   key of the operation (``bu_compare``, ``dj_relax`` ...); the GUI turns
            it into a title and a "what is happening now" text.
    t       group of the step (pass, merge, visited node ...) for the timeline; -1 if none.
    active  element keys lit up on the canvas during this frame.
    wires   edge keys along which a pulse travels during this frame.
    values  the whole state of the algorithm at this frame (array, queue, table ...).
    formula the operation written out with the frame's own values.
    concept glossary key explaining this frame's operation.
    extra   values for the narration text ({a}, {b}, {i} ...).
    """

    phase: str
    t: int
    active: list[str]
    wires: list[str]
    values: dict[str, Any]
    formula: str
    concept: str
    extra: dict[str, Any] = field(default_factory=dict)


@dataclass
class Trace:
    model: str
    frames: list[Frame]
    meta: dict[str, Any]

    def __len__(self) -> int:
        return len(self.frames)

    def __getitem__(self, i: int) -> Frame:
        return self.frames[i]


class Recorder:
    """Builds frames while an algorithm runs; ``state`` is copied into every frame."""

    def __init__(self, **state) -> None:
        self.frames: list[Frame] = []
        self.state: dict[str, Any] = dict(state)
        self.t = 0

    def set(self, **kv) -> None:
        self.state.update(kv)

    def add(self, phase: str, formula: str = "", concept: str = "", *, active=(), wires=(), t: int | None = None,
            **extra) -> None:
        snap = copy.deepcopy(self.state)
        self.frames.append(Frame(phase, self.t if t is None else t, list(active), list(wires), snap, formula,
                                 concept, dict(extra)))

    def trace(self, model: str, **meta) -> Trace:
        return Trace(model, self.frames, meta)
