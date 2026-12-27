"""Preflight local inference requirements without launching a model."""
from __future__ import annotations
def check_inference_preflight(*,checkpoint_exists:bool,checkpoint_verified:bool,model_ready:bool,local_runtime_available:bool):
 checks={"checkpoint_exists":bool(checkpoint_exists),"checkpoint_verified":bool(checkpoint_verified),"model_ready":bool(model_ready),"local_runtime_available":bool(local_runtime_available)}
 blockers=[name for name,value in checks.items() if not value]
 return {"ready":not blockers,"checks":checks,"blockers":blockers}
