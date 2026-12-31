#!/usr/bin/env python3
"""Generate original procedural BGM loops and SFX for browser games.

No network, no third-party samples, and no audio-generation model are used.
The script depends only on the Python standard library. Output is 44.1 kHz,
16-bit stereo WAV plus a small JSON sidecar. Loop boundaries are sample-exact
because note tails are rendered into a circular buffer.

Examples:
    python generate_audio.py list
    python generate_audio.py bgm --preset playground --bars 16 --out assets/audio/bgm_playground.wav
    python generate_audio.py sfx --preset success --out assets/audio/sfx_success.wav
"""
from __future__ import annotations

import argparse
import json
import math
import random
import shutil
import subprocess
import sys
import wave
from array import array
from pathlib import Path
from typing import Any

SAMPLE_RATE = 44100
TWO_PI = 2.0 * math.pi

# ---------------------------------------------------------------- presets

BGM_PRESETS: dict[str, dict[str, Any]] = {
    "playground": {
        "description": "Bright, friendly playground loop: marimba-like lead, soft pad, bass and light shaker/clap.",
        "bpm": 116,
        "bars": 8,
        "key": "C major",
        "chords": [[60, 64, 67], [57, 60, 64], [53, 57, 60], [55, 59, 62]],
        "chord_bars": 2,
        "melody_steps": 8,
        "patterns": [
            [0, 2, 1, 3, 2, None, 4, 3],
            [0, None, 2, 1, 3, 2, 4, None],
            [2, 1, 3, 2, 4, None, 2, 1],
            [1, 2, None, 3, 2, 4, 3, None],
        ],
        "bass": [(0, 0.9, 0), (1.5, 0.5, 0), (2, 0.9, 7), (3, 0.5, 0)],
        "pad_partials": [(1.0, 1.0), (1.004, 0.38)],
        "pad_amp": 0.052,
        "pad_attack": 0.14,
        "pad_release": 0.38,
        "bass_partials": [(1.0, 1.0), (2.0, 0.22)],
        "bass_amp": 0.15,
        "bass_decay": 2.2,
        "lead_partials": [(1.0, 1.0), (2.0, 0.28), (3.0, 0.09)],
        "lead_amp": 0.125,
        "lead_decay": 4.2,
        "lead_dur_factor": 1.65,
        "drums": {
            "kick": [(0, 0.14), (2, 0.14)],
            "clap": [(1, 0.032), (3, 0.032)],
            "hat": [(i * 0.5, 0.028 if i % 2 == 0 else 0.022) for i in range(8)],
        },
        "hat_decay": 55.0,
    },
    "puzzle": {
        "description": "Calm thinking loop: airy pad, sparse bell melody, gentle bass and soft pulse.",
        "bpm": 84,
        "bars": 8,
        "key": "F major / D minor colours",
        "chords": [[53, 57, 60], [50, 53, 57], [58, 62, 65], [48, 52, 55], [53, 57, 60], [55, 59, 62]],
        "chord_bars": 2,
        "melody_steps": 8,
        "patterns": [
            [None, 0, None, 2, None, 1, None, None],
            [0, None, 2, None, 3, None, 2, None],
            [None, 1, None, 2, None, 4, None, None],
            [2, None, 1, None, None, 3, None, 0],
        ],
        "bass": [(0, 2.2, 0), (2.5, 1.2, 7)],
        "pad_partials": [(1.0, 1.0), (1.005, 0.42)],
        "pad_amp": 0.06,
        "pad_attack": 0.3,
        "pad_release": 0.55,
        "bass_partials": [(1.0, 1.0), (2.0, 0.18)],
        "bass_amp": 0.12,
        "bass_decay": 1.0,
        "lead_partials": [(1.0, 1.0), (2.76, 0.34), (5.4, 0.1)],
        "lead_amp": 0.105,
        "lead_decay": 2.8,
        "lead_dur_factor": 2.3,
        "drums": {
            "kick": [(0, 0.09), (2.5, 0.06)],
            "hat": [(0, 0.018), (1, 0.014), (2, 0.018), (3, 0.014)],
        },
        "hat_decay": 70.0,
    },
    "festival": {
        "description": "More energetic stage loop: four-on-the-floor pulse, brighter lead and fuller bass.",
        "bpm": 126,
        "bars": 8,
        "key": "G major",
        "chords": [[55, 59, 62], [52, 55, 59], [48, 52, 55], [50, 54, 57]],
        "chord_bars": 2,
        "melody_steps": 16,
        "patterns": [
            [0, None, 2, 1, 3, None, 2, 4, 3, 2, None, 1, 0, None, 2, 3],
            [1, 2, 3, None, 2, 1, 0, None, 2, 3, 4, None, 2, 1, 3, None],
            [0, 2, None, 3, 2, 4, 3, 2, None, 1, 2, 3, None, 4, 2, 1],
            [2, None, 1, 0, 3, 2, None, 4, 2, 3, 1, None, 0, 2, 3, None],
        ],
        "bass": [(0, 0.45, 0), (0.5, 0.45, 0), (1.5, 0.45, 7), (2, 0.45, 0), (2.5, 0.45, 0), (3.5, 0.45, 7)],
        "pad_partials": [(1.0, 1.0), (1.004, 0.36)],
        "pad_amp": 0.043,
        "pad_attack": 0.1,
        "pad_release": 0.3,
        "bass_partials": [(1.0, 1.0), (2.0, 0.25)],
        "bass_amp": 0.16,
        "bass_decay": 2.8,
        "lead_partials": [(1.0, 1.0), (2.0, 0.30), (4.0, 0.10)],
        "lead_amp": 0.115,
        "lead_decay": 4.8,
        "lead_dur_factor": 1.15,
        "drums": {
            "kick": [(0, 0.19), (1, 0.17), (2, 0.19), (3, 0.17)],
            "clap": [(1, 0.09), (3, 0.09)],
            "hat": [(i * 0.5, 0.033 if i % 2 else 0.038) for i in range(8)],
        },
        "hat_decay": 48.0,
    },
}

SFX_PRESETS: dict[str, str] = {
    "click": "short soft UI click",
    "bounce": "upward sine sweep for landing/bounce",
    "success": "bright C-major bell arpeggio for win/complete",
    "fail": "descending warm phrase for fail/flip",
    "balance": "two-note chime for balance/aligned state",
    "alarm": "two short high beeps for danger/countdown",
}


# ---------------------------------------------------------------- synthesis helpers

def midi_hz(note: float) -> float:
    return 440.0 * (2.0 ** ((note - 69.0) / 12.0))


def pan_gains(pan: float) -> tuple[float, float]:
    p = max(-1.0, min(1.0, pan))
    return math.cos((p + 1.0) * math.pi / 4.0), math.sin((p + 1.0) * math.pi / 4.0)


def add_tone(
    buf: array,
    n_frames: int,
    start_frame: int,
    dur: float,
    freq: float,
    amp: float,
    pan: float,
    partials: list[tuple[float, float]],
    attack: float = 0.01,
    release: float = 0.05,
    decay: float = 0.0,
) -> None:
    """Render a tone into a circular stereo float buffer (tails wrap at the loop)."""
    steps = max(1, int(round(dur * SAMPLE_RATE)))
    left, right = pan_gains(pan)
    sin = math.sin
    exp = math.exp
    w = TWO_PI * freq
    attack = max(0.0005, attack)
    release = max(0.001, release)
    idx = start_frame % n_frames
    for i in range(steps):
        t = i / SAMPLE_RATE
        if t < attack:
            env = t / attack
        elif t > dur - release:
            env = max(0.0, (dur - t) / release)
        else:
            env = 1.0
        if decay:
            env *= exp(-decay * t)
        if env <= 0.0:
            continue
        s = 0.0
        for ratio, pa in partials:
            s += pa * sin(w * ratio * t)
        v = amp * env * s
        p = (idx + i) % n_frames
        buf[2 * p] += v * left
        buf[2 * p + 1] += v * right


def add_sweep(
    buf: array,
    n_frames: int,
    start_frame: int,
    dur: float,
    f_start: float,
    f_end: float,
    amp: float,
    pan: float = 0.0,
    decay: float = 8.0,
    attack: float = 0.004,
    release: float = 0.04,
) -> None:
    """Sine pitch sweep with accumulated phase (used by bounce/impact SFX)."""
    steps = max(1, int(round(dur * SAMPLE_RATE)))
    left, right = pan_gains(pan)
    idx = start_frame % n_frames
    phase = 0.0
    attack = max(0.0005, attack)
    release = max(0.001, release)
    for i in range(steps):
        t = i / SAMPLE_RATE
        u = i / max(1, steps - 1)
        freq = f_start * ((f_end / f_start) ** u)
        phase += TWO_PI * freq / SAMPLE_RATE
        if t < attack:
            env = t / attack
        elif t > dur - release:
            env = max(0.0, (dur - t) / release)
        else:
            env = 1.0
        if decay:
            env *= math.exp(-decay * t)
        v = amp * env * math.sin(phase)
        p = (idx + i) % n_frames
        buf[2 * p] += v * left
        buf[2 * p + 1] += v * right


def add_noise(
    buf: array,
    n_frames: int,
    start_frame: int,
    dur: float,
    amp: float,
    pan: float,
    rng: random.Random,
    decay: float = 20.0,
    highpass: float = 0.0,
    attack: float = 0.002,
    release: float = 0.02,
) -> None:
    """Short noise burst for clap/hat/click transients."""
    steps = max(1, int(round(dur * SAMPLE_RATE)))
    left, right = pan_gains(pan)
    idx = start_frame % n_frames
    prev = 0.0
    attack = max(0.0005, attack)
    release = max(0.001, release)
    for i in range(steps):
        t = i / SAMPLE_RATE
        n = rng.uniform(-1.0, 1.0)
        if highpass:
            n = n - highpass * prev
            prev = n
        if t < attack:
            env = t / attack
        elif t > dur - release:
            env = max(0.0, (dur - t) / release)
        else:
            env = 1.0
        if decay:
            env *= math.exp(-decay * t)
        v = amp * env * n
        p = (idx + i) % n_frames
        buf[2 * p] += v * left
        buf[2 * p + 1] += v * right


def add_kick(buf: array, n_frames: int, start_frame: int, amp: float) -> None:
    dur = 0.26
    steps = int(dur * SAMPLE_RATE)
    idx = start_frame % n_frames
    phase = 0.0
    for i in range(steps):
        t = i / SAMPLE_RATE
        freq = 50.0 + 95.0 * math.exp(-t * 24.0)
        phase += TWO_PI * freq / SAMPLE_RATE
        env = min(1.0, t / 0.002) * math.exp(-t * 12.0) * max(0.0, (dur - t) / 0.03)
        v = amp * env * math.sin(phase)
        p = (idx + i) % n_frames
        buf[2 * p] += v * 0.7071
        buf[2 * p + 1] += v * 0.7071


def add_clap(buf: array, n_frames: int, start_frame: int, amp: float, rng: random.Random) -> None:
    # Two very short noise bursts read as a soft clap/snare without harshness.
    add_noise(buf, n_frames, start_frame, 0.12, amp, -0.08, rng, decay=30.0, highpass=0.75, attack=0.001, release=0.025)
    add_noise(buf, n_frames, start_frame + int(0.014 * SAMPLE_RATE), 0.08, amp * 0.65, 0.08, rng, decay=38.0, highpass=0.65, attack=0.001, release=0.02)
    add_tone(buf, n_frames, start_frame, 0.09, 190.0, amp * 0.45, 0.0, [(1.0, 1.0), (2.0, 0.3)], attack=0.002, release=0.03, decay=28.0)


# ---------------------------------------------------------------- BGM renderer

def render_bgm(preset_name: str, bars_override: int | None, bpm_override: int | None, seed: int) -> tuple[array, dict[str, Any]]:
    preset = BGM_PRESETS[preset_name]
    bpm = int(bpm_override or preset["bpm"])
    bars = int(bars_override or preset["bars"])
    if not (40 <= bpm <= 220):
        raise ValueError("bpm must be between 40 and 220")
    if not (1 <= bars <= 64):
        raise ValueError("bars must be between 1 and 64")
    beat_sec = 60.0 / bpm
    bar_sec = beat_sec * 4.0
    n_frames = int(round(bars * bar_sec * SAMPLE_RATE))
    buf = array("f", [0.0]) * (n_frames * 2)
    rng = random.Random(seed)

    chords = preset["chords"]
    chord_bars = int(preset["chord_bars"])
    steps = int(preset["melody_steps"])
    patterns = preset["patterns"]
    step_beats = 4.0 / steps

    for bar in range(bars):
        bar_start_sec = bar * bar_sec
        bar_start_frame = int(round(bar_start_sec * SAMPLE_RATE))
        chord = chords[(bar // chord_bars) % len(chords)]

        # Warm pad (one chord per bar, tails wrap into the loop start).
        pad_dur = bar_sec * 0.98
        for j, note in enumerate(chord):
            pan = (-0.28, 0.0, 0.28)[j % 3]
            add_tone(
                buf, n_frames, bar_start_frame, pad_dur, midi_hz(note), preset["pad_amp"], pan,
                preset["pad_partials"], attack=preset["pad_attack"], release=preset["pad_release"],
            )

        # Bass line.
        for beat, dur_beats, offset in preset["bass"]:
            start = bar_start_frame + int(round(beat * beat_sec * SAMPLE_RATE))
            dur = max(0.05, dur_beats * beat_sec * 0.94)
            add_tone(
                buf, n_frames, start, dur, midi_hz(chord[0] - 12 + offset),
                preset["bass_amp"], 0.0, preset["bass_partials"],
                attack=0.008, release=0.05, decay=preset["bass_decay"],
            )

        # Consonant lead melody built from chord tones.
        tones = [chord[0] + 12, chord[1] + 12, chord[2] + 12, chord[0] + 24, chord[1] + 24, chord[2] + 24]
        pattern = patterns[bar % len(patterns)]
        for step_index, tone_index in enumerate(pattern):
            if tone_index is None:
                continue
            t_sec = bar_start_sec + step_index * step_beats * beat_sec
            midi_note = tones[tone_index % len(tones)]
            # A small deterministic humanised timing/velocity variation.
            human = rng.uniform(-0.004, 0.004)
            start = max(0, int(round((t_sec + human) * SAMPLE_RATE)))
            dur = max(0.08, step_beats * beat_sec * preset["lead_dur_factor"])
            pan = -0.18 if step_index % 2 == 0 else 0.18
            vel = 0.88 + 0.12 * math.sin((bar + step_index) * 1.7 + seed * 0.3) ** 2
            add_tone(
                buf, n_frames, start, dur, midi_hz(midi_note),
                preset["lead_amp"] * vel, pan, preset["lead_partials"],
                attack=0.004, release=0.035, decay=preset["lead_decay"],
            )

        # Percussion.
        drums = preset["drums"]
        for beat, amp in drums.get("kick", []):
            add_kick(buf, n_frames, bar_start_frame + int(round(beat * beat_sec * SAMPLE_RATE)), amp)
        for beat, amp in drums.get("clap", []):
            add_clap(buf, n_frames, bar_start_frame + int(round(beat * beat_sec * SAMPLE_RATE)), amp, rng)
        for beat, amp in drums.get("hat", []):
            # Slight alternating pan keeps shakers lively but not fatiguing.
            pan = -0.22 if int(round(beat * 2)) % 2 == 0 else 0.22
            add_noise(
                buf, n_frames, bar_start_frame + int(round(beat * beat_sec * SAMPLE_RATE)),
                0.055, amp, pan, rng, decay=preset.get("hat_decay", 55.0),
                highpass=0.82, attack=0.001, release=0.015,
            )

    meta = {
        "type": "bgm_loop",
        "preset": preset_name,
        "description": preset["description"],
        "bpm": bpm,
        "bars": bars,
        "beats_per_bar": 4,
        "beat_seconds": round(beat_sec, 6),
        "bar_seconds": round(bar_sec, 6),
        "duration_seconds": round(n_frames / SAMPLE_RATE, 6),
        "sample_rate": SAMPLE_RATE,
        "channels": 2,
        "bits": 16,
        "loop_start_sample": 0,
        "loop_end_sample": n_frames,
        "key": preset["key"],
        "seed": seed,
        "generated": True,
        "license_spdx": "CC0-1.0",
        "source": "original procedural synthesis by douyin-game-studio/scripts/generate_audio.py",
        "third_party_samples": False,
    }
    return buf, meta


# ---------------------------------------------------------------- SFX renderer

def render_sfx(preset: str, seed: int) -> tuple[array, dict[str, Any]]:
    rng = random.Random(seed)
    bell = [(1.0, 1.0), (2.0, 0.26), (3.0, 0.1)]

    if preset == "click":
        total = 0.16
        n_frames = int(total * SAMPLE_RATE)
        buf = array("f", [0.0]) * (n_frames * 2)
        add_tone(buf, n_frames, 0, 0.08, 760.0, 0.34, 0.0, [(1.0, 1.0), (2.0, 0.2)], attack=0.002, release=0.03, decay=34.0)
        add_noise(buf, n_frames, 0, 0.035, 0.16, 0.0, rng, decay=75.0, highpass=0.65, attack=0.001, release=0.012)
    elif preset == "bounce":
        total = 0.36
        n_frames = int(total * SAMPLE_RATE)
        buf = array("f", [0.0]) * (n_frames * 2)
        add_sweep(buf, n_frames, 0, 0.22, 280.0, 720.0, 0.42, 0.0, decay=11.0, attack=0.003, release=0.04)
        add_tone(buf, n_frames, int(0.03 * SAMPLE_RATE), 0.28, 360.0, 0.16, 0.0, [(1.0, 1.0), (2.0, 0.35)], attack=0.004, release=0.05, decay=10.0)
    elif preset == "success":
        total = 1.15
        n_frames = int(total * SAMPLE_RATE)
        buf = array("f", [0.0]) * (n_frames * 2)
        for i, (note, start, amp) in enumerate([(72, 0.0, 0.24), (76, 0.085, 0.22), (79, 0.17, 0.23), (84, 0.27, 0.25)]):
            add_tone(buf, n_frames, int(start * SAMPLE_RATE), total - start - 0.03, midi_hz(note), amp, (-0.18, 0.18, -0.1, 0.12)[i], bell, attack=0.004, release=0.12, decay=4.0)
        add_tone(buf, n_frames, 0, total - 0.03, midi_hz(60), 0.055, 0.0, [(1.0, 1.0), (2.0, 0.2)], attack=0.05, release=0.25)
    elif preset == "fail":
        total = 0.86
        n_frames = int(total * SAMPLE_RATE)
        buf = array("f", [0.0]) * (n_frames * 2)
        for i, (note, start, dur, amp) in enumerate([(64, 0.0, 0.3, 0.25), (60, 0.17, 0.32, 0.23), (55, 0.35, 0.46, 0.25)]):
            add_tone(buf, n_frames, int(start * SAMPLE_RATE), dur, midi_hz(note), amp, (-0.12, 0.08, 0.0)[i], [(1.0, 1.0), (2.0, 0.32), (3.0, 0.12)], attack=0.008, release=0.09, decay=2.3)
        add_tone(buf, n_frames, int(0.51 * SAMPLE_RATE), 0.3, 65.0, 0.16, 0.0, [(1.0, 1.0), (2.0, 0.25)], attack=0.004, release=0.12, decay=7.0)
    elif preset == "balance":
        total = 0.9
        n_frames = int(total * SAMPLE_RATE)
        buf = array("f", [0.0]) * (n_frames * 2)
        add_tone(buf, n_frames, 0, 0.62, midi_hz(81), 0.22, -0.16, [(1.0, 1.0), (2.76, 0.30), (5.4, 0.08)], attack=0.003, release=0.2, decay=3.3)
        add_tone(buf, n_frames, int(0.135 * SAMPLE_RATE), 0.72, midi_hz(88), 0.23, 0.16, [(1.0, 1.0), (2.76, 0.26), (5.4, 0.07)], attack=0.003, release=0.25, decay=3.0)
        add_tone(buf, n_frames, 0, 0.5, midi_hz(69), 0.055, 0.0, [(1.0, 1.0), (2.0, 0.2)], attack=0.08, release=0.22)
        add_noise(buf, n_frames, int(0.18 * SAMPLE_RATE), 0.25, 0.018, 0.0, rng, decay=16.0, highpass=0.88, attack=0.02, release=0.08)
    elif preset == "alarm":
        total = 0.56
        n_frames = int(total * SAMPLE_RATE)
        buf = array("f", [0.0]) * (n_frames * 2)
        for start in (0.0, 0.24):
            add_tone(buf, n_frames, int(start * SAMPLE_RATE), 0.13, 880.0, 0.25, 0.0, [(1.0, 1.0), (3.0, 0.22), (5.0, 0.08)], attack=0.004, release=0.035, decay=3.0)
        add_tone(buf, n_frames, 0, 0.12, 440.0, 0.09, 0.0, [(1.0, 1.0), (2.0, 0.2)], attack=0.005, release=0.04)
    else:
        raise ValueError(f"unknown sfx preset: {preset}")

    meta = {
        "type": "sfx",
        "preset": preset,
        "description": SFX_PRESETS[preset],
        "duration_seconds": round(n_frames / SAMPLE_RATE, 6),
        "sample_rate": SAMPLE_RATE,
        "channels": 2,
        "bits": 16,
        "seed": seed,
        "generated": True,
        "license_spdx": "CC0-1.0",
        "source": "original procedural synthesis by douyin-game-studio/scripts/generate_audio.py",
        "third_party_samples": False,
    }
    return buf, meta


# ---------------------------------------------------------------- WAV / MP3 output

def normalize(buf: array, target_peak_db: float) -> tuple[float, float]:
    """Peak-normalize in place; return (peak_dbfs, rms_dbfs)."""
    peak = max((abs(v) for v in buf), default=0.0)
    if peak <= 1e-12:
        raise ValueError("generated audio is silent")
    target = 10.0 ** (target_peak_db / 20.0)
    scale = target / peak
    # Use a safe ceiling below full scale to leave headroom for encoders/mixing.
    scale = min(scale, 0.97 / peak)
    total_sq = 0.0
    for i in range(len(buf)):
        v = buf[i] * scale
        buf[i] = v
        total_sq += v * v
    rms = math.sqrt(total_sq / max(1, len(buf)))
    peak_after = max((abs(v) for v in buf), default=0.0)
    peak_db = 20.0 * math.log10(max(1e-12, peak_after))
    rms_db = 20.0 * math.log10(max(1e-12, rms))
    return round(peak_db, 3), round(rms_db, 3)


def write_wav(path: Path, buf: array) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    pcm = array("h", (int(round(max(-1.0, min(1.0, v)) * 32767.0)) for v in buf))
    if sys.byteorder == "big":
        pcm.byteswap()
    with wave.open(str(path), "wb") as wav:
        wav.setnchannels(2)
        wav.setsampwidth(2)
        wav.setframerate(SAMPLE_RATE)
        wav.writeframes(pcm.tobytes())


def try_mp3(wav_path: Path, mp3_path: Path) -> tuple[str | None, str | None]:
    ffmpeg = shutil.which("ffmpeg")
    if not ffmpeg:
        return None, "ffmpeg not found; kept WAV only"
    try:
        proc = subprocess.run(
            [ffmpeg, "-y", "-hide_banner", "-loglevel", "error", "-i", str(wav_path), "-codec:a", "libmp3lame", "-q:a", "4", str(mp3_path)],
            capture_output=True, text=True, timeout=60,
        )
    except (OSError, subprocess.TimeoutExpired) as exc:
        return None, f"ffmpeg conversion failed: {exc}"
    if proc.returncode != 0 or not mp3_path.is_file():
        detail = (proc.stderr or "unknown ffmpeg error").strip().splitlines()[-1] if (proc.stderr or "").strip() else "unknown ffmpeg error"
        return None, f"ffmpeg conversion failed: {detail}"
    return str(mp3_path), None


def resolve_paths(out_arg: str, want_mp3: bool) -> tuple[Path, Path | None]:
    out = Path(out_arg).expanduser()
    if out.suffix.lower() == ".mp3":
        mp3_path = out
        wav_path = out.with_suffix(".wav")
    else:
        wav_path = out if out.suffix.lower() == ".wav" else out.with_suffix(".wav")
        mp3_path = out.with_suffix(".mp3") if want_mp3 else None
    return wav_path, mp3_path


def main_bgm(args: argparse.Namespace) -> int:
    buf, meta = render_bgm(args.preset, args.bars, args.bpm, args.seed)
    peak_db, rms_db = normalize(buf, args.peak_db)
    wav_path, mp3_target = resolve_paths(args.out, args.mp3)
    write_wav(wav_path, buf)
    warnings: list[str] = []
    mp3_path: str | None = None
    if args.mp3 and mp3_target is not None:
        mp3_path, warning = try_mp3(wav_path, mp3_target)
        if warning:
            warnings.append(warning)
    meta.update({
        "wav_path": str(wav_path),
        "mp3_path": mp3_path,
        "bytes_wav": wav_path.stat().st_size,
        "peak_dbfs": peak_db,
        "rms_dbfs": rms_db,
        "warnings": warnings,
    })
    sidecar = wav_path.with_suffix(".loop.json")
    sidecar.write_text(json.dumps(meta, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    meta["sidecar"] = str(sidecar)
    print(json.dumps(meta, ensure_ascii=False, indent=2))
    return 0


def main_sfx(args: argparse.Namespace) -> int:
    buf, meta = render_sfx(args.preset, args.seed)
    peak_db, rms_db = normalize(buf, args.peak_db)
    wav_path, mp3_target = resolve_paths(args.out, args.mp3)
    write_wav(wav_path, buf)
    warnings: list[str] = []
    mp3_path: str | None = None
    if args.mp3 and mp3_target is not None:
        mp3_path, warning = try_mp3(wav_path, mp3_target)
        if warning:
            warnings.append(warning)
    meta.update({
        "wav_path": str(wav_path),
        "mp3_path": mp3_path,
        "bytes_wav": wav_path.stat().st_size,
        "peak_dbfs": peak_db,
        "rms_dbfs": rms_db,
        "warnings": warnings,
    })
    sidecar = wav_path.with_suffix(".sfx.json")
    sidecar.write_text(json.dumps(meta, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    meta["sidecar"] = str(sidecar)
    print(json.dumps(meta, ensure_ascii=False, indent=2))
    return 0


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = parser.add_subparsers(dest="command", required=True)

    sub.add_parser("list", help="list built-in BGM and SFX presets")

    bgm = sub.add_parser("bgm", help="generate an original loopable BGM WAV")
    bgm.add_argument("--preset", choices=sorted(BGM_PRESETS), default="playground")
    bgm.add_argument("--bars", type=int, default=None, help="loop length in bars (overrides preset default; 1..64)")
    bgm.add_argument("--bpm", type=int, default=None, help="tempo override (40..220)")
    bgm.add_argument("--seed", type=int, default=7)
    bgm.add_argument("--peak-db", type=float, default=-3.0, help="target peak in dBFS (default -3)")
    bgm.add_argument("--out", required=True, help="output .wav (or .mp3 with --mp3)")
    bgm.add_argument("--mp3", action="store_true", help="also try converting to MP3 with ffmpeg if available")
    bgm.set_defaults(func=main_bgm)

    sfx = sub.add_parser("sfx", help="generate a one-shot SFX WAV")
    sfx.add_argument("--preset", choices=sorted(SFX_PRESETS), default="click")
    sfx.add_argument("--seed", type=int, default=1)
    sfx.add_argument("--peak-db", type=float, default=-2.0, help="target peak in dBFS (default -2)")
    sfx.add_argument("--out", required=True, help="output .wav (or .mp3 with --mp3)")
    sfx.add_argument("--mp3", action="store_true", help="also try converting to MP3 with ffmpeg if available")
    sfx.set_defaults(func=main_sfx)

    return parser


def main(argv: list[str] | None = None) -> int:
    if hasattr(sys.stdout, "reconfigure"):
        try:
            sys.stdout.reconfigure(encoding="utf-8")
        except Exception:
            pass
    parser = build_parser()
    args = parser.parse_args(argv)
    if args.command == "list":
        print(json.dumps({
            "bgm": {name: {"default_bpm": cfg["bpm"], "default_bars": cfg["bars"], "key": cfg["key"], "description": cfg["description"]} for name, cfg in BGM_PRESETS.items()},
            "sfx": SFX_PRESETS,
            "output": {"sample_rate": SAMPLE_RATE, "channels": 2, "bits": 16, "license_spdx": "CC0-1.0"},
        }, ensure_ascii=False, indent=2))
        return 0
    try:
        return int(args.func(args))
    except ValueError as exc:
        print(f"error: {exc}", file=sys.stderr)
        return 2


if __name__ == "__main__":
    raise SystemExit(main())
