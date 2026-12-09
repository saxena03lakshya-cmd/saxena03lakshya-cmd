#!/usr/bin/env python3
"""
Illustrated intro: an original crystal kaiju, glowing smoke, a laser that burns
LAKSHYA SAXENA onto the sky as scrambled code, which then decrypts.

  python3 scripts/kaiju_hd.py   -> assets/kaiju.webp (animated)

Drawn at 2x and downsampled for smooth edges; glows are Gaussian-blurred layers.
Needs Pillow with WebP. Not part of the daily refresh.
"""
import math
import os
import random

from PIL import Image, ImageChops, ImageDraw, ImageFilter

W, H, N, MS = 1200, 450, 72, 80
S = 2  # supersample
OUT = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), 'assets', 'kaiju.webp')
NAME = 'LAKSHYA SAXENA'

CHARGE1, FIRE0, FIRE1, HOLD1, FADE1, GLITCH0 = 16, 16, 26, 36, 42, 64
MOUTH = (604, 237)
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
SMALL = {
    'D': '110101101101110', 'E': '111100110100111', 'C': '111100100100111', 'R': '110101110101101', 'Y': '101101010010010',
    'P': '111101111100100', 'T': '111010010010010', 'I': '111010010010111', 'N': '101111111111101', 'G': '111100101101111',
    'O': '111101101101111', 'F': '111100110100100', 'L': '100100100100111', 'K': '101110100110101', 'S': '111100111001111',
    'A': '010101111101101', 'H': '101101111101101', 'X': '101101010101101', 'M': '101111111101101', 'U': '101101101101111',
    '>': '100010001010100', '.': '000000000000010', ' ': '000000000000000', '0': '111101101101111', '1': '010110010010111',
    '/': '001001010100100', ':': '000010000010000', '3': '111001111001111', 'V': '101101101101010',
}
CELL = 6
NAME_COLS = sum(6 if c != ' ' else 4 for c in NAME) - 1
NX, NY = 44, MOUTH[1] - 21


def rgb(h, a=255):
    return (int(h[1:3], 16), int(h[3:5], 16), int(h[5:7], 16), a)


def lerp(a, b, t):
    return tuple(int(a[i] + (b[i] - a[i]) * t) for i in range(len(a)))


def sc(pts):
    return [(x * S, y * S) for x, y in pts]


def layer():
    return Image.new('RGBA', (W * S, H * S), (0, 0, 0, 0))


def down(im):
    return im.resize((W, H), Image.LANCZOS)


def glow(im, radius):
    return im.filter(ImageFilter.GaussianBlur(radius))


def tint(mask, color):
    out = Image.new('RGBA', mask.size, color[:3] + (0,))
    out.putalpha(ImageChops.multiply(mask, Image.new('L', mask.size, color[3])))
    return out


# ---------------------------------------------------------------- static layers

def sky():
    im = Image.new('RGBA', (W, H))
    top, mid, low = rgb('#0d0830'), rgb('#2a0f78'), rgb('#7a2fd8')
    px = im.load()
    for y in range(H):
        t = y / H
        c = lerp(top, mid, t / 0.55) if t < 0.55 else lerp(mid, low, (t - 0.55) / 0.45)
        for x in range(W):
            px[x, y] = c
    d = ImageDraw.Draw(im)
    r = random.Random(3)
    for _ in range(260):
        x, y = r.randint(0, W), r.randint(0, int(H * 0.75))
        a = r.randint(60, 230)
        if r.random() < 0.08:
            d.ellipse([x - 1, y - 1, x + 1, y + 1], fill=(255, 240, 255, a))
        else:
            d.point((x, y), fill=(230, 220, 255, a))
    return im


def puff_cluster(d, pts, fill, line, lw):
    for x, y, r in pts:  # outlines first, then fills, so only the outer edge keeps a line
        d.ellipse([(x - r - lw) * S, (y - r - lw) * S, (x + r + lw) * S, (y + r + lw) * S], fill=line)
    for x, y, r in pts:
        d.ellipse([(x - r) * S, (y - r) * S, (x + r) * S, (y + r) * S], fill=fill)


rnd = random.Random(11)
SMOKE = []
for cx, cy, n, spread, rr in ((880, 230, 9, 70, 34), (960, 170, 8, 60, 30), (1010, 260, 9, 80, 36), (1060, 140, 6, 50, 24),
                              (1100, 300, 8, 70, 34), (1150, 220, 7, 60, 30), (1110, 90, 5, 40, 18), (1000, 330, 7, 70, 30), (1180, 340, 6, 50, 30)):
    for _ in range(n):
        SMOKE.append((cx + rnd.uniform(-spread, spread) * 0.8, cy + rnd.uniform(-spread, spread) * 0.6, rr * rnd.uniform(0.6, 1.15)))
WISPS = [(1190, 70, 10), (1170, 52, 7), (1150, 40, 5)]
GROUND_CLOUDS = []
for cx in range(-20, 1260, 46):
    GROUND_CLOUDS.append((cx + rnd.uniform(-10, 10), 432 + rnd.uniform(-8, 6), rnd.uniform(18, 34)))


def smoke_layer():
    L = layer()
    d = ImageDraw.Draw(L)
    puff_cluster(d, SMOKE + WISPS, rgb('#3a1f8a'), rgb('#21104f'), 3)
    # inner shading puffs
    for x, y, r in SMOKE[::2]:
        d.ellipse([(x - r * 0.55 - 6) * S, (y - r * 0.55 - 6) * S, (x + r * 0.55 - 6) * S, (y + r * 0.55 - 6) * S], fill=rgb('#4a2aa6'))
    return down(L)


def smoke_lit():
    L = layer()
    d = ImageDraw.Draw(L)
    puff_cluster(d, SMOKE, rgb('#e9b8ff'), rgb('#b26cf0'), 3)
    for x, y, r in SMOKE[::2]:
        d.ellipse([(x - r * 0.5 - 8) * S, (y - r * 0.5 - 8) * S, (x + r * 0.5 - 8) * S, (y + r * 0.5 - 8) * S], fill=rgb('#fff0ff'))
    return down(L)


# kaiju silhouette (facing left), in 1200x450 space
HEAD_TOP = [(598, 226), (606, 214), (626, 204), (652, 199), (676, 203), (694, 214), (702, 228)]
UPPER_JAW_BOTTOM = [(702, 236), (670, 236), (636, 234), (606, 232)]
LOWER_JAW = [(612, 250), (636, 248), (664, 247), (690, 250), (700, 262), (680, 272), (650, 270), (624, 262)]
BODY = [(694, 214), (720, 222), (748, 238), (782, 262), (820, 292), (856, 326), (884, 360), (900, 392), (896, 430), (872, 450),
        (842, 450), (836, 420), (812, 410), (780, 420), (764, 450), (716, 450), (724, 418), (714, 388), (700, 350), (690, 318), (684, 290), (690, 270), (700, 262), (702, 236)]
TAIL = [(880, 380), (930, 400), (990, 418), (1050, 422), (1110, 410), (1160, 386), (1200, 350)]
ARM = [(700, 300), (688, 318), (672, 332), (660, 346)]
SPINES = [(712, 214, 30), (736, 222, 44), (762, 238, 58), (790, 258, 70), (818, 282, 78), (846, 310, 80), (872, 340, 72), (896, 372, 62), (928, 396, 50), (968, 412, 40), (1010, 418, 32), (1056, 416, 26), (1100, 404, 20), (1140, 386, 16)]


def spine_shards(x, y, h, k):
    """Three angular crystal shards leaning up-right from the back at (x, y)."""
    shards = []
    lean = 0.35
    for j, (dx, hh, wd) in enumerate(((-8, 0.7, 7), (0, 1.0, 9), (9, 0.6, 6))):
        bx, by = x + dx, y + 4
        tx, ty = bx + h * hh * lean + (k % 2) * 3, by - h * hh
        shards.append([(bx - wd, by), (bx - wd * 0.6, by - h * hh * 0.55), (tx, ty), (bx + wd * 0.9, by - h * hh * 0.4), (bx + wd, by)])
    return shards


def kaiju_mask():
    M = Image.new('L', (W * S, H * S), 0)
    d = ImageDraw.Draw(M)
    d.polygon(sc(HEAD_TOP + UPPER_JAW_BOTTOM), fill=255)
    d.polygon(sc(LOWER_JAW), fill=255)
    d.polygon(sc(BODY), fill=255)
    for i in range(len(TAIL) - 1):
        t = i / (len(TAIL) - 1)
        wdt = (44 - 32 * t) * S
        d.line(sc([TAIL[i], TAIL[i + 1]]), fill=255, width=int(wdt))
        x, y = TAIL[i + 1]
        r = wdt / 2
        d.ellipse([x * S - r, y * S - r, x * S + r, y * S + r], fill=255)
    d.line(sc(ARM), fill=255, width=13 * S, joint='curve')
    for cx, cy in ((660, 346), ):
        for a in (-40, 0, 40):  # claws
            ex, ey = cx + math.cos(math.radians(110 + a)) * 16, cy + math.sin(math.radians(110 + a)) * 16
            d.line(sc([(cx, cy), (ex, ey)]), fill=255, width=4 * S)
    # feet claws
    for fx in (716, 730, 744, 842, 856, 870):
        d.polygon(sc([(fx - 8, 450), (fx - 14, 446), (fx - 4, 440)]), fill=255)
    return M


def kaiju_base(M):
    L = Image.new('RGBA', M.size, rgb('#160c33'))
    L.putalpha(M)
    d = ImageDraw.Draw(L)
    # scale texture: short dark/light arcs inside the body
    r = random.Random(5)
    tex = layer()
    td = ImageDraw.Draw(tex)
    for _ in range(900):
        x, y = r.uniform(680, 1180), r.uniform(210, 450)
        td.arc([(x - 7) * S, (y - 4) * S, (x + 7) * S, (y + 4) * S], 200, 340, fill=rgb('#2d1a5e'), width=2 * S)
    for k, y in enumerate(range(286, 420, 13)):  # belly plates
        td.arc([(688 + k * 2) * S, (y - 8) * S, (744 + k * 3) * S, (y + 8) * S], 20, 160, fill=rgb('#3a2470'), width=2 * S)
    tex.putalpha(ImageChops.multiply(tex.getchannel('A'), M))
    L = Image.alpha_composite(L, tex)
    # teeth
    d = ImageDraw.Draw(L)
    for i, tx in enumerate(range(612, 698, 11)):
        d.polygon(sc([(tx, 233), (tx + 4, 243), (tx + 8, 233)]), fill=rgb('#f4eaff'))
        d.polygon(sc([(tx + 4, 251), (tx + 8, 242), (tx + 12, 251)]), fill=rgb('#e4d8ff'))
    return L


def spines_layer(lit):
    """lit=0: dark crystal; lit=1: blazing edges."""
    L = layer()
    d = ImageDraw.Draw(L)
    for k, (x, y, h) in enumerate(SPINES):
        for sh in spine_shards(x, y, h, k):
            if lit:
                d.polygon(sc(sh), fill=rgb('#ff8af0'))
                cx = sum(p[0] for p in sh) / len(sh)
                cy = sum(p[1] for p in sh) / len(sh)
                mid = [(cx + (px - cx) * 0.8, cy + (py - cy) * 0.8 + 1) for px, py in sh]
                d.polygon(sc(mid), fill=rgb('#fff0ff'))
                inner = [(cx + (px - cx) * 0.55, cy + (py - cy) * 0.55 + 4) for px, py in sh]
                d.polygon(sc(inner), fill=rgb('#3a1a78'))
            else:
                d.polygon(sc(sh), fill=rgb('#231248'), outline=rgb('#4b2a96'))
                d.line(sc([sh[0], sh[2]]), fill=rgb('#3a2178'), width=2 * S)
    return down(L)


def rim_layer(M, color):
    """Light along the left-facing edges of the silhouette."""
    shifted = ImageChops.offset(M, 5 * S, 0)
    edge = ImageChops.subtract(M, shifted)
    return down(tint(edge.filter(ImageFilter.GaussianBlur(1.5 * S)), color))


def ground():
    L = layer()
    d = ImageDraw.Draw(L)
    puff_cluster(d, GROUND_CLOUDS, rgb('#3b1e86'), rgb('#22104e'), 3)
    pts = [(0, 450)]
    r = random.Random(9)
    for x in range(0, 1201, 24):
        pts.append((x, 440 + r.uniform(-6, 4)))
    pts.append((1200, 450))
    d.polygon(sc(pts), fill=rgb('#0e0724'))
    return down(L)


# ---------------------------------------------------------------- per-frame

def charge(f, i):
    """0..1 light level for spine i, measured from the tail end of the list."""
    n = len(SPINES)
    order = n - 1 - i  # tail first
    if f < CHARGE1:
        lit = f / CHARGE1 * (n + 3)
        return max(0.0, min(1.0, (lit - order) / 3))
    if f < FADE1:
        return 0.85 + 0.15 * ((f + i) % 2)
    if f < FADE1 + 12:
        return max(0.15, 1 - (f - FADE1) / 12)
    return 0.12 + 0.1 * math.sin(f * 0.5 + i)


def draw_name(d, f, mx):
    colors = [rgb('#00e5ff'), rgb('#4fb8ff'), rgb('#7f9cff'), rgb('#9d7bff'), rgb('#c47cf0'), rgb('#ff6bcb')]
    x = NX
    li = 0
    for ci, ch in enumerate(NAME):
        if ch == ' ':
            x += 4 * CELL
            continue
        lx = x
        x += 6 * CELL
        if f < FIRE0:
            continue
        burnt = FIRE0 + (mx - (lx + 30)) / (mx + 20) * (FIRE1 - FIRE0)
        if f < burnt:
            continue
        dec = FIRE1 + 1 + li * 0.8
        glitch = f >= GLITCH0 and (f - GLITCH0) * 2 > li % 5
        li += 1
        rs = random.Random(f * 131 + ci)
        t = (lx - NX) / (NAME_COLS * CELL)
        col = colors[min(5, int(t * 6))]
        for r, row in enumerate(GLYPHS[ch]):
            for c, bit in enumerate(row):
                px, py = lx + c * CELL, NY + r * CELL
                if f < dec or glitch:
                    if rs.random() < 0.45:
                        d.rectangle([px, py, px + CELL - 2, py + CELL - 2], fill=rgb('#2fd6a0') if rs.random() < 0.6 else rgb('#1a7a64'))
                elif bit == '1':
                    fill = rgb('#ffffff') if f - dec < 2 else col
                    d.rectangle([px, py, px + CELL - 1, py + CELL - 1], fill=fill)
                    d.rectangle([px, py, px + 1, py + 1], fill=(255, 255, 255, 200))


def draw_small(d, s, x, y, col, k=2):
    for ch in s:
        g = SMALL.get(ch, SMALL[' '])
        for i, b in enumerate(g):
            if b == '1':
                d.rectangle([x + (i % 3) * k, y + (i // 3) * k, x + (i % 3) * k + k - 1, y + (i // 3) * k + k - 1], fill=col)
        x += 4 * k


def main():
    print('building static layers…')
    base_sky = sky()
    smoke_dark, smoke_bright = smoke_layer(), smoke_lit()
    M = kaiju_mask()
    body = down(kaiju_base(M))
    rim_soft = rim_layer(M, rgb('#7a46e0', 210))
    rim_hot = rim_layer(M, rgb('#ff9af6', 255))
    sp_dark, sp_lit = spines_layer(0), spines_layer(1)
    sp_glow = glow(sp_lit, 10)
    gnd = ground()
    # smoke light falls off away from the spines
    light_mask = Image.new('L', (W, H), 0)
    ld = ImageDraw.Draw(light_mask)
    for x, y, h in SPINES:
        ld.ellipse([x - 40, y - h - 70, x + 140, y + 30], fill=255)
    light_mask = light_mask.filter(ImageFilter.GaussianBlur(40))
    bright_masked = smoke_bright.copy()
    bright_masked.putalpha(ImageChops.multiply(smoke_bright.getchannel('A'), light_mask))
    bg = Image.alpha_composite(base_sky, smoke_dark)

    frames = []
    mx, my = MOUTH
    for f in range(N):
        im = bg.copy()
        lvl = sum(charge(f, i) for i in range(len(SPINES))) / len(SPINES)
        # lit smoke
        if lvl > 0.02:
            a = bright_masked.copy()
            a.putalpha(a.getchannel('A').point(lambda v: int(v * min(0.7, lvl * 0.8))))
            im = Image.alpha_composite(im, a)
        im = Image.alpha_composite(im, body)
        beam_on = FIRE0 <= f < FADE1
        im = Image.alpha_composite(im, rim_soft)
        if beam_on:
            im = Image.alpha_composite(im, rim_hot)
        # spines: dark base, then per-spine lit overlay
        im = Image.alpha_composite(im, sp_dark)
        lit_frame = layer().resize((W, H))
        lmask = Image.new('L', (W, H), 0)
        lmd = ImageDraw.Draw(lmask)
        for i, (x, y, h) in enumerate(SPINES):
            v = int(255 * charge(f, i))
            if v:
                lmd.rectangle([x - 22, y - h - 14, x + h * 0.45 + 22, y + 10], fill=v)
        lmask = lmask.filter(ImageFilter.GaussianBlur(6))
        lit = sp_lit.copy()
        lit.putalpha(ImageChops.multiply(sp_lit.getchannel('A'), lmask))
        gl = sp_glow.copy()
        gl.putalpha(ImageChops.multiply(sp_glow.getchannel('A'), lmask))
        im = Image.alpha_composite(im, gl)
        im = Image.alpha_composite(im, lit)
        im = Image.alpha_composite(im, gl)

        fx = Image.new('RGBA', (W, H), (0, 0, 0, 0))
        d = ImageDraw.Draw(fx)
        # eye
        eye_a = 255 if (beam_on or f % 30 > 2) else 60
        d.ellipse([640, 212, 652, 218], fill=(255, 90, 230, eye_a))
        # mouth glow
        if beam_on or CHARGE1 - 6 <= f < FADE1 + 4:
            k = 1 if beam_on else (f - CHARGE1 + 7) / 7 if f < FIRE0 else max(0, 1 - (f - FADE1) / 4)
            d.polygon([(606, 233), (700, 237), (698, 249), (614, 249)], fill=(255, 140, 240, int(220 * k)))
        # beam
        head = None
        if beam_on:
            head = mx - (mx + 30) * (f - FIRE0 + 1) / (FIRE1 - FIRE0) if f < FIRE1 else -30
            fade = 1.0 if f < HOLD1 else max(0.0, 1 - (f - HOLD1) / (FADE1 - HOLD1))
            x0 = max(0, int(head))
            wob = [math.sin(x * 0.08 + f * 1.3) * 1.5 for x in range(0, mx + 1)]
            for w_, col in ((16, (190, 40, 220, int(150 * fade))), (8, (255, 90, 240, int(230 * fade))), (3, (255, 235, 255, int(255 * fade)))):
                pts_top = [(x, my - w_ / 2 + wob[x]) for x in range(x0, mx + 1, 6)]
                pts_bot = [(x, my + w_ / 2 + wob[x]) for x in range(mx, x0 - 1, -6)]
                if len(pts_top) > 1:
                    d.polygon(pts_top + pts_bot, fill=col)
            if fade > 0.5:
                d.ellipse([mx - 16, my - 14, mx + 16, my + 14], fill=(255, 120, 240, 230))
                d.ellipse([mx - 8, my - 7, mx + 8, my + 7], fill=(255, 255, 255, 255))
                if head > 0:
                    d.ellipse([head - 12, my - 10, head + 12, my + 10], fill=(255, 160, 245, 240))
            rs = random.Random(f)
            for _ in range(40):  # sparkles around the mouth, like embers
                a = rs.uniform(math.pi * 0.55, math.pi * 1.45)
                dist = rs.uniform(10, 90)
                sx, sy = mx + math.cos(a) * dist, my + math.sin(a) * dist * 0.9
                rr = rs.choice([1, 1, 1.5, 2])
                d.ellipse([sx - rr, sy - rr, sx + rr, sy + rr], fill=(255, rs.randint(150, 240), 255, int(rs.randint(120, 255) * fade)))
            if head is not None and head > 0:
                for _ in range(14):
                    sx, sy = head + rs.uniform(-20, 10), my + rs.uniform(-16, 16)
                    d.ellipse([sx - 1, sy - 1, sx + 1, sy + 1], fill=(255, 220, 255, 230))
        elif CHARGE1 - 6 <= f < FIRE0:
            rr = 3 + (f - CHARGE1 + 6) * 1.5
            d.ellipse([mx - rr, my - rr, mx + rr, my + rr], fill=(255, 150, 240, 200))
        # binary drifting off the burnt line
        if FIRE0 <= f < FADE1 + 8:
            rs = random.Random(99)
            for k in range(26):
                bx = rs.randint(30, 560)
                if f >= FIRE0 + (mx - bx) / (mx + 30) * (FIRE1 - FIRE0):
                    t = (f - FIRE0) * 0.9 + k * 1.7
                    by = my - 34 - (t * 3 % 90)
                    draw_small(d, '1' if k % 2 else '0', bx, by, (47, 214, 160, 120 + (k * 37) % 120), 2)
        # name + status
        draw_name(d, f, mx)
        if FIRE0 <= f < GLITCH0:
            if f < HOLD1 + 2:
                msg, col = '> DECRYPTING PROFILE' + '.' * ((f // 3) % 4), (47, 214, 160, 255)
            else:
                msg = '> ACCESS GRANTED: STUDENT DEV / 3D GAMES / OFFLINE AI'[:max(0, (f - HOLD1 - 2) * 4)]
                col = (180, 232, 85, 255)
            sy = NY + 7 * CELL + 16
            draw_small(d, msg, NX, sy, col, 2)
            if (f // 3) % 2:
                d.rectangle([NX + len(msg) * 8, sy, NX + len(msg) * 8 + 5, sy + 9], fill=col)
        im = Image.alpha_composite(im, glow(fx, 7))
        im = Image.alpha_composite(im, fx)
        im = Image.alpha_composite(im, gnd)
        # vignette
        frames.append(im.convert('RGB'))
        print(f'frame {f + 1}/{N}', end='\r')
    vig = Image.new('L', (W, H), 0)
    ImageDraw.Draw(vig).ellipse([-160, -140, W + 160, H + 140], fill=255)
    vig = vig.filter(ImageFilter.GaussianBlur(60))
    black = Image.new('RGB', (W, H), (4, 2, 14))
    frames = [Image.composite(fr, black, vig) for fr in frames]
    durations = [MS] * N
    durations[-1] = 500
    frames[0].save(OUT, save_all=True, append_images=frames[1:], duration=durations, loop=0, quality=82, method=4)
    print(f'\n{OUT}: {os.path.getsize(OUT) // 1024} KB, {N} frames')
    frames[30].save(OUT.replace('.webp', '-frame30.png'))
    frames[50].save(OUT.replace('.webp', '-frame50.png'))


if __name__ == '__main__':
    main()
