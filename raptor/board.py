"""Board helpers + KPI computation.

The board is RAPTOR's source of truth (no CRM writes). KPIs are derived, never
stored, so they cannot drift from loop state.
"""
from __future__ import annotations

from dataclasses import dataclass

from .models import Board, Loop, LoopState


@dataclass
class KPIs:
    loops_total: int
    loops_closed: int
    loops_closed_no_touch: int
    no_touch_pct: float
    roster_size: int
    looped_in: int
    pruned: int
    avg_time_to_close_sec: float | None


def compute_kpis(board: Board) -> KPIs:
    ttc = [lp.time_to_close_sec for lp in board.closed_loops if lp.time_to_close_sec is not None]
    avg = sum(ttc) / len(ttc) if ttc else None
    return KPIs(
        loops_total=len(board.loops),
        loops_closed=len(board.closed_loops),
        loops_closed_no_touch=len(board.closed_no_touch),
        no_touch_pct=round(board.no_touch_pct, 1),
        roster_size=board.roster_size,
        looped_in=board.looped_in_count,
        pruned=board.pruned_count,
        avg_time_to_close_sec=avg,
    )


# Display helpers -----------------------------------------------------------

STATE_BADGE = {
    LoopState.SENT: "📨 sent",
    LoopState.SILENT: "🔇 silent",
    LoopState.NUDGED: "🔁 nudged",
    LoopState.CALLED: "📞 called",
    LoopState.CONFIRMED: "✅ confirmed",
}


def fmt_duration(seconds: float | None) -> str:
    if seconds is None:
        return "—"
    m, s = divmod(int(seconds), 60)
    if m == 0:
        return f"{s}s"
    h, m = divmod(m, 60)
    if h == 0:
        return f"{m}m {s}s"
    return f"{h}h {m}m"


def loop_badge(loop: Loop) -> str:
    return STATE_BADGE.get(loop.state, str(loop.state))
