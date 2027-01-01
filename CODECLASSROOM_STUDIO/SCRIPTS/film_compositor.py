#!/usr/bin/env python3
"""Master CodeClassroom 1080p 30 FPS Cinematic Film Compositor & Assembler.

Composites:
- Real Blender 4.0 Cycles 3D plates with smooth animated camera dolly & dust VFX
- Real Manim 1080p 30 FPS educational animations (sc02, sc04, sc05, sc06)
- Authentic Python 3.12.16 terminal execution animation (verbatim captured traceback & output)
- Editorial kinetic typography in Montserrat ExtraBold, Poppins, and JetBrains Mono
- Authoritative supplied CodeClassroom circular emblem reveal (unmodified original artwork)
- Multi-track audio mix: Hinglish voiceover + ducked ambient score + bespoke SFX
- Synchronized SRT subtitles + final faststart H.264/AAC 1080p MP4 mastering
"""
import json
import math
import subprocess
import textwrap
from pathlib import Path
import cv2
import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageFont

STUDIO = Path(__file__).resolve().parent.parent
FONTS = STUDIO / "BRAND" / "FONTS"
LOGO_RGBA = STUDIO / "BRAND" / "LOGO" / "codeclassroom_emblem_rgba.png"
BLENDER_STILLS = STUDIO / "RENDERS" / "BLENDER" / "STILLS"
MANIM_DIR = STUDIO / "RENDERS" / "MANIM" / "videos"
VOICE_DIR = STUDIO / "FILM" / "AUDIO" / "VOICE"
SFX_DIR = STUDIO / "PRODUCTION_PACKS" / "SOUND_DESIGN" / "SFX"
MUSIC_WAV = STUDIO / "PRODUCTION_PACKS" / "SOUND_DESIGN" / "MUSIC" / "codeclassroom_documentary_score.wav"
DEMO_DIR = STUDIO / "FILM" / "PYTHON_DEMOS"
CH_OUT = STUDIO / "RENDERS" / "CHAPTERS"
EXPORT_DIR = STUDIO / "EXPORTS"

W, H, FPS = 1920, 1080, 30

# Official CodeClassroom Palette (RGB)
NAVY = (20, 43, 58)
NAVY_DARK = (11, 24, 34)
TEAL = (39, 143, 136)
GOLD = (216, 184, 121)
IVORY = (243, 240, 232)
SLATE = (96, 117, 129)
CORAL = (224, 90, 90)
MINT = (59, 196, 156)


def font(name: str, size: int) -> ImageFont.FreeTypeFont:
    mapping = {
        "display": FONTS / "Montserrat-ExtraBold-Static.ttf",
        "display_bold": FONTS / "Montserrat-Bold-Static.ttf",
        "body": FONTS / "Poppins-Regular.ttf",
        "body_med": FONTS / "Poppins-Medium.ttf",
        "body_semi": FONTS / "Poppins-SemiBold.ttf",
        "body_bold": FONTS / "Poppins-Bold.ttf",
        "mono": FONTS / "JetBrainsMono-Regular.ttf",
        "mono_bold": FONTS / "JetBrainsMono-Bold.ttf",
    }
    return ImageFont.truetype(str(mapping[name]), size)


def ease_out_cubic(x: float) -> float:
    x = max(0.0, min(1.0, x))
    return 1.0 - (1.0 - x) ** 3


def ease_in_out(x: float) -> float:
    x = max(0.0, min(1.0, x))
    return 3 * x * x - 2 * x * x * x


def make_vignette(w=W, h=H, strength=0.45) -> np.ndarray:
    yy, xx = np.ogrid[:h, :w]
    cx, cy = w / 2.0, h / 2.0
    r = np.sqrt(((xx - cx) / cx) ** 2 + ((yy - cy) / cy) ** 2)
    mask = 1.0 - np.clip((r - 0.55) / 0.85, 0.0, 1.0) ** 1.6 * strength
    return mask[:, :, None].astype(np.float32)


VIGNETTE = make_vignette()

# Deterministic ambient dust particles for subtle studio atmosphere
RNG = np.random.default_rng(2027)
PARTICLES = [
    (RNG.uniform(0, W), RNG.uniform(0, H), RNG.uniform(1.2, 3.6), RNG.uniform(6, 18), RNG.uniform(0, 6.28), RNG.random() > 0.35)
    for _ in range(48)
]


def draw_particles(img: Image.Image, t: float, alpha_scale: float = 0.28) -> None:
    overlay = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    d = ImageDraw.Draw(overlay)
    for px, py, rad, speed, phase, is_gold in PARTICLES:
        x = (px + math.sin(t * 0.25 + phase) * 28.0) % W
        y = (py - t * speed) % H
        pulse = 0.5 + 0.5 * math.sin(t * 0.8 + phase)
        a = int(255 * alpha_scale * (0.25 + 0.75 * pulse))
        col = (*GOLD, a) if is_gold else (*TEAL, a)
        d.ellipse([x - rad, y - rad, x + rad, y + rad], fill=col)
    img.alpha_composite(overlay)


def draw_hud(img: Image.Image, ch_idx: int, total_ch: int, ch_title: str, t: float, ch_dur: float) -> None:
    """Subtle documentary chrome: top-left brand tag, chapter title, thin bottom progress bar."""
    ov = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    d = ImageDraw.Draw(ov)

    # Fade in HUD gently after 0.3s
    hud_a = int(210 * ease_out_cubic(min(t / 0.8, 1.0)))
    if ch_idx == total_ch - 1 and t > ch_dur - 4.0:
        hud_a = int(hud_a * max(0.0, (ch_dur - t) / 4.0))

    if hud_a > 5:
        f_k = font("display_bold", 16)
        f_t = font("body_med", 16)
        d.rectangle([58, 40, 62, 66], fill=(*GOLD, hud_a))
        d.text((74, 38), "CODECLASSROOM", font=f_k, fill=(*IVORY, hud_a))
        d.text((74, 57), ch_title, font=f_t, fill=(*SLATE, hud_a))

        # Top-right chapter pill
        pill = f"CH 0{ch_idx + 1} / 0{total_ch}"
        d.text((W - 180, 44), pill, font=f_k, fill=(*GOLD, int(hud_a * 0.9)))

    # Bottom hairline progress bar across whole film
    prog = (ch_idx + min(t / max(ch_dur, 0.01), 1.0)) / total_ch
    d.rectangle([0, H - 5, W, H], fill=(*SLATE, 70))
    d.rectangle([0, H - 5, int(W * prog), H], fill=(*GOLD, 210))
    img.alpha_composite(ov)


def ken_burns(src_rgb: np.ndarray, progress: float, z0=1.0, z1=1.10, dx0=0.0, dx1=0.0, dy0=0.0, dy1=0.0) -> np.ndarray:
    """Smooth sub-pixel eased dolly/pan over a high-res image plate."""
    p = ease_in_out(progress)
    z = z0 + (z1 - z0) * p
    dx = dx0 + (dx1 - dx0) * p
    dy = dy0 + (dy1 - dy0) * p
    sh, sw = src_rgb.shape[:2]
    crop_w, crop_h = sw / z, sh / z
    cx = sw * 0.5 + dx * sw
    cy = sh * 0.5 + dy * sh
    x1 = max(0.0, min(sw - crop_w, cx - crop_w * 0.5))
    y1 = max(0.0, min(sh - crop_h, cy - crop_h * 0.5))
    # Affine warp for buttery sub-pixel interpolation
    m = np.array([
        [W / crop_w, 0, -x1 * (W / crop_w)],
        [0, H / crop_h, -y1 * (H / crop_h)],
    ], dtype=np.float32)
    out = cv2.warpAffine(src_rgb, m, (W, H), flags=cv2.INTER_CUBIC, borderMode=cv2.BORDER_REFLECT)
    out = (out.astype(np.float32) * VIGNETTE).clip(0, 255).astype(np.uint8)
    return out


def find_blender_still(prefix: str) -> np.ndarray | None:
    matches = sorted(BLENDER_STILLS.glob(f"{prefix}*.png"))
    if not matches:
        return None
    img = Image.open(matches[0]).convert("RGB")
    if img.size != (W, H):
        img = img.resize((W, H), Image.Resampling.LANCZOS)
    arr = np.array(img)
    # Gentle edge-preserving denoise to polish CPU Cycles samples
    return cv2.bilateralFilter(arr, d=7, sigmaColor=24, sigmaSpace=24)


def find_manim_mp4(keyword: str) -> Path | None:
    matches = sorted(MANIM_DIR.rglob(f"*{keyword}*.mp4"))
    # Prefer 1080p high quality
    hq = [m for m in matches if "1080p" in str(m)]
    return hq[0] if hq else (matches[0] if matches else None)


def draw_centered_text(d: ImageDraw.ImageDraw, y: int, text: str, fnt, color, alpha=255):
    bbox = d.textbbox((0, 0), text, font=fnt)
    tw = bbox[2] - bbox[0]
    d.text(((W - tw) // 2, y), text, font=fnt, fill=(*color, alpha))


def draw_glass_panel(img: Image.Image, box, fill_col=NAVY_DARK, fill_a=215, border_col=SLATE, border_a=140, radius=18):
    ov = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    d = ImageDraw.Draw(ov)
    d.rounded_rectangle(box, radius=radius, fill=(*fill_col, fill_a), outline=(*border_col, border_a), width=2)
    img.alpha_composite(ov)


def make_gradient_bg() -> np.ndarray:
    yy, xx = np.mgrid[0:H, 0:W]
    nx = (xx - W * 0.5) / (W * 0.65)
    ny = (yy - H * 0.42) / (H * 0.72)
    d = np.clip(np.sqrt(nx * nx + ny * ny), 0.0, 1.0)
    bg = np.zeros((H, W, 3), dtype=np.float32)
    inner = np.array([28, 62, 82], dtype=np.float32)
    outer = np.array([11, 24, 34], dtype=np.float32)
    for c in range(3):
        bg[:, :, c] = inner[c] * (1.0 - d) + outer[c] * d
    # Subtle architectural grid
    bg[::72, :, :] += 5.0
    bg[:, ::72, :] += 5.0
    return bg.clip(0, 255).astype(np.uint8)


GRAD_BG = make_gradient_bg()


def open_ffmpeg_writer(out_mp4: Path):
    out_mp4.parent.mkdir(parents=True, exist_ok=True)
    cmd = [
        "ffmpeg", "-y", "-v", "error",
        "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", str(FPS),
        "-i", "-",
        "-c:v", "libx264", "-preset", "fast", "-crf", "19",
        "-pix_fmt", "yuv420p", "-movflags", "+faststart",
        str(out_mp4),
    ]
    return subprocess.Popen(cmd, stdin=subprocess.PIPE)


def write_frame(proc, img_rgba: Image.Image):
    proc.stdin.write(img_rgba.convert("RGB").tobytes())


def render_beat_overlay(img: Image.Image, beats: list[tuple[float, float, str, str, tuple]], t: float):
    """Display crisp editorial headline + subline synchronized to chapter time `t`."""
    for t0, t1, head, sub, col in beats:
        if t0 <= t <= t1:
            fi = ease_out_cubic(min((t - t0) / 0.55, 1.0))
            fo = ease_out_cubic(min((t1 - t) / 0.45, 1.0))
            a = int(255 * min(fi, fo))
            shift_y = int((1.0 - fi) * 22)
            ov = Image.new("RGBA", (W, H), (0, 0, 0, 0))
            d = ImageDraw.Draw(ov)
            # Soft dark lower-band scrim for effortless readability
            d.rounded_rectangle([140, H - 220 + shift_y, W - 140, H - 64 + shift_y],
                                radius=16, fill=(*NAVY_DARK, int(a * 0.78)),
                                outline=(*col, int(a * 0.55)), width=2)
            draw_centered_text(d, H - 196 + shift_y, head, font("display", 38), col, a)
            if sub:
                draw_centered_text(d, H - 134 + shift_y, sub, font("body_med", 22), IVORY, int(a * 0.94))
            img.alpha_composite(ov)
            break


def read_video_frames_loop(video_path: Path, target_frames: int):
    """Yield exactly `target_frames` RGB numpy frames (1920x1080), smoothly holding final frame."""
    cap = cv2.VideoCapture(str(video_path))
    last = GRAD_BG.copy()
    for i in range(target_frames):
        ret, frame = cap.read()
        if ret:
            rgb = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
            if rgb.shape[1] != W or rgb.shape[0] != H:
                rgb = cv2.resize(rgb, (W, H), interpolation=cv2.INTER_CUBIC)
            last = rgb
        yield last
    cap.release()


def render_sc01_hook(ch_idx: int, total_ch: int, title: str, dur: float, out_mp4: Path):
    """SC01 — Blender 3D night study desk + live tutorial copy/paste -> TypeError reveal."""
    plate = find_blender_still("sc01_desk_intro")
    if plate is None:
        plate = GRAD_BG.copy()

    n_frames = int(round(dur * FPS))
    proc = open_ffmpeg_writer(out_mp4)
    beats = [
        (0.6, 8.0, "EK HONEST SAWAAL", "Code dekha tha... ya sach mein samjha tha?", GOLD),
        (8.4, 18.0, "COPY. PASTE. RUN.", "Tutorial chalta hai... lagta hai coding aa gayi.", TEAL),
        (18.4, 28.0, "1 TINY CHANGE → TypeError", "Ek line badli... aur confidence zero.", CORAL),
        (28.4, dur - 1.2, "PROBLEM CODE MEIN NAHI THI", "Understanding is where real engineering begins.", GOLD),
    ]
    for i in range(n_frames):
        t = i / FPS
        p = i / max(n_frames - 1, 1)
        base = ken_burns(plate, p, z0=1.02, z1=1.16, dx0=-0.02, dx1=0.02, dy0=0.0, dy1=-0.02)
        img = Image.fromarray(base).convert("RGBA")
        draw_particles(img, t, 0.25)

        # Floating subtle code terminal card in middle third during tutorial/error phase
        if 8.5 <= t <= 28.0:
            ca = int(235 * min(ease_out_cubic((t - 8.5) / 0.6), ease_out_cubic((28.0 - t) / 0.6)))
            draw_glass_panel(img, [1040, 210, 1780, 560], fill_col=NAVY_DARK, fill_a=int(ca * 0.90),
                             border_col=CORAL if t > 18.2 else TEAL, border_a=ca, radius=16)
            ov = Image.new("RGBA", (W, H), (0, 0, 0, 0))
            d = ImageDraw.Draw(ov)
            d.text((1076, 238), "● ● ●   learner_demo.py", font=font("mono_bold", 16), fill=(*SLATE, ca))
            d.text((1076, 290), "age = 16", font=font("mono", 26), fill=(*IVORY, ca))
            d.text((1076, 338), 'message = "Age: " + age', font=font("mono", 26),
                   fill=(*(CORAL if t > 18.2 else TEAL), ca))
            d.text((1076, 386), "print(message)", font=font("mono", 26), fill=(*IVORY, ca))
            if t > 18.2:
                d.text((1076, 456), 'TypeError: can only concatenate', font=font("mono_bold", 20), fill=(*CORAL, ca))
                d.text((1076, 488), '  str (not "int") to str', font=font("mono_bold", 20), fill=(*CORAL, ca))
            else:
                d.text((1076, 464), ">>> Copying tutorial code...", font=font("mono", 20), fill=(*MINT, ca))
            img.alpha_composite(ov)

        render_beat_overlay(img, beats, t)
        draw_hud(img, ch_idx, total_ch, title, t, dur)
        write_frame(proc, img)
    proc.stdin.close()
    proc.wait()
    print(f"[OK] Rendered {out_mp4.name} ({dur:.2f}s, {n_frames} frames)")


def render_manim_hybrid_chapter(ch_idx: int, total_ch: int, title: str, dur: float, out_mp4: Path,
                                manim_kw: str, beats: list, plate_prefix: str | None = None):
    """Combines real Manim 1080p animation (scaled smoothly across chapter) + optional Blender plate."""
    mp4 = find_manim_mp4(manim_kw)
    n_frames = int(round(dur * FPS))
    proc = open_ffmpeg_writer(out_mp4)

    if mp4 and mp4.exists():
        # Stretch/sample Manim smoothly across chapter duration using OpenCV index mapping
        cap = cv2.VideoCapture(str(mp4))
        total_src = max(int(cap.get(cv2.CAP_PROP_FRAME_COUNT)), 1)
        src_frames = []
        while True:
            ret, fr = cap.read()
            if not ret:
                break
            src_frames.append(cv2.cvtColor(fr, cv2.COLOR_BGR2RGB))
        cap.release()
        if not src_frames:
            src_frames = [GRAD_BG.copy()]
        for i in range(n_frames):
            t = i / FPS
            # Map chapter progress smoothly through Manim animation, holding end gracefully
            idx = min(int((i / max(n_frames - 1, 1)) * (len(src_frames) - 1) * 1.06), len(src_frames) - 1)
            base = src_frames[idx]
            if base.shape[1] != W or base.shape[0] != H:
                base = cv2.resize(base, (W, H), interpolation=cv2.INTER_CUBIC)
            img = Image.fromarray(base).convert("RGBA")
            draw_particles(img, t, 0.14)
            render_beat_overlay(img, beats, t)
            draw_hud(img, ch_idx, total_ch, title, t, dur)
            write_frame(proc, img)
    else:
        plate = find_blender_still(plate_prefix) if plate_prefix else None
        plate = plate if plate is not None else GRAD_BG.copy()
        for i in range(n_frames):
            t = i / FPS
            base = ken_burns(plate, i / max(n_frames - 1, 1), 1.0, 1.09)
            img = Image.fromarray(base).convert("RGBA")
            draw_particles(img, t, 0.22)
            render_beat_overlay(img, beats, t)
            draw_hud(img, ch_idx, total_ch, title, t, dur)
            write_frame(proc, img)

    proc.stdin.close()
    proc.wait()
    print(f"[OK] Rendered {out_mp4.name} ({dur:.2f}s, {n_frames} frames)")


def render_blender_editorial(ch_idx: int, total_ch: int, title: str, dur: float, out_mp4: Path,
                             plate_prefix: str, beats: list, cards: list[tuple[float, float, str, str, tuple]]):
    plate = find_blender_still(plate_prefix)
    if plate is None:
        plate = GRAD_BG.copy()
    n_frames = int(round(dur * FPS))
    proc = open_ffmpeg_writer(out_mp4)
    for i in range(n_frames):
        t = i / FPS
        p = i / max(n_frames - 1, 1)
        base = ken_burns(plate, p, z0=1.0, z1=1.13, dx0=-0.015, dx1=0.015)
        # Subtle darken for ultra-crisp editorial legibility
        base = (base.astype(np.float32) * 0.72).astype(np.uint8)
        img = Image.fromarray(base).convert("RGBA")
        draw_particles(img, t, 0.30)

        # Center editorial callout cards
        for t0, t1, heading, body, col in cards:
            if t0 <= t <= t1:
                fi = ease_out_cubic(min((t - t0) / 0.55, 1.0))
                fo = ease_out_cubic(min((t1 - t) / 0.45, 1.0))
                a = int(255 * min(fi, fo))
                dy = int((1.0 - fi) * 28)
                draw_glass_panel(img, [290, 290 + dy, W - 290, 620 + dy], fill_col=NAVY_DARK,
                                 fill_a=int(a * 0.84), border_col=col, border_a=int(a * 0.8), radius=22)
                ov = Image.new("RGBA", (W, H), (0, 0, 0, 0))
                d = ImageDraw.Draw(ov)
                d.rectangle([W // 2 - 70, 345 + dy, W // 2 + 70, 351 + dy], fill=(*col, a))
                draw_centered_text(d, 382 + dy, heading, font("display", 52), IVORY, a)
                draw_centered_text(d, 476 + dy, body, font("body_med", 26), col, int(a * 0.96))
                img.alpha_composite(ov)
                break

        render_beat_overlay(img, beats, t)
        draw_hud(img, ch_idx, total_ch, title, t, dur)
        write_frame(proc, img)
    proc.stdin.close()
    proc.wait()
    print(f"[OK] Rendered {out_mp4.name} ({dur:.2f}s, {n_frames} frames)")


def render_sc05_proof(ch_idx: int, total_ch: int, title: str, dur: float, out_mp4: Path):
    """SC05 — Centerpiece: REAL Python 3.12 terminal capture + Manim TypeError memory visual."""
    broken_err = (DEMO_DIR / "broken_stderr.txt").read_text().strip().splitlines()
    fixed_out = (DEMO_DIR / "fixed_stdout.txt").read_text().strip()
    py_ver = (DEMO_DIR / "python_version.txt").read_text().strip()

    # Load Manim TypeError video frames
    manim_mp4 = find_manim_mp4("TypeErrorDemo")
    manim_frames = []
    if manim_mp4 and manim_mp4.exists():
        cap = cv2.VideoCapture(str(manim_mp4))
        while True:
            ret, fr = cap.read()
            if not ret:
                break
            manim_frames.append(cv2.cvtColor(fr, cv2.COLOR_BGR2RGB))
        cap.release()

    n_frames = int(round(dur * FPS))
    proc = open_ffmpeg_writer(out_mp4)

    # Split chapter: 0–22s real broken Python terminal, 22s–(dur-16s) Manim deep dive, last 16s fixed real output!
    t_manim_start = 22.0
    t_fixed_start = max(t_manim_start + 15.0, dur - 18.0)

    for i in range(n_frames):
        t = i / FPS
        if t < t_manim_start or t >= t_fixed_start or not manim_frames:
            img = Image.fromarray(GRAD_BG.copy()).convert("RGBA")
            draw_particles(img, t, 0.2)
            draw_glass_panel(img, [150, 155, W - 150, H - 185], fill_col=(10, 21, 30), fill_a=245,
                             border_col=MINT if t >= t_fixed_start else (CORAL if t > 11.5 else TEAL),
                             border_a=210, radius=18)
            ov = Image.new("RGBA", (W, H), (0, 0, 0, 0))
            d = ImageDraw.Draw(ov)
            d.text((195, 185), f"● ● ●   REAL EXECUTION — {py_ver}", font=font("mono_bold", 19), fill=(*GOLD, 240))
            d.line([(150, 232), (W - 150, 232)], fill=(*SLATE, 130), width=2)

            if t < t_fixed_start:
                # Typing animation of broken code
                lines = [
                    ('1   age = 16', IVORY),
                    ('2   message = "Age: " + age', CORAL if t > 11.5 else TEAL),
                    ('3', SLATE),
                    ('4   print(message)', IVORY),
                ]
                y = 285
                for idx, (ln, col) in enumerate(lines):
                    if t > 1.0 + idx * 1.4:
                        d.text((210, y), ln, font=font("mono_bold", 34), fill=(*col, 255))
                    y += 56
                if t > 11.5:
                    d.text((210, 540), "$ python3 typeerror_broken.py", font=font("mono_bold", 24), fill=(*GOLD, 255))
                    y = 595
                    for bl in broken_err:
                        short = bl.replace(str(DEMO_DIR) + "/", "")
                        for wl in textwrap.wrap(short, width=78):
                            d.text((210, y), wl, font=font("mono", 22), fill=(*CORAL, 255))
                            y += 32
                else:
                    d.text((210, 550), "$ running against live Python 3.12...", font=font("mono", 24), fill=(*SLATE, 220))
            else:
                # Fixed real code & captured output
                lines = [
                    ('1   age = 16', IVORY),
                    ('2   message = "Age: " + str(age)', MINT),
                    ('3', SLATE),
                    ('4   print(message)', IVORY),
                ]
                y = 285
                for ln, col in lines:
                    d.text((210, y), ln, font=font("mono_bold", 34), fill=(*col, 255))
                    y += 56
                d.text((210, 555), "$ python3 typeerror_fixed.py", font=font("mono_bold", 24), fill=(*GOLD, 255))
                d.text((210, 618), fixed_out, font=font("mono_bold", 46), fill=(*MINT, 255))
                d.text((210, 705), "✓ Exit Code 0  —  Verified real Python 3.12.16 output", font=font("body_semi", 24), fill=(*IVORY, 235))
            img.alpha_composite(ov)
        else:
            # Play Manim TypeError memory box animation smoothly!
            mp = (t - t_manim_start) / max(t_fixed_start - t_manim_start, 0.01)
            midx = min(int(mp * (len(manim_frames) - 1)), len(manim_frames) - 1)
            fr = manim_frames[midx]
            if fr.shape[1] != W or fr.shape[0] != H:
                fr = cv2.resize(fr, (W, H), interpolation=cv2.INTER_CUBIC)
            img = Image.fromarray(fr).convert("RGBA")
            draw_particles(img, t, 0.10)

        beats = [
            (0.6, 11.2, "REAL PYTHON 3.12 DEMO", "No fake slides — genuine code execution.", GOLD),
            (11.6, t_manim_start - 0.5, "REAL TRACEBACK CAPTURED", 'TypeError: can only concatenate str (not "int") to str', CORAL),
            (t_fixed_start + 0.5, dur - 1.0, "VERIFIED OUTPUT: Age: 16", "Understand the type system — solve a thousand future bugs.", MINT),
        ]
        render_beat_overlay(img, beats, t)
        draw_hud(img, ch_idx, total_ch, title, t, dur)
        write_frame(proc, img)

    proc.stdin.close()
    proc.wait()
    print(f"[OK] Rendered {out_mp4.name} ({dur:.2f}s, {n_frames} frames)")


def render_sc08_commitment(ch_idx: int, total_ch: int, title: str, dur: float, out_mp4: Path):
    items = [
        ("01", "CLARITY OVER HYPE", "No overnight shortcuts or empty promises."),
        ("02", "REAL ERRORS, REAL CODE", "We show the traceback and teach you to trace it."),
        ("03", "CONCEPTS BEFORE SHORTCUTS", "Mental models that outlast every new framework."),
        ("04", "LEARNERS FIRST, ALWAYS", "Paced for genuine confidence, not speed."),
    ]
    n_frames = int(round(dur * FPS))
    proc = open_ffmpeg_writer(out_mp4)
    for i in range(n_frames):
        t = i / FPS
        img = Image.fromarray(GRAD_BG.copy()).convert("RGBA")
        draw_particles(img, t, 0.34)
        ov = Image.new("RGBA", (W, H), (0, 0, 0, 0))
        d = ImageDraw.Draw(ov)
        draw_centered_text(d, 130, "OUR COMMITMENT TO LEARNERS", font("display", 32), GOLD, 245)
        d.rectangle([W // 2 - 120, 182, W // 2 + 120, 186], fill=(*GOLD, 220))

        seg = max(dur - 4.0, 1.0) / len(items)
        for idx, (num, head, desc) in enumerate(items):
            appear = 1.2 + idx * seg * 0.78
            if t < appear:
                continue
            fi = ease_out_cubic(min((t - appear) / 0.75, 1.0))
            a = int(255 * fi)
            y = 265 + idx * 160 + int((1.0 - fi) * 20)
            d.rounded_rectangle([260, y, W - 260, y + 122], radius=16,
                                fill=(*NAVY_DARK, int(a * 0.85)),
                                outline=(*(GOLD if idx % 2 == 0 else TEAL), int(a * 0.75)), width=2)
            d.text((310, y + 36), num, font=font("display", 36), fill=(*GOLD, a))
            d.text((405, y + 22), head, font=font("display", 30), fill=(*IVORY, a))
            d.text((405, y + 70), desc, font=font("body_med", 22), fill=(*SLATE, int(a * 0.98)))
        img.alpha_composite(ov)
        draw_hud(img, ch_idx, total_ch, title, t, dur)
        write_frame(proc, img)
    proc.stdin.close()
    proc.wait()
    print(f"[OK] Rendered {out_mp4.name} ({dur:.2f}s, {n_frames} frames)")


def render_sc09_brand_reveal(ch_idx: int, total_ch: int, title: str, dur: float, out_mp4: Path):
    """SC09 — Final iconic reveal of the EXACT unmodified supplied CodeClassroom emblem."""
    emblem = Image.open(LOGO_RGBA).convert("RGBA")
    n_frames = int(round(dur * FPS))
    proc = open_ffmpeg_writer(out_mp4)

    for i in range(n_frames):
        t = i / FPS
        img = Image.fromarray(GRAD_BG.copy()).convert("RGBA")
        draw_particles(img, t, 0.38)

        # Warm golden radial halo bloom behind emblem
        halo = Image.new("RGBA", (W, H), (0, 0, 0, 0))
        hd = ImageDraw.Draw(halo)
        bloom = ease_out_cubic(min(t / 3.2, 1.0))
        hr = int(260 + 80 * bloom)
        hd.ellipse([W // 2 - hr, 390 - hr, W // 2 + hr, 390 + hr], fill=(*GOLD, int(52 * bloom)))
        halo = halo.filter(ImageFilter.GaussianBlur(radius=65))
        img.alpha_composite(halo)

        # Emblem faithful scale-in (strictly 1:1 aspect ratio, zero distortion!)
        ep = ease_out_cubic(min(max((t - 1.2) / 2.2, 0.0), 1.0))
        if ep > 0.01:
            size = int(420 + 60 * ep)
            emb = emblem.resize((size, size), Image.Resampling.LANCZOS)
            # Apply smooth fade-in alpha without touching RGB values
            if ep < 1.0:
                r, g, b, a = emb.split()
                a = a.point(lambda x: int(x * ep))
                emb = Image.merge("RGBA", (r, g, b, a))
            img.alpha_composite(emb, (W // 2 - size // 2, 390 - size // 2))

        # Wordmark + official tagline fade-in
        tp = ease_out_cubic(min(max((t - 3.6) / 1.8, 0.0), 1.0))
        if tp > 0.01:
            ta = int(255 * tp)
            ov = Image.new("RGBA", (W, H), (0, 0, 0, 0))
            d = ImageDraw.Draw(ov)
            draw_centered_text(d, 695, "CODECLASSROOM", font("display", 74), IVORY, ta)
            d.rectangle([W // 2 - 220, 792, W // 2 + 220, 796], fill=(*GOLD, ta))
            draw_centered_text(d, 818, "LEARN BEYOND CLASSROOMS.", font("display_bold", 30), GOLD, ta)
            draw_centered_text(d, 878, "A Modern Education & Skill Development Platform", font("body_med", 22), SLATE, int(ta * 0.92))
            img.alpha_composite(ov)

        # Elegant fade to black at final 2.5 seconds
        if t > dur - 2.5:
            fa = ease_in_out((t - (dur - 2.5)) / 2.5)
            fade = Image.new("RGBA", (W, H), (0, 0, 0, int(255 * fa)))
            img.alpha_composite(fade)

        draw_hud(img, ch_idx, total_ch, title, t, dur)
        write_frame(proc, img)

    proc.stdin.close()
    proc.wait()
    print(f"[OK] Rendered {out_mp4.name} ({dur:.2f}s, {n_frames} frames)")


def format_srt_time(sec: float) -> str:
    ms = int(round((sec - int(sec)) * 1000))
    s = int(sec)
    h, s = divmod(s, 3600)
    m, s = divmod(s, 60)
    return f"{h:02d}:{m:02d}:{s:02d},{ms:03d}"


def build_srt(manifest: dict, out_srt: Path) -> None:
    """Create evenly paced readable SRT subtitle cues aligned to each chapter's actual speech window."""
    idx = 1
    lines = []
    for ch in manifest["chapters"]:
        start = ch["start_sec"] + ch["pre_pad_sec"]
        raw_dur = ch["raw_duration_sec"]
        words = ch["text"].split()
        # Group into readable 10-13 word chunks
        chunks = [" ".join(words[i:i + 11]) for i in range(0, len(words), 11)]
        total_chars = max(sum(len(c) for c in chunks), 1)
        cursor = start
        for c in chunks:
            cdur = raw_dur * (len(c) / total_chars)
            lines.append(f"{idx}\n{format_srt_time(cursor)} --> {format_srt_time(cursor + cdur)}\n{c}\n")
            cursor += cdur
            idx += 1
    out_srt.parent.mkdir(parents=True, exist_ok=True)
    out_srt.write_text("\n".join(lines), encoding="utf-8")
    print(f"[OK] Wrote synchronized SRT subtitles: {out_srt} ({idx - 1} cues)")


def mix_audio(manifest: dict, out_wav: Path) -> None:
    """Mix full narration track + ducked ambient documentary score + chapter booms & key SFX."""
    import soundfile as sf
    SR = 48000
    total_sec = manifest["total_duration_sec"]
    n_total = int(math.ceil(total_sec * SR))
    voice = np.zeros((n_total, 2), dtype=np.float32)

    for ch in manifest["chapters"]:
        data, sr = sf.read(ch["padded_wav_path"], dtype="float32")
        if data.ndim == 1:
            data = np.stack([data, data], axis=1)
        i0 = int(round(ch["start_sec"] * SR))
        i1 = min(i0 + len(data), n_total)
        voice[i0:i1] += data[:i1 - i0]

    # Ambient score (ducked -15 dB under voice)
    score, _ = sf.read(str(MUSIC_WAV), dtype="float32")
    if len(score) < n_total:
        reps = int(math.ceil(n_total / len(score)))
        score = np.tile(score, (reps, 1))
    score = score[:n_total].copy()

    # Smooth envelope ducking based on voice RMS
    v_mono = np.mean(np.abs(voice), axis=1)
    win = int(0.4 * SR)
    kernel = np.ones(win, dtype=np.float32) / win
    v_env = np.convolve(v_mono, kernel, mode="same")
    duck = np.where(v_env > 0.015, 0.14, 0.34).astype(np.float32)
    # Smooth ducking curve
    duck = np.convolve(duck, np.ones(int(0.6 * SR), dtype=np.float32) / int(0.6 * SR), mode="same")
    mix = voice * 0.96 + score * duck[:, None]

    def add_sfx(name: str, at_sec: float, gain: float = 0.25):
        p = SFX_DIR / name
        if not p.exists():
            return
        sfx, _ = sf.read(str(p), dtype="float32")
        if sfx.ndim == 1:
            sfx = np.stack([sfx, sfx], axis=1)
        s0 = int(round(at_sec * SR))
        s1 = min(s0 + len(sfx), n_total)
        if s0 >= 0 and s1 > s0:
            mix[s0:s1] += sfx[:s1 - s0] * gain

    # Chapter booms & whooshes
    for ci, ch in enumerate(manifest["chapters"]):
        if ci == 0:
            add_sfx("chapter_boom.wav", 0.4, 0.22)
            add_sfx("error_chime.wav", 18.2, 0.28)
        else:
            add_sfx("soft_whoosh.wav", max(0.0, ch["start_sec"] - 0.35), 0.18)
            add_sfx("chapter_boom.wav", ch["start_sec"] + 0.1, 0.16)
        if ch["id"] == "ch05_proof":
            add_sfx("error_chime.wav", ch["start_sec"] + 11.5, 0.30)
            add_sfx("success_chime.wav", ch["start_sec"] + max(37.0, ch["padded_duration_sec"] - 18.0), 0.32)
        if ch["id"] == "ch09_reveal":
            add_sfx("golden_resolve.wav", ch["start_sec"] + 2.0, 0.38)

    # Soft peak limit
    peak = np.max(np.abs(mix))
    if peak > 0.89:
        mix *= (0.89 / peak)

    out_wav.parent.mkdir(parents=True, exist_ok=True)
    sf.write(str(out_wav), mix.astype(np.float32), SR, subtype="PCM_16")
    print(f"[OK] Mixed master soundtrack: {out_wav} ({total_sec:.2f}s)")


def main():
    import sys
    args = sys.argv[1:]
    manifest_path = VOICE_DIR / "narration_manifest.json"
    if not manifest_path.exists():
        raise FileNotFoundError(f"Run voice_engine.py first: {manifest_path}")
    manifest = json.loads(manifest_path.read_text())
    chapters = manifest["chapters"]
    total = len(chapters)
    CH_OUT.mkdir(parents=True, exist_ok=True)
    EXPORT_DIR.mkdir(parents=True, exist_ok=True)

    only_assemble = "--assemble" in args
    targets = [a for a in args if not a.startswith("--")]

    rendered_clips = []
    for idx, ch in enumerate(chapters):
        cid, title, dur = ch["id"], ch["title"], ch["padded_duration_sec"]
        out_mp4 = CH_OUT / f"{cid}.mp4"
        rendered_clips.append(out_mp4)
        if only_assemble:
            continue
        if targets and cid not in targets:
            continue
        if out_mp4.exists() and out_mp4.stat().st_size > 200_000 and not targets:
            print(f"[SKIP] Already rendered: {out_mp4.name} ({out_mp4.stat().st_size // 1024} KB)")
            continue
        if cid == "ch01_hook":
            render_sc01_hook(idx, total, title, dur, out_mp4)
        elif cid == "ch02_reality":
            render_manim_hybrid_chapter(
                idx, total, title, dur, out_mp4, "FragileTower",
                [
                    (0.5, 16.0, "RESOURCES EVERYWHERE", "Videos, AI snippets, 30-day promises — still stuck?", GOLD),
                    (dur * 0.45, dur * 0.80, "TYPING ≠ PROGRAMMING", "Real world edge cases demand real mental models.", CORAL),
                    (dur * 0.82, dur - 0.8, "ERROR ≠ FAILURE", "Skipping why it broke — that is the real gap.", MINT),
                ],
                plate_prefix="sc03_learning_hall",
            )
        elif cid == "ch03_why":
            render_blender_editorial(
                idx, total, title, dur, out_mp4, "sc03_learning_hall",
                [
                    (0.6, dur * 0.48, "THE MISSING MIDDLE", "Not superficial shortcuts. Not overwhelming jargon.", TEAL),
                    (dur * 0.50, dur - 1.0, "REASON FIRST. CODE SECOND.", "Built to make you genuinely capable.", GOLD),
                ],
                [
                    (2.5, dur * 0.46, "WHY CODECLASSROOM?", "Learners aren't weak — they need better explanations.", GOLD),
                    (dur * 0.49, dur - 2.0, "CAPABLE, NOT MEMORIZED", "Learn beyond classrooms. Build real logic.", TEAL),
                ],
            )
        elif cid == "ch04_method":
            render_manim_hybrid_chapter(
                idx, total, title, dur, out_mp4, "SixStagesJourney",
                [
                    (0.6, 12.0, "ONE CONNECTED JOURNEY", "Not six isolated slides — a living workflow.", GOLD),
                    (dur * 0.72, dur - 1.0, "DEBUGGING IS NORMAL", "When code breaks, trace the root cause.", MINT),
                ],
            )
        elif cid == "ch05_proof":
            render_sc05_proof(idx, total, title, dur, out_mp4)
        elif cid == "ch06_journey":
            render_manim_hybrid_chapter(
                idx, total, title, dur, out_mp4, "PythonRoadmap",
                [
                    (0.6, 14.0, "FLAGSHIP PROGRAMME: PYTHON", "Learn to think cleanly without syntax noise.", GOLD),
                    (dur * 0.70, dur - 1.0, "BEGINNER → BUILDER", "Every chapter builds directly on the last.", MINT),
                ],
            )
        elif cid == "ch07_beyond":
            render_blender_editorial(
                idx, total, title, dur, out_mp4, "sc07_constellation",
                [
                    (0.6, dur * 0.48, "MORE THAN PYTHON", "Python is the first pillar — not the ceiling.", GOLD),
                    (dur * 0.50, dur - 1.0, "FOUNDATIONS OUTLAST TOOLS", "Data • Web • AI • Core CS • Career Skills", TEAL),
                ],
                [
                    (2.5, dur * 0.48, "BEYOND PYTHON", "Data Science • Web • AI • Problem Solving", TEAL),
                    (dur * 0.52, dur - 2.0, "FUTURE-PROOF THINKING", "Tools evolve. Strong fundamentals stay.", GOLD),
                ],
            )
        elif cid == "ch08_commitment":
            render_sc08_commitment(idx, total, title, dur, out_mp4)
        elif cid == "ch09_reveal":
            render_sc09_brand_reveal(idx, total, title, dur, out_mp4)

    if targets and not only_assemble:
        return

    # Concatenate all chapters losslessly into silent video master
    concat_txt = CH_OUT / "concat_list.txt"
    concat_txt.write_text("\n".join(f"file '{p}'" for p in rendered_clips) + "\n")
    video_master = CH_OUT / "video_master_silent.mp4"
    subprocess.run([
        "ffmpeg", "-y", "-v", "error", "-f", "concat", "-safe", "0",
        "-i", str(concat_txt), "-c", "copy", str(video_master),
    ], check=True)

    # Build synchronized SRT + master audio mix
    final_mp4 = EXPORT_DIR / "CODECLASSROOM_OFFICIAL_BRAND_INTRODUCTION_FILM_FINAL_1080P.mp4"
    final_srt = EXPORT_DIR / "CODECLASSROOM_OFFICIAL_BRAND_INTRODUCTION_FILM_FINAL_1080P.srt"
    build_srt(manifest, final_srt)

    master_wav = STUDIO / "FILM" / "AUDIO" / "MIX" / "master_mix_48k.wav"
    mix_audio(manifest, master_wav)

    # Final broadcast encode: H.264 1080p + AAC stereo 48kHz + loudnorm (-16 LUFS) + embedded mov_text subtitles + faststart
    print("=== MASTERING FINAL 1080P MP4 ===")
    subprocess.run([
        "ffmpeg", "-y", "-v", "warning",
        "-i", str(video_master),
        "-i", str(master_wav),
        "-i", str(final_srt),
        "-map", "0:v:0", "-map", "1:a:0", "-map", "2:s:0",
        "-c:v", "libx264", "-preset", "medium", "-crf", "18", "-pix_fmt", "yuv420p",
        "-af", "loudnorm=I=-16:TP=-1.5:LRA=11",
        "-c:a", "aac", "-b:a", "192k", "-ar", "48000", "-ac", "2",
        "-c:s", "mov_text", "-metadata:s:s:0", "language=hin",
        "-movflags", "+faststart",
        "-shortest",
        str(final_mp4),
    ], check=True)
    print(f"\n=== FINAL FILM EXPORTED: {final_mp4} ({final_mp4.stat().st_size / (1024*1024):.1f} MB) ===")


if __name__ == "__main__":
    main()
