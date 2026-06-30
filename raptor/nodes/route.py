"""ROUTE node (Phase 1).

Goal + roster in -> pruned, sequenced Plan out, using ROUTE_SYSTEM_PROMPT
VERBATIM as the system prompt. Stubbed in Phase 0.
"""
from __future__ import annotations

from ..models import Person, Plan


def route(goal: str, roster: list[Person]) -> Plan:
    raise NotImplementedError("ROUTE lands in Phase 1.")
