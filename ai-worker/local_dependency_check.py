"""Check required local executables without downloading or contacting external services."""
import shutil

def inspect_local_tools(*, ffmpeg_path: str = "ffmpeg", ffprobe_path: str = "ffprobe") -> dict:
    if not ffmpeg_path.strip() or not ffprobe_path.strip():
        raise ValueError("Caminhos de ferramentas locais inválidos.")
    ffmpeg = shutil.which(ffmpeg_path)
    ffprobe = shutil.which(ffprobe_path)
    return {"ready": bool(ffmpeg and ffprobe), "ffmpeg": ffmpeg, "ffprobe": ffprobe,
            "network_required": False, "auto_install": False}
