#!/usr/bin/env python3
"""
Pixel-art animated header: Lakshya's room on the Moon Base.

  python3 scripts/room.py        -> assets/room.gif

Drawn pixel by pixel at 320x180, then scaled 4x with hard edges. Every moving
part loops cleanly over N frames. Needs Pillow (pip install pillow); it is not
part of the daily refresh, so run it by hand only when the scene changes.
"""
import math
import os
import random

from PIL import Image, ImageDraw

W, H, SCALE, N, MS = 320, 180, 4, 48, 90
OUT = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), 'assets', 'room.gif')

PAL = {
    'void': '#05050f', 'sky0': '#07071a', 'sky1': '#120e38', 'sky2': '#24145a',
    'wall': '#1b1840', 'wall2': '#16143a', 'wallhi': '#25225a', 'ceil': '#0e0d26', 'light': '#c9d4ff', 'glow': '#3a3a80',
    'frame': '#3d3a78', 'frame2': '#5a56a8', 'floor': '#231c3e', 'floor2': '#1b1632', 'rug': '#3a2470', 'rug2': '#4b2f8c',
    'wood': '#5a3a52', 'wood2': '#432a40', 'desk': '#2e2a5c', 'desk2': '#3f3a7a', 'deskhi': '#5550a0',
    'mon': '#0c0c1c', 'bezel': '#2a2850', 'code0': '#00e5ff', 'code1': '#9d7bff', 'code2': '#b4e855', 'code3': '#ff6bcb', 'code4': '#ffc933', 'codebg': '#0b1026',
    'white': '#eef0ff', 'grey': '#8a8fb8', 'grey2': '#55597f', 'moon': '#5d5a86', 'moon2': '#46436e', 'moon3': '#7a77a6',
    'earth': '#2f7fe0', 'earth2': '#3fbf6a', 'cloud': '#e8f0ff', 'planet': '#ff9a5c', 'planet2': '#d9548f', 'ring': '#ffd7a8',
    'pink': '#ff4fbf', 'pinkd': '#7a2468', 'pinkg': '#43183f', 'cyan': '#00e5ff', 'cyand': '#0a5a72', 'lime': '#b4e855', 'limed': '#5d7a2a',
    'gold': '#ffc933', 'goldd': '#a8781a', 'violet': '#9d7bff', 'violetd': '#5a3fb0', 'violetdd': '#3a2878',
    'hair': '#1c1220', 'hair2': '#2e1f30', 'skin': '#c98e6b', 'hood': '#6a4bd6', 'hood2': '#4b33a6', 'chair': '#22213e', 'chair2': '#34325c',
    'cat': '#f0a050', 'cat2': '#c27832', 'leaf': '#4fbf6a', 'leaf2': '#2f8a4a', 'pot': '#c46a4a', 'pot2': '#8a4432',
    'lava': '#ff5f7a', 'lava2': '#ff9a5c', 'glass': '#2a1f50', 'red': '#ff5f57', 'green': '#28c840', 'amber': '#febc2e', 'steam': '#8a8fc8',
}
NAMES = list(PAL)
IDX = {k: i for i, k in enumerate(NAMES)}
FLAT = []
for k in NAMES:
    v = PAL[k]
    FLAT += [int(v[1:3], 16), int(v[3:5], 16), int(v[5:7], 16)]
FLAT += [0] * (768 - len(FLAT))

FONT = {  # 3x5
    'S': '111100111001111', 'H': '101101111101101', 'I': '111010010010111', 'P': '111101111100100', 'T': '111010010010010',
    'K': '101110100110101', 'A': '010101111101101', 'E': '111100110100111', 'R': '110101110101101', 'N': '101111111111101',
    'L': '100100100100111', 'Y': '101101010010010', 'X': '101101010101101', 'D': '110101101101110', 'V': '101101101101010', ' ': '000000000000000',
    '.': '000000000000010', '3': '111001111001111', 'O': '111101101101111', 'G': '111100101101111', 'M': '101111111101101', 'C': '111100100100111',
}


class Pix:
    def __init__(self):
        self.im = Image.new('P', (W, H), IDX['void'])
        self.im.putpalette(FLAT)
        self.d = ImageDraw.Draw(self.im)

    def r(self, x0, y0, x1, y1, c):  # inclusive rect
        if x1 >= x0 and y1 >= y0:
            self.d.rectangle([x0, y0, x1, y1], fill=IDX[c])

    def p(self, x, y, c):
        if 0 <= x < W and 0 <= y < H:
            self.im.putpixel((int(x), int(y)), IDX[c])

    def disc(self, cx, cy, rad, c):
        for y in range(-rad, rad + 1):
            for x in range(-rad, rad + 1):
                if x * x + y * y <= rad * rad + rad * 0.6:
                    self.p(cx + x, cy + y, c)

    def text(self, s, x, y, c, k=1):
        for ch in s:
            g = FONT.get(ch, FONT[' '])
            for i, b in enumerate(g):
                if b == '1':
                    self.r(x + (i % 3) * k, y + (i // 3) * k, x + (i % 3) * k + k - 1, y + (i // 3) * k + k - 1, c)
            x += 4 * k


rnd = random.Random(42)
STARS = [(rnd.randint(16, 146), rnd.randint(18, 76), rnd.random(), rnd.random() < 0.25) for _ in range(46)]
LEDS = [(x, y, rnd.choice(['green', 'cyan', 'amber', 'red']), rnd.randint(0, N - 1), rnd.choice([6, 8, 12, 16, 24])) for y in range(80, 146, 6) for x in (298, 302, 306)]
CODE = [(0, 14, 'code1'), (2, 22, 'code0'), (4, 18, 'code2'), (4, 10, 'code4'), (2, 26, 'code0'), (0, 8, 'code3'), (2, 16, 'code1'), (4, 24, 'code2')]


def tri(f, period):  # 0..1..0 over period frames
    t = (f % period) / period
    return 1 - abs(2 * t - 1)


def draw(f):
    P = Pix()
    ph = f / N * math.tau

    # ---- wall, ceiling, floor
    P.r(0, 0, W - 1, 127, 'wall')
    for x in range(0, W, 40):
        P.r(x, 6, x, 127, 'wall2')
        P.r(x + 1, 6, x + 1, 127, 'wallhi')
    P.r(0, 100, W - 1, 100, 'wall2')
    for x in range(20, W, 40):
        P.p(x, 9, 'wallhi'); P.p(x, 97, 'wallhi')
    P.r(0, 0, W - 1, 5, 'ceil')
    for x in (40, 120, 200, 280):
        P.r(x - 14, 4, x + 14, 5, 'light')
        for k in range(1, 4):
            P.r(x - 14 + k * 3, 5 + k, x + 14 - k * 3, 5 + k, 'glow')
    P.r(0, 128, W - 1, H - 1, 'floor')
    for i, y in enumerate((140, 156, 172)):
        P.r(0, y, W - 1, y, 'floor2')
        for x in range(i * 23 % 60, W, 60):
            P.r(x, y - (12 if y > 140 else 11), x, y - 1, 'floor2')
    P.r(0, 128, W - 1, 129, 'wall2')
    # rug (dithered ellipse)
    for y in range(146, 176):
        for x in range(150, 300):
            v = ((x - 225) / 74) ** 2 + ((y - 161) / 14) ** 2
            if v <= 1:
                P.p(x, y, 'rug2' if (v > 0.82 or ((x + y) % 2 == 0 and v < 0.35)) else 'rug')

    # ---- window onto the Moon Base
    P.r(10, 12, 152, 98, 'frame')
    P.r(11, 13, 151, 97, 'frame2')
    P.r(14, 16, 148, 94, 'sky0')
    for y in range(16, 95):  # dithered sky bands
        for x in range(14, 149):
            t = (y - 16) / 78
            if t > 0.45 and (x + y) % 2 == 0:
                P.p(x, y, 'sky1')
            if t > 0.7:
                P.p(x, y, 'sky1' if (x + y) % 2 else 'sky2')
    for sx, sy, s0, big in STARS:
        b = 0.5 + 0.5 * math.sin(ph * (1 + int(s0 * 3)) + s0 * 9)
        if b > 0.25:
            P.p(sx, sy, 'white' if b > 0.7 else 'grey')
            if big and b > 0.8:
                for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1)):
                    P.p(sx + dx, sy + dy, 'grey2')
    # earth with drifting clouds
    ex, ey, er = 118, 34, 13
    for y in range(-er, er + 1):
        for x in range(-er, er + 1):
            if x * x + y * y <= er * er:
                land = math.sin((x + f * 26 / N) * 0.45) + math.cos(y * 0.55 + x * 0.12) > 0.9
                cloud = math.sin(x * 0.55 - f * math.tau / N) * math.cos(y * 0.9 + x * 0.2) > 0.72
                c = 'cloud' if cloud else ('earth2' if land else 'earth')
                if x - y > er * 0.9:
                    c = 'violetdd' if not cloud else 'grey2'
                P.p(ex + x, ey + y, c)
    # ringed planet
    P.disc(38, 30, 5, 'planet')
    for x in range(-4, 2):
        P.p(37 + x // 2, 27 + abs(x) // 3, 'planet2')
    for x in range(-10, 11):
        y = round(-x * 0.3)
        if not (abs(x) < 5 and y > -1 and x > -2):
            P.p(38 + x, 31 + y, 'ring')
    # shooting star
    if 6 <= f < 16:
        k = f - 6
        hx, hy = 140 - k * 9, 20 + k * 4
        for t in range(7):
            P.p(hx + t * 2, hy - t, 'white' if t < 2 else 'grey')
    # spaceship crossing
    if 18 <= f < 46:
        sx = 150 - (f - 18) * 5.2
        sy = 58 + round(math.sin(f * 0.5))
        P.r(sx, sy, sx + 6, sy + 1, 'grey'); P.r(sx + 1, sy - 1, sx + 3, sy - 1, 'cyan'); P.p(sx + 7, sy, 'pink' if f % 2 else 'gold')
    # moon surface with the skate park from Skateboard Arena
    for x in range(14, 149):
        top = 80 + round(3 * math.sin(x * 0.07) + 2 * math.sin(x * 0.19))
        P.r(x, top, x, 94, 'moon2')
        P.p(x, top, 'moon3')
        if (x * 7) % 23 == 0:
            P.p(x, top + 3, 'moon')
    for t in range(0, 360, 6):  # track loop
        a = math.radians(t)
        rr = 1 + 0.25 * math.cos(3 * a)
        P.p(80 + round(math.sin(a) * 30 * rr), 87 + round(math.cos(a) * 4 * rr), 'grey')
    k = int(f / N * 60)
    for j in range(2):
        a = math.radians((k * 6 + j * 180) % 360)
        rr = 1 + 0.25 * math.cos(3 * a)
        P.p(80 + round(math.sin(a) * 30 * rr), 87 + round(math.cos(a) * 4 * rr), 'cyan' if j else 'pink')
    for x in range(-5, 6):  # dome
        hgt = round(math.sqrt(max(0, 25 - x * x)) * 0.9)
        P.r(80 + x, 85 - hgt, 80 + x, 85, 'moon3' if x < 0 else 'grey')
    P.p(80, 79, 'gold' if f % 12 < 6 else 'red')
    for lx in (30, 54, 108, 132):
        P.p(lx, 84, 'gold' if (f // 4 + lx) % 3 else 'amber')
    # window cross bars and shine
    P.r(80, 16, 81, 79, 'frame')
    P.r(14, 55, 148, 55, 'frame')
    for k2 in range(10):
        P.p(20 + k2, 24 - k2, 'frame2'); P.p(24 + k2, 24 - k2, 'frame2')

    # ---- neon sign
    on = f not in (5, 7, 31)
    P.text('SHIP IT', 170, 14, 'pinkd' if on else 'pinkg', 2)
    if on:
        P.text('SHIP IT', 170, 14, 'pink', 2)
        for x in range(168, 226, 2):
            P.p(x, 12, 'pinkg'); P.p(x + 1, 25, 'pinkg')
    # poster: Skateboard Arena
    P.r(240, 10, 278, 48, 'frame2'); P.r(242, 12, 276, 46, 'sky0')
    for i in range(14):
        P.p(244 + (i * 7) % 31, 14 + (i * 5) % 18, 'grey')
    P.disc(268, 18, 3, 'planet')
    P.r(242, 38, 276, 46, 'moon2')
    P.r(252, 35, 262, 36, 'lime'); P.p(253, 37, 'white'); P.p(261, 37, 'white')  # board
    P.r(255, 28, 258, 34, 'white'); P.r(255, 26, 258, 27, 'violet')  # rider
    P.text('ARENA', 247, 40, 'gold')
    # wall skateboard
    P.r(290, 10, 297, 62, 'lime'); P.r(291, 9, 296, 9, 'lime'); P.r(291, 63, 296, 63, 'lime')
    P.r(290, 30, 297, 40, 'violet'); P.r(293, 11, 294, 61, 'limed')
    for wy in (16, 56):
        P.r(288, wy, 289, wy + 2, 'white'); P.r(298, wy, 299, wy + 2, 'white')

    # ---- shelf and things on it
    P.r(164, 58, 282, 59, 'wood'); P.r(164, 60, 282, 60, 'wood2')
    P.r(170, 61, 171, 64, 'wood2'); P.r(275, 61, 276, 64, 'wood2')
    sway = round(math.sin(ph * 2))
    P.r(167, 51, 175, 57, 'pot'); P.r(167, 56, 175, 57, 'pot2')
    for lx, ly, c in ((169, 48, 'leaf'), (171, 45, 'leaf2'), (173, 47, 'leaf'), (168, 44, 'leaf'), (174, 43, 'leaf2'), (171, 41, 'leaf')):
        P.r(lx + (sway if ly < 46 else 0), ly, lx + 1 + (sway if ly < 46 else 0), ly + 3, c)
    for i, c in enumerate(('cyan', 'violet', 'pink', 'gold', 'lime')):  # books
        P.r(181 + i * 3, 46 + (i % 2) * 2, 182 + i * 3, 57, c)
    P.r(198, 46, 200, 57, 'grey2')
    P.r(204, 54, 210, 57, 'goldd'); P.r(206, 50, 208, 53, 'gold'); P.r(204, 45, 210, 49, 'gold'); P.p(207, 46, 'white')  # trophy
    P.r(215, 40, 221, 57, 'glass'); P.r(214, 54, 222, 57, 'grey2'); P.r(215, 38, 221, 39, 'grey2')  # lava lamp
    for j in range(3):
        by = 54 - ((f * (1 + j * 0.5) + j * 17) % 16)
        P.r(216 + j % 2 * 2, round(by), 218 + j % 2 * 2, round(by) + 1 + (j == 0), 'lava' if j != 1 else 'lava2')
    P.r(228, 44, 231, 55, 'white'); P.r(228, 42, 231, 43, 'red'); P.p(229, 41, 'red'); P.p(230, 41, 'red')  # rocket
    P.r(226, 52, 227, 57, 'red'); P.r(232, 52, 233, 57, 'red'); P.p(229, 47, 'cyan'); P.r(229, 56, 230, 57, 'grey')
    for i, c in enumerate(('violetd', 'cyand', 'pinkd')):  # game carts
        P.r(239, 53 - i * 4, 252, 57 - i * 4, c); P.r(242, 54 - i * 4, 249, 55 - i * 4, 'grey')
    P.r(258, 46, 261, 57, 'leaf2'); P.r(256, 49, 257, 52, 'leaf2'); P.r(262, 47, 263, 51, 'leaf2'); P.p(259, 45, 'pink')  # cactus
    P.r(267, 50, 274, 57, 'grey2'); P.r(268, 46, 273, 50, 'grey'); P.p(269, 48, 'cyan' if f % 16 else 'grey'); P.p(272, 48, 'cyan' if f % 16 else 'grey')
    P.p(270, 45, 'red' if f % 8 < 4 else 'grey2')

    # ---- server rack
    P.r(294, 70, 315, 150, 'chair'); P.r(295, 71, 314, 149, 'mon')
    for y in range(76, 146, 6):
        P.r(296, y, 313, y + 4, 'chair2')
    for lx, ly, c, o, per in LEDS:
        if (f + o) % per < per // 2:
            P.p(lx, ly, c)
    P.r(310, 78, 312, 78, 'cyand')

    # ---- desk
    P.r(152, 108, 288, 111, 'desk2'); P.r(152, 108, 288, 108, 'deskhi')
    P.r(154, 112, 157, 146, 'desk'); P.r(262, 112, 288, 142, 'desk'); P.r(264, 116, 286, 127, 'desk2'); P.r(264, 130, 286, 140, 'desk2')
    P.r(273, 121, 277, 121, 'grey'); P.r(273, 134, 277, 134, 'grey')
    # monitor A: code
    P.r(158, 70, 206, 102, 'bezel'); P.r(160, 72, 204, 100, 'codebg'); P.r(180, 103, 184, 107, 'bezel'); P.r(174, 107, 190, 107, 'grey2')
    off = f // 2
    for y in range(73, 99):
        row = (y + off) // 3
        if (y + off) % 3 == 0:
            ind, ln, c = CODE[row % len(CODE)]
            P.r(162 + ind * 2, y, min(162 + ind * 2 + ln, 202), y, c)
    if f % 12 < 6:
        P.r(196, 96, 198, 98, 'white')
    # monitor B: Skateboard Arena running
    P.r(208, 64, 264, 102, 'bezel'); P.r(210, 66, 262, 100, 'sky0')
    for i in range(9):
        P.p(212 + (i * 13) % 49, 68 + (i * 7) % 16, 'grey')
    P.disc(254, 72, 3, 'planet')
    P.r(210, 92, 262, 100, 'moon2'); P.r(210, 92, 262, 92, 'moon3')
    P.r(232, 88, 240, 91, 'moon'); P.r(234, 86, 238, 87, 'moon')  # ramp
    gx = 210 + (f * 52 // N)
    air = 0
    if 232 <= gx <= 244:
        air = round(8 * math.sin((gx - 232) / 12 * math.pi))
    gy = 90 - air
    P.r(gx - 3, gy, gx + 3, gy, 'lime'); P.p(gx - 2, gy + 1, 'white'); P.p(gx + 2, gy + 1, 'white')
    P.r(gx - 1, gy - 4, gx + 1, gy - 1, 'white'); P.r(gx - 1, gy - 6, gx + 1, gy - 5, 'violet')
    P.r(234, 103, 238, 107, 'bezel'); P.r(228, 107, 244, 107, 'grey2')
    # keyboard with RGB sweep, mouse, mug
    P.r(196, 104, 236, 107, 'chair')
    rgb = ['cyan', 'violet', 'pink', 'gold', 'lime']
    for kx in range(198, 235, 3):
        P.p(kx, 105, rgb[((kx - f * 2) // 6) % 5]); P.p(kx + 1, 106, rgb[((kx - f * 2) // 6 + 1) % 5])
    P.r(242, 105, 245, 107, 'grey')
    P.r(250, 100, 256, 107, 'white'); P.r(257, 102, 258, 105, 'white'); P.r(251, 101, 255, 101, 'hair2')
    for j in range(3):
        t = (f + j * 16) % N / N
        sy = 98 - round(t * 22)
        sx = 252 + j + round(math.sin(t * 9 + j) * 1.5)
        if t < 0.8:
            P.p(sx, sy, 'steam'); P.p(sx, sy - 1, 'steam' if t < 0.5 else 'grey2')

    # ---- you, from behind, coding
    bob = 1 if (f // 6) % 2 else 0
    P.r(208, 94, 236, 134, 'chair'); P.r(210, 92, 234, 93, 'chair'); P.r(212, 91, 232, 91, 'chair')
    P.r(212, 98, 232, 130, 'chair2')
    P.r(220, 135, 224, 143, 'grey2'); P.r(206, 144, 238, 145, 'grey2')
    for wx in (206, 216, 228, 238):
        P.r(wx - 1, 146, wx + 1, 147, 'chair')
    P.r(210, 96 + bob, 234, 104, 'hood')  # shoulders above chair
    P.r(212, 95 + bob, 232, 95 + bob, 'hood2')
    P.r(218, 92 + bob, 226, 95 + bob, 'skin')
    P.disc(222, 85 + bob, 7, 'hair')
    for hx in (217, 220, 224, 227):
        P.p(hx, 79 + bob, 'hair2')
    for hx in range(215, 230):  # headphones band
        hy = 78 + bob + round(((hx - 222) / 7.5) ** 2 * 5)
        P.p(hx, hy, 'lime')
    P.r(213, 84 + bob, 215, 89 + bob, 'violet'); P.r(229, 84 + bob, 231, 89 + bob, 'violet')
    P.p(214, 85 + bob, 'lime'); P.p(230, 85 + bob, 'lime')
    for hx in range(216, 229):  # monitor rim light
        P.p(hx, 79 + bob + (1 if abs(hx - 222) > 4 else 0), 'cyand')
    lt = 1 if f % 3 == 0 else 0
    rt = 1 if f % 3 == 1 else 0
    P.r(205, 100, 210, 103, 'hood2'); P.r(202, 102 - lt, 205, 104 - lt, 'skin')
    P.r(234, 100, 239, 103, 'hood2'); P.r(237, 102 - rt, 240, 104 - rt, 'skin')

    # ---- robot buddy
    by = 106 + round(2 * math.sin(ph * 2))
    P.disc(132, by, 5, 'grey'); P.r(128, by + 3, 136, by + 4, 'grey2')
    P.r(129, by - 2, 135, by + 1, 'mon')
    blink = f in (30, 31)
    if not blink:
        P.p(130 + (1 if (f // 12) % 2 else 0), by - 1, 'cyan'); P.p(133 + (1 if (f // 12) % 2 else 0), by - 1, 'cyan')
    P.r(132, by - 8, 132, by - 6, 'grey2'); P.p(132, by - 9, 'pink' if f % 8 < 4 else 'red')
    P.p(131, by + 6, 'gold' if f % 2 else 'amber'); P.p(133, by + 6, 'amber' if f % 2 else 'gold'); P.p(132, by + 7 + f % 2, 'red')
    for k3 in range(3):  # shadow
        P.r(127 + k3, 150 - 0, 137 - k3, 150, 'floor2')

    # ---- sleeping cat
    br = 1 if (f // 12) % 2 else 0
    P.r(60, 156 - br, 78, 162, 'cat'); P.r(62, 155 - br, 76, 155 - br, 'cat')
    for sx in (64, 68, 72):
        P.r(sx, 157 - br, sx + 1, 157 - br, 'cat2')
    P.r(76, 153, 84, 160, 'cat'); P.p(77, 152, 'cat'); P.p(83, 152, 'cat'); P.p(77, 151, 'cat2'); P.p(83, 151, 'cat2')
    P.r(79, 156, 80, 156, 'cat2'); P.r(82, 156, 83, 156, 'cat2'); P.p(81, 158, 'pot2')
    tail = [(58, 160), (56, 159), (55, 157)] if (f // 8) % 3 else [(58, 160), (56, 160), (54, 159)]
    for tx, ty in tail:
        P.r(tx, ty, tx + 1, ty + 1, 'cat2')
    if (f // 12) % 2:
        zt = (f % 24) / 24
        P.p(86 + round(zt * 6), 148 - round(zt * 10), 'grey')

    # ---- floor skateboard and big plant
    P.r(18, 166, 46, 167, 'violet'); P.p(17, 165, 'violet'); P.p(47, 165, 'violet')
    for wx in (22, 42):
        P.r(wx - 1, 168, wx + 1, 170, 'white')
    P.r(0, 132, 10, 150, 'pot'); P.r(0, 147, 10, 150, 'pot2')
    s2 = round(math.sin(ph * 2 + 1))
    for lx, ly, ln in ((2, 104, 26), (6, 110, 20), (9, 116, 15), (0, 120, 11)):
        for t in range(ln):
            xx = lx + round(math.sin(t * 0.25) * 2) + (s2 if t < ln // 2 else 0)
            P.p(xx, ly + t, 'leaf' if t % 3 else 'leaf2'); P.p(xx + 1, ly + t, 'leaf2')

    # vignette (dithered corners)
    for y in range(H):
        for x in range(W):
            v = ((x - W / 2) / (W * 0.62)) ** 2 + ((y - H / 2) / (H * 0.66)) ** 2
            if v > 1 and (x + y) % 2 == 0:
                P.p(x, y, 'void')
    return P.im


def main():
    frames = [draw(f).resize((W * SCALE, H * SCALE), Image.NEAREST) for f in range(N)]
    frames[0].save(OUT, save_all=True, append_images=frames[1:], duration=MS, loop=0, optimize=False, disposal=1)
    print(f'{OUT}: {os.path.getsize(OUT) // 1024} KB, {N} frames')


if __name__ == '__main__':
    main()
