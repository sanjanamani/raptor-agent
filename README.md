# 🦅 RAPTOR

A manager's coordination agent. Hand it a goal, it decides the **minimal** set
of people to loop in, reaches out to each, and chases the stragglers —
escalating to a **real phone call** — until every loop is closed. The manager
never chases anyone by hand.

> Copilot writes the email. RAPTOR decides who's even on it, sends it, and calls
> the one who ghosts you — and you never touched it.

## The four skills (LangGraph nodes)

`route → reach → chase → close`

1. **ROUTE** — goal + roster in, the smallest loop-in set out (plus inform/cc
   and leave-out), with channel, sequence, and a one-line reason each. Pruning
   is the point.
2. **REACH** — per-person grounded outreach drafts; `--live-send` sends via
   Gmail to a controlled test address, default is simulate.
3. **CHASE** — tracks sent / confirmed / silent; on silence escalates
   nudge → **real phone call** (Twilio + ElevenLabs). Calls dial **only**
   `CHASE_TEST_NUMBER` — a hard guardrail in code.
4. **CLOSE** — the status board: every loop's state, confirmations, what got
   pruned. The board is the source of truth.

## Build status

| Phase | What | State |
|------|------|-------|
| 0 | Streamlit shell + data contracts + guardrail | ✅ this build |
| 1 | ROUTE node (verbatim prompt) + routing-precision eval | next |
| 2 | REACH node — grounded drafts, simulate-send | — |
| 3 | CHASE node — escalation + real call to `CHASE_TEST_NUMBER` | — |
| 4 | CLOSE board + KPIs | partially scaffolded |
| 5 | Voice command in, cab/flight tail (stubs only) | — |

## Run locally

```bash
pip install -r requirements.txt
streamlit run streamlit_app.py
```

Phase 0 renders one hardcoded plan (from `scenario.json`) so the full shape —
plan panel, status board, KPIs — is visible end to end. No env vars required;
no secrets in code.

## Deploy (Render)

`render.yaml` defines the web service. Secrets are set in the Render dashboard
(`sync: false`), never committed. Start command:

```
streamlit run streamlit_app.py --server.port $PORT --server.address 0.0.0.0
```

## Configuration

Copy `.env.example` → `.env`. Phase 0 needs none of it. Key var:

- `CHASE_TEST_NUMBER` — the **only** number a chase call may ever dial.

## Layout

```
streamlit_app.py     Phase 0 shell (entry point)
scenario.json        labeled Eaton scenario for routing evals
raptor/
  config.py          env + CHASE_TEST_NUMBER guardrail (assert_callable)
  models.py          Plan / Loop / Board / KPI data contracts
  prompts.py         ROUTE system prompt — VERBATIM
  fixtures.py        Phase 0 hardcoded plan + board
  board.py           board helpers + KPI computation
  graph.py           LangGraph wiring (Phase 1+)
  nodes/             route / reach / chase / close
ui/components.py     plan panel + board + KPI renderers
evals/               routing precision, no-hallucination, escalation, integrity
```

## KPIs on the board

- Loops closed without human touch (count + %)
- Time-to-close per loop
- People pruned (roster size vs looped-in) — the "7 in the room → 2 who matter"
