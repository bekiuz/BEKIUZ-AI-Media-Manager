from __future__ import annotations

import argparse
import json
import random
import subprocess
from datetime import datetime
from pathlib import Path

import imageio_ffmpeg
from gtts import gTTS
from PIL import Image, ImageDraw, ImageFont

ROOT = Path(__file__).parent
OUT = ROOT / "output"
WIDTH, HEIGHT = 1080, 1920
FPS = 24
DURATION = 15
BG = (10, 10, 20)
WHITE = (248, 248, 255)
MUTED = (177, 180, 202)
PURPLE = (151, 91, 255)
CYAN = (73, 215, 226)


def load_font(size: int, bold: bool = False):
    candidates = [
        "C:/Windows/Fonts/arialbd.ttf" if bold else "C:/Windows/Fonts/arial.ttf",
        "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf" if bold else "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf",
    ]
    for candidate in candidates:
        if Path(candidate).exists():
            return ImageFont.truetype(candidate, size)
    return ImageFont.load_default()


def wrap_text(draw, text, font, max_width):
    words, lines, current = text.split(), [], ""
    for word in words:
        test = f"{current} {word}".strip()
        if draw.textbbox((0, 0), test, font=font)[2] <= max_width:
            current = test
        else:
            if current:
                lines.append(current)
            current = word
    if current:
        lines.append(current)
    return lines


def draw_centered(draw, text, y, font, fill, max_width=900, spacing=22):
    lines = wrap_text(draw, text, font, max_width)
    line_height = font.size + spacing
    for index, line in enumerate(lines):
        box = draw.textbbox((0, 0), line, font=font)
        x = (WIDTH - (box[2] - box[0])) // 2
        draw.text((x, y + index * line_height), line, font=font, fill=fill)
    return y + len(lines) * line_height


def make_frame(project, phase, output_path):
    image = Image.new("RGB", (WIDTH, HEIGHT), BG)
    draw = ImageDraw.Draw(image)

    # Subtle abstract gradient-like bands and glowing rings.
    for radius in range(560, 80, -12):
        alpha = (560 - radius) / 560
        color = (int(18 + 35 * alpha), int(12 + 10 * alpha), int(35 + 65 * alpha))
        draw.ellipse((WIDTH // 2 - radius, 250 - radius, WIDTH // 2 + radius, 250 + radius), outline=color, width=3)
    draw.rounded_rectangle((70, 95, 1010, 1825), radius=48, outline=(65, 55, 95), width=3)

    draw_centered(draw, "BEKIUZ COMPANY", 175, load_font(38, True), CYAN)
    draw_centered(draw, project["category"], 390, load_font(34, True), PURPLE)

    if phase == 0:
        draw_centered(draw, project["name"], 660, load_font(86, True), WHITE)
        draw_centered(draw, project["headline"], 870, load_font(48, True), CYAN)
    elif phase == 1:
        draw_centered(draw, "BIZNING LOYIHA", 590, load_font(40, True), PURPLE)
        draw_centered(draw, project["name"], 700, load_font(72, True), WHITE)
        draw_centered(draw, project["description"], 900, load_font(43), MUTED, 820, 24)
    else:
        draw_centered(draw, "BIZ BILAN KUZATING", 620, load_font(42, True), PURPLE)
        draw_centered(draw, project["cta"], 790, load_font(62, True), WHITE)
        draw_centered(draw, "@bekiuz.company", 1030, load_font(48, True), CYAN)

    draw_centered(draw, "MUSTAQIL TEXNOLOGIK STUDIO", 1640, load_font(27, True), MUTED)
    image.save(output_path, quality=95)


def build_caption(project):
    return (
        f"🚀 {project['name']} — BEKIUZ ekotizimidagi yangi loyiha!\n\n"
        f"{project['description']}\n\n"
        f"Bizning texnologik loyihalarimiz va yangiliklarimizni kuzatib boring: "
        f"@bekiuz.company\n\n"
        f"#BEKIUZ #StartupUz #UzbekistanTech #AIUzbekistan #Texnologiya"
    )


def generate(project):
    OUT.mkdir(exist_ok=True)
    stamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    slug = project["id"]
    frames_dir = OUT / f"frames_{slug}_{stamp}"
    frames_dir.mkdir(parents=True, exist_ok=True)

    # 3 designed scenes, held for equal durations with a gentle fade via FFmpeg.
    scene_paths = []
    for phase in range(3):
        path = frames_dir / f"scene_{phase}.png"
        make_frame(project, phase, path)
        scene_paths.append(path)

    audio_path = OUT / f"{slug}_{stamp}.mp3"
    video_path = OUT / f"{slug}_{stamp}.mp4"
    caption_path = OUT / f"{slug}_{stamp}.txt"

    narration = (
        f"BEKIUZ Company taqdim etadi. {project['name']}. "
        f"{project['headline']}. {project['description']} "
        f"{project['cta']}. Bizni Instagramda kuzating."
    )
    try:
        gTTS(text=narration, lang="uz").save(str(audio_path))
    except Exception as exc:
        print(f"Voice generation skipped: {exc}")

    ffmpeg = imageio_ffmpeg.get_ffmpeg_exe()
    # Concatenate the three scenes into a vertical video.
    inputs = []
    for path in scene_paths:
        inputs += ["-loop", "1", "-t", str(DURATION / 3), "-i", str(path)]
    filter_complex = (
        "[0:v]scale=1080:1920,setsar=1[v0];"
        "[1:v]scale=1080:1920,setsar=1[v1];"
        "[2:v]scale=1080:1920,setsar=1[v2];"
        "[v0][v1][v2]concat=n=3:v=1:a=0,format=yuv420p[v]"
    )
    command = [ffmpeg, "-y", *inputs, "-filter_complex", filter_complex, "-map", "[v]"]
    if audio_path.exists():
        command += ["-i", str(audio_path), "-map", "3:a", "-shortest"]
    command += ["-r", str(FPS), "-c:v", "libx264", "-preset", "ultrafast", "-pix_fmt", "yuv420p", str(video_path)]
    subprocess.run(command, check=True, capture_output=True)

    caption_path.write_text(build_caption(project), encoding="utf-8")
    print(f"VIDEO: {video_path}")
    print(f"CAPTION: {caption_path}")


def main():
    parser = argparse.ArgumentParser(description="Create BEKIUZ startup Reels drafts.")
    parser.add_argument("--project", help="Project id from config/projects.json")
    args = parser.parse_args()

    catalog = json.loads((ROOT / "config" / "projects.json").read_text(encoding="utf-8"))
    projects = catalog["projects"]
    project = next((p for p in projects if p["id"] == args.project), None) if args.project else random.choice(projects)
    if not project:
        raise SystemExit(f"Project not found: {args.project}")
    generate(project)


if __name__ == "__main__":
    main()
