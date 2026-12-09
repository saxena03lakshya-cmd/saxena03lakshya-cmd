#!/usr/bin/env python3
"""
Intro banner: an original crystal kaiju charges up and fires a beam that burns
LAKSHYA SAXENA onto the screen as scrambled code, which then decrypts.

  python3 scripts/kaiju.py   -> assets/kaiju.gif

Pixel art at 320x150, scaled 4x with hard edges. Needs Pillow. Not part of the
daily refresh; run it by hand when the scene changes.
"""
import math
import os
import random

from PIL import Image, ImageDraw

W, H, SCALE, N, MS = 400, 150, 3, 72, 80
OX = 80  # the kaiju is drawn in a 320-wide frame shifted right by this much
OUT = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), 'assets', 'kaiju.gif')
NAME = 'LAKSHYA SAXENA'

PAL = {
    'void': '#04030c', 'sky0': '#0a0626', 'sky1': '#160c45', 'sky2': '#2a1468', 'sky3': '#3d1a86',
    'star': '#e8e6ff', 'star2': '#7d76b8',
    'smoke0': '#2a1a5c', 'smoke1': '#3d2880', 'smoke2': '#5a3aae', 'smoke3': '#8a5ae0',
    'kai': '#140d2c', 'kai2': '#211646', 'kai3': '#2f2062', 'rim': '#6a3fd0', 'rim2': '#b07bff',
    'cry0': '#3a2a7a', 'cry1': '#6a4be0', 'cry2': '#00e5ff', 'cry3': '#c8fbff',
    'eye': '#ff4fd8', 'mouth': '#ff9af0',
    'b0': '#5a1a7a', 'b1': '#c02ad0', 'b2': '#ff5ff0', 'b3': '#ffd6fb', 'white': '#ffffff',
    'ground': '#0c0820', 'ground2': '#1a1238',
    'n0': '#00e5ff', 'n1': '#4fb8ff', 'n2': '#7f9cff', 'n3': '#9d7bff', 'n4': '#c47cf0', 'n5': '#ff6bcb',
    'code': '#2fd6a0', 'coded': '#1a6a58', 'lime': '#b4e855', 'grey': '#8a8fb8',
}
NAMES = list(PAL)
IDX = {k: i for i, k in enumerate(NAMES)}
FLAT = []
for k in NAMES:
    v = PAL[k]
    FLAT += [int(v[1:3], 16), int(v[3:5], 16), int(v[5:7], 16)]
FLAT += [0] * (768 - len(FLAT))

GLYPHS = {
    'L': ['10000', '10000', '10000', '10000', '10000', '10000', '11111'],
    'A': ['01110', '10001', '10001', '11111', '10001', '10001', '10001'],
    'K': ['10001', '10010', '10100', '11000', '10100', '10010', '10001'],
    'S': ['01111', '10000', '10000', '01110', '00001', '00001', '11110'],
    'H': ['10001', '10001', '10001', '11111', '10001', '10001', '10001'],
    'Y': ['10001', '10001', '01010', '00100', '00100', '00100', '00100'],
    'X': ['10001', '10001', '01010', '00100', '01010', '10001', '10001'],
    'E': ['11111', '10000', '10000', '11110', '10000', '10000', '11111'],
    'N': ['10001', '11001', '10101', '10011', '10001', '10001', '10001'],
}
SMALL = {  # 3x5
    'D': '110101101101110', 'E': '111100110100111', 'C': '111100100100111', 'R': '110101110101101', 'Y': '101101010010010',
    'P': '111101111100100', 'T': '111010010010010', 'I': '111010010010111', 'N': '101111111111101', 'G': '111100101101111',
    'O': '111101101101111', 'F': '111100110100100', 'L': '100100100100111', 'K': '101110100110101', 'S': '111100111001111',
    'A': '010101111101101', 'H': '101101111101101', 'X': '101101010101101', 'M': '101111111101101', 'U': '101101101101111',
    '>': '100010001010100', '.': '000000000000010', ' ': '000000000000000', '0': '111101101101111', '1': '010110010010111',
    '_': '000000000000111', '3': '111001111001111', 'V': '101101101101010', 'B': '110101110101110', '/': '001001010100100', ':': '000010000010000',
}

# ---- timeline (frames)
CHARGE0, CHARGE1 = 0, 16      # spines light up tail -> head
FIRE0, FIRE1 = 16, 26         # beam travels to the left edge
HOLD1 = 36                    # beam holds while the name decrypts
FADE1 = 42                    # beam fades
GLITCH0 = 66                  # name glitches out before the loop restarts

CELL = 3
NAME_W = sum(6 if c != ' ' else 4 for c in NAME) * CELL - CELL
NX, NY = 14, 49
MOUTH = (196 + OX, 60)


class Pix:
    def __init__(self):
        self.im = Image.new('P', (W, H), IDX['void'])
        self.im.putpalette(FLAT)
        self.d = ImageDraw.Draw(self.im)
        self.ox = 0

    def r(self, x0, y0, x1, y1, c):
        x0, y0, x1, y1 = int(x0 + self.ox), int(y0), int(x1 + self.ox), int(y1)
        if x1 >= x0 and y1 >= y0:
            self.d.rectangle([x0, y0, x1, y1], fill=IDX[c])

    def p(self, x, y, c):
        x, y = int(x + self.ox), int(y)
        if 0 <= x < W and 0 <= y < H:
            self.im.putpixel((x, y), IDX[c])

    def get(self, x, y):
        x = int(x + self.ox)
        if not (0 <= x < W and 0 <= y < H):
            return 'void'
        return NAMES[self.im.getpixel((x, int(y)))]

    def poly(self, pts, c):
        self.d.polygon([(int(a + self.ox), int(b)) for a, b in pts], fill=IDX[c])

    def disc(self, cx, cy, rad, c, dither=False):
        for y in range(-int(rad), int(rad) + 1):
            for x in range(-int(rad), int(rad) + 1):
                if x * x + y * y <= rad * rad and (not dither or (x + y) % 2 == 0):
                    self.p(cx + x, cy + y, c)

    def small(self, s, x, y, c):
        for ch in s:
            g = SMALL.get(ch, SMALL[' '])
            for i, b in enumerate(g):
                if b == '1':
                    self.p(x + i % 3, y + i // 3, c)
            x += 4


rnd = random.Random(7)
STARS = [(rnd.randint(0, W - 1), rnd.randint(0, 110), rnd.random()) for _ in range(120)]
SMOKE = []  # clouds: clusters of puffs billowing up behind the back
for cx, cy, size in ((282, 62, 1.2), (300, 38, 1.0), (276, 96, 1.2), (306, 84, 1.1), (262, 126, 1.0), (300, 122, 1.1), (290, 18, 0.7), (312, 58, 0.9)):
    for _ in range(6):
        SMOKE.append((cx + rnd.randint(-12, 12) * size, cy + rnd.randint(-8, 8) * size, rnd.randint(4, 8) * size, rnd.random()))
RUBBLE = [(rnd.randint(0, W), rnd.randint(2, 7)) for _ in range(40)]
# spines along the back: (x, y, size), tail -> head
SPINES = [(306, 118, 6), (300, 108, 8), (294, 97, 10), (288, 86, 12), (281, 76, 13), (273, 66, 14), (264, 57, 13), (255, 50, 11), (246, 45, 8), (238, 42, 6)]


def spine_charge(f, i):
    """0..3 brightness for spine i (0 = tail) at frame f."""
    if f < CHARGE0:
        return 0
    if f < CHARGE1:
        lit = (f - CHARGE0) / (CHARGE1 - CHARGE0) * (len(SPINES) + 2)
        return 3 if lit - i > 2 else (2 if lit - i > 1 else (1 if lit - i > 0 else 0))
    if f < FADE1:
        return 3 if (f + i) % 3 else 2
    if f < FADE1 + 10:
        return 2 if (f - FADE1) < 5 else 1
    return 1 if (f // 6 + i) % 4 == 0 else 0


def draw_kaiju(P, f, dy, beam_on):
    # tail (thick curve to the lower right)
    for t in range(0, 40):
        u = t / 39
        x = 292 + u * 34
        y = 112 + u * 22 + math.sin(u * 3 + f * 0.15) * 2
        P.disc(x, y + dy, 11 - u * 6, 'kai')
    # legs
    P.poly([(234, 110 + dy), (258, 104 + dy), (262, 140), (266, 146), (230, 146), (238, 136)], 'kai')
    P.poly([(268, 104 + dy), (294, 100 + dy), (298, 140), (304, 146), (266, 146), (272, 134)], 'kai')
    # torso
    P.poly([(226, 66 + dy), (244, 48 + dy), (270, 50 + dy), (292, 70 + dy), (304, 100 + dy), (298, 122 + dy), (262, 126 + dy), (236, 118 + dy), (226, 96 + dy)], 'kai')
    # neck + head (facing left), jaw open
    P.poly([(222, 70 + dy), (230, 50 + dy), (246, 44 + dy), (250, 62 + dy), (236, 78 + dy)], 'kai')
    P.poly([(194, 54 + dy), (206, 46 + dy), (226, 42 + dy), (240, 46 + dy), (238, 60 + dy), (198, 59 + dy)], 'kai')  # upper jaw
    jaw = 3 if beam_on else (1 if f % 24 < 12 else 0)
    P.poly([(200, 62 + dy + jaw), (234, 60 + dy), (238, 70 + dy), (220, 74 + dy + jaw), (204, 68 + dy + jaw)], 'kai')  # lower jaw
    # mouth glow
    if beam_on or CHARGE1 - 6 <= f < FADE1 + 4:
        P.r(200, 59 + dy, 228, 61 + dy + jaw, 'mouth' if beam_on else 'b1')
    for tx in range(201, 226, 4):  # teeth
        P.p(tx, 59 + dy, 'star'); P.p(tx + 1, 61 + dy + jaw, 'star')
    # arms
    P.poly([(234, 84 + dy), (244, 82 + dy), (238, 96 + dy), (228, 100 + dy), (226, 96 + dy)], 'kai2')
    for cx in (226, 229, 232):
        P.p(cx, 101 + dy, 'star2')
    # belly plates
    for k, y in enumerate(range(80, 120, 6)):
        P.r(232 + k, y + dy, 250 - k // 2, y + dy + 1, 'kai2')
    # scales texture
    for y in range(52, 124, 5):
        for x in range(244, 300, 7):
            if P.get(x, y + dy) == 'kai':
                P.p(x + (y // 5) % 3, y + dy, 'kai3')
    # rim light on the left edges (from the beam / spines glow)
    rim = 'rim2' if beam_on else 'rim'
    for y in range(40, 147):
        for x in range(190, 330):
            if P.get(x, y) in ('kai', 'kai2', 'kai3'):
                P.p(x, y, rim)
                if beam_on and y < 100:
                    P.p(x + 1, y, 'rim')
                break
    # crystal spines
    for i, (sx, sy, sz) in enumerate(SPINES):
        lvl = spine_charge(f, i)
        base, mid, tip = [('cry0', 'cry1', 'cry1'), ('cry1', 'cry1', 'cry2'), ('cry1', 'cry2', 'cry3'), ('cry2', 'cry3', 'white')][lvl]
        y0 = sy + dy
        P.poly([(sx - sz * 0.45, y0 + 3), (sx - sz * 0.1, y0 - sz), (sx + sz * 0.35, y0 - sz * 0.55), (sx + sz * 0.5, y0 + 3)], base)
        P.poly([(sx - sz * 0.2, y0 + 1), (sx - sz * 0.1, y0 - sz * 0.8), (sx + sz * 0.15, y0 - sz * 0.45), (sx + sz * 0.2, y0 + 1)], mid)
        P.p(sx - sz * 0.1, y0 - sz + 1, tip); P.p(sx - sz * 0.05, y0 - sz + 2, tip)
        if lvl >= 2:  # sparkle
            P.p(sx + (f % 3) - 1, y0 - sz - 2, 'cry3')
    # eye
    P.r(218, 48 + dy, 221, 49 + dy, 'eye')
    if beam_on or f % 30 > 2:
        P.p(217, 48 + dy, 'mouth')


def draw(f):
    P = Pix()
    # sky with dithered bands
    for y in range(H):
        t = y / H
        for x in range(W):
            c = 'sky0'
            if t > 0.25:
                c = 'sky1' if (t < 0.45 and (x + y) % 2) or t >= 0.45 else 'sky0'
            if t > 0.6:
                c = 'sky2' if (t < 0.75 and (x + y) % 2) or t >= 0.75 else 'sky1'
            if t > 0.85:
                c = 'sky3' if (x + y) % 2 else 'sky2'
            P.p(x, y, c)
    for sx, sy, s in STARS:
        b = 0.5 + 0.5 * math.sin(f / N * math.tau * (1 + int(s * 3)) + s * 20)
        if b > 0.3:
            P.p(sx, sy, 'star' if b > 0.75 else 'star2')
    beam_on = FIRE0 <= f < FADE1
    charging = CHARGE0 <= f < FADE1
    # smoke behind the kaiju, lit by the spines
    P.ox = OX
    for layer in range(3):
        for i, (sx, sy, sr, s) in enumerate(SMOKE):
            drift = math.sin(f / N * math.tau + s * 6) * 1.5
            rise = -((f / N + s) % 1) * 3
            lit = charging and spine_charge(f, max(0, min(9, int((140 - sy) / 12)))) >= 2
            if layer == 0:
                P.disc(sx + drift, sy + rise, sr, 'smoke0')
            elif layer == 1:
                P.disc(sx + drift - 1, sy + rise - 1, sr * 0.75, 'smoke1')
            elif lit or s < 0.3:
                P.disc(sx + drift - 2, sy + rise - 2, sr * 0.4, 'smoke3' if lit and f % 4 < 2 else 'smoke2')
    dy = 1 if (f // 12) % 2 else 0
    draw_kaiju(P, f, dy, beam_on)
    P.ox = 0
    # ground
    for x in range(W):
        gy = 140 + round(math.sin(x * 0.05) * 2 + math.sin(x * 0.17))
        P.r(x, gy, x, H - 1, 'ground')
        P.p(x, gy, 'ground2')
    for rx, rh in RUBBLE:
        P.r(rx, 146 - rh, rx + rh, 149, 'ground2')

    mx, my = MOUTH[0], MOUTH[1] + dy
    # ---- the beam
    head = None
    if beam_on:
        if f < FIRE1:
            head = mx - (mx + 6) * (f - FIRE0 + 1) / (FIRE1 - FIRE0)
        else:
            head = -6
        fade = f >= HOLD1
        w_glow = 7 if not fade else 7 - (f - HOLD1)
        for x in range(max(0, int(head)), mx):
            wob = round(math.sin(x * 0.35 + f * 1.7) * 0.8)
            if w_glow > 2:
                for k in range(-w_glow, w_glow + 1):
                    if (x + k) % 2 == 0:
                        P.p(x, my + k + wob, 'b0')
            if w_glow > 0:
                P.r(x, my - 2 + wob, x, my + 2 + wob, 'b1')
                P.r(x, my - 1 + wob, x, my + 1 + wob, 'b2')
            P.p(x, my + wob, 'b3' if not fade or f % 2 else 'b2')
        # mouth flare
        fr = 6 + (f % 3)
        if not fade:
            P.disc(mx, my, fr, 'b1', dither=True); P.disc(mx, my, fr - 3, 'b2'); P.disc(mx, my, 2, 'white')
        # head flare + sparks
        if head > 0:
            P.disc(head, my, 5, 'b2'); P.disc(head, my, 2, 'white')
        hx = max(head, 2)
        rs = random.Random(f)
        for _ in range(16):
            a = rs.uniform(-1.2, 1.2)
            d = rs.uniform(2, 16)
            P.p(hx + math.cos(a) * d, my + math.sin(a) * d * 1.4, rs.choice(['b2', 'b3', 'cry2', 'white']))
        for _ in range(10):  # sparks at the mouth
            P.p(mx + rs.uniform(-12, 4), my + rs.uniform(-10, 10), rs.choice(['b2', 'b3']))
        if head <= 0 and not fade:  # impact flash on the left edge
            P.disc(0, my, 10 + f % 3, 'b1', dither=True); P.disc(0, my, 6, 'b3')
    elif f < FIRE0 and f >= CHARGE1 - 6:  # charging glow
        P.disc(mx, my, 1 + (f - CHARGE1 + 6) // 2, 'b2', dither=True)

    # ---- the name: scrambled code where the beam has passed, then decrypting left -> right
    x = NX
    letter_i = 0
    colors = ['n0', 'n1', 'n2', 'n3', 'n4', 'n5']
    for ci, ch in enumerate(NAME):
        if ch == ' ':
            x += 4 * CELL
            continue
        lx = x
        x += 6 * CELL
        if f < FIRE0:
            continue
        burnt_at = FIRE0 + (mx - (lx + 15)) / (mx + 6) * (FIRE1 - FIRE0)
        if f < burnt_at:
            continue
        decrypt_at = FIRE1 + 1 + letter_i * 0.8
        glitch = f >= GLITCH0 and (f - GLITCH0) * 2 > letter_i % 5
        letter_i += 1
        rs = random.Random(f * 131 + ci)
        color = colors[min(5, (lx - NX) * 6 // NAME_W)]
        for r, row in enumerate(GLYPHS[ch]):
            for c, bit in enumerate(row):
                px, py = lx + c * CELL, NY + r * CELL
                if f < decrypt_at or glitch:
                    on = rs.random() < 0.45
                    if on:
                        P.r(px, py, px + CELL - 2, py + CELL - 2, 'code' if rs.random() < 0.6 else 'coded')
                elif bit == '1':
                    P.r(px, py, px + CELL - 1, py + CELL - 1, color)
                    P.p(px, py, 'star')  # bevel highlight
                    if f - decrypt_at < 2:
                        P.r(px, py, px + CELL - 1, py + CELL - 1, 'white')
        # underline shimmer sweeping across once decrypted
        if not glitch and f >= decrypt_at:
            sweep = (f - HOLD1) * 7 + NX
            if abs(lx - sweep) < 8:
                P.r(lx, NY - 2, lx + 5 * CELL, NY - 2, 'star2')

    # ---- status line under the name
    if FIRE0 <= f < GLITCH0:
        if f < HOLD1 + 2:
            msg = '> DECRYPTING PROFILE' + '.' * ((f // 3) % 4)
            col = 'code'
        else:
            msg = '> ACCESS GRANTED: STUDENT DEV / 3D GAMES / OFFLINE AI'
            msg = msg[:max(0, (f - HOLD1 - 2) * 4)]
            col = 'lime'
        P.small(msg, NX, NY + 7 * CELL + 9, col)
        if (f // 3) % 2:
            P.r(NX + len(msg) * 4, NY + 7 * CELL + 9, NX + len(msg) * 4 + 2, NY + 7 * CELL + 13, col)
    # binary drifting off the burnt line
    if FIRE0 <= f < FADE1 + 6:
        rs = random.Random(99)
        for k in range(18):
            bx = rs.randint(4, 190)
            if f >= FIRE0 + (mx - bx) / (mx + 6) * (FIRE1 - FIRE0):
                t = (f - FIRE0) * 0.8 + k
                by = my - 12 - (t * 1.5 % 30)
                P.small('1' if k % 2 else '0', bx, by, 'coded' if (k + f) % 3 else 'code')

    # vignette
    for y in range(H):
        for x in range(W):
            v = ((x - W / 2) / (W * 0.6)) ** 2 + ((y - H / 2) / (H * 0.7)) ** 2
            if v > 1 and (x + y) % 2 == 0:
                P.p(x, y, 'void')
    return P.im


def main():
    frames = [draw(f).resize((W * SCALE, H * SCALE), Image.NEAREST) for f in range(N)]
    durations = [MS] * N
    durations[-1] = 400  # short pause before it loops
    frames[0].save(OUT, save_all=True, append_images=frames[1:], duration=durations, loop=0, optimize=False, disposal=1)
    print(f'{OUT}: {os.path.getsize(OUT) // 1024} KB, {N} frames')


if __name__ == '__main__':
    main()
