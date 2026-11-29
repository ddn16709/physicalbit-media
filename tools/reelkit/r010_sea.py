#!/usr/bin/env python3
"""Reel 010 - why is the sea blue (part 1 of 2). @physicalbit pixel-art style.

usage: python3 r010_sea.py OUTDIR [--preview t1,t2,...]
"""
import math, os, random, sys
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import numpy as np
from PIL import Image, ImageDraw
from pbcore import *                                       # noqa: F401,F403

TEMPO = 1.08
VO = prep_vo(os.path.join(HERE, "vo", "010-sea.mp3"), TEMPO)
# paragraph bounds in the original take, scaled by the tempo change
SEG = [(0.00, 3.85), (4.30, 12.90), (13.25, 18.50), (18.75, 23.60), (23.85, 27.30), (27.55, 35.00), (35.02, 41.44)]
SCN = [("hook", 0.0, 3.9), ("light", 3.9, 12.05), ("glass", 12.05, 17.05), ("deep", 17.05, 21.7),
       ("guess", 21.7, 28.2), ("reveal", 28.2, 35.25), ("outro", 35.25, 41.4)]
CFG.update(scenes=SCN, steps=["LIGHT", "GLASS", "DEEP"], ep="EP.10", vo_file=VO, out_name="010-sea-v2.mp4",
           vo_segs=[(a / TEMPO, b / TEMPO, SCN[i][1] + 0.1) for i, (a, b) in enumerate(SEG)])

# Pure-water absorption, per metre (Pope & Fry 1997, as tabulated by NASA):
# 700 nm 0.624, 600 nm 0.222, 550 nm 0.0565, 450 nm 0.00922. 580 nm is interpolated.
A_R, A_O, A_Y, A_G, A_B = 0.624, 0.222, 0.09, 0.0565, 0.00922
BANDS = [("R", (236, 60, 60), A_R), ("O", (246, 150, 50), A_O), ("Y", (246, 222, 70), A_Y),
         ("G", (90, 210, 110), A_G), ("B", (70, 130, 255), A_B)]

def water_rgb(d):
    base = np.array([150.0, 215.0, 255.0])
    t = np.array([math.exp(-A_R * d), math.exp(-A_G * d), math.exp(-A_B * d)]) * math.exp(-0.04 * d)
    return base * t

def dither(img):
    h, w = img.shape[:2]
    th = np.tile(BAYER, (h // 4 + 1, w // 4 + 1))[:h, :w][:, :, None]
    return np.clip(np.floor(img / 10 + th) * 10, 0, 255).astype(np.uint8)

R = random.Random(10)
CLOUDS = [(R.choice([R.randint(4, 40), R.randint(196, 236)]), R.randint(76, 150), R.randint(18, 30)) for _ in range(5)]

# ---------------------------------------------------------------- backgrounds
HORIZON = 175          # art rows
SHORE = 300

def beach_art():
    a = np.zeros((AH, AW, 3))
    ys = np.arange(HORIZON)[:, None] / HORIZON
    a[:HORIZON] = (np.array([66, 134, 228]) * (1 - ys[..., None]) + np.array([178, 220, 250]) * ys[..., None])[:, 0][:, None, :]
    for cx, cy, cw in CLOUDS:
        for i in range(3):
            put(a, cx + i * cw // 3, cy - (4 if i == 1 else 0), cw // 2 + 4, 8 + (4 if i == 1 else 0), (246, 248, 255))
    yy, xx = np.mgrid[0:AH, 0:AW]
    m = (xx - 212) ** 2 + (yy - 128) ** 2 < 16 ** 2
    a[m] = (255, 244, 190)
    for y in range(HORIZON, SHORE):
        f = (y - HORIZON) / (SHORE - HORIZON)
        a[y] = np.array([22, 72, 170]) * (1 - f) + np.array([60, 196, 206]) * f
    put(a, 0, SHORE, AW, AH - SHORE, (232, 204, 146))
    for i in range(400):
        put(a, R.randint(0, AW), R.randint(SHORE + 2, AH), 1, 1, (210, 180, 120))
    # the glass on the sand
    put(a, 52, SHORE - 2, 22, 28, (200, 228, 240)); put(a, 54, SHORE, 18, 24, (226, 240, 248))
    put(a, 54, SHORE + 6, 18, 18, (206, 232, 246))
    return dither(a)

def sky_over_water_art(surface):
    """cross-section: sky above `surface`, water below shaded by depth (0-20 m over 210 rows)."""
    a = np.zeros((AH, AW, 3))
    for y in range(AH):
        if y < surface:
            f = y / surface
            a[y] = np.array([70, 140, 230]) * (1 - f) + np.array([180, 222, 250]) * f
        else:
            a[y] = water_rgb((y - surface) / 210 * 20)
    return dither(a)

def room_art():
    a = gradient([(0, (54, 44, 78)), (1, (92, 72, 110))], AH, AW, step=6).astype(float)
    put(a, 0, 300, AW, 12, (120, 84, 60)); put(a, 0, 312, AW, AH - 312, (84, 58, 44))
    return dither(a)

print("precomputing backgrounds...", file=sys.stderr)
BEACH = up(beach_art())
XSEC = up(sky_over_water_art(150))
DEEP = up(sky_over_water_art(130))
ROOM = up(room_art())

DEPTH_Y0, DEPTH_Y1 = 130 * S, (130 + 210) * S        # 0 m and 20 m in full-res pixels
def ydepth(d): return DEPTH_Y0 + d / 20 * (DEPTH_Y1 - DEPTH_Y0)

def waves(d, t, y0, x0=0, x1=W):
    for i in range(8):
        x = (i * 160 + t * 40) % (x1 - x0) + x0
        d.rectangle([x, y0 + (i % 3) * 18, x + 56, y0 + (i % 3) * 18 + 4], fill=(200, 236, 250))

def apple(d, cx, cy, depth, r=26):
    illum = np.array([math.exp(-A_R * depth), math.exp(-A_G * depth), math.exp(-A_B * depth)])
    col = tuple(int(min(255, c)) for c in np.array([235, 40, 40]) * illum * (1 + depth * 0.06) + 18)
    d.ellipse([cx - r, cy - r, cx + r, cy + r], fill=col, outline=COL["dark"], width=4)
    d.rectangle([cx - 3, cy - r - 14, cx + 3, cy - r + 2], fill=(90, 60, 40))
    d.ellipse([cx + 2, cy - r - 14, cx + 22, cy - r - 2], fill=tuple(int(c) for c in np.array([80, 200, 90]) * illum + 10))

def diver(d, cx, cy, depth, t):
    b = 8
    px = lambda x, y, c: d.rectangle([cx + x * b, cy + y * b, cx + x * b + b - 1, cy + y * b + b - 1], fill=c)
    suit = (30, 30, 44); skin = (230, 186, 150)
    for y in range(0, 10):
        for x in range(-2, 2): px(x, y, suit)
    for x in range(-2, 2): px(x, -3, skin); px(x, -2, skin)
    for x in range(-2, 2): px(x, -4, suit)
    px(-2, -3, (250, 214, 60)); px(-1, -3, (120, 200, 255)); px(0, -3, (120, 200, 255)); px(1, -3, (250, 214, 60))
    for y in range(1, 8): px(-3, y, (210, 210, 220))                     # tank
    kick = int(t * 4) % 2
    for x in range(-3, 0): px(x - kick, 10, (250, 214, 60)); px(x - kick, 11, (250, 214, 60))
    for x in range(1, 4): px(x + kick, 10, (250, 214, 60)); px(x + kick, 11, (250, 214, 60))
    for x in range(2, 5): px(x, 3, suit)                                 # arm
    apple(d, cx + 6 * b, cy + 3 * b, depth, r=22)
    if int(t * 3) % 3 == 0:
        d.rectangle([cx - 4, cy - 52 - (t * 60) % 40, cx + 4, cy - 44 - (t * 60) % 40], outline=(220, 240, 255), width=2)

def depth_ruler(d, maxd=20):
    x = 108
    d.rectangle([x, DEPTH_Y0, x + 6, DEPTH_Y1], fill=COL["white"])
    for m in range(0, maxd + 1, 5):
        y = ydepth(m)
        d.rectangle([x - 14, y - 3, x + 6, y + 3], fill=COL["white"])
        d.text((x + 18, y - 12), f"{m} M", font=F24, fill=COL["white"])

def band_columns(d, t_on=1.0):
    x0 = 640
    for i, (nm, c, a) in enumerate(BANDS):
        x = x0 + i * 46
        for k in range(0, 84):
            dep = k / 84 * 20
            f = math.exp(-a * dep) * t_on
            y = ydepth(dep)
            d.rectangle([x, y, x + 34, y + 10], fill=lerpc((10, 20, 40), c, f))
        d.rectangle([x - 2, DEPTH_Y0 - 44, x + 36, DEPTH_Y0 - 8], fill=COL["dark"])
        d.text((x + 6, DEPTH_Y0 - 36), nm, font=F24, fill=c)

# ---------------------------------------------------------------- frame
def frame(t):
    name, st, sd = scene_at(t)
    once("cut-" + name, t, "whoosh")

    if name in ("hook", "outro"):
        img = Image.fromarray(BEACH.copy()); d = ImageDraw.Draw(img); d.fontmode = "1"
        waves(d, t, HORIZON * S + 60)
        hud(d, ("play", "REAL SPEED"), "RED 100%", 1.0, t, ep=True, meter_col=COL["red"])
        if name == "hook":
            n = typed("title", t, 19, 0.15)
            yb = title_box(d, ["WHY IS THE", "SEA BLUE?"], n, hi={"SEA", "BLUE"})
            if t > 1.3: once("tag", t, "pop"); tag(d, "WATER ISN'T CLEAR.", yb + 18)
            if t > 2.0:
                once("l1", t, "pop"); label(d, "BLUE?", 600, 860, COL["blue"], to=(560, 960))
            if t > 2.6:
                once("l2", t, "pop"); label(d, "CLEAR?", 120, 1080, COL["white"], to=(62 * S, (SHORE + 4) * S))
        else:
            if 0.2 < st < 2.75:
                once("o1", t, "pop"); tag(d, "NOT A MIRROR OF THE SKY.", 300)
            elif 2.75 <= st < sd - 0.35:
                once("o2", t, "win"); tag(d, "PART 2: WHY IS THE SKY BLUE?", 300)
        return img

    if name == "light":
        img = Image.fromarray(XSEC.copy()); d = ImageDraw.Draw(img); d.fontmode = "1"
        surf = 150 * S
        waves(d, t, surf - 6, 0, W)
        hud(d, ("pause", "SIDE VIEW"), "RED LIGHT 100%", 1.0, t, meter_col=COL["red"])
        step_header(d, 1, "SUNLIGHT", "EVERY COLOUR GOES IN", 0, st)
        sx, sy = 170, 520
        d.ellipse([sx - 46, sy - 46, sx + 46, sy + 46], fill=(255, 236, 160))
        hit = (380, surf)
        fb = smooth((st - 0.2) / 0.8)
        if fb > 0: arrow(d, (sx + 30, sy + 20), (lerp(sx + 30, hit[0], fb), lerp(sy + 20, hit[1], fb)), COL["white"], 1, width=12)
        if st > 1.0:
            once("split", t, "pop")
            grow = smooth((st - 2.3) / 2.4); red_end = hit
            for i, (nm, c, a) in enumerate(BANDS):
                reach = -math.log(0.03) / a                                  # metres until 97% is gone
                depth_px = min(1280, reach / 20 * 840) * grow + 30
                x0 = hit[0] + (i - 2) * 22
                x1 = x0 + 0.42 * depth_px
                d.line([x0, hit[1], x1, hit[1] + depth_px], fill=c, width=10)
                if nm == "R": red_end = (x1, hit[1] + depth_px)
                if nm == "R" and grow > 0.3:
                    d.ellipse([x1 - 12, hit[1] + depth_px - 12, x1 + 12, hit[1] + depth_px + 12], outline=c, width=4)
            if grow > 0.25:
                once("red", t, "bad"); label(d, "RED: EATEN 70x FASTER", 380, 1000, COL["red"], to=(int(red_end[0]) + 14, int(red_end[1]) + 14))
        if st > 5.5:
            fu = smooth((st - 5.5) / 1.2)
            p0 = (hit[0] + 40 + 0.42 * 700, surf + 700); p1 = (800, surf - 40)
            arrow(d, p0, (lerp(p0[0], p1[0], fu), lerp(p0[1], p1[1], fu)), COL["blue"], 1, width=10)
            if fu >= 1:
                once("eye", t, "ding")
                ex, ey = 820, surf - 90
                d.ellipse([ex - 40, ey - 24, ex + 40, ey + 24], fill=COL["white"], outline=COL["dark"], width=4)
                d.ellipse([ex - 14, ey - 14, ex + 14, ey + 14], fill=COL["blue"])
                label(d, "BLUE COMES BACK UP", 420, surf + 160, COL["blue"])
        return img

    if name == "glass":
        img = Image.fromarray(ROOM.copy()); d = ImageDraw.Draw(img); d.fontmode = "1"
        hud(d, ("pause", "ZOOM"), "RED LIGHT 94%" if st > 3.6 else "RED LIGHT 100%", 0.94 if st > 3.6 else 1.0, t, meter_col=COL["red"])
        step_header(d, 2, "THE GLASS", "10 CM: ONLY 6% OF RED GONE", 1, st)
        gx0, gx1, gy0, gy1 = 380, 700, 640, 1196
        d.rectangle([gx0 - 12, gy0, gx1 + 12, gy1 + 12], fill=(200, 226, 240))
        d.rectangle([gx0, gy0, gx1, gy1], fill=(36, 30, 54))
        d.rectangle([gx0, gy0 + 120, gx1, gy1], fill=(206, 232, 246))
        d.rectangle([gx0 + 24, gy0 + 140, gx0 + 44, gy1 - 30], fill=(240, 250, 255))
        if st > 0.2:
            once("ruler", t, "pop")
            d.line([gx0, gy1 + 50, gx1, gy1 + 50], fill=COL["yellow"], width=6)
            d.rectangle([gx0 - 3, gy1 + 34, gx0 + 3, gy1 + 66], fill=COL["yellow"]); d.rectangle([gx1 - 3, gy1 + 34, gx1 + 3, gy1 + 66], fill=COL["yellow"])
            d.text(((gx0 + gx1) // 2 - text_w("10 CM", F24) // 2, gy1 + 74), "10 CM", font=F24, fill=COL["yellow"])
        fb = smooth((st - 1.6) / 0.8)
        if fb > 0:
            once("beam", t, "pop")
            y = 900
            for i, (nm, c, a) in enumerate(BANDS):
                yy = y + (i - 2) * 14
                xe = lerp(140, 940, fb)
                fade = 1.0 if (nm != "R" or xe < gx1) else (0.94 if st > 3.6 else 1.0)
                d.line([140, yy, xe, yy], fill=lerpc((40, 40, 60), c, fade), width=12)
        if st > 2.0: once("clear", t, "pop"); label(d, "LOOKS CLEAR", 120, 560, COL["white"])
        if st > 3.0:
            once("red6", t, "ding")
            box(d, 160, 1300, 920, 1400, border=COL["red"], bw=3)
            fr = 1 - 0.06 * smooth((st - 3.0) / 0.8)
            d.text((184, 1336), "RED OUT", font=F24, fill=COL["red"])
            d.rectangle([380, 1330, 380 + int(420 * fr), 1366], fill=COL["red"])
            d.text((816, 1336), f"{int(round(fr * 100))}%", font=F24, fill=COL["white"])
        return img

    # deep / guess / reveal share the underwater column
    img = Image.fromarray(DEEP.copy()); d = ImageDraw.Draw(img); d.fontmode = "1"
    if name == "deep":
        dep = 6.0 * smooth(st / 2.8) if st < 2.8 else 6.0 + (st - 2.8) * 0.3
    elif name == "guess":
        dep = 6.84
    else:
        dep = lerp(6.84, 10.0, smooth(st / 1.2))
    depth_ruler(d)
    band_columns(d)
    diver(d, 300, int(ydepth(dep)) - 40, dep, t)
    red_left = math.exp(-A_R * dep) * 100
    if name == "deep":
        hud(d, ("play", f"DEPTH {dep:.0f} M"), f"RED LIGHT {red_left:.0f}%", red_left / 100, t, meter_col=COL["red"])
        step_header(d, 3, "THE DEEP", "RED GOES FIRST", 2, st)
        if st > 2.6:
            once("5m", t, "ding"); label(d, "5 M: 96% OF RED GONE", 140, int(ydepth(5)) + 150, COL["red"], to=(118, int(ydepth(5))))
        return img
    if name == "guess":
        ov = Image.new("RGB", (W, H), (6, 8, 24)); img = Image.blend(img, ov, 0.55); d = ImageDraw.Draw(img); d.fontmode = "1"
        hud(d, ("guess", "GUESS!"), "RED LIGHT ??%", 0.5, t, meter_col=COL["red"])
        gl = ["GUESS: HOW DEEP UNTIL", "RED LIGHT IS GONE?"]
        n = typed("guess", t, sum(map(len, gl)), 0.1, rate=40)
        title_box(d, gl, n, f=F24, hi={"RED", "GONE"}, minw=720)
        for i in range(3):
            tc = sd - 3.05 + i
            if tc <= st < tc + 1:
                once(f"cd{i}", t, "beep")
                box(d, 492, 470, 588, 566, border=COL["yellow"], bw=4)
                d.text((520, 498), str(3 - i), font=F40, fill=COL["yellow"])
        if st > 1.5:
            once("opts", t, "pop")
            for i, (k, p) in enumerate([("A", "1 M"), ("B", "10 M"), ("C", "100 M")]):
                x0 = 120 + i * 255
                box(d, x0, 1290, x0 + 230, 1356, border=COL["white"], bw=3)
                d.text((x0 + 20, 1310), f"{k} {p}", font=F32, fill=COL["white"])
        return img
    # reveal
    hud(d, ("pause", f"DEPTH {dep:.0f} M"), f"RED LIGHT {red_left:.0f}%", red_left / 100, t, meter_col=COL["red"])
    n = typed("rv", t, 17, 0.1)
    title_box(d, ["B: ABOUT", "10 METRES"], n, f=F40, hi={"10"})
    once("rvwin", t, "win")
    if st > 1.5:
        once("apple", t, "pop"); label(d, "RED APPLE, LOOKS GREY", 110, int(ydepth(10)) + 110, COL["white"], to=(300 + 48 + 22, int(ydepth(dep)) - 40 + 24))
    if st > 3.5:
        once("bars", t, "pop")
        fb = smooth((st - 3.5) / 2.6)
        px0, py0, px1, py1 = 130, 1170, 900, 1400
        box(d, px0, py0, px1, py1, border=COL["white"], bw=3)
        d.text((px0 + 24, py0 + 30), "RED", font=F24, fill=COL["red"])
        d.rectangle([px0 + 180, py0 + 26, px0 + 180 + int(540 * 10 / 200 * min(1, fb * 6)), py0 + 62], fill=COL["red"])
        d.text((px0 + 180 + 50, py0 + 34), "~10 M", font=F24, fill=COL["white"])
        d.text((px0 + 24, py0 + 110), "BLUE", font=F24, fill=COL["blue"])
        d.rectangle([px0 + 180, py0 + 106, px0 + 180 + int(540 * fb), py0 + 142], fill=COL["blue"])
        d.text((px0 + 180 + 12, py0 + 152), f"UP TO {int(200 * fb)} M", font=F24, fill=COL["white"])
        cite = "POPE & FRY 1997 / NOAA"
        d.text(((W - text_w(cite, F16)) // 2, py1 + 14), cite, font=F16, fill=(200, 200, 220))
    return img

if __name__ == "__main__":
    run(frame, sys.argv)
