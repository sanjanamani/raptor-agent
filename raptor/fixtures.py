"""Phase 0 hardcoded plan + board.

This is the "one fake plan to see the shape" the build order asks for. It is
derived from the Eaton scenario and deliberately shows every board state —
confirmed, nudged, escalated-to-call, still-silent — so the UI is exercised.
Phase 1-4 replace this with live data; the types are identical.
"""
from __future__ import annotations

import json
import time
from pathlib import Path

from .models import (
    Board,
    ConfirmSource,
    InformPerson,
    LeaveOutPerson,
    Loop,
    LoopInPerson,
    LoopState,
    Person,
    Plan,
)

SCENARIO_PATH = Path(__file__).resolve().parent.parent / "scenario.json"


def load_scenario() -> dict:
    return json.loads(SCENARIO_PATH.read_text())


def scenario_roster() -> list[Person]:
    data = load_scenario()
    return [Person(**p) for p in data["roster"]]


def fake_plan() -> Plan:
    """Hardcoded ROUTE result matching the scenario's expected labels."""
    return Plan(
        loop_in=[
            LoopInPerson(
                name="Ross Schalmo",
                role="Chief Data & AI Officer (decision owner)",
                channel="email",
                needs_to="Confirm he chairs the go/no-go and attends Thu 2pm.",
                order=1,
                why_required="Owns the funding decision — the review cannot conclude without him.",
            ),
            LoopInPerson(
                name="Finance Director",
                role="Controls the funding sign-off",
                channel="email",
                needs_to="Confirm the funding envelope is ready to sign off on Thursday.",
                order=2,
                why_required="No go decision is real without the funding authority present.",
            ),
            LoopInPerson(
                name="HCL Client Partner",
                role="Owns the engagement, runs the review",
                channel="message",
                needs_to="Confirm agenda + circulate the pre-read before Thursday.",
                order=3,
                why_required="Runs the review; the meeting stalls without an owner driving it.",
            ),
            LoopInPerson(
                name="Reliability Lead",
                role="Technical SME, presents the zone-2 pilot results",
                channel="email",
                needs_to="Confirm the zone-2 pilot results pre-read is ready to present.",
                order=4,
                why_required="The decision rests on the pilot evidence only this SME can present.",
            ),
        ],
        inform=[
            InformPerson(
                name="Plant Manager A",
                why="Operates the affected site — should be aware, but not a decider here.",
            ),
            InformPerson(
                name="Comms Coordinator",
                why="Handles room/logistics; cc for scheduling, not on the critical path.",
            ),
        ],
        leave_out=[
            LeaveOutPerson(
                name="Procurement Analyst",
                why="No role in a go/no-go funding decision.",
            ),
        ],
        pruning_summary="4 of 7 people are actually needed; the deciders and the SME who presents the evidence — everyone else is awareness-only or off.",
    )


def fake_board() -> Board:
    """A board mid-run, showing the full lifecycle including an escalation."""
    now = time.time()
    plan = fake_plan()
    loops: list[Loop] = []

    # Ross — confirmed by email reply, no human touch.
    loops.append(
        Loop(
            name="Ross Schalmo",
            channel="email",
            needs_to=plan.loop_in[0].needs_to,
            state=LoopState.CONFIRMED,
            human_touched=False,
            started_at=now - 3600,
            confirmed_at=now - 3300,
            confirm_source=ConfirmSource.EMAIL_REPLY,
            captured_response="\"Yes, I'll chair it Thursday 2pm.\"",
            escalations=["sent email", "reply captured"],
        )
    )
    # Finance Director — went silent, escalated nudge -> CALL, captured on call.
    loops.append(
        Loop(
            name="Finance Director",
            channel="email",
            needs_to=plan.loop_in[1].needs_to,
            state=LoopState.CONFIRMED,
            human_touched=False,
            started_at=now - 3600,
            confirmed_at=now - 600,
            confirm_source=ConfirmSource.CALL_CAPTURE,
            captured_response="\"Funding envelope is ready, I'll sign off Thursday.\"",
            escalations=[
                "sent email",
                "silent 30m -> nudge re-sent",
                "still silent -> CALL to CHASE_TEST_NUMBER",
                "spoken confirmation captured",
            ],
        )
    )
    # HCL Client Partner — confirmed by message.
    loops.append(
        Loop(
            name="HCL Client Partner",
            channel="message",
            needs_to=plan.loop_in[2].needs_to,
            state=LoopState.CONFIRMED,
            human_touched=False,
            started_at=now - 3600,
            confirmed_at=now - 2900,
            confirm_source=ConfirmSource.MESSAGE_REPLY,
            captured_response="\"Agenda set, pre-read goes out tomorrow AM.\"",
            escalations=["sent message", "reply captured"],
        )
    )
    # Reliability Lead — silent, currently being chased (nudged), not yet closed.
    loops.append(
        Loop(
            name="Reliability Lead",
            channel="email",
            needs_to=plan.loop_in[3].needs_to,
            state=LoopState.NUDGED,
            human_touched=False,
            started_at=now - 3600,
            escalations=["sent email", "silent 30m -> nudge re-sent", "awaiting reply before CALL"],
        )
    )

    data = load_scenario()
    return Board(goal=data["goal"], roster_size=len(data["roster"]), loops=loops)
