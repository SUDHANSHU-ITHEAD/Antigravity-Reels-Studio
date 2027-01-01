#!/usr/bin/env python3
"""CodeClassroom v2 — Hollywood Cinematic Orchestral Score & Trailer SFX Engine.

Uses NumPy/SciPy synthesis + Spotify Pedalboard (C++ Reverb, Chorus, Compressor,
Distortion, Limiter) to produce a 100% original, copyright-free, Avengers-style
hybrid orchestral trailer soundtrack tailored to the 9-chapter film arc.
"""
import math
from pathlib import Path
import numpy as np
import soundfile as sf
from scipy.signal import butter, sosfilt
from pedalboard import Pedalboard, Reverb, Compressor, Limiter, Chorus, HighpassFilter, LowpassFilter

STUDIO = Path(__file__).resolve().parent.parent
MUSIC_OUT = STUDIO / "PRODUCTION_PACKS" / "SOUND_DESIGN" / "MUSIC" / "codeclassroom_hollywood_score_v2.wav"
SFX_DIR = STUDIO / "PRODUCTION_PACKS" / "SOUND_DESIGN" / "SFX_V2"
SR = 48000


def lp(sig: np.ndarray, cutoff: float, order: int = 4) -> np.ndarray:
    sos = butter(order, cutoff, btype="low", fs=SR, output="sos")
    return sosfilt(sos, sig, axis=0)


def hp(sig: np.ndarray, cutoff: float, order: int = 3) -> np.ndarray:
    sos = butter(order, cutoff, btype="high", fs=SR, output="sos")
    return sosfilt(sos, sig, axis=0)


def norm(sig: np.ndarray, peak: float = 0.88) -> np.ndarray:
    m = float(np.max(np.abs(sig)))
    return sig * (peak / m) if m > 1e-8 else sig


def save_stereo(path: Path, data: np.ndarray) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    if data.ndim == 1:
        data = np.stack([data, data], axis=1)
    sf.write(str(path), data.astype(np.float32), SR, subtype="PCM_16")


def saw_wave(freq_arr: np.ndarray) -> np.ndarray:
    phase = np.cumsum(freq_arr) / SR
    return 2.0 * (phase - np.floor(phase + 0.5))


def make_braam(dur: float = 3.2, root_hz: float = 55.0) -> np.ndarray:
    """Deep theatrical Hans-Zimmer-style brass/sub BRAAM hit."""
    n = int(dur * SR)
    t = np.arange(n, dtype=np.float32) / SR
    env = np.minimum(t / 0.08, 1.0) * np.exp(-t * 0.95)
    # Slight pitch drop for weight
    pitch = root_hz * (1.0 + 0.04 * np.exp(-t * 5.0))
    l_ch = np.zeros(n, dtype=np.float32)
    r_ch = np.zeros(n, dtype=np.float32)
    for det in (-0.012, -0.005, 0.0, 0.006, 0.013):
        l_ch += saw_wave(pitch * (1.0 + det)) * 0.16
        r_ch += saw_wave(pitch * (1.0 - det)) * 0.16
    # Sub sine foundation
    sub = np.sin(2 * np.pi * np.cumsum(pitch * 0.5) / SR) * 0.55
    l_ch += sub
    r_ch += sub
    # Soft warm saturation
    stereo = np.tanh(np.stack([l_ch, r_ch], axis=1) * 1.9) * env[:, None]
    # Sweeping brass filter opening then darkening
    stereo = lp(stereo, 680.0, order=4)
    return norm(stereo, 0.9)


def make_taiko_hit(dur: float = 1.1, freq0: float = 135.0, freq1: float = 42.0) -> np.ndarray:
    rng = np.random.default_rng(7)
    n = int(dur * SR)
    t = np.arange(n, dtype=np.float32) / SR
    freq = freq1 + (freq0 - freq1) * np.exp(-t * 14.0)
    body = np.sin(2 * np.pi * np.cumsum(freq) / SR) * np.exp(-t * 4.2)
    snap = lp(rng.normal(0, 1, n).astype(np.float32), 2200) * np.exp(-t * 36.0) * 0.35
    return norm(body + snap, 0.85)


def make_riser(dur: float = 3.5) -> np.ndarray:
    rng = np.random.default_rng(99)
    n = int(dur * SR)
    t = np.arange(n, dtype=np.float32) / SR
    prog = t / dur
    env = (prog ** 2.4) * np.minimum((dur - t) / 0.06, 1.0)
    freq = 90.0 * (2.0 ** (prog * 3.1))
    tone = np.sin(2 * np.pi * np.cumsum(freq) / SR) * 0.35
    noise_l = lp(hp(rng.normal(0, 1, n).astype(np.float32), 300), 4200) * 0.4
    noise_r = lp(hp(rng.normal(0, 1, n).astype(np.float32), 350), 4600) * 0.4
    out = np.stack([(tone + noise_l) * env, (tone + noise_r) * env], axis=1)
    return norm(out, 0.82)


def make_sfx_v2() -> None:
    SFX_DIR.mkdir(parents=True, exist_ok=True)
    reverb_fx = Pedalboard([Reverb(room_size=0.82, damping=0.45, wet_level=0.42, dry_level=0.72)])

    braam = reverb_fx(make_braam(3.4, 55.0).T, SR).T
    save_stereo(SFX_DIR / "braam_impact.wav", norm(braam, 0.9))

    riser = reverb_fx(make_riser(3.2).T, SR).T
    save_stereo(SFX_DIR / "trailer_riser.wav", norm(riser, 0.82))

    taiko = make_taiko_hit(1.1)
    save_stereo(SFX_DIR / "taiko_hit.wav", norm(np.stack([taiko, taiko], axis=1), 0.88))

    # Crisp glitch hit for TypeError
    rng = np.random.default_rng(12)
    n = int(0.65 * SR)
    t = np.arange(n, dtype=np.float32) / SR
    buzz = (np.sin(2 * np.pi * 110 * t) + np.sin(2 * np.pi * 116.5 * t)) * np.exp(-t * 5.0)
    stutter = np.where((t * 28).astype(int) % 2 == 0, 1.0, 0.25)
    glitch = buzz * stutter * 0.7 + lp(rng.normal(0, 1, n).astype(np.float32), 3500) * np.exp(-t * 22) * 0.4
    save_stereo(SFX_DIR / "glitch_crash.wav", norm(np.stack([glitch, np.roll(glitch, 120)], axis=1), 0.85))

    # Heroic D-major 9 shockwave resolve chord
    n = int(5.0 * SR)
    t = np.arange(n, dtype=np.float32) / SR
    env = np.minimum(t / 0.12, 1.0) * np.exp(-np.maximum(t - 0.5, 0) * 0.55)
    freqs = [73.42, 146.83, 220.00, 293.66, 369.99, 440.00, 587.33, 659.25]
    l_ch = np.zeros(n, dtype=np.float32)
    r_ch = np.zeros(n, dtype=np.float32)
    for i, f in enumerate(freqs):
        gain = 0.25 / (1.0 + i * 0.22)
        l_ch += (saw_wave(np.full(n, f * 0.997, dtype=np.float32)) * 0.5 + np.sin(2 * np.pi * f * t) * 0.5) * gain
        r_ch += (saw_wave(np.full(n, f * 1.003, dtype=np.float32)) * 0.5 + np.sin(2 * np.pi * f * t) * 0.5) * gain
    hero = lp(np.stack([l_ch * env, r_ch * env], axis=1), 2400)
    hero = reverb_fx(hero.T, SR).T
    save_stereo(SFX_DIR / "heroic_resolve.wav", norm(hero, 0.92))
    print(f"[OK] Generated v2 Hollywood Trailer SFX pack in {SFX_DIR}")


def build_hollywood_score(duration_sec: float = 610.0) -> Path:
    n = int(duration_sec * SR)
    out_l = np.zeros(n, dtype=np.float32)
    out_r = np.zeros(n, dtype=np.float32)

    # Epic progression: Dm -> Bb -> F -> C (8s per chord, high emotional tension!)
    chords = [
        [73.42, 146.83, 220.00, 261.63, 349.23],   # Dm7
        [58.27, 116.54, 174.61, 220.00, 293.66],   # Bbmaj7
        [87.31, 174.61, 220.00, 261.63, 329.63],   # Fmaj7
        [65.41, 130.81, 196.00, 246.94, 329.63],   # Cmaj7
    ]
    chord_len = 8.0
    total_chords = int(math.ceil(duration_sec / chord_len))

    taiko_sample = make_taiko_hit(0.95, 128.0, 44.0)
    pulse_tick_n = int(0.08 * SR)
    tt_tick = np.arange(pulse_tick_n, dtype=np.float32) / SR
    tick_wave = np.sin(2 * np.pi * 1240 * tt_tick) * np.exp(-tt_tick * 95) * 0.16

    for ci in range(total_chords):
        s0 = ci * chord_len
        e0 = min(s0 + chord_len + 1.8, duration_sec)
        i0, i1 = int(s0 * SR), int(e0 * SR)
        seg_n = i1 - i0
        if seg_n <= 0:
            continue
        tt = np.arange(seg_n, dtype=np.float32) / SR
        seg_dur = seg_n / SR
        prog = s0 / duration_sec

        # Cinematic intensity curve: tense open -> driving middle -> soaring finale!
        intensity = 0.48 + 0.45 * (math.sin(math.pi * min(prog * 1.05, 1.0)) ** 0.7)
        if prog > 0.88:
            intensity = 0.82

        fi = np.minimum(tt / 1.4, 1.0)
        fo = np.minimum((seg_dur - tt) / 1.8, 1.0)
        env = np.clip(fi * fo, 0.0, 1.0) * intensity

        freqs = chords[ci % len(chords)]
        sl = np.zeros(seg_n, dtype=np.float32)
        sr_buf = np.zeros(seg_n, dtype=np.float32)

        # Warm detuned orchestral string ensemble
        for k, f in enumerate(freqs):
            vib = 1.0 + 0.0022 * np.sin(2 * np.pi * (4.6 + 0.18 * k) * tt)
            g = 0.22 / (1.0 + 0.30 * k)
            if k == 0:
                # Deep cello/bass pulse
                sl += np.sin(2 * np.pi * f * tt) * 0.34
                sr_buf += np.sin(2 * np.pi * f * tt) * 0.34
            else:
                sl += saw_wave(np.full(seg_n, f * 0.996, dtype=np.float32) * vib) * g
                sr_buf += saw_wave(np.full(seg_n, f * 1.004, dtype=np.float32) * vib) * g

        # Dramatic driving rhythmic string ostinato (Hans Zimmer 8th-note momentum!)
        if 0.06 < prog < 0.95:
            beat_len = 0.5  # 120 BPM epic eighth-note drive
            n_beats = int((chord_len) / beat_len)
            for b in range(n_beats):
                bp = int(b * beat_len * SR)
                bl = min(int(0.42 * SR), seg_n - bp)
                if bl <= 0:
                    break
                btt = np.arange(bl, dtype=np.float32) / SR
                bf = freqs[(b % 3) + 1]
                benv = np.exp(-btt * 7.5) * np.minimum(btt / 0.012, 1.0)
                accent = 1.25 if b % 4 == 0 else (0.95 if b % 2 == 0 else 0.65)
                ost = saw_wave(np.full(bl, bf, dtype=np.float32)) * benv * 0.09 * accent
                sl[bp:bp + bl] += ost * (0.85 if b % 2 == 0 else 1.15)
                sr_buf[bp:bp + bl] += ost * (1.15 if b % 2 == 0 else 0.85)

                # Subtle cinematic clockwork tick
                if bp + pulse_tick_n < seg_n and b % 2 == 0:
                    sl[bp:bp + pulse_tick_n] += tick_wave * 0.35
                    sr_buf[bp:bp + pulse_tick_n] += tick_wave * 0.35

            # Deep taiko downbeats on major phrases
            for b_hit in (0.0, 4.0, 6.0):
                if b_hit == 6.0 and prog < 0.35:
                    continue
                hp0 = i0 + int(b_hit * SR)
                hpl = min(len(taiko_sample), n - hp0)
                if hp0 >= 0 and hpl > 0:
                    g_hit = 0.44 if b_hit == 0.0 else 0.28
                    out_l[hp0:hp0 + hpl] += taiko_sample[:hpl] * g_hit * intensity
                    out_r[hp0:hp0 + hpl] += taiko_sample[:hpl] * g_hit * intensity

        out_l[i0:i1] += sl * env
        out_r[i0:i1] += sr_buf * env

    stereo = np.stack([out_l, out_r], axis=1)
    # Process through Spotify Pedalboard mastering chain for REAL theater acoustics!
    board = Pedalboard([
        HighpassFilter(cutoff_frequency_hz=30.0),
        LowpassFilter(cutoff_frequency_hz=3200.0),
        Chorus(rate_hz=0.45, depth=0.18, mix=0.22),
        Reverb(room_size=0.78, damping=0.48, wet_level=0.34, dry_level=0.76),
        Compressor(threshold_db=-16.0, ratio=3.2, attack_ms=15.0, release_ms=160.0),
        Limiter(threshold_db=-1.2),
    ])
    print("Processing orchestral score through Spotify Pedalboard DSP chain...")
    mastered = board(stereo.T, SR).T

    # Smooth fade-in and fade-out
    t_all = np.arange(n, dtype=np.float32) / SR
    fade = np.clip(np.minimum(t_all / 1.5, 1.0) * np.minimum((duration_sec - t_all) / 3.5, 1.0), 0, 1)[:, None]
    mastered = norm(mastered * fade, 0.85)
    save_stereo(MUSIC_OUT, mastered)
    print(f"[OK] Composed Hollywood v2 orchestral score: {MUSIC_OUT} ({duration_sec:.1f}s)")
    return MUSIC_OUT


if __name__ == "__main__":
    make_sfx_v2()
    build_hollywood_score(610.0)
