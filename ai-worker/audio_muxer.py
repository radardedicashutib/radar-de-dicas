"""Mux narration and optional background music into a rendered MP4 using local FFmpeg."""
from __future__ import annotations
import subprocess
import tempfile
from pathlib import Path
from audio_mix_plan import AudioMixPlan, validate_audio_plan


class AudioMuxError(RuntimeError): pass


def mux_audio(video: bytes, narration: bytes, music: bytes | None, plan: AudioMixPlan,
              *, video_duration: float, ffmpeg_path: str = "ffmpeg", timeout_seconds: int = 180) -> bytes:
    if not isinstance(video,bytes) or len(video)<12 or video[4:8]!=b"ftyp":
        raise ValueError("Vídeo de entrada precisa ser MP4.")
    if not isinstance(narration,bytes) or not narration: raise ValueError("Arquivo de narração inválido.")
    if plan.music_path and (not isinstance(music,bytes) or not music):
        raise ValueError("Música foi configurada, mas o arquivo não foi fornecido.")
    validate_audio_plan(plan,video_duration=video_duration)
    with tempfile.TemporaryDirectory(prefix="robo-audio-") as folder:
        root=Path(folder); vp=root/"video.mp4"; np=root/"narration.audio"; out=root/"final.mp4"
        vp.write_bytes(video); np.write_bytes(narration)
        command=[ffmpeg_path,"-nostdin","-hide_banner","-loglevel","error","-y","-i",str(vp),"-i",str(np)]
        if plan.music_path:
            mp=root/"music.audio"; mp.write_bytes(music); command += ["-i",str(mp)]
            filters=(f"[1:a]volume={plan.narration_gain_db}dB[n];"
                     f"[2:a]volume={plan.music_gain_db}dB,atrim=duration={video_duration},"
                     f"afade=t=in:st=0:d={plan.fade_in_seconds},"
                     f"afade=t=out:st={max(0,video_duration-plan.fade_out_seconds)}:d={plan.fade_out_seconds}[m];"
                     "[n][m]amix=inputs=2:duration=first:dropout_transition=2[a]")
        else:
            filters=f"[1:a]volume={plan.narration_gain_db}dB,atrim=duration={video_duration}[a]"
        command += ["-filter_complex",filters,"-map","0:v:0","-map","[a]","-c:v","copy",
                    "-c:a","aac","-b:a","192k","-shortest","-movflags","+faststart",str(out)]
        try:
            subprocess.run(command,stdin=subprocess.DEVNULL,stdout=subprocess.DEVNULL,
                           stderr=subprocess.DEVNULL,timeout=timeout_seconds,check=True)
        except (OSError,subprocess.SubprocessError) as exc:
            raise AudioMuxError(f"Falha na finalização de áudio ({type(exc).__name__}).") from None
        if not out.is_file(): raise AudioMuxError("FFmpeg não criou o MP4 final.")
        result=out.read_bytes()
        if len(result)<12 or result[4:8]!=b"ftyp": raise AudioMuxError("Resultado final não é MP4.")
        return result
