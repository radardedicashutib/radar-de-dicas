"""Create a clearly labelled product promo MP4 from a still image.

This is a deterministic FFmpeg/Pillow compositor, NOT neural video generation.
It is useful for producing a first usable product promo while the generative
model backend remains unavailable.
"""
from __future__ import annotations

import argparse
import subprocess
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont, ImageOps


WIDTH = 576
HEIGHT = 1024


def _font(size: int) -> ImageFont.ImageFont:
    candidates = [
        Path(r"C:\\Windows\\Fonts\\arialbd.ttf"),
        Path("/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"),
    ]
    for candidate in candidates:
        if candidate.is_file():
            return ImageFont.truetype(str(candidate), size=size)
    return ImageFont.load_default()


def build_promo_frame(image_path: str | Path, product_name: str) -> Image.Image:
    source_path = Path(image_path)
    if not source_path.is_file():
        raise FileNotFoundError(f"Imagem do produto não encontrada: {source_path}")
    if not product_name.strip() or len(product_name) > 80:
        raise ValueError("Informe um nome de produto entre 1 e 80 caracteres.")

    source = Image.open(source_path).convert("RGB")
    canvas = Image.new("RGB", (WIDTH, HEIGHT), (12, 17, 34))
    draw = ImageDraw.Draw(canvas)
    draw.rounded_rectangle((28, 30, WIDTH - 28, 142), radius=24, fill=(28, 38, 68))
    draw.text((52, 58), "OFERTA EM DESTAQUE", font=_font(30), fill=(255, 210, 85))

    product_box = (30, 175, WIDTH - 30, 770)
    fitted = ImageOps.contain(source, (product_box[2] - product_box[0],
                                       product_box[3] - product_box[1]))
    x = (WIDTH - fitted.width) // 2
    y = product_box[1] + (product_box[3] - product_box[1] - fitted.height) // 2
    draw.rounded_rectangle(product_box, radius=26, fill=(245, 246, 250))
    canvas.paste(fitted, (x, y))

    draw.rounded_rectangle((28, 805, WIDTH - 28, 984), radius=24, fill=(28, 38, 68))
    font = _font(34)
    words = product_name.strip().split()
    lines: list[str] = []
    current = ""
    for word in words:
        trial = f"{current} {word}".strip()
        if draw.textbbox((0, 0), trial, font=font)[2] <= WIDTH - 100:
            current = trial
        else:
            if current:
                lines.append(current)
            current = word
    if current:
        lines.append(current)
    if len(lines) > 2:
        lines = [lines[0], " ".join(lines[1:])]
    text_y = 835
    for line in lines:
        draw.text((52, text_y), line, font=font, fill=(255, 255, 255))
        text_y += 44
    draw.text((52, 940), "Confira os detalhes e aproveite", font=_font(21),
              fill=(255, 210, 85))
    return canvas


def create_product_promo(image_path: str | Path, output_path: str | Path,
                         product_name: str, ffmpeg: str = "ffmpeg",
                         duration: int = 10) -> Path:
    if not 5 <= duration <= 30:
        raise ValueError("A duração deve ficar entre 5 e 30 segundos.")
    output = Path(output_path).resolve()
    output.parent.mkdir(parents=True, exist_ok=True)
    frame = build_promo_frame(image_path, product_name)

    import tempfile
    with tempfile.TemporaryDirectory(prefix="robo-product-promo-") as tmp:
        still = Path(tmp) / "promo.png"
        frame.save(still, format="PNG")
        command = [
            ffmpeg, "-nostdin", "-hide_banner", "-loglevel", "error", "-y",
            "-loop", "1", "-framerate", "30", "-i", str(still),
            "-vf", f"zoompan=z='min(zoom+0.0005,1.05)':d={duration * 30}:s={WIDTH}x{HEIGHT}:fps=30,format=yuv420p",
            "-t", str(duration), "-an", "-c:v", "libx264", "-preset", "ultrafast",
            "-crf", "23", "-movflags", "+faststart", str(output),
        ]
        try:
            result = subprocess.run(command, capture_output=True, text=True,
                                    timeout=300, check=False)
        except FileNotFoundError:
            raise RuntimeError("FFmpeg não encontrado. Verifique a instalação.") from None
        except subprocess.TimeoutExpired:
            raise RuntimeError("FFmpeg excedeu o tempo limite.") from None
        if result.returncode != 0 or not output.is_file() or output.stat().st_size < 1000:
            raise RuntimeError(f"Falha ao criar o MP4 (código {result.returncode}).")
    return output


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--image", required=True, help="Caminho da imagem do produto")
    parser.add_argument("--name", required=True, help="Nome exibido no vídeo")
    parser.add_argument("--output", default="artifacts/first-product-promo.mp4")
    parser.add_argument("--duration", type=int, default=10)
    parser.add_argument("--ffmpeg", default="ffmpeg")
    args = parser.parse_args()
    result = create_product_promo(args.image, args.output, args.name,
                                  ffmpeg=args.ffmpeg, duration=args.duration)
    print(f"MP4_COMPOSTO={result}")
    print("TIPO=vídeo promocional composto a partir de imagem; não é geração neural.")
    print(f"TAMANHO_BYTES={result.stat().st_size}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
