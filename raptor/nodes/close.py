"""CLOSE node (Phase 4).

Assemble the status board + KPIs; enforce board integrity (no loop CONFIRMED
without a captured confirmation). Stubbed in Phase 0.
"""
from __future__ import annotations

from ..models import Board


def close(board: Board) -> Board:
    raise NotImplementedError("CLOSE lands in Phase 4.")
