"""Environment + the hard chase-call guardrail.

The single most important rule in RAPTOR lives here: a chase call may dial
ONLY the number in CHASE_TEST_NUMBER, never a roster number. Phase 3's call
code routes through `resolve_chase_number()` / `assert_callable()` so the
guardrail cannot be bypassed by passing a roster phone in directly.
"""
from __future__ import annotations

import os

try:
    from dotenv import load_dotenv

    load_dotenv()
except Exception:  # python-dotenv optional at import time
    pass


def get(name: str, default: str | None = None) -> str | None:
    val = os.environ.get(name)
    return val if val not in (None, "") else default


# --- Reasoning ---
ANTHROPIC_API_KEY = get("ANTHROPIC_API_KEY")
RAPTOR_MODEL = get("RAPTOR_MODEL", "claude-sonnet-4-6")

# --- Chase behavior ---
CHASE_SILENCE_THRESHOLD_MIN = int(get("CHASE_SILENCE_THRESHOLD_MIN", "30"))


def chase_test_number() -> str | None:
    """The ONLY number a chase call is permitted to dial."""
    return get("CHASE_TEST_NUMBER")


class GuardrailError(RuntimeError):
    """Raised when something tries to dial a non-test number."""


def assert_callable(number: str) -> str:
    """Hard guardrail. Returns `number` only if it equals CHASE_TEST_NUMBER.

    Phase 3's Twilio call MUST pass every destination through this. Any roster
    phone — or a literal "env:CHASE_TEST_NUMBER" placeholder — is rejected
    unless it resolves to the configured test number.
    """
    target = chase_test_number()
    if not target:
        raise GuardrailError(
            "CHASE_TEST_NUMBER is not set; refusing to place any call."
        )
    if number != target:
        raise GuardrailError(
            "Chase calls may ONLY dial CHASE_TEST_NUMBER. "
            f"Refused to dial a different number."
        )
    return target


def resolve_chase_number(roster_phone: str | None = None) -> str:
    """Resolve the destination for a chase call.

    Roster entries carry the placeholder "env:CHASE_TEST_NUMBER" by design, so
    even the data model points at the test number. Whatever is passed, the
    result is the test number and only the test number — or it raises.
    """
    return assert_callable(chase_test_number() or "")
