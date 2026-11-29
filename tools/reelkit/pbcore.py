#!/usr/bin/env python3
"""reelkit core: the shared look of @physicalbit reels (HUD, boxes, sound, encode).

usage: python3 render.py OUTDIR [--preview t1,t2,...]
Writes OUTDIR/009-4d-v2.mp4 (1080x1920, 30 fps, AAC audio), or PNG frames
at the given times with --preview.
"""
import math, os, random, subprocess, sys, wave
import numpy as np
from PIL import Image, ImageDraw, ImageFont

HERE = os.path.dirname(os.path.abspath(__file__))
FONT = os.path.join(HERE, "build", "PressStart2P-Regular.ttf")
FONT_URL = "https://raw.githubusercontent.com/google/fonts/main/ofl/pressstart2p/PressStart2P-Regular.ttf"
if not os.path.exists(FONT):                       # Press Start 2P (OFL), fetched once, not committed
    import urllib.request
    os.makedirs(os.path.dirname(FONT), exist_ok=True)
    urllib.request.urlretrieve(FONT_URL, FONT)

def prep_vo(mp3, tempo=1.0):
    """Decode an ElevenLabs take to mono 44.1 kHz WAV, sped up by `tempo`. Cached in build/."""
    out = os.path.join(HERE, "build", os.path.basename(mp3).rsplit(".", 1)[0] + f"_{tempo}.wav")
    if not os.path.exists(out):
        os.makedirs(os.path.dirname(out), exist_ok=True)
        subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", mp3, "-af", f"atempo={tempo}", "-ar", "44100",
                        "-ac", "1", "-c:a", "pcm_s16le", out], check=True)
    return out
W, H, S, FPS = 1080, 1920, 4, 30
AW, AH = W // S, H // S

def fnt(sz): return ImageFont.truetype(FONT, sz)
F48, F40, F32, F24, F16 = fnt(48), fnt(40), fnt(32), fnt(24), fnt(16)

COL = dict(orange=(242, 158, 52), blue=(86, 164, 255), yellow=(255, 212, 64),
           white=(242, 238, 226), grey=(132, 130, 156), dark=(14, 11, 28),
           red=(255, 86, 86), green=(96, 224, 128), pink=(255, 118, 196),
           cyan=(96, 226, 255), dim=(70, 66, 96))


# Per-reel settings, filled in by the reel script before rendering.
CFG = dict(scenes=[], steps=[], ep="EP.00", vo_file=None, vo_segs=[], out_name="reel.mp4")

def scene_at(t):
    sc = CFG["scenes"]
    for name, a, b in sc:
        if a <= t < b: return name, t - a, b - a
    return sc[-1][0], t - sc[-1][1], sc[-1][2] - sc[-1][1]

def dur(): return CFG["scenes"][-1][2]

def clamp(x, a=0.0, b=1.0): return max(a, min(b, x))
def smooth(x): x = clamp(x); return x * x * (3 - 2 * x)
def lerp(a, b, t): return a + (b - a) * t
def lerpc(c1, c2, t): return tuple(int(round(lerp(a, b, t))) for a, b in zip(c1, c2))

EVENTS = []                                   # (time, kind) for the audio pass
def ev(t, kind): EVENTS.append((round(t, 3), kind))

# ---------------------------------------------------------------- art layer
BAYER = (np.array([[0, 8, 2, 10], [12, 4, 14, 6], [3, 11, 1, 9], [15, 7, 13, 5]]) + 0.5) / 16

def gradient(stops, h, w, step=14):
    ys = np.linspace(0, 1, h)
    out = np.zeros((h, w, 3))
    pos = [p for p, _ in stops]
    for c in range(3):
        col = np.interp(ys, pos, [s[1][c] for s in stops])
        out[:, :, c] = col[:, None]
    th = np.tile(BAYER, (h // 4 + 1, w // 4 + 1))[:h, :w][:, :, None]
    return np.clip(np.floor(out / step + th) * step, 0, 255).astype(np.uint8)


def put(a, x, y, w, h, c):
    x0, y0, x1, y1 = max(0, int(x)), max(0, int(y)), min(a.shape[1], int(x + w)), min(a.shape[0], int(y + h))
    if x1 > x0 and y1 > y0: a[y0:y1, x0:x1] = c


def up(a): return np.repeat(np.repeat(a, S, 0), S, 1)

def scale_nn(a, f):
    h, w = a.shape[:2]
    ys = (np.arange(int(h * f)) / f).astype(int); xs = (np.arange(int(w * f)) / f).astype(int)
    return a[ys][:, xs]


# ---------------------------------------------------------------- HUD + text helpers
def text_w(s, f): return int(f.getlength(s))

def box(d, x0, y0, x1, y1, border=COL["white"], fill=COL["dark"], bw=4):
    d.rectangle([x0, y0, x1, y1], fill=border)
    d.rectangle([x0 + bw, y0 + bw, x1 - bw, y1 - bw], fill=fill)

def rich(d, x, y, s, f, base=COL["white"], hi=None, hi_col=COL["yellow"]):
    """Draw s at x,y; words in `hi` get hi_col."""
    hi = set(hi or [])
    cx = x
    for tok in s.split(" "):
        c = hi_col if tok.strip("?.,!") in hi else base
        d.text((cx, y), tok, font=f, fill=c); cx += text_w(tok + " ", f)

def title_box(d, lines, n_chars, hi=(), f=F40, y=250, minw=0):
    """Typewriter title, centered. n_chars = characters revealed so far."""
    lh = f.size + 18
    w = max(max(text_w(l, f) for l in lines) + 56, minw)
    x0 = (W - w) // 2
    box(d, x0, y, x0 + w, y + 30 + lh * len(lines))
    left = n_chars
    for i, l in enumerate(lines):
        shown = l[:max(0, left)]; left -= len(l)
        lx = (W - text_w(l, f)) // 2
        rich(d, lx, y + 24 + i * lh, shown, f, hi=hi)
        if 0 < len(shown) < len(l): break
    return y + 30 + lh * len(lines)

def tag(d, s, y, col=COL["yellow"], f=F24):
    w = text_w(s, f) + 28; x0 = (W - w) // 2
    box(d, x0, y, x0 + w, y + f.size + 22, border=col, bw=3)
    d.text((x0 + 14, y + 12), s, font=f, fill=col)

def label(d, s, x, y, col=COL["white"], to=None, f=F24, fill=COL["dark"]):
    w = text_w(s, f) + 20; h = f.size + 16
    if to:
        ax = x + w // 2 if abs(to[0] - (x + w / 2)) < w / 2 else (x if to[0] < x else x + w)
        ay = y + h if to[1] > y + h else (y if to[1] < y else y + h // 2)
        d.line([ax, ay, to[0], to[1]], fill=col, width=3)
        d.rectangle([to[0] - 4, to[1] - 4, to[0] + 4, to[1] + 4], fill=col)
    box(d, x, y, x + w, y + h, border=col, bw=3, fill=fill)
    d.text((x + 10, y + 8), s, font=f, fill=col)
    return w, h

def hud(d, mode, meter_txt, meter_frac, t, meter_col=None, ep=False):
    kind, txt = mode
    col = {"play": COL["orange"], "pause": COL["blue"], "guess": COL["yellow"]}[kind]
    x, y = 96, 168
    w = text_w(txt, F24) + 58
    box(d, x, y, x + w, y + 46, border=col, bw=3)
    if kind == "play":
        d.polygon([(x + 12, y + 12), (x + 12, y + 34), (x + 28, y + 23)], fill=col)
    else:
        d.rectangle([x + 12, y + 12, x + 16, y + 34], fill=col); d.rectangle([x + 22, y + 12, x + 26, y + 34], fill=col)
    d.text((x + 38, y + 11), txt, font=F24, fill=col)
    for i in range(6):
        on = (int(t * 6) + i) % 6 < 4 if kind != "guess" else True
        d.rectangle([x + 4 + i * 20, y + 54, x + 18 + i * 20, y + 60], fill=col if on else COL["dim"])
    if ep:
        ex = x + w + 18
        box(d, ex, y + 3, ex + 144, y + 43, border=COL["grey"], bw=2)
        d.text((ex + 12, y + 11), CFG["ep"], font=F24, fill=COL["grey"])
    R = 900
    mw = max(text_w(meter_txt, F24) + 28, 250); mx = R - mw
    box(d, mx, y, R, y + 66, border=COL["white"], bw=3)
    d.text((mx + 14, y + 11), meter_txt, font=F24, fill=COL["white"])
    segs = 16; sw = (mw - 28) / segs
    for i in range(segs):
        fr = i / segs
        c = meter_col or (COL["green"] if fr < 0.5 else COL["yellow"] if fr < 0.8 else COL["red"])
        on = fr < meter_frac - 1e-6
        d.rectangle([mx + 14 + i * sw, y + 46, mx + 14 + i * sw + sw - 3, y + 55], fill=c if on else COL["dim"])

def step_header(d, n, word, sub, active, t_in):
    """Numbered header like the account's '1 PUSH' boxes, plus the step chips."""
    w = max(text_w(word, F40) + 140, text_w(sub, F24) + 60, 560); x0 = (W - w) // 2; y = 256
    box(d, x0, y, x0 + w, y + 128)
    nx = x0 + (w - (52 + 18 + text_w(word, F40))) // 2
    d.rectangle([nx, y + 18, nx + 52, y + 70], fill=COL["yellow"])
    d.text((nx + 6, y + 24), str(n), font=F40, fill=COL["dark"])
    d.text((nx + 70, y + 24), word, font=F40, fill=COL["white"])
    shown = sub[:int(max(0, t_in - 0.25) * 45)]
    d.text(((W - text_w(sub, F24)) // 2, y + 84), shown, font=F24, fill=COL["yellow"])
    STEPS = CFG["steps"]
    cw = [text_w(s, F24) + 24 for s in STEPS]; total = sum(cw) + 12 * (len(cw) - 1)
    cx = (W - total) // 2
    for i, s in enumerate(STEPS):
        on = i == active
        box(d, cx, y + 144, cx + cw[i], y + 188, border=COL["yellow"] if on else COL["dim"], bw=2,
            fill=COL["yellow"] if on else COL["dark"])
        d.text((cx + 12, y + 154), s, font=F24, fill=COL["dark"] if on else COL["grey"])
        cx += cw[i] + 12

def arrow(d, p0, p1, col, frac, width=10):
    if frac <= 0: return
    x = lerp(p0[0], p1[0], frac); y = lerp(p0[1], p1[1], frac)
    d.line([p0[0], p0[1], x, y], fill=col, width=width)
    ang = math.atan2(y - p0[1], x - p0[0]); L = 30
    pts = [(x + 6 * math.cos(ang), y + 6 * math.sin(ang)),
           (x - L * math.cos(ang - 0.5), y - L * math.sin(ang - 0.5)),
           (x - L * math.cos(ang + 0.5), y - L * math.sin(ang + 0.5))]
    d.polygon(pts, fill=col)

def clock(d, cx, cy, r, minutes, hand_col=COL["dark"], face=(246, 236, 210), seconds=None, label_txt=None):
    d.ellipse([cx - r - 8, cy - r - 8, cx + r + 8, cy + r + 8], fill=COL["dark"])
    d.ellipse([cx - r, cy - r, cx + r, cy + r], fill=face)
    for i in range(12):
        a = i / 12 * 2 * math.pi; l = 18 if i % 3 == 0 else 9
        x0, y0 = cx + (r - 6) * math.sin(a), cy - (r - 6) * math.cos(a)
        x1, y1 = cx + (r - 6 - l) * math.sin(a), cy - (r - 6 - l) * math.cos(a)
        d.line([x0, y0, x1, y1], fill=COL["dark"], width=6 if i % 3 == 0 else 4)
    if seconds is not None:
        a = seconds / 60 * 2 * math.pi
        d.line([cx, cy, cx + (r - 16) * math.sin(a), cy - (r - 16) * math.cos(a)], fill=COL["red"], width=8)
    else:
        ha = (minutes / 60 % 12) / 12 * 2 * math.pi; ma = (minutes % 60) / 60 * 2 * math.pi
        d.line([cx, cy, cx + r * 0.5 * math.sin(ha), cy - r * 0.5 * math.cos(ha)], fill=hand_col, width=12)
        d.line([cx, cy, cx + r * 0.78 * math.sin(ma), cy - r * 0.78 * math.cos(ma)], fill=hand_col, width=8)
    d.rectangle([cx - 8, cy - 8, cx + 8, cy + 8], fill=COL["dark"])


STATE = {"last_t": None, "typed": {}}

def typed(key, t, n_total, t0, rate=34):
    n = int(clamp((t - t0) * rate, 0, n_total))
    prev = STATE["typed"].get(key, 0)
    if n > prev:
        for _ in range(n - prev): ev(t, "type")
    STATE["typed"][key] = n
    return n

ONCE = set()
def once(key, t, kind):
    if key not in ONCE: ONCE.add(key); ev(t, kind)


# ---------------------------------------------------------------- audio
def synth(path, dur):
    sr = 44100; n = int(dur * sr); out = np.zeros(n); mus = np.zeros(n)
    tt = np.arange(n) / sr
    def note(f): return 440 * 2 ** ((f - 69) / 12)
    # music bed: A minor arpeggio, square + triangle bass
    bpm = 112; beat = 60 / bpm; eighth = beat / 2
    prog = [(57, [69, 72, 76]), (53, [65, 69, 72]), (48, [64, 67, 72]), (55, [62, 67, 71])]
    i = 0; tpos = 0.0
    while tpos < dur:
        bar = int(tpos / (beat * 4)) % 4; bass, ch = prog[bar]
        f = note(ch[i % 3] + (12 if i % 6 == 5 else 0))
        s0 = int(tpos * sr); L = int(eighth * sr * 0.9); seg = np.arange(L) / sr
        if s0 + L < n:
            sq = np.sign(np.sin(2 * np.pi * f * seg)) * 0.5 + 0.5 * np.sign(np.sin(2 * np.pi * f * 2 * seg)) * 0.15
            mus[s0:s0 + L] += 0.045 * sq * np.exp(-seg * 7)
            if i % 4 == 0:
                fb = note(bass - 12); L2 = int(beat * 2 * sr * 0.95); seg2 = np.arange(min(L2, n - s0)) / sr
                tri = 2 * np.abs(2 * ((fb * seg2) % 1) - 1) - 1
                mus[s0:s0 + len(seg2)] += 0.09 * tri * np.minimum(1, np.exp(-(seg2 - 0.6) * 2))
        tpos += eighth; i += 1
    def add(t0, sig):
        s0 = int(t0 * sr)
        if s0 >= n: return
        L = min(len(sig), n - s0); out[s0:s0 + L] += sig[:L]
    def tone(f, d, vol, decay=20, wave="sq"):
        seg = np.arange(int(d * sr)) / sr
        w = np.sign(np.sin(2 * np.pi * f * seg)) if wave == "sq" else np.sin(2 * np.pi * f * seg)
        return vol * w * np.exp(-seg * decay)
    rng = np.random.default_rng(1)
    for (t0, k) in EVENTS:
        if k == "type": add(t0, tone(1250 + rng.integers(-80, 80), 0.025, 0.05, 60))
        elif k == "pop": add(t0, tone(660, 0.06, 0.08, 30) + np.pad(tone(990, 0.05, 0.06, 30), (int(0.03 * sr), 0))[:int(0.06 * sr)])
        elif k == "tick": add(t0, tone(2400, 0.012, 0.06, 200))
        elif k == "beep": add(t0, tone(880, 0.16, 0.12, 6))
        elif k == "ding": add(t0, tone(1320, 0.3, 0.08, 9, "sin") + tone(1980, 0.3, 0.04, 12, "sin"))
        elif k == "bad": add(t0, tone(300, 0.12, 0.08, 10)); add(t0 + 0.13, tone(220, 0.2, 0.08, 8))
        elif k in ("win", "win2"):
            for j, f in enumerate([72, 76, 79, 84] if k == "win" else [79, 84]):
                add(t0 + j * 0.08, tone(note(f), 0.18, 0.08, 10))
        elif k == "whoosh":
            L = int(0.28 * sr); nz = rng.standard_normal(L)
            env = np.sin(np.linspace(0, np.pi, L)) ** 2
            k2 = np.ones(12) / 12; nz = np.convolve(nz, k2, "same")
            add(max(0, t0 - 0.1), 0.18 * nz * env)
    with wave.open(CFG["vo_file"]) as w:
        vsr = w.getframerate(); src = np.frombuffer(w.readframes(w.getnframes()), np.int16).astype(float) / 32768
    assert vsr == sr
    vo = np.zeros(n)
    for a, b, d0 in CFG["vo_segs"]:
        seg = src[int(a * sr):int(b * sr)].copy(); f = int(0.012 * sr)
        seg[:f] *= np.linspace(0, 1, f); seg[-f:] *= np.linspace(1, 0, f)
        s0 = int(d0 * sr); L = min(len(seg), n - s0); vo[s0:s0 + L] += seg[:L]
    env = np.convolve(np.abs(vo), np.ones(int(0.15 * sr)) / int(0.15 * sr), "same")
    env = np.convolve((env > 0.01).astype(float), np.ones(int(0.25 * sr)) / int(0.25 * sr), "same")
    vo *= 0.5 / max(1e-6, np.percentile(np.abs(vo[np.abs(vo) > 0.01]), 99))
    out = mus * (1 - 0.6 * np.clip(env, 0, 1)) + out * 0.7 + vo
    out = out / max(1.0, np.abs(out).max() / 0.98)
    st = np.stack([out, out], 1); pcm = (st * 32000).astype(np.int16)
    with wave.open(path, "wb") as w:
        w.setnchannels(2); w.setsampwidth(2); w.setframerate(sr); w.writeframes(pcm.tobytes())


# ---------------------------------------------------------------- main
def run(frame, argv):
    """argv: OUTDIR [--preview t1,t2,...]"""
    outdir = argv[1]; os.makedirs(outdir, exist_ok=True)
    nf = int(dur() * FPS)
    if "--preview" in argv:
        times = [float(x) for x in argv[argv.index("--preview") + 1].split(",")]
        want = {int(round(x * FPS)) for x in times}
        for i in range(nf):              # every frame runs so stateful scenes stay right
            img = frame(i / FPS)
            if i in want: img.resize((360, 640), Image.NEAREST).save(os.path.join(outdir, f"p_{i / FPS:05.2f}.png"))
        return
    vid = os.path.join(outdir, "video.mp4"); wav = os.path.join(outdir, "audio.wav")
    p = subprocess.Popen(["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}",
                          "-r", str(FPS), "-i", "-", "-c:v", "libx264", "-preset", "medium", "-crf", "17",
                          "-pix_fmt", "yuv420p", vid], stdin=subprocess.PIPE)
    for i in range(nf):
        p.stdin.write(frame(i / FPS).convert("RGB").tobytes())
        if i % 120 == 0: print(f"frame {i}/{nf}", file=sys.stderr)
    p.stdin.close(); p.wait()
    synth(wav, dur())
    final = os.path.join(outdir, CFG["out_name"])
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", vid, "-i", wav, "-c:v", "copy",
                    "-af", "loudnorm=I=-17:TP=-2:LRA=11,alimiter=limit=0.79:level=false,aresample=44100",
                    "-c:a", "aac", "-b:a", "160k", "-ar", "44100", "-shortest", "-movflags", "+faststart", final], check=True)
    print(final)
