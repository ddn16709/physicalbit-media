#!/usr/bin/env python3
"""Reel 011 - why is the sky blue (part 2 of 2). @physicalbit pixel-art style.

usage: python3 r011_sky.py OUTDIR [--preview t1,t2,...]
"""
import math, os, random, sys
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import numpy as np
from PIL import Image, ImageDraw
from pbcore import *                                       # noqa: F401,F403
import r010_sea as sea                                     # shared beach, so part 1 and 2 match

TEMPO = 1.08
VO = prep_vo(os.path.join(HERE, "vo", "011-sky.mp3"), TEMPO)
SEG = [(0.00, 2.20), (2.55, 9.25), (9.58, 17.25), (17.68, 24.65), (24.90, 28.98), (29.40, 33.80), (34.22, 38.48)]
SCN = [("hook", 0.0, 3.0), ("air", 3.0, 9.45), ("scatter", 9.45, 16.8), ("sunset", 16.8, 23.5),
       ("guess", 23.5, 30.55), ("reveal", 30.55, 34.85), ("outro", 34.85, 39.0)]
CFG.update(scenes=SCN, steps=["AIR", "SCATTER", "SUNSET"], ep="EP.11", vo_file=VO, out_name="011-sky-v2.mp4",
           vo_segs=[(a / TEMPO, b / TEMPO, SCN[i][1] + 0.1) for i, (a, b) in enumerate(SEG)])
STATE.clear(); STATE.update({"last_t": None, "typed": {}}); ONCE.clear()

R = random.Random(11)
SPEC = [("V", (170, 110, 255)), ("B", (70, 130, 255)), ("G", (90, 210, 110)),
        ("Y", (246, 222, 70)), ("O", (246, 150, 50)), ("R", (236, 60, 60))]

# ---------------------------------------------------------------- backgrounds
def desert_art():
    a = np.zeros((AH, AW, 3))
    hz = 200
    for y in range(360):
        f = min(1.0, y / hz)
        a[y] = np.array([52, 110, 220]) * (1 - f) + np.array([176, 214, 246]) * f
    yy, xx = np.mgrid[0:AH, 0:AW]
    a[(xx - 60) ** 2 + (yy - 120) ** 2 < 15 ** 2] = (255, 244, 196)
    for k, (base, amp, ph, col) in enumerate([(200, 10, 0.0, (220, 170, 100)), (232, 14, 1.7, (236, 190, 118)),
                                              (276, 18, 3.1, (226, 176, 104)), (330, 22, 0.6, (240, 198, 128))]):
        top = base + amp * np.sin(xx[0] / (38 + 9 * k) + ph)
        for x in range(AW):
            t0 = int(top[x]); a[t0:, x] = col
            a[t0:t0 + 2, x] = np.minimum(255, np.array(col) + 22)
    return sea.dither(a)

def space_grid_art():
    a = gradient([(0, (10, 10, 30)), (1, (26, 18, 52))], AH, AW, step=6).astype(float)
    a[::14, :] = (30, 26, 60); a[:, ::14] = (30, 26, 60)
    for _ in range(90):
        a[R.randint(0, AH - 1), R.randint(0, AW - 1)] = (200, 200, 220)
    return sea.dither(a)

print("precomputing backgrounds (sky)...", file=sys.stderr)
DESERT = up(desert_art()); NIGHT = up(space_grid_art())
MOLS = [(R.randint(220, 860), R.randint(640, 1060)) for _ in range(16)]
SPRAY = [(R.uniform(0, 2 * math.pi), R.uniform(0.6, 1.0)) for _ in range(12)]

def molecule(d, x, y):
    d.ellipse([x - 12, y - 12, x + 12, y + 12], fill=(160, 170, 200)); d.ellipse([x + 6, y - 10, x + 28, y + 12], fill=(140, 150, 186))

def eye(d, x, y):
    d.ellipse([x - 44, y - 26, x + 44, y + 26], fill=COL["white"], outline=COL["dark"], width=4)
    d.ellipse([x - 15, y - 15, x + 15, y + 15], fill=COL["blue"])
    d.rectangle([x - 5, y - 5, x + 5, y + 5], fill=COL["dark"])

# ---------------------------------------------------------------- frame
def frame(t):
    name, st, sd = scene_at(t)
    once("cut-" + name, t, "whoosh")

    if name in ("hook", "outro"):
        img = Image.fromarray(sea.BEACH.copy()); d = ImageDraw.Draw(img); d.fontmode = "1"
        sea.waves(d, t, sea.HORIZON * S + 60)
        hud(d, ("play", "REAL SPEED"), "PART 2/2", 1.0, t, ep=True, meter_col=COL["blue"])
        if name == "hook":
            n = typed("title", t, 19, 0.15)
            yb = title_box(d, ["WHY IS THE", "SKY BLUE?"], n, hi={"SKY", "BLUE"})
            if t > 1.0: once("tag", t, "pop"); tag(d, "IT'S NOT THE SEA.", yb + 18)
            if t > 1.6:
                once("l1", t, "bad"); label(d, "NOT FROM HERE", 560, 930, COL["red"], to=(540, 1000))
        else:
            if 0.2 < st < 1.55:
                once("o1", t, "pop"); tag(d, "PART 1: WATER IS BLUE.", 300)
            elif 1.55 <= st < sd - 0.35:
                once("o2", t, "win"); tag(d, "PART 2: AIR PAINTS THE SKY.", 300)
        return img

    if name == "air":
        img = Image.fromarray(DESERT.copy()); d = ImageDraw.Draw(img); d.fontmode = "1"
        hud(d, ("play", "REAL SPEED"), "SEA: 1,000+ KM", 0.0, t, meter_col=COL["blue"])
        step_header(d, 1, "THE AIR", "BLUE OVER THE SAHARA TOO", 0, st)
        if st > 1.0: once("blue", t, "pop"); label(d, "STILL BLUE", 560, 560, COL["blue"], to=(700, 700))
        if st > 2.5: once("km", t, "ding"); label(d, "1,000+ KM FROM ANY SEA", 150, 1120, COL["yellow"])
        if st > 5.4: once("air", t, "win"); tag(d, "IT'S THE AIR.", 1260)
        return img

    if name == "scatter":
        img = Image.fromarray(NIGHT.copy()); d = ImageDraw.Draw(img); d.fontmode = "1"
        hud(d, ("pause", "ZOOM: AIR"), "BLUE 6x RED" if st > 2.6 else "BLUE ?x RED", 0.85 if st > 2.6 else 0.2, t, meter_col=COL["blue"])
        step_header(d, 2, "SCATTER", "AIR BOUNCES BLUE 6x MORE", 1, st)
        for (x, y) in MOLS: molecule(d, x, y)
        fb = smooth((st - 0.2) / 1.0)
        y0 = 850
        for i, (nm, c) in enumerate(SPEC):
            yy = y0 + (i - 2.5) * 12
            d.line([0, yy, lerp(0, W, fb), yy], fill=c, width=8)
        if st > 1.4:
            once("spray", t, "ding")
            k = st - 1.4
            for j, (x, y) in enumerate(MOLS):
                if x > lerp(0, W, fb): continue
                for m, (ang, sp) in enumerate(SPRAY):
                    if m % 6 == 0:
                        col = COL["red"]                        # 1 red ray for every 6 blue
                    else:
                        col = COL["blue"]
                    r = ((k * 140 * sp + j * 23 + m * 11) % 120) + 20
                    a = ang + j
                    d.line([x, y, x + r * math.cos(a), y + r * math.sin(a)], fill=col, width=5)
        if 2.6 < st < 4.9:
            once("bars", t, "pop")
            box(d, 150, 1130, 900, 1260, border=COL["white"], bw=3)
            fr = smooth((st - 2.6) / 1.0)
            d.text((172, 1158), "BLUE", font=F24, fill=COL["blue"]); d.rectangle([330, 1152, 330 + int(480 * fr), 1180], fill=COL["blue"])
            d.text((172, 1206), "RED", font=F24, fill=COL["red"]); d.rectangle([330, 1200, 330 + int(80 * fr), 1228], fill=COL["red"])
            d.text((330 + int(480 * fr) - 70 if fr > 0.2 else 340, 1186), "", font=F16, fill=COL["white"])
            d.text((432, 1206), "6x LESS", font=F24, fill=COL["white"])
        if st > 4.9:
            once("eye", t, "pop")
            ex, ey = 720, 1340
            for k2 in range(5):
                ang = math.pi * (1.15 + 0.175 * k2)
                arrow(d, (ex + 260 * math.cos(ang), ey + 260 * math.sin(ang)), (ex + 70 * math.cos(ang), ey + 70 * math.sin(ang)), COL["blue"], smooth((st - 4.9) / 0.6), width=6)
            eye(d, ex, ey)
            label(d, "BLUE FROM EVERYWHERE", 110, 1330, COL["blue"])
        return img

    # sunset / guess / reveal share the earth-and-atmosphere diagram
    img = Image.fromarray(NIGHT.copy()); d = ImageDraw.Draw(img); d.fontmode = "1"
    ER, ECX, ECY = 1250, 540, 2600
    warm = smooth((st - 5.2) / 1.0) if name == "sunset" else 1.0
    atm = lerpc((90, 150, 240), (240, 140, 80), warm)
    d.ellipse([ECX - ER - 150, ECY - ER - 150, ECX + ER + 150, ECY + ER + 150], fill=lerpc((20, 20, 40), atm, 0.55))
    d.ellipse([ECX - ER, ECY - ER, ECX + ER, ECY + ER], fill=(60, 120, 80))
    d.ellipse([ECX - ER + 40, ECY - ER + 40, ECX + ER - 40, ECY + ER - 40], fill=(50, 96, 66))
    ox, oy = ECX, ECY - ER
    d.rectangle([ox - 8, oy - 48, ox + 8, oy], fill=COL["cyan"]); d.rectangle([ox - 8, oy - 64, ox + 8, oy - 48], fill=(238, 194, 160))
    if name == "sunset":
        f_air = 1 + 39 * smooth((st - 1.0) / 1.8)
        hud(d, ("play", "SUNSET"), f"AIR {f_air:.0f}x", f_air / 40, t, meter_col=COL["orange"])
        step_header(d, 3, "SUNSET", "~40x MORE AIR", 2, st)
    else:
        f_air = 40
    if st > 0.2 or name != "sunset":
        arrow(d, (ox, 560), (ox, oy - 70), COL["white"], 1, width=8)
        label(d, "NOON: 1x AIR", ox + 30, 600, COL["white"])
    fs = smooth((st - 1.0) / 1.8) if name == "sunset" else 1.0
    if fs > 0:
        x0, x1 = -20, ox - 20
        xe = lerp(x0, x1, fs)
        n = 24
        for i in range(n):
            xa = lerp(x0, xe, i / n); xb = lerp(x0, xe, (i + 1) / n)
            prog = (xa - x0) / (x1 - x0)
            c = lerpc((246, 246, 240), (236, 60, 60), clamp(prog * 1.2))
            d.line([xa, oy - 36, xb, oy - 36], fill=c, width=12)
        if name == "sunset" and fs >= 1: once("sun40", t, "ding")
        if fs > 0.9:
            label(d, "SUNSET: ~40x AIR", 110, oy - 150, COL["orange"])
    if name == "sunset" and st > 3.6:
        once("blueaway", t, "pop")
        k = smooth((st - 3.6) / 1.2)
        for i in range(6):
            xb = 80 + i * 70
            arrow(d, (xb, oy - 40), (xb + 20, oy - 40 - 160 * k), COL["blue"], 1, width=5)
        label(d, "BLUE SCATTERED AWAY", 110, oy - 330, COL["blue"])
    if name == "sunset" and st > 5.3:
        once("redleft", t, "win"); label(d, "RED IS LEFT", ox + 30, oy - 110, COL["red"])
    if name == "sunset":
        d.text((W - 110 - text_w("NOT TO SCALE", F16), 1420), "NOT TO SCALE", font=F16, fill=COL["grey"])
        return img

    if name == "guess":
        ov = Image.new("RGB", (W, H), (6, 8, 24)); img = Image.blend(img, ov, 0.6); d = ImageDraw.Draw(img); d.fontmode = "1"
        hud(d, ("guess", "GUESS!"), "SKY: ??", 0.5, t, meter_col=COL["blue"])
        gl = ["VIOLET SCATTERS EVEN MORE.", "WHY ISN'T THE SKY VIOLET?"]
        n = typed("guess", t, sum(map(len, gl)), 0.1, rate=40)
        title_box(d, gl, n, f=F24, hi={"VIOLET", "VIOLET?"}, minw=720)
        for i in range(3):
            tc = sd - 3.05 + i
            if tc <= st < tc + 1:
                once(f"cd{i}", t, "beep")
                box(d, 492, 430, 588, 526, border=COL["yellow"], bw=4)
                d.text((520, 458), str(3 - i), font=F40, fill=COL["yellow"])
        if st > 2.0:
            once("opts", t, "pop")
            for i, s in enumerate(["A LESS VIOLET IN SUNLIGHT", "B YOUR EYES BARELY SEE IT", "C BOTH"]):
                y0 = 1110 + i * 92
                box(d, 180, y0, 860, y0 + 70, border=COL["white"], bw=3)
                d.text((204, y0 + 23), s, font=F24, fill=COL["white"])
        return img

    # reveal
    ov = Image.new("RGB", (W, H), (6, 8, 24)); img = Image.blend(img, ov, 0.45); d = ImageDraw.Draw(img); d.fontmode = "1"
    hud(d, ("pause", "ANSWER"), "SKY: BLUE", 1.0, t, meter_col=COL["blue"])
    n = typed("rv", t, 7, 0.1)
    title_box(d, ["C: BOTH"], n, f=F40, hi={"BOTH"})
    once("rvwin", t, "win")
    sun = [0.55, 0.85, 1.0, 0.98, 0.95, 0.9]
    eyes = [0.04, 0.2, 1.0, 0.85, 0.45, 0.1]
    px0, py0 = 150, 560
    box(d, px0, py0, 900, py0 + 660, border=COL["white"], bw=3)
    for row, (lab, vals, t_on) in enumerate([("SUNLIGHT", sun, 1.0), ("YOUR EYES", eyes, 2.3)]):
        if st < t_on: continue
        once(f"row{row}", t, "pop")
        fr = smooth((st - t_on) / 0.8)
        ytop = py0 + 40 + row * 310
        d.text((px0 + 24, ytop), lab, font=F24, fill=COL["white"])
        for i, ((nm, c), v) in enumerate(zip(SPEC, vals)):
            x = px0 + 60 + i * 110; hbar = int(200 * v * fr)
            d.rectangle([x, ytop + 250 - hbar, x + 70, ytop + 250], fill=c)
            d.text((x + 23, ytop + 262), nm, font=F24, fill=c)
        if row == 0 and fr > 0.6: label(d, "LESS VIOLET", px0 + 30, ytop + 60, COL["white"], to=(px0 + 95, ytop + 250 - int(200 * vals[0])))
        if row == 1 and fr > 0.6: label(d, "WEAK FOR VIOLET", px0 + 230, ytop + 60, COL["white"], to=(px0 + 95, ytop + 240))
    if st > 3.4:
        once("eq", t, "win"); tag(d, "= A BLUE SKY", 1260, COL["blue"])
    d.text(((W - text_w("NOT TO SCALE", F16)) // 2, 1236 - 4), "", font=F16, fill=COL["grey"])
    return img

if __name__ == "__main__":
    run(frame, sys.argv)
