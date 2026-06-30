"""LangGraph nodes: route -> reach -> chase -> close.

Phase 0 ships these as typed stubs so the graph contract is fixed. Each phase
fills in one node:
  route.py  -> Phase 1   reach.py -> Phase 2
  chase.py  -> Phase 3   close.py -> Phase 4
"""
