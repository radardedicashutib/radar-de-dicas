"""Local training loop for first-party 3D clip autoencoder reconstruction."""
from __future__ import annotations
def train_clip_autoencoder(model,train_batches,validation_batches,*,epochs=1,learning_rate=1e-4,device="cpu"):
 if not isinstance(epochs,int) or isinstance(epochs,bool) or epochs<1 or learning_rate<=0: raise ValueError("epochs e learning_rate precisam ser positivos.")
 import neural_clip_autoencoder as arch
 if arch.torch is None: raise arch.NeuralDependencyMissing("PyTorch não instalado.")
 torch=arch.torch
 if device=="cuda" and not torch.cuda.is_available(): raise RuntimeError("CUDA não disponível.")
 if device not in ("cpu","cuda"): raise ValueError("device inválido.")
 model=model.to(device); opt=torch.optim.AdamW(model.parameters(),lr=learning_rate); history=[]
 for epoch in range(epochs):
  model.train(); tr=[]
  for batch in train_batches:
   if isinstance(batch,(tuple,list)): batch=batch[0]
   batch=batch.to(device,dtype=torch.float32); opt.zero_grad(set_to_none=True)
   loss=arch.clip_reconstruction_loss(model(batch),batch); loss.backward(); torch.nn.utils.clip_grad_norm_(model.parameters(),1.0); opt.step(); tr.append(float(loss.detach().cpu()))
  if not tr: raise ValueError("treino sem lotes.")
  model.eval(); va=[]
  with torch.no_grad():
   for batch in validation_batches:
    if isinstance(batch,(tuple,list)): batch=batch[0]
    batch=batch.to(device,dtype=torch.float32); va.append(float(arch.clip_reconstruction_loss(model(batch),batch).cpu()))
  if not va: raise ValueError("validação sem lotes.")
  history.append({"epoch":epoch+1,"train_mse":sum(tr)/len(tr),"validation_mse":sum(va)/len(va)})
 return {"history":history,"scope":"clip-reconstruction-only","video_generation_ready":False}
