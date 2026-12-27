"""Mux locally exported PNG frames into MP4 with installed FFmpeg; no hosted service."""
from __future__ import annotations
import shutil,subprocess
from pathlib import Path
def encode_mp4(frame_directory,output_path,*,fps=24):
 if not isinstance(fps,int) or fps<1 or fps>60: raise ValueError("fps deve ser inteiro entre 1 e 60.")
 ffmpeg=shutil.which("ffmpeg")
 if not ffmpeg: raise RuntimeError("FFmpeg não está instalado localmente.")
 root=Path(frame_directory).expanduser().resolve(); output=Path(output_path).expanduser().resolve()
 if not list(root.glob("frame-*.png")): raise ValueError("nenhum quadro PNG encontrado.")
 output.parent.mkdir(parents=True,exist_ok=True)
 cmd=[ffmpeg,"-y","-framerate",str(fps),"-i",str(root/"frame-%05d.png"),"-c:v","libx264","-pix_fmt","yuv420p","-movflags","+faststart",str(output)]
 result=subprocess.run(cmd,capture_output=True,text=True,timeout=300)
 if result.returncode or not output.is_file() or output.stat().st_size==0: raise RuntimeError("FFmpeg falhou: "+result.stderr[-1200:])
 return {"path":str(output),"bytes":output.stat().st_size,"fps":fps,"codec":"h264"}
