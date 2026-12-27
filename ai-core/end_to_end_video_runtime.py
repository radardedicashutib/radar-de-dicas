"""Local end-to-end latent sampling, decoding and MP4 export; trained weights required."""
from __future__ import annotations
from video_generation_pipeline import generate_video_latent
from video_clip_decoder import decode_video_latent
from video_frame_export import export_clip_frames
from local_mp4_encoder import encode_mp4
def generate_local_mp4(*,denoiser,condition,latent_shape,alpha_bars,checkpoint_verified,autoencoder,frame_directory,output_path,fps=24,steps=30,seed=42,device="cpu"):
 latent=generate_video_latent(denoiser=denoiser,condition=condition,latent_shape=latent_shape,alpha_bars=alpha_bars,checkpoint_verified=checkpoint_verified,steps=steps,seed=seed,device=device)
 frames=decode_video_latent(autoencoder,latent)
 paths=export_clip_frames(frames,frame_directory)
 mp4=encode_mp4(frame_directory,output_path,fps=fps)
 return {"mp4":mp4,"frame_count":len(paths),"seed":seed,"warning":"experimental neural output; quality and product fidelity require evaluation"}
