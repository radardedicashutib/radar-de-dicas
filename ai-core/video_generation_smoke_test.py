"""Explicit smoke-test plan; never marks random weights as successful generation."""
from __future__ import annotations
def build_smoke_test_report(*,runtime_ready,checkpoint_verified,conditioning_ready,decoder_ready,mp4_verified):
 gates={"runtime":bool(runtime_ready),"checkpoint":bool(checkpoint_verified),"conditioning":bool(conditioning_ready),"decoder":bool(decoder_ready),"mp4":bool(mp4_verified)}
 passed=all(gates.values())
 return {"passed":passed,"gates":gates,"status":"real-mp4-smoke-test-passed" if passed else "blocked","can_enable_product":passed}
