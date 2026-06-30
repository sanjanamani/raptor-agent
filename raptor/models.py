"""Typed data contracts shared across all phases.

These mirror the ROUTE output schema and the status board so the UI renders
the same shapes in Phase 0 (hardcoded) as in Phase 1-4 (live). Later phases
swap the data source, not these types.
"""
from __future__ import annotations

from dataclasses import dataclass, field
from enum import Enum
from typing import Optional


# --- Roster ---
@dataclass
class Person:
    name: str
    role: str
    email: str = ""
    phone: str = ""  # roster phones carry "env:CHASE_TEST_NUMBER" by design


# --- ROUTE output (matches the verbatim prompt's JSON schema) ---
@dataclass
class LoopInPerson:
    name: str
    role: str
    channel: str          # email / message / call
    needs_to: str         # what they specifically must confirm/decide
    order: int            # deciders first, supporting after
    why_required: str


@dataclass
class InformPerson:
    name: str
    why: str


@dataclass
class LeaveOutPerson:
    name: str
    why: str


@dataclass
class Plan:
    loop_in: list[LoopInPerson] = field(default_factory=list)
    inform: list[InformPerson] = field(default_factory=list)
    leave_out: list[LeaveOutPerson] = field(default_factory=list)
    pruning_summary: str = ""


# --- CHASE / CLOSE: per-person loop state on the board ---
class LoopState(str, Enum):
    SENT = "sent"          # outreach delivered, awaiting reply
    NUDGED = "nudged"      # silent past threshold, re-sent
    CALLED = "called"      # escalated to a real phone call
    CONFIRMED = "confirmed"  # captured a confirmation — loop closed
    SILENT = "silent"      # no response yet, not yet escalated


# How a loop got closed — used by the board-integrity check: a loop may only
# show CONFIRMED if it carries a captured confirmation.
class ConfirmSource(str, Enum):
    EMAIL_REPLY = "email_reply"
    MESSAGE_REPLY = "message_reply"
    CALL_CAPTURE = "call_capture"


@dataclass
class Loop:
    name: str                       # must be a roster name
    channel: str
    needs_to: str
    state: LoopState = LoopState.SENT
    human_touched: bool = False     # True if a human had to chase manually
    started_at: Optional[float] = None      # epoch seconds, goal-start
    confirmed_at: Optional[float] = None     # epoch seconds, confirmation
    confirm_source: Optional[ConfirmSource] = None
    captured_response: str = ""     # the actual spoken/written confirmation
    escalations: list[str] = field(default_factory=list)  # human-readable trail

    @property
    def is_closed(self) -> bool:
        return self.state == LoopState.CONFIRMED

    @property
    def time_to_close_sec(self) -> Optional[float]:
        if self.started_at is None or self.confirmed_at is None:
            return None
        return max(0.0, self.confirmed_at - self.started_at)


@dataclass
class Board:
    goal: str
    roster_size: int
    loops: list[Loop] = field(default_factory=list)

    # --- KPI surface ---
    @property
    def looped_in_count(self) -> int:
        return len(self.loops)

    @property
    def pruned_count(self) -> int:
        return max(0, self.roster_size - self.looped_in_count)

    @property
    def closed_loops(self) -> list[Loop]:
        return [lp for lp in self.loops if lp.is_closed]

    @property
    def closed_no_touch(self) -> list[Loop]:
        return [lp for lp in self.closed_loops if not lp.human_touched]

    @property
    def no_touch_pct(self) -> float:
        if not self.loops:
            return 0.0
        return 100.0 * len(self.closed_no_touch) / len(self.loops)

    def integrity_violations(self) -> list[str]:
        """A loop must never show CONFIRMED without a captured confirmation."""
        bad = []
        for lp in self.loops:
            if lp.state == LoopState.CONFIRMED and not lp.captured_response.strip():
                bad.append(lp.name)
        return bad
