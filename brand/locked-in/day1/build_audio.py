"""LOCKED IN · Day 1 — audio mix (voices + procedural SFX), then mux.

Usage: python3 build_audio.py VO_DIR SILENT.mp4 OUT.mp4
VO_DIR holds: narrator.mp3 tannoy.mp3 bagley.mp3 barb.mp3 nicky.mp3
"""
import sys, subprocess, numpy as np, wave

SR = 48000
END = 44.0
rng = np.random.default_rng(7)

def load(path):
    raw = subprocess.run(["ffmpeg", "-loglevel", "error", "-i", path, "-f", "f32le", "-ac", "1", "-ar", str(SR), "-"],
                         capture_output=True, check=True).stdout
    return np.frombuffer(raw, np.float32).copy()

def tannoy_fx(x):
    # band-limited, slightly crushed PA speaker
    import scipy.signal as ss
    b, a = ss.butter(4, [450 / (SR / 2), 3200 / (SR / 2)], "band")
    y = ss.lfilter(b, a, x) * 2.2
    y = np.tanh(y * 2.5) / 2.0
    hiss = rng.normal(0, 0.012, len(y))
    return y + hiss

def env(n, a=0.005, r=0.2):
    e = np.ones(n)
    na, nr = int(a * SR), int(r * SR)
    e[:na] = np.linspace(0, 1, na)
    e[-nr:] *= np.linspace(1, 0, nr)
    return e

def lp(x, fc):
    import scipy.signal as ss
    b, a = ss.butter(2, fc / (SR / 2))
    return ss.lfilter(b, a, x)

def hp(x, fc):
    import scipy.signal as ss
    b, a = ss.butter(2, fc / (SR / 2), "high")
    return ss.lfilter(b, a, x)

def t_(n):
    return np.arange(n) / SR

def thump(dur=0.6, f0=55, f1=35):
    n = int(dur * SR); t = t_(n)
    f = np.linspace(f0, f1, n)
    return np.sin(2 * np.pi * np.cumsum(f) / SR) * np.exp(-t * 7)

def slam():
    n = int(1.6 * SR); t = t_(n)
    noise = lp(rng.normal(0, 1, n), 1800) * np.exp(-t * 5)
    ring = sum(np.sin(2 * np.pi * f * t) * np.exp(-t * d) for f, d in [(220, 3), (331, 4), (587, 5), (911, 6)]) * 0.15
    rattle = hp(rng.normal(0, 1, n), 2500) * (np.sin(2 * np.pi * 28 * t) > 0) * np.exp(-t * 3) * 0.25
    x = 0.9 * noise + ring + rattle
    x[: len(thump(1.0))] += 1.4 * thump(1.0, 70, 30)
    return x * 0.55

def glass_bang():
    n = int(0.5 * SR); t = t_(n)
    x = 1.1 * thump(0.5, 95, 60) + 0.25 * lp(rng.normal(0, 1, n), 3000) * np.exp(-t * 30)
    x += 0.06 * np.sin(2 * np.pi * 1800 * t) * np.exp(-t * 18)
    return x * 0.6

def sting():
    n = int(2.6 * SR); t = t_(n)
    fs = [110, 116.5, 155.6, 233, 246.9]
    x = sum(np.sin(2 * np.pi * f * t + rng.uniform(0, 6)) for f in fs) / len(fs)
    e = np.minimum(1, t / 0.05) * np.exp(-t * 1.1)
    hit = 1.2 * thump(0.8, 80, 35)
    x = x * e * 0.7
    x[: len(hit)] += hit
    return x * 0.55

def heartbeat(start, end, bpm0=80, bpm1=110):
    out = []
    t = start
    while t < end:
        bpm = bpm0 + (bpm1 - bpm0) * (t - start) / (end - start)
        out.append((t, 0.9)); out.append((t + 0.22, 0.6))
        t += 60 / bpm
    return out

def whoosh():
    n = int(0.6 * SR); t = t_(n)
    x = rng.normal(0, 1, n)
    x = lp(x, 900) * np.sin(np.pi * t / 0.6) ** 2
    return x * 0.35

def pop():
    n = int(0.12 * SR); t = t_(n)
    return np.sin(2 * np.pi * (600 + 900 * t / 0.12) * t) * np.exp(-t * 40) * 0.35

def buzz(dur):
    n = int(dur * SR); t = t_(n)
    x = np.sign(np.sin(2 * np.pi * 100 * t)) * 0.05 * (np.sin(2 * np.pi * 12 * t) > -0.2)
    return lp(x, 2000)

def crackle(dur):
    n = int(dur * SR)
    x = hp(rng.normal(0, 0.02, n), 1500)
    clicks = (rng.random(n) < 0.0009) * rng.normal(0, 0.6, n)
    return lp(x + clicks, 6000) * 0.6

def drone():
    n = int(END * SR); t = t_(n)
    lfo = 0.6 + 0.4 * np.sin(2 * np.pi * 0.11 * t)
    x = (np.sin(2 * np.pi * 55 * t) + 0.6 * np.sin(2 * np.pi * 82.4 * t) + 0.3 * np.sin(2 * np.pi * 58.3 * t)) * lfo
    x += 0.5 * lp(rng.normal(0, 1, n), 300)
    swell = np.clip((t - 30) / 8, 0, 1) * 0.8 + 1
    fade = np.clip((END - t) / 1.5, 0, 1)
    return x * 0.05 * swell * fade

def main(vo, silent, out):
    import scipy  # noqa
    mix = np.zeros(int((END + 1) * SR))
    def put(x, at, g=1.0):
        i = int(at * SR)
        j = min(len(mix), i + len(x))
        mix[i:j] += g * x[: j - i]

    nar = load(f"{vo}/narrator.mp3")
    # narrator line offsets in the joined file (from vidIQ line timings)
    segs = [(0, 4.4408), (4.4408, 9.0384), (9.0384, 10.9976), (10.9976, 14.3935), (14.3935, 16.9012), (16.9012, 18.7820), (18.7820, 23.8498)]
    nar_at = [0.3, 9.3, 14.1, 24.0, 32.0, 34.9, 37.3]
    for (a, b), at in zip(segs, nar_at):
        put(nar[int(a * SR): int(b * SR)], at, 1.0)
    put(tannoy_fx(load(f"{vo}/tannoy.mp3")), 5.0, 0.9)
    put(load(f"{vo}/bagley.mp3"), 16.6, 1.0)
    put(load(f"{vo}/barb.mp3"), 20.9, 1.05)
    put(load(f"{vo}/nicky.mp3"), 27.8, 1.0)

    put(drone(), 0, 1.0)
    put(slam(), 0.15)
    put(buzz(0.9), 0.0)
    put(buzz(2.0), 7.2, 0.7)
    put(crackle(4.3), 4.9)
    for b in [9.6, 10.15, 10.7, 11.2, 33.5, 34.0]:
        put(glass_bang(), b)
    put(sting(), 14.0)
    for at, g in heartbeat(31.9, 37.2):
        put(thump(0.3, 60, 40), at, 0.55 * g)
    put(thump(0.6, 90, 40), 31.9, 0.5)
    put(thump(0.6, 90, 40), 32.9, 0.5)
    put(whoosh(), 36.9)
    put(pop(), 37.6); put(pop(), 38.4); put(pop(), 39.6)

    mix = mix[: int(END * SR)]
    mix = mix / max(1e-6, np.abs(mix).max()) * 0.9
    pcm = (mix * 32767).astype(np.int16)
    with wave.open("/tmp/day1_mix.wav", "wb") as w:
        w.setnchannels(1); w.setsampwidth(2); w.setframerate(SR); w.writeframes(pcm.tobytes())
    # two-pass loudnorm to -14 LUFS
    r = subprocess.run(["ffmpeg", "-i", "/tmp/day1_mix.wav", "-af", "loudnorm=I=-14:TP=-1.5:LRA=11:print_format=json", "-f", "null", "-"],
                       capture_output=True, text=True).stderr
    import json, re
    m = json.loads(re.findall(r"\{[^{}]*\}", r)[-1])
    af = (f"loudnorm=I=-14:TP=-1.5:LRA=11:measured_I={m['input_i']}:measured_TP={m['input_tp']}:"
          f"measured_LRA={m['input_lra']}:measured_thresh={m['input_thresh']}:offset={m['target_offset']}:linear=true")
    subprocess.run(["ffmpeg", "-loglevel", "error", "-y", "-i", silent, "-i", "/tmp/day1_mix.wav", "-af", af,
                    "-c:v", "copy", "-c:a", "aac", "-b:a", "192k", "-ar", "48000", "-shortest", out], check=True)

if __name__ == "__main__":
    main(*sys.argv[1:4])
