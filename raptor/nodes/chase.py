"""CHASE node (Phase 3).

Status tracking + escalation: sent -> nudge -> real phone call. The call uses
Twilio + ElevenLabs and dials ONLY CHASE_TEST_NUMBER (config.assert_callable).
Stubbed in Phase 0.
"""
from __future__ import annotations

from ..models import Loop


def chase(loop: Loop) -> Loop:
    raise NotImplementedError("CHASE lands in Phase 3.")
