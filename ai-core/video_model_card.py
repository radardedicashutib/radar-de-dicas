"""Honest capability card for first-party video model checkpoints."""
from __future__ import annotations
def build_video_model_card(*,checkpoint_sha256,trained_steps,training_dataset_id,validation_loss,has_real_video_eval=False):
 if not isinstance(checkpoint_sha256,str) or len(checkpoint_sha256)!=64: raise ValueError("SHA-256 inválido.")
 if not isinstance(trained_steps,int) or trained_steps<0: raise ValueError("trained_steps inválido.")
 if not isinstance(training_dataset_id,str) or not training_dataset_id.strip(): raise ValueError("dataset id obrigatório.")
 if validation_loss is not None and (not isinstance(validation_loss,(int,float)) or validation_loss<0): raise ValueError("validation_loss inválido.")
 return {"model_family":"ge-first-party-latent-video-diffusion","checkpoint_sha256":checkpoint_sha256,"trained_steps":trained_steps,"training_dataset_id":training_dataset_id,"validation_loss":validation_loss,"real_video_evaluation":bool(has_real_video_eval),"status":"evaluated" if has_real_video_eval and trained_steps>0 else "experimental-untrained-or-unverified","claims":{"generates_real_video":bool(has_real_video_eval and trained_steps>0),"realistic_human_presenter":False,"product_interaction":False}}
