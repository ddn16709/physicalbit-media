#!/usr/bin/env python3
"""Reel 012 - electrons are slower than a snail (electricity 1/3). @physicalbit pixel-art style.

usage: python3 r012_electrons.py OUTDIR [--preview t1,t2,...]
"""
import math, os, random, sys
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import numpy as np
from PIL import Image, ImageDraw
from pbcore import *                                       # noqa: F401,F403

TEMPO = 1.08
VO = prep_vo(os.path.join(HERE, "vo", "012-electrons.mp3"), TEMPO)
# paragraph bounds in the original take (filled from silencedetect), and the scene list
SEG = [(0.00, 3.50), (3.75, 12.85), (13.05, 15.50), (15.85, 25.10), (25.35, 33.05), (33.30, 40.48)]
SCN = [("hook", 0.0, 3.6), ("crawl", 3.6, 12.3), ("guess", 12.3, 17.9), ("push", 17.9, 26.7),
       ("wall", 26.7, 34.1), ("outro", 34.1, 41.0)]
CFG.update(scenes=SCN, steps=["CRAWL", "PUSH", "WALL"], ep="EP.12", vo_file=VO, out_name="012-electrons-v2.mp4",
           vo_segs=[(a / TEMPO, b / TEMPO, SCN[i][1] + 0.1) for i, (a, b) in enumerate(SEG)])

R = random.Random(12)
COPPER = (196, 120, 56)

def dither(img):
    h, w = img.shape[:2]
    th = np.tile(BAYER, (h // 4 + 1, w // 4 + 1))[:h, :w][:, :, None]
    return np.clip(np.floor(img / 10 + th) * 10, 0, 255).astype(np.uint8)

# ---------------------------------------------------------------- backgrounds
STARS = [(R.randint(32, 88), R.randint(124, 200)) for _ in range(14)]

def room_art(on):
    a = np.zeros((AH, AW, 3))
    for y in range(AH):
        a[y] = np.array([34, 28, 62]) * (1 - y / AH) + np.array([58, 46, 92]) * (y / AH)
    if on:
        yy, xx = np.mgrid[0:AH, 0:AW]
        glow = np.clip(1 - np.sqrt((xx - 215) ** 2 + ((yy - 262) * 1.3) ** 2) / 150, 0, 1)[..., None]
        a = a * (1 - glow * 0.6) + np.array([255, 214, 140]) * glow * 0.6
    put(a, 0, 330, AW, AH - 330, (92, 62, 46))
    for x in range(0, AW, 30): put(a, x, 330, 2, AH - 330, (70, 46, 34))
    put(a, 28, 120, 64, 84, (200, 190, 170)); put(a, 32, 124, 56, 76, (14, 16, 40))
    for sx, sy in STARS: put(a, sx, sy, 1, 1, (230, 230, 255))
    put(a, 72, 132, 9, 9, (240, 236, 200))
    put(a, 59, 124, 2, 76, (200, 190, 170))
    put(a, 52, 262, 160, 3, (210, 210, 220))                         # wire along the wall
    put(a, 168, 300, 84, 6, (130, 86, 60)); put(a, 176, 306, 6, 24, (110, 70, 50)); put(a, 238, 306, 6, 24, (110, 70, 50))
    put(a, 211, 270, 8, 30, (60, 54, 70)); put(a, 202, 296, 26, 5, (60, 54, 70))
    shade = (255, 226, 150) if on else (150, 140, 160)
    put(a, 196, 240, 38, 26, shade); put(a, 200, 236, 30, 4, shade)
    put(a, 212, 262, 3, 10, (210, 210, 220))
    return dither(a)

def grid_dark():
    a = gradient([(0, (16, 12, 34)), (1, (30, 20, 52))], AH, AW, step=6).astype(float)
    a[::14, :] = (36, 30, 66); a[:, ::14] = (36, 30, 66)
    return dither(a)

print("precomputing backgrounds (012)...", file=sys.stderr)
ROOM_OFF, ROOM_ON, DARK = up(room_art(False)), up(room_art(True)), up(grid_dark())

def switch(d, on):
    x0, y0 = 150, 900
    box(d, x0, y0, x0 + 64, y0 + 100, border=(220, 220, 230), fill=(240, 240, 245), bw=4)
    d.rectangle([x0 + 24, y0 + (16 if on else 54), x0 + 40, y0 + (46 if on else 84)], fill=(120, 120, 140))

# ---------------------------------------------------------------- wire close-up
TUBE = (60, 700, 1020, 1080)
IONS = [(x, y) for x in range(110, 1000, 70) for y in range(745, 1060, 70)]
ELEC = [(R.uniform(80, 1000), R.uniform(724, 1056), R.uniform(0, 6.28), R.uniform(4, 8)) for _ in range(70)]

def wire_close(d, t, drift_px=0.0, mark=True):
    x0, y0, x1, y1 = TUBE
    d.rectangle([x0, y0, x1, y1], fill=COPPER)
    d.rectangle([x0 + 16, y0 + 16, x1 - 16, y1 - 16], fill=(34, 22, 24))
    for (x, y) in IONS:
        d.rectangle([x - 12, y - 12, x + 12, y + 12], fill=(150, 96, 60))
    for k, (x, y, ph, f) in enumerate(ELEC):
        ex = x + 10 * math.sin(t * f + ph) + drift_px
        ey = y + 10 * math.cos(t * f * 1.3 + ph)
        ex = x0 + 24 + (ex - x0 - 24) % (x1 - x0 - 48)
        d.ellipse([ex - 8, ey - 8, ex + 8, ey + 8], fill=COL["cyan"])
    if mark:
        mx, my = 330 + drift_px + 10 * math.sin(t * 6), 900 + 10 * math.cos(t * 7)
        d.ellipse([mx - 10, my - 10, mx + 10, my + 10], fill=COL["yellow"])
        d.ellipse([mx - 22, my - 22, mx + 22, my + 22], outline=COL["yellow"], width=4)
        for yy in range(720, 1060, 24): d.rectangle([328, yy, 332, yy + 12], fill=COL["yellow"])
        return (mx, my)

def snail(d, x, y, t):
    b = 9
    px = lambda cx, cy, c: d.rectangle([x + cx * b, y + cy * b, x + cx * b + b - 1, y + cy * b + b - 1], fill=c)
    body = (214, 184, 130); shell = (176, 100, 60); dark = (110, 60, 36)
    for cx in range(-2, 12): px(cx, 0, body); px(cx, 1, body)
    for cx in range(9, 12): px(cx, -1, body)
    px(10, -3, body); px(10, -2, body); px(12, -3, body); px(12, -2, body); px(11, -2, body)
    px(10, -4, COL["dark"]); px(12, -4, COL["dark"])
    for cy in range(-7, 0):
        for cx in range(0, 8):
            if (cx - 3.5) ** 2 + (cy + 3.5) ** 2 < 14: px(cx, cy, shell)
    for (cx, cy) in [(3, -4), (4, -4), (4, -3), (3, -2), (2, -3), (2, -5), (5, -5), (5, -2)]: px(cx, cy, dark)

# ---------------------------------------------------------------- frame
def frame(t):
    name, st, sd = scene_at(t)
    once("cut-" + name, t, "whoosh")

    if name in ("hook", "outro"):
        on = (name == "hook" and t > 1.6) or (name == "outro" and st < sd - 0.35)
        if name == "hook" and t > 1.6: once("click", t, "ding")
        img = Image.fromarray((ROOM_ON if on else ROOM_OFF).copy()); d = ImageDraw.Draw(img); d.fontmode = "1"
        switch(d, on)
        hud(d, ("play", "REAL SPEED"), "SERIES 1/3", 1 / 3, t, ep=True, meter_col=COL["yellow"])
        if name == "hook":
            n = typed("title", t, 23, 0.15)
            yb = title_box(d, ["HOW FAST ARE", "ELECTRONS?"], n, hi={"ELECTRONS"})
            if t > 1.0: once("tag", t, "pop"); tag(d, "1 METRE = 9 HOURS.", yb + 18)
            if t > 1.9: once("l1", t, "pop"); label(d, "LIGHT: INSTANT", 560, 760, COL["yellow"], to=(860, 1000))
        else:
            if 0.2 < st < 3.15:
                once("o1", t, "pop"); tag(d, "NEXT: A BIRD ON 11,000 VOLTS", 300)
            elif 3.15 <= st < sd - 0.35:
                once("o2", t, "win"); tag(d, "ENERGY FLIES. ELECTRONS CRAWL.", 300)
        return img

    if name == "crawl":
        img = Image.fromarray(DARK.copy()); d = ImageDraw.Draw(img); d.fontmode = "1"
        hud(d, ("pause", "ZOOM: WIRE"), "DRIFT 0.03 MM/S", 0.05, t, meter_col=COL["cyan"])
        step_header(d, 1, "THE CRAWL", "1 AMP IN COPPER: 0.03 MM/S", 0, st)
        mx, my = wire_close(d, t, drift_px=st * 1.2)
        sx = lerp(80, 760, smooth((st - 6.4) / 2.0))
        if st > 6.3: snail(d, int(sx), 662, t)
        if st > 0.6: once("cu", t, "pop"); label(d, "COPPER ATOMS", 640, 1120, COPPER, to=(670, 1025))
        if st > 2.6: once("el", t, "pop"); label(d, "ONE ELECTRON", 140, 1120, COL["yellow"], to=(int(mx), int(my) + 24))
        if st > 7.0: once("sn", t, "ding"); label(d, "A SNAIL WINS", 600, 560, COL["white"], to=(int(sx) + 60, 640))
        return img

    if name == "guess":
        img = Image.fromarray(ROOM_ON.copy()); d = ImageDraw.Draw(img); d.fontmode = "1"
        switch(d, True)
        ov = Image.new("RGB", (W, H), (6, 8, 24)); img = Image.blend(img, ov, 0.6); d = ImageDraw.Draw(img); d.fontmode = "1"
        hud(d, ("guess", "GUESS!"), "SPEED ??", 0.5, t, meter_col=COL["yellow"])
        gl = ["SO WHY DOES THE LIGHT", "COME ON INSTANTLY?"]
        n = typed("guess", t, sum(map(len, gl)), 0.1, rate=40)
        title_box(d, gl, n, f=F24, hi={"INSTANTLY?"}, minw=720)
        for i in range(3):
            tc = sd - 3.05 + i
            if tc <= st < tc + 1:
                once(f"cd{i}", t, "beep")
                box(d, 492, 430, 588, 526, border=COL["yellow"], bw=4)
                d.text((520, 458), str(3 - i), font=F40, fill=COL["yellow"])
        if st > 1.2:
            once("opts", t, "pop")
            for i, s in enumerate(["A ELECTRONS ARE FAST", "B THE PUSH IS FAST", "C THE BULB WAITS READY"]):
                y0 = 1110 + i * 92
                box(d, 180, y0, 860, y0 + 70, border=COL["white"], bw=3)
                d.text((204, y0 + 23), s, font=F24, fill=COL["white"])
        return img

    if name == "push":
        img = Image.fromarray(DARK.copy()); d = ImageDraw.Draw(img); d.fontmode = "1"
        hud(d, ("pause", "ANSWER: B"), "PUSH 200,000 KM/S", 1.0, t, meter_col=COL["yellow"])
        step_header(d, 2, "THE PUSH", "2/3 OF LIGHT SPEED", 1, st)
        x0, x1, yc = 140, 900, 900
        d.rectangle([x0 - 20, yc - 46, x1 + 20, yc + 46], fill=(200, 200, 215))
        d.rectangle([x0 - 20, yc - 36, x1 + 20, yc + 36], fill=(34, 26, 52))
        nb = 20; sp = (x1 - x0) / (nb - 1)
        period = 1.6; ph = ((st - 0.6) % period) / 0.35 if st > 0.6 else -1
        for i in range(nb):
            hit = 0 <= ph * nb - i < 1.2
            bx = x0 + i * sp + (6 if hit else 0)
            d.ellipse([bx - 18, yc - 18, bx + 18, yc + 18], fill=COL["yellow"] if hit else COL["cyan"])
        lit = 0.95 <= ph <= 3.5
        d.ellipse([x1 + 60, yc - 50, x1 + 140, yc + 30], fill=(255, 230, 140) if lit else (90, 84, 110), outline=COL["dark"], width=4)
        d.rectangle([x1 + 84, yc + 30, x1 + 116, yc + 56], fill=(150, 150, 160))
        if st > 0.6:
            arrow(d, (20, yc), (x0 - 30, yc), COL["yellow"], 1, width=10)
            if int((st - 0.6) / period) != int((st - 0.6 - 1 / FPS) / period) or abs(st - 0.6) < 1 / FPS: ev(t, "pop")
        if st > 1.6: once("pipe", t, "pop"); label(d, "PUSH ONE IN, ONE POPS OUT", 160, 760, COL["white"])
        if st > 5.9:
            once("bars", t, "win")
            box(d, 130, 1100, 900, 1330, border=COL["white"], bw=3)
            d.text((154, 1134), "1 METRE OF WIRE", font=F24, fill=COL["grey"])
            d.text((154, 1194), "THE PUSH", font=F24, fill=COL["yellow"]); d.text((560, 1194), "5 NANOSEC", font=F24, fill=COL["white"])
            d.text((154, 1258), "1 ELECTRON", font=F24, fill=COL["cyan"]); d.text((560, 1258), "9 HOURS", font=F24, fill=COL["white"])
        return img

    if name == "wall":
        img = Image.fromarray(DARK.copy()); d = ImageDraw.Draw(img); d.fontmode = "1"
        hud(d, ("pause", "ZOOM: WALL"), "AC 50-60 HZ", 0.6, t, meter_col=COL["green"])
        step_header(d, 3, "YOUR WALL", "BACK AND FORTH, 50-60x A SECOND", 2, st)
        box(d, 360, 520, 720, 800, border=(220, 220, 230), fill=(240, 240, 245), bw=6)
        d.ellipse([440, 620, 490, 670], fill=(40, 40, 50)); d.ellipse([590, 620, 640, 670], fill=(40, 40, 50))
        box(d, 130, 860, 950, 1080, border=COPPER, bw=12, fill=(34, 22, 24))
        sw = math.sin(2 * math.pi * 0.9 * st)
        for k in range(12):
            ex = 190 + k * 66 + 22 * sw
            d.ellipse([ex - 10, 960, ex + 10, 980], fill=COL["cyan"])
        if st > 0.5:
            d.line([540 - 40, 1040, 540 + 40, 1040], fill=COL["yellow"], width=4)
            arrow(d, (540, 1040), (540 + 44, 1040), COL["yellow"], 1, width=4); arrow(d, (540, 1040), (540 - 44, 1040), COL["yellow"], 1, width=4)
        if 1.0 < st < 3.0: once("noway", t, "bad"); label(d, "THEY GO NOWHERE", 130, 1096, COL["cyan"])
        y0, h = 1260, 70
        pts = [(x, y0 - h * math.sin((x - 130) / 70 - st * 6)) for x in range(130, 951, 8)]
        d.line([(130, y0), (950, y0)], fill=COL["dim"], width=2)
        d.line(pts, fill=COL["green"], width=6)
        if st >= 3.0: once("tiny", t, "pop"); label(d, "SWING: UNDER 0.001 MM", 130, 1096, COL["yellow"])
        return img

if __name__ == "__main__":
    run(frame, sys.argv)
