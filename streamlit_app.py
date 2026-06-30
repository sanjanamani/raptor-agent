"""RAPTOR — Phase 0 Streamlit shell.

Goal box + roster table (left), RAPTOR plan panel (center), status board + KPIs
(bottom). Phase 0 renders ONE hardcoded fake plan from fixtures so the shape is
visible end to end. Deployable to Render as-is — no secrets in code.

  streamlit run streamlit_app.py
"""
from __future__ import annotations

import streamlit as st

from raptor import __version__
from raptor.board import compute_kpis
from raptor.config import chase_test_number
from raptor.fixtures import fake_board, fake_plan, load_scenario, scenario_roster
from ui.components import render_board, render_kpis, render_plan, render_roster_editor

st.set_page_config(page_title="RAPTOR", page_icon="🦅", layout="wide")


def header() -> None:
    st.title("🦅 RAPTOR")
    st.markdown(
        "**Copilot writes the email. RAPTOR decides who's even on it, sends it, "
        "and calls the one who ghosts you — and you never touched it.**"
    )
    guard = chase_test_number()
    cols = st.columns([3, 1])
    with cols[1]:
        st.caption(f"Phase 0 · v{__version__}")
        if guard:
            st.success("Chase guardrail: CHASE_TEST_NUMBER set", icon="🔒")
        else:
            st.warning("Chase guardrail: CHASE_TEST_NUMBER unset (calls disabled)", icon="🔒")


def main() -> None:
    header()

    scenario = load_scenario()
    plan = fake_plan()
    board = fake_board()
    kpis = compute_kpis(board)

    left, center = st.columns([1, 2], gap="large")

    with left:
        st.subheader("Goal")
        st.text_area(
            "What are we trying to close?",
            value=scenario["goal"],
            height=140,
            key="goal_box",
        )
        st.subheader("Roster")
        st.caption("Who *could* be involved. RAPTOR prunes this down.")
        render_roster_editor(scenario_roster())
        st.button("Run RAPTOR", type="primary", use_container_width=True, disabled=True,
                  help="Wired in Phase 1 — Phase 0 shows a hardcoded plan.")

    with center:
        render_plan(plan, roster_size=len(scenario["roster"]))

    st.divider()
    render_kpis(kpis)
    render_board(board)

    st.caption(
        "Phase 0 — UI shell with a hardcoded plan. Phase 1 wires ROUTE; "
        "the panels above already render the live data contracts."
    )


if __name__ == "__main__":
    main()
