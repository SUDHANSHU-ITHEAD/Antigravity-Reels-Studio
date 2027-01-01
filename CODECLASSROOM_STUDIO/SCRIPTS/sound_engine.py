#!/usr/bin/env python3
"""Generate original CodeClassroom ambient documentary score and bespoke SFX library.

Uses pure mathematical synthesis (NumPy/SciPy) so every single audio asset is
100% original, royalty-free, and legally reusable for CodeClassroom.
"""
from pathlib import Path
import numpy as np
import soundfile as sf
from scipy.signal import butter, sosfilt

STUDIO = Path(__file__).resolve().parent.parent
SFX_DIR = STUDIO / "PRODUCTION_PACKS" / "SOUND_DESIGN" / "SFX"
MUSIC_DIR = STUDIO / "PRODUCTION_PACKS" / "SOUND_DESIGN" / "MUSIC"
SR = 48000


def lowpass(sig: np.ndarray, cutoff: float, order: int = 4) -> np.ndarray:
    sos = butter(order, cutoff, btype="low", fs=SR, output="sos")
    return sosfilt(sos, sig, axis=0)


def highpass(sig: np.ndarray, cutoff: float, order: int = 3) -> np.ndarray:
    sos = butter(order, cutoff, btype="high", fs=SR, output="sos")
    return sosfilt(sos, sig, axis=0)


def normalize(sig: np.ndarray, peak: float = 0.85) -> np.ndarray:
    m = np.max(np.abs(sig))
    return sig * (peak / m) if m > 1e-9 else sig


def save_stereo(path: Path, data: np.ndarray) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    if data.ndim == 1:
        data = np.stack([data, data], axis=1)
    sf.write(str(path), data.astype(np.float32), SR, subtype="PCM_16")


def build_sfx_library() -> None:
    rng = np.random.default_rng(42)

    # 1. Soft mechanical keyboard tap
    n = int(0.065 * SR)
    t = np.arange(n) / SR
    click = np.sin(2 * np.pi * 1650 * t) * np.exp(-t * 140) * 0.45
    thump = np.sin(2 * np.pi * 190 * t) * np.exp(-t * 85) * 0.6
    noise = rng.normal(0, 1, n) * np.exp(-t * 180) * 0.25
    key = normalize(lowpass(click + thump + noise, 4200), 0.7)
    save_stereo(SFX_DIR / "keyboard_tap.wav", key)

    # 2. UI soft click
    n = int(0.09 * SR)
    t = np.arange(n) / SR
    ui = (np.sin(2 * np.pi * 920 * t) + 0.35 * np.sin(2 * np.pi * 1840 * t)) * np.exp(-t * 55)
    save_stereo(SFX_DIR / "ui_click.wav", normalize(ui, 0.5))

    # 3. Soft cinematic whoosh
    n = int(0.75 * SR)
    t = np.arange(n) / SR
    env = np.sin(np.pi * t / 0.75) ** 2.2
    raw_l = rng.normal(0, 1, n)
    raw_r = rng.normal(0, 1, n)
    whoosh_l = lowpass(highpass(raw_l, 180), 1400) * env
    whoosh_r = lowpass(highpass(raw_r, 220), 1650) * env
    save_stereo(SFX_DIR / "soft_whoosh.wav", normalize(np.stack([whoosh_l, whoosh_r], axis=1), 0.55))

    # 4. Chapter low boom / pulse
    n = int(1.6 * SR)
    t = np.arange(n) / SR
    freq = 92 * np.exp(-t * 1.4) + 38
    phase = 2 * np.pi * np.cumsum(freq) / SR
    boom = np.sin(phase) * np.exp(-t * 2.2)
    warm = np.sin(2 * np.pi * 146.83 * t) * np.exp(-t * 3.1) * 0.18
    save_stereo(SFX_DIR / "chapter_boom.wav", normalize(lowpass(boom + warm, 480), 0.78))

    # 5. Subtle TypeError alert chime (minor second tension, NOT harsh buzzer)
    n = int(0.85 * SR)
    t = np.arange(n) / SR
    err = (
        np.sin(2 * np.pi * 293.66 * t) * 0.55
        + np.sin(2 * np.pi * 311.13 * t) * 0.45
        + np.sin(2 * np.pi * 146.83 * t) * 0.3
    ) * np.exp(-t * 4.2)
    save_stereo(SFX_DIR / "error_chime.wav", normalize(lowpass(err, 2400), 0.65))

    # 6. Execution success mint chime (warm major 9th)
    n = int(1.3 * SR)
    t = np.arange(n) / SR
    notes = [293.66, 369.99, 440.00, 659.25]  # D major 9
    suc = np.zeros(n)
    for idx, f in enumerate(notes):
        delay = int(idx * 0.055 * SR)
        tt = np.arange(n - delay) / SR
        suc[delay:] += np.sin(2 * np.pi * f * tt) * np.exp(-tt * 2.9) * (0.38 if idx == 0 else 0.25)
    save_stereo(SFX_DIR / "success_chime.wav", normalize(suc, 0.72))

    # 7. Brand reveal golden resolve chord
    n = int(4.5 * SR)
    t = np.arange(n) / SR
    env = np.minimum(t / 0.6, 1.0) * np.exp(-np.maximum(t - 0.8, 0) * 0.75)
    freqs = [146.83, 220.00, 293.66, 369.99, 440.00, 587.33]
    l_ch = np.zeros(n)
    r_ch = np.zeros(n)
    for i, f in enumerate(freqs):
        det = 0.002 * (i % 3 - 1)
        l_ch += np.sin(2 * np.pi * f * (1 - det) * t) * (1.0 / (i * 0.45 + 1.0))
        r_ch += np.sin(2 * np.pi * f * (1 + det) * t) * (1.0 / (i * 0.45 + 1.0))
    chord = lowpass(np.stack([l_ch * env, r_ch * env], axis=1), 3200)
    save_stereo(SFX_DIR / "golden_resolve.wav", normalize(chord, 0.8))
    print(f"[OK] Generated 7 bespoke SFX assets in {SFX_DIR}")


def build_ambient_score(duration_sec: float = 610.0) -> Path:
    """Compose a calm, evolving 10+ minute documentary ambient bed in D minor / F major."""
    n = int(duration_sec * SR)
    t = np.arange(n, dtype=np.float32) / SR
    out_l = np.zeros(n, dtype=np.float32)
    out_r = np.zeros(n, dtype=np.float32)

    # Chord progression: Dm9 -> Bbmaj7 -> Fmaj7 -> C6 (12s per chord = 48s loop)
    chords = [
        [146.83, 220.00, 261.63, 329.63],  # Dm7/9
        [116.54, 174.61, 220.00, 293.66],  # Bbmaj7
        [174.61, 220.00, 261.63, 329.63],  # Fmaj7
        [130.81, 196.00, 246.94, 293.66],  # Cmaj9-ish open
    ]
    chord_len = 12.0
    total_chords = int(np.ceil(duration_sec / chord_len))

    for ci in range(total_chords):
        start_s = ci * chord_len
        end_s = min(start_s + chord_len + 2.5, duration_sec)
        i0, i1 = int(start_s * SR), int(end_s * SR)
        seg_n = i1 - i0
        if seg_n <= 0:
            continue
        tt = np.arange(seg_n, dtype=np.float32) / SR
        seg_dur = seg_n / SR

        # Smooth crossfade pad envelope
        fade_in = np.minimum(tt / 2.8, 1.0)
        fade_out = np.minimum((seg_dur - tt) / 3.0, 1.0)
        env = np.clip(fade_in * fade_out, 0.0, 1.0)

        # Gentle emotional arc: quieter intro, fuller middle, soaring resolve
        prog = start_s / duration_sec
        arc = 0.55 + 0.35 * np.sin(np.pi * np.clip(prog, 0, 1)) ** 0.8

        pad_l = np.zeros(seg_n, dtype=np.float32)
        pad_r = np.zeros(seg_n, dtype=np.float32)
        freqs = chords[ci % len(chords)]

        for k, f in enumerate(freqs):
            wob = 1.0 + 0.0018 * np.sin(2 * np.pi * (0.11 + 0.04 * k) * tt)
            det_l = 0.9985 if k % 2 == 0 else 1.0012
            det_r = 1.0015 if k % 2 == 0 else 0.9988
            gain = 0.24 / (1.0 + 0.28 * k)
            pad_l += np.sin(2 * np.pi * f * det_l * wob * tt) * gain
            pad_r += np.sin(2 * np.pi * f * det_r * wob * tt) * gain
            # Subtle octave warmth
            pad_l += np.sin(2 * np.pi * (f * 0.5) * tt) * (0.09 if k == 0 else 0.02)
            pad_r += np.sin(2 * np.pi * (f * 0.5) * tt) * (0.09 if k == 0 else 0.02)

        # Gentle felt-marimba pulse every 1.5s during mid film
        if 0.08 < prog < 0.92:
            for step in range(8):
                pt = step * 1.5 + 0.3
                if pt + 1.4 >= seg_dur:
                    break
                p0 = int(pt * SR)
                pl = int(1.4 * SR)
                ptt = np.arange(pl, dtype=np.float32) / SR
                pf = freqs[step % len(freqs)] * 2.0
                p_env = np.exp(-ptt * 3.8) * np.minimum(ptt / 0.015, 1.0)
                tone = (np.sin(2 * np.pi * pf * ptt) + 0.15 * np.sin(4 * np.pi * pf * ptt)) * p_env * 0.085
                pan = 0.35 if step % 2 == 0 else 0.65
                pad_l[p0:p0 + pl] += tone * (1.0 - pan)
                pad_r[p0:p0 + pl] += tone * pan

        out_l[i0:i1] += pad_l * env * arc
        out_r[i0:i1] += pad_r * env * arc

    # Warm analog lowpass smoothing
    mix = np.stack([out_l, out_r], axis=1)
    mix = lowpass(mix, 2100, order=3)

    # Global 2s fade-in and 4s fade-out
    fi = np.minimum(t / 2.2, 1.0)
    fo = np.minimum((duration_sec - t) / 4.2, 1.0)
    global_env = np.clip(fi * fo, 0.0, 1.0)[:, None]
    mix = normalize(mix * global_env, 0.72)

    out_path = MUSIC_DIR / "codeclassroom_documentary_score.wav"
    save_stereo(out_path, mix)
    print(f"[OK] Composed original ambient score: {out_path} ({duration_sec:.1f}s)")
    return out_path


if __name__ == "__main__":
    build_sfx_library()
    build_ambient_score(610.0)
