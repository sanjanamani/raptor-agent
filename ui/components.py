"""Reusable Streamlit renderers: roster input, plan panel, status board, KPIs.

Pure rendering against the typed models so Phase 0 (fixtures) and later phases
(live) draw identically.
"""
from __future__ import annotations

import streamlit as st

from raptor.board import KPIs, fmt_duration, loop_badge
from raptor.models import Board, Person, Plan


def render_roster_editor(roster: list[Person]) -> list[Person]:
    """Editable roster table on the left. Returns the (possibly edited) roster."""
    rows = [{"name": p.name, "role": p.role, "email": p.email, "phone": p.phone} for p in roster]
    edited = st.data_editor(
        rows,
        num_rows="dynamic",
        use_container_width=True,
        column_config={
            "name": st.column_config.TextColumn("Name", width="medium"),
            "role": st.column_config.TextColumn("Role", width="large"),
            "email": st.column_config.TextColumn("Email"),
            "phone": st.column_config.TextColumn("Phone"),
        },
        key="roster_editor",
    )
    out: list[Person] = []
    for r in edited:
        name = (r.get("name") or "").strip()
        if not name:
            continue
        out.append(
            Person(
                name=name,
                role=(r.get("role") or "").strip(),
                email=(r.get("email") or "").strip(),
                phone=(r.get("phone") or "").strip(),
            )
        )
    return out


def render_plan(plan: Plan, roster_size: int) -> None:
    """Center panel: who's looped in / cc'd / pruned."""
    looped = len(plan.loop_in)
    st.subheader("RAPTOR plan")
    st.caption(plan.pruning_summary or "—")

    c1, c2, c3 = st.columns(3)
    c1.metric("Loop in", looped)
    c2.metric("Inform (cc)", len(plan.inform))
    c3.metric("Pruned / left out", len(plan.leave_out))

    st.markdown("##### 🟢 Loop in — on the critical path")
    if plan.loop_in:
        st.table(
            [
                {
                    "#": p.order,
                    "Name": p.name,
                    "Channel": p.channel,
                    "Needs to": p.needs_to,
                    "Why required": p.why_required,
                }
                for p in sorted(plan.loop_in, key=lambda x: x.order)
            ]
        )
    else:
        st.info("No one looped in yet.")

    col_a, col_b = st.columns(2)
    with col_a:
        st.markdown("##### 🔵 Inform — awareness only (cc)")
        if plan.inform:
            for p in plan.inform:
                st.markdown(f"- **{p.name}** — {p.why}")
        else:
            st.caption("None.")
    with col_b:
        st.markdown("##### ⚪ Left out — off this goal")
        if plan.leave_out:
            for p in plan.leave_out:
                st.markdown(f"- **{p.name}** — {p.why}")
        else:
            st.caption("None.")


def render_kpis(kpis: KPIs) -> None:
    st.markdown("##### KPIs")
    c1, c2, c3 = st.columns(3)
    c1.metric(
        "Loops closed, no human touch",
        f"{kpis.loops_closed_no_touch}/{kpis.loops_total}",
        f"{kpis.no_touch_pct:.0f}%",
    )
    c2.metric(
        "People pruned",
        f"{kpis.pruned} of {kpis.roster_size}",
        f"{kpis.looped_in} looped in",
    )
    c3.metric("Avg time-to-close", fmt_duration(kpis.avg_time_to_close_sec))


def render_board(board: Board) -> None:
    """Bottom panel: per-loop status with the escalation trail."""
    st.subheader("Status board")
    st.caption("RAPTOR's source of truth — loops closed with zero human chasing.")

    violations = board.integrity_violations()
    if violations:
        st.error(
            "Board integrity violation — confirmed without a captured confirmation: "
            + ", ".join(violations)
        )

    if not board.loops:
        st.info("No loops yet. Run ROUTE then REACH to populate the board.")
        return

    st.table(
        [
            {
                "Name": lp.name,
                "Channel": lp.channel,
                "State": loop_badge(lp),
                "Time-to-close": fmt_duration(lp.time_to_close_sec),
                "Captured confirmation": lp.captured_response or "—",
            }
            for lp in board.loops
        ]
    )

    with st.expander("Escalation trail"):
        for lp in board.loops:
            trail = "  →  ".join(lp.escalations) if lp.escalations else "—"
            st.markdown(f"**{lp.name}**: {trail}")
