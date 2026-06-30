"""REACH node (Phase 2).

Per-person grounded outreach drafts; send via Gmail behind --live-send, else
simulate. Stubbed in Phase 0.
"""
from __future__ import annotations

from ..models import LoopInPerson


def reach(goal: str, person: LoopInPerson, live_send: bool = False) -> dict:
    raise NotImplementedError("REACH lands in Phase 2.")
