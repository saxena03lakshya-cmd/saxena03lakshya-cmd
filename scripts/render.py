#!/usr/bin/env python3
"""
Draws every graphic on the profile README from live GitHub data.

  python3 scripts/render.py            # animated (what the README shows)
  STATIC=1 python3 scripts/render.py   # final frame only, handy for screenshots

Everything is plain SVG with CSS keyframes / SMIL, which GitHub allows inside <img>.
No third-party image services: the files live in assets/ and a daily GitHub Action
(.github/workflows/refresh.yml) re-runs this script and commits the result.
Standard library only.
"""
import base64
import datetime as dt
import html
import json
import math
import os
import re
import urllib.request

USER = os.environ.get('PROFILE_USER', 'saxena03lakshya-cmd')
NAME = 'Lakshya Saxena'
GAME_URL = 'https://saxena03lakshya-cmd.github.io/Skateboard-Arena/'
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
ASSETS = os.path.join(ROOT, 'assets')
STATIC = os.environ.get('STATIC') == '1'

# palette: the Moon Base map from Skateboard Arena
BG0, BG1 = '#07071a', '#1a1145'
CYAN, VIOLET, LIME, GOLD, PINK = '#00e5ff', '#9d7bff', '#b4e855', '#ffc933', '#ff6bcb'
TEXT, MUTED = '#eef0ff', '#9aa0c8'
FONT = "font-family=\"'Segoe UI', Inter, -apple-system, BlinkMacSystemFont, Roboto, Helvetica, Arial, sans-serif\""
MONO = "font-family=\"'JetBrains Mono', 'SFMono-Regular', Menlo, Consolas, 'Liberation Mono', monospace\""

esc = html.escape


def fetch(url, headers=None):
    req = urllib.request.Request(url, headers={'User-Agent': 'profile-readme-renderer', **(headers or {})})
    with urllib.request.urlopen(req, timeout=30) as r:
        return r.read().decode('utf-8')


def api(path):
    headers = {'Accept': 'application/vnd.github+json'}
    if os.environ.get('GITHUB_TOKEN'):
        headers['Authorization'] = 'Bearer ' + os.environ['GITHUB_TOKEN']
    return json.loads(fetch('https://api.github.com' + path, headers))


# ---------------------------------------------------------------- data

def contributions():
    """Daily contribution counts for the last year, from the public calendar."""
    page = fetch(f'https://github.com/users/{USER}/contributions')
    cells = re.findall(r'<td[^>]*data-date="(\d{4}-\d\d-\d\d)"[^>]*id="([^"]+)"[^>]*data-level="(\d)"', page)
    if not cells:
        cells = [(d, i, l) for i, d, l in re.findall(r'<td[^>]*id="([^"]+)"[^>]*data-date="(\d{4}-\d\d-\d\d)"[^>]*data-level="(\d)"', page)]
    tips = dict(re.findall(r'<tool-tip[^>]*for="([^"]+)"[^>]*>([^<]+)</tool-tip>', page))
    days = []
    for date, cid, level in cells:
        m = re.match(r'\s*(\d+|No) contribution', tips.get(cid, ''))
        count = 0 if not m or m.group(1) == 'No' else int(m.group(1))
        days.append({'date': date, 'level': int(level), 'count': count})
    days.sort(key=lambda d: d['date'])
    return days


def summarise(days):
    total = sum(d['count'] for d in days)
    active = sum(1 for d in days if d['count'])
    longest = run = 0
    for d in days:
        run = run + 1 if d['count'] else 0
        longest = max(longest, run)
    current = 0
    for d in reversed(days):
        if d['count']:
            current += 1
        elif current or d['date'] != days[-1]['date']:
            break
    best = max(days, key=lambda d: d['count']) if days else {'date': '-', 'count': 0}
    return {'total': total, 'active': active, 'longest': longest, 'current': current, 'best': best}


def repo_info():
    repos = [r for r in api(f'/users/{USER}/repos?per_page=100') if not r['fork']]
    langs = {}
    for r in repos:
        if r.get('language'):
            langs[r['language']] = langs.get(r['language'], 0) + max(1, r.get('size', 1))
    stars = sum(r['stargazers_count'] for r in repos)
    return {'count': len(repos), 'stars': stars, 'langs': sorted(langs.items(), key=lambda kv: -kv[1])[:5]}


# ---------------------------------------------------------------- helpers

def svg(w, h, body, extra_style=''):
    reduce = '@media (prefers-reduced-motion: reduce) { * { animation: none !important; } }'
    still = '* { animation-delay: 0s !important; animation-duration: 0s !important; }' if STATIC else ''
    return (f'<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}" viewBox="0 0 {w} {h}" role="img">'
            f'<style>{extra_style}{reduce}{still}</style>{body}</svg>')


def write(name, content):
    with open(os.path.join(ASSETS, name), 'w', encoding='utf-8') as f:
        f.write(content)


def stars_field(w, h, n, seed):
    rnd = seed
    out = []
    for i in range(n):
        rnd = (rnd * 9301 + 49297) % 233280
        x = rnd / 233280 * w
        rnd = (rnd * 9301 + 49297) % 233280
        y = rnd / 233280 * h
        r = 0.6 + (i % 3) * 0.45
        out.append(f'<circle class="tw" cx="{x:.1f}" cy="{y:.1f}" r="{r:.1f}" fill="#fff" style="animation-delay:{(i % 9) * 0.37:.2f}s"/>')
    return ''.join(out)


def chip(x, y, label, color):
    w = 14 + len(label) * 7.4
    return (f'<g transform="translate({x:.1f},{y})"><rect width="{w:.1f}" height="24" rx="12" fill="{color}" fill-opacity=".14" stroke="{color}" stroke-opacity=".55"/>'
            f'<text x="{w / 2:.1f}" y="16.5" text-anchor="middle" font-size="12" font-weight="600" fill="{color}" {MONO}>{esc(label)}</text></g>'), w


def chips(x, y, items):
    out = []
    for label, color in items:
        g, w = chip(x, y, label, color)
        out.append(g)
        x += w + 8
    return ''.join(out)


SKATER = (  # a little astronaut on a board, origin at the board's centre
    '<g>'
    f'<rect x="-15" y="-3" width="30" height="5" rx="2.5" fill="{LIME}"/>'
    '<circle cx="-9" cy="4" r="2.6" fill="#fff"/><circle cx="9" cy="4" r="2.6" fill="#fff"/>'
    '<rect x="-6" y="-17" width="12" height="14" rx="5" fill="#dfe3ff"/>'
    '<circle cx="0" cy="-24" r="8" fill="#eef1ff"/>'
    f'<rect x="-5" y="-28" width="10" height="7" rx="3.5" fill="{VIOLET}"/>'
    '<rect x="-12" y="-15" width="6" height="3" rx="1.5" fill="#dfe3ff" transform="rotate(-25 -9 -13)"/>'
    '<rect x="6" y="-15" width="6" height="3" rx="1.5" fill="#dfe3ff" transform="rotate(25 9 -13)"/>'
    '</g>'
)


# ---------------------------------------------------------------- graphics

# 5x7 pixel font for the title screen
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


def hero(s=None, info=None):
    """A game title screen: boot, the name drops in as pixel blocks, the skater grinds across it."""
    s = s or {'total': 0, 'active': 0, 'longest': 0}
    info = info or {'count': 0}
    w, h = 1200, 440
    px, cell = 11, 12
    top, ground = 148, 338
    word = NAME.upper()
    # lay out the letters
    letters, x = [], 0
    for ch in word:
        if ch == ' ':
            x += cell * 3
            continue
        letters.append((ch, x))
        x += cell * 6
    width = x - cell
    x0 = (w - width) / 2
    letters = [(ch, x0 + lx) for ch, lx in letters]

    # ---- the skater's run: roll in, ollie onto the name, grind it, kickflip off, roll out (one loop = P seconds)
    P, START = 7.0, 2.6
    lift = 15  # board height above whatever it rides on (the sprite is drawn scaled 1.5x)
    gx0, gx1 = x0 - 4, x0 + width + 4
    pts, marks = [], {}

    def add(xx, yy):
        pts.append((xx, yy))

    add(-80, ground - lift)
    for i in range(1, 11):  # roll in
        add(-80 + (gx0 - 150 + 80) * i / 10, ground - lift)
    marks['ollie'] = len(pts) - 1
    for i in range(1, 21):  # ollie arc up onto the rail
        t = i / 20
        xx = gx0 - 150 + 150 * t
        yy = (ground - lift) + ((top - lift) - (ground - lift)) * t - 70 * math.sin(math.pi * t) * (1 - t * 0.4)
        add(xx, yy)
    marks['grind0'] = len(pts) - 1
    for i in range(1, 41):  # grind along the tops of the letters
        add(gx0 + (gx1 - gx0) * i / 40, top - lift)
    marks['grind1'] = len(pts) - 1
    for i in range(1, 21):  # pop off with a kickflip and land
        t = i / 20
        xx = gx1 + 170 * t
        yy = (top - lift) + ((ground - lift) - (top - lift)) * t * t - 60 * math.sin(math.pi * t)
        add(xx, yy)
    marks['land'] = len(pts) - 1
    for i in range(1, 11):  # roll out
        add(gx1 + 170 + (w + 80 - gx1 - 170) * i / 10, ground - lift)
    seg = [0.0]
    for i in range(1, len(pts)):
        seg.append(seg[-1] + math.dist(pts[i - 1], pts[i]))
    L = seg[-1]
    frac = {k: seg[v] / L for k, v in marks.items()}
    # time spent on each part of the run (fractions of P)
    T = {'ollie': 0.16, 'grind0': 0.27, 'grind1': 0.66, 'land': 0.78}
    key_times = '0;' + ';'.join(f"{T[k]:.3f}" for k in ['ollie', 'grind0', 'grind1', 'land']) + ';1'
    key_points = '0;' + ';'.join(f"{frac[k]:.4f}" for k in ['ollie', 'grind0', 'grind1', 'land']) + ';1'
    path_d = 'M' + ' L'.join(f'{a:.1f},{b:.1f}' for a, b in pts)

    def when(xx):  # time in the loop (fraction) when the skater passes x during the grind
        return T['grind0'] + (xx - gx0) / (gx1 - gx0) * (T['grind1'] - T['grind0'])

    # ---- the letters: dropped in once, then each dips as the board grinds over it
    blocks, style_extra = [], []
    for i, (ch, lx) in enumerate(letters):
        rects = []
        for r, row in enumerate(GLYPHS[ch]):
            for c, bit in enumerate(row):
                if bit == '1':
                    rects.append(f'<rect x="{lx + c * cell:.1f}" y="{top + r * cell}" width="{px}" height="{px}" rx="2"/>')
        t = when(lx + cell * 2.5) * 100
        a, b, c2 = max(0, t - 2.5), t, min(100, t + 4)
        style_extra.append(f'@keyframes dip{i} {{ 0%, {a:.2f}% {{ transform: none }} {b:.2f}% {{ transform: translateY(7px) }} {c2:.2f}%, 100% {{ transform: none }} }}'
                           f'.d{i} {{ animation: dip{i} {P}s linear {START}s infinite }}')
        blocks.append(f'<g class="drop" style="animation-delay:{0.9 + i * 0.07:.2f}s"><g class="d{i}">{"".join(rects)}</g></g>')
        # the shine on the top row of each letter (the "rail")
    # ---- trick call-outs, timed to the run
    def callout(text, color, t0, t1, xx, yy, size=22):
        k0, k1 = t0 * 100, t1 * 100
        name = f'co{abs(hash(text)) % 10000}'
        style_extra.append(f'@keyframes {name} {{ 0%, {max(0, k0 - 0.1):.2f}% {{ opacity: 0; transform: translateY(6px) }} {k0 + 2:.2f}%, {k1 - 3:.2f}% {{ opacity: 1; transform: none }} {k1:.2f}%, 100% {{ opacity: 0; transform: translateY(-10px) }} }}'
                           f'.{name} {{ opacity: 0; animation: {name} {P}s linear {START}s infinite }}')
        return f'<text class="{name}" x="{xx:.0f}" y="{yy}" text-anchor="middle" font-size="{size}" font-weight="900" fill="{color}" letter-spacing="2" {FONT}>{esc(text)}</text>'

    calls = (callout('OLLIE', CYAN, T['ollie'], T['grind0'] + 0.04, max(gx0 - 60, 90), top - 50)
             + callout('50-50 GRIND', LIME, T['grind0'] + 0.03, T['grind1'], w / 2, top - 62)
             + callout('KICKFLIP!', PINK, T['grind1'], T['land'] + 0.03, min(gx1 + 60, w - 110), top - 50)
             + callout(f"+{s['total']:,} XP", GOLD, T['land'], 0.97, min(gx1 + 150, w - 90), ground - 64, 26))

    # sparks while grinding, flip while airborne off the end
    g0, g1, fl0, fl1 = T['grind0'], T['grind1'], T['grind1'] + 0.01, T['land'] - 0.01
    style_extra.append(f'@keyframes spark {{ 0%, {g0 * 100:.2f}% {{ opacity: 0 }} {g0 * 100 + 1:.2f}%, {g1 * 100:.2f}% {{ opacity: 1 }} {g1 * 100 + 0.5:.2f}%, 100% {{ opacity: 0 }} }}'
                       f'.sparks {{ opacity: 0; animation: spark {P}s linear {START}s infinite }}'
                       f'.sp {{ animation: fly .28s linear infinite }} @keyframes fly {{ from {{ transform: none; opacity: 1 }} to {{ transform: translate(-26px, -12px); opacity: 0 }} }}')
    sparks = '<g class="sparks">' + ''.join(
        f'<circle class="sp" cx="{-14 + k * 3}" cy="10" r="{1.6 + (k % 2) * 0.6}" fill="{GOLD if k % 2 else "#fff"}" style="animation-delay:{k * 0.05:.2f}s"/>' for k in range(6)) + '</g>'
    flip = (f'<animateTransform attributeName="transform" type="scale" dur="{P}s" begin="{START}s" repeatCount="indefinite" calcMode="linear" '
            f'keyTimes="0;{fl0:.3f};{(fl0 + fl1) / 2:.3f};{fl1:.3f};1" values="1 1;1 1;1 -1;1 1;1 1"/>') if not STATIC else ''
    rider_inner = f'<g transform="scale(1.5)"><g>{SKATER}{flip}</g></g>{sparks}'
    if STATIC:
        rider = f'<g transform="translate({x0 + width * 0.42:.1f},{top - lift})">{rider_inner}</g>'
    else:
        rider = (f'<g class="rider"><animateMotion dur="{P}s" begin="{START}s" repeatCount="indefinite" calcMode="linear" '
                 f'keyTimes="{key_times}" keyPoints="{key_points}" path="{path_d}"/>{rider_inner}</g>')

    # ---- HUD with live numbers
    hud = (f'<g class="boot2" {MONO} font-size="14" font-weight="700">'
           f'<text x="40" y="44" fill="{MUTED}">SCORE <tspan fill="{GOLD}">{s["total"]:06d}</tspan></text>'
           f'<text x="210" y="44" fill="{MUTED}">STREAK <tspan fill="{CYAN}">{s["longest"]:02d}d</tspan></text>'
           f'<text x="370" y="44" fill="{MUTED}">REPOS <tspan fill="{VIOLET}">{info["count"]:02d}</tspan></text>'
           f'<text x="{w - 40}" y="44" text-anchor="end" fill="{MUTED}">PLAYER 1 · <tspan fill="{LIME}">LAKSHYA</tspan></text></g>')
    levels = ['LEVEL 1 · 3D GAMES FOR THE BROWSER', 'LEVEL 2 · OFFLINE AI ASSISTANTS', 'LEVEL 3 · IDEAS INTO PRODUCTS']
    rotor = ''.join(f'<text class="lvl" x="{w / 2}" y="{ground + 50}" text-anchor="middle" font-size="16" font-weight="700" letter-spacing="3" fill="{TEXT}" {MONO} style="animation-delay:{2.6 + i * 4}s">{esc(t)}</text>' for i, t in enumerate(levels))
    grid = ''.join(f'<line x1="{w / 2 + (k - 10) * 30:.0f}" y1="{ground + 8}" x2="{w / 2 + (k - 10) * 150:.0f}" y2="{h}" stroke="{VIOLET}" stroke-opacity=".18"/>' for k in range(21))
    grid += ''.join(f'<line x1="0" y1="{ground + 8 + d * d * 2.2:.0f}" x2="{w}" y2="{ground + 8 + d * d * 2.2:.0f}" stroke="{VIOLET}" stroke-opacity="{0.22 - d * 0.012:.2f}"/>' for d in range(1, 10))

    body = f"""
<defs>
  <linearGradient id="sky" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="{BG0}"/><stop offset=".7" stop-color="{BG1}"/><stop offset="1" stop-color="#2a1660"/></linearGradient>
  <linearGradient id="name" gradientUnits="userSpaceOnUse" x1="{x0}" y1="0" x2="{x0 + width}" y2="0"><stop offset="0" stop-color="{CYAN}"/><stop offset=".5" stop-color="{VIOLET}"/><stop offset="1" stop-color="{PINK}"/></linearGradient>
  <pattern id="scan" width="4" height="4" patternUnits="userSpaceOnUse"><rect width="4" height="2" fill="#000" fill-opacity=".22"/></pattern>
  <radialGradient id="vig" cx=".5" cy=".5" r=".75"><stop offset=".6" stop-color="#000" stop-opacity="0"/><stop offset="1" stop-color="#000" stop-opacity=".65"/></radialGradient>
  <radialGradient id="planet" cx=".35" cy=".35"><stop offset="0" stop-color="#ffb26b"/><stop offset=".6" stop-color="#d9548f"/><stop offset="1" stop-color="#5a2a7a"/></radialGradient>
  <clipPath id="clip"><rect width="{w}" height="{h}" rx="22"/></clipPath>
</defs>
<g clip-path="url(#clip)">
  <rect width="{w}" height="{h}" fill="url(#sky)"/>
  {stars_field(w, ground, 120, 13)}
  <g class="drift"><circle cx="96" cy="262" r="26" fill="url(#planet)" opacity=".85"/><ellipse cx="96" cy="264" rx="44" ry="8" fill="none" stroke="#ffd7a8" stroke-opacity=".5" stroke-width="2" transform="rotate(-14 96 264)"/></g>
  <rect x="0" y="{ground + 8}" width="{w}" height="{h - ground}" fill="#120b30"/>
  {grid}
  <line x1="0" y1="{ground + 8}" x2="{w}" y2="{ground + 8}" stroke="{CYAN}" stroke-opacity=".6" stroke-width="2"/>
  <g class="boot" {MONO}>
    <text x="{w / 2}" y="190" text-anchor="middle" font-size="16" fill="{LIME}">LAKSHYA_OS v2.0 · loading skater…</text>
    <rect x="{w / 2 - 150}" y="208" width="300" height="10" rx="5" fill="#1f1a46"/>
    <rect class="bar" x="{w / 2 - 150}" y="208" width="300" height="10" rx="5" fill="{LIME}"/>
  </g>
  {hud}
  <g fill="url(#name)">{''.join(blocks)}</g>
  <rect x="{x0 - 6:.0f}" y="{top - 3}" width="{width + 12:.0f}" height="3" rx="1.5" fill="#fff" fill-opacity=".55" class="boot2"/>
  {calls}
  {rider}
  {rotor}
  <text class="start" x="{w / 2}" y="{h - 22}" text-anchor="middle" font-size="15" font-weight="800" letter-spacing="4" fill="{GOLD}" {FONT}>▶ PRESS START</text>
  <rect width="{w}" height="{h}" fill="url(#scan)"/>
  <rect width="{w}" height="{h}" fill="url(#vig)"/>
</g>
<rect x=".5" y=".5" width="{w - 1}" height="{h - 1}" rx="22" fill="none" stroke="{VIOLET}" stroke-opacity=".4"/>"""
    style = f"""
.tw {{ animation: tw 3.4s ease-in-out infinite alternate; opacity: .3 }} @keyframes tw {{ to {{ opacity: .95 }} }}
.drift {{ animation: drift 16s ease-in-out infinite alternate }} @keyframes drift {{ to {{ transform: translate(-22px, 8px) }} }}
.boot {{ animation: bootout .3s ease 1s forwards }} @keyframes bootout {{ to {{ opacity: 0 }} }}
.bar {{ transform-box: fill-box; transform-origin: left; animation: load .9s cubic-bezier(.3,.8,.3,1) forwards; transform: scaleX(0) }}
@keyframes load {{ to {{ transform: scaleX(1) }} }}
.boot2 {{ opacity: 0; animation: in .4s ease 1.1s forwards }} @keyframes in {{ to {{ opacity: 1 }} }}
.drop {{ opacity: 0; animation: drop .6s cubic-bezier(.3,1.6,.5,1) forwards }}
@keyframes drop {{ from {{ opacity: 0; transform: translateY(-260px) }} 60% {{ opacity: 1 }} to {{ opacity: 1; transform: none }} }}
.lvl {{ opacity: 0; animation: cycle 12s infinite }}
@keyframes cycle {{ 0% {{ opacity: 0 }} 4%, 30% {{ opacity: 1 }} 34%, 100% {{ opacity: 0 }} }}
.rider {{ opacity: 0; animation: in .01s linear {START}s forwards }}
.start {{ opacity: 0; animation: blink 1.1s steps(1) 2.2s infinite }} @keyframes blink {{ 0% {{ opacity: 1 }} 50% {{ opacity: 0 }} }}
{''.join(style_extra)}"""
    if STATIC:
        style += '.drop,.boot2,.start{opacity:1}.boot{opacity:0}.lvl{opacity:0}.lvl:first-of-type{opacity:1}'
    return svg(w, h, body, style)


def typing():
    """Name typed out under the room scene, then cycling lines, like a terminal."""
    w, h, size = 1200, 120, 40
    cw = size * 0.6  # monospace advance
    lines = ["Hi, I'm Lakshya Saxena.", 'I build 3D games for the browser.', 'I build AI that runs offline.', 'I turn ideas into things people use.']
    TYPE, HOLD, DEL, GAP = 0.075, 2.2, 0.03, 0.35
    spans, total, carets = [], 0.0, []
    sched = []
    for ln in lines:
        start = total
        total += len(ln) * TYPE + HOLD + len(ln) * DEL + GAP
        sched.append((ln, start))
    rules = []
    for li, (ln, start) in enumerate(sched):
        x0 = (w - len(ln) * cw) / 2
        chars = []
        n = len(ln)
        for i, ch in enumerate(ln):
            on = start + (i + 1) * TYPE
            off = start + n * TYPE + HOLD + (n - i) * DEL
            k0, k1 = on / total * 100, off / total * 100
            rules.append(f'.c{li}_{i}{{animation:a{li}_{i} {total:.2f}s steps(1) infinite}}'
                         f'@keyframes a{li}_{i}{{0%{{opacity:0}}{k0:.3f}%{{opacity:1}}{k1:.3f}%{{opacity:0}}}}')
            chars.append(f'<tspan class="c{li}_{i}" x="{x0 + i * cw:.1f}">{esc(ch) if ch != " " else "&#160;"}</tspan>')
        spans.append(f'<text y="72" font-size="{size}" font-weight="700" fill="url(#tg)" {MONO}>{"".join(chars)}</text>')
        # caret positions for this line
        for i in range(n + 1):
            carets.append((start + i * TYPE, x0 + i * cw))
        for i in range(n, -1, -1):
            carets.append((start + n * TYPE + HOLD + (n - i) * DEL, x0 + i * cw))
    carets.sort()
    kt = ';'.join(f'{t / total:.4f}' for t, _ in carets)
    vals = ';'.join(f'{x + 2:.1f}' for _, x in carets)
    if not kt.startswith('0.0000'):
        kt = '0;' + kt
        vals = f'{carets[0][1] + 2:.1f};' + vals
    caret = (f'<rect class="cur" x="{carets[0][1]:.1f}" y="40" width="{cw * 0.55:.1f}" height="42" fill="{LIME}">'
             + ('' if STATIC else f'<animate attributeName="x" dur="{total:.2f}s" repeatCount="indefinite" calcMode="discrete" keyTimes="{kt}" values="{vals}"/>') + '</rect>')
    body = (f'<defs><linearGradient id="tg" x1="0" x2="1"><stop offset="0" stop-color="{CYAN}"/><stop offset=".5" stop-color="{VIOLET}"/><stop offset="1" stop-color="{PINK}"/></linearGradient></defs>'
            + ''.join(spans) + caret)
    style = ''.join(rules) + '.cur{animation:blink 1s steps(1) infinite}@keyframes blink{50%{opacity:0}}'
    if STATIC:
        style = '[class^=c0_]{opacity:1}' + '[class^=c1_],[class^=c2_],[class^=c3_]{opacity:0}'
    return svg(w, h, body, style)


def about():
    w, h = 1200, 300
    rows = [
        ('name', f'"{NAME}"', TEXT),
        ('role', '"student developer"', TEXT),
        ('builds', '[ 3D web games, offline AI assistants, full-stack web apps ]', CYAN),
        ('now', '"Skateboard Arena: multiplayer skating in the browser"', LIME),
        ('stack', '[ three.js, TypeScript, Next.js, Python, WebRTC ]', VIOLET),
        ('motto', '"ship it first, then make it smooth"', GOLD),
        ('open_to', '[ collaborations, hackathons, internships ]', PINK),
    ]
    lines = []
    for i, (k, v, color) in enumerate(rows):
        y = 104 + i * 26
        lines.append(f'<g class="row" style="animation-delay:{0.5 + i * 0.32:.2f}s"><text x="44" y="{y}" font-size="16" {MONO}>'
                     f'<tspan fill="{VIOLET}">{esc(k)}</tspan><tspan fill="{MUTED}">: </tspan><tspan fill="{color}">{esc(v)}</tspan></text></g>')
    cursor_y = 104 + len(rows) * 26
    body = f'''
<rect width="{w}" height="{h}" rx="18" fill="#0d0d22"/>
<rect x=".5" y=".5" width="{w - 1}" height="{h - 1}" rx="18" fill="none" stroke="#2c2c5a"/>
<rect width="{w}" height="40" rx="18" fill="#15153a"/><rect y="22" width="{w}" height="18" fill="#15153a"/>
<circle cx="26" cy="20" r="6" fill="#ff5f57"/><circle cx="46" cy="20" r="6" fill="#febc2e"/><circle cx="66" cy="20" r="6" fill="#28c840"/>
<text x="{w / 2}" y="25" text-anchor="middle" font-size="13" fill="{MUTED}" {MONO}>lakshya@moonbase: ~/about.yml</text>
<text x="44" y="76" font-size="16" fill="{LIME}" {MONO}>$ <tspan fill="{TEXT}">cat about.yml</tspan></text>
{''.join(lines)}
<text x="44" y="{cursor_y}" font-size="16" fill="{LIME}" {MONO} class="row" style="animation-delay:{0.5 + len(rows) * 0.32:.2f}s">$ <tspan class="cur" fill="{TEXT}">▋</tspan></text>'''
    style = '''
.row { opacity: 0; animation: in .35s ease forwards }
@keyframes in { from { opacity: 0; transform: translateX(-6px) } to { opacity: 1; transform: none } }
.cur { animation: blink 1s steps(1) infinite }
@keyframes blink { 50% { opacity: 0 } }'''
    if STATIC:
        style += '.row{opacity:1}'
    return svg(w, h, body, style)


def skate_graph(days, s):
    w, h = 1200, 330
    weeks = []
    for i in range(0, len(days), 7):
        weeks.append(days[i:i + 7])
    cols = len(weeks)
    cell, gap = 15, 4
    grid_w = cols * (cell + gap) - gap
    gx = (w - grid_w) / 2
    gy = 190
    palette = ['#1b1b3a', '#3b2f7a', '#6a4bd6', '#22b8e6', LIME]
    cells = []
    for c, wk in enumerate(weeks):
        for r, d in enumerate(wk):
            lvl = d['level']
            cells.append(f'<rect x="{gx + c * (cell + gap):.1f}" y="{gy + r * (cell + gap):.1f}" width="{cell}" height="{cell}" rx="3.5" fill="{palette[lvl]}">'
                         f'<title>{d["count"]} on {d["date"]}</title></rect>')
    # terrain: each week's total becomes a ramp the skater rides over
    peak = max([sum(d['count'] for d in wk) for wk in weeks] + [1])
    base = gy - 18
    pts = []
    for c, wk in enumerate(weeks):
        x = gx + c * (cell + gap) + cell / 2
        tot = sum(d['count'] for d in wk)
        lift = 0 if tot == 0 else 16 + 92 * math.log1p(tot) / math.log1p(peak)
        pts.append((x, base - lift))
    path = f'M{gx - 30:.1f},{base} L{pts[0][0]:.1f},{pts[0][1]:.1f}'
    for i in range(1, len(pts)):
        (x0, y0), (x1, y1) = pts[i - 1], pts[i]
        mx = (x0 + x1) / 2
        path += f' C{mx:.1f},{y0:.1f} {mx:.1f},{y1:.1f} {x1:.1f},{y1:.1f}'
    path += f' L{gx + grid_w + 30:.1f},{base}'
    ramps = ''.join(
        f'<path d="M{x - 13:.1f},{base} Q{x:.1f},{y - 6:.1f} {x + 13:.1f},{base}Z" fill="{VIOLET}" fill-opacity=".22"/>'
        f'<circle cx="{x:.1f}" cy="{y - 16:.1f}" r="5" fill="{GOLD}" class="coin" style="animation-delay:{(i % 7) * 0.3:.1f}s"/>'
        for i, (x, y) in enumerate(pts) if y < base)
    motion = '' if STATIC else f'<animateMotion dur="16s" repeatCount="indefinite" rotate="auto" path="{path}"/>'
    rider = f'<g>{SKATER}{motion}</g>' if not STATIC else f'<g transform="translate({gx + grid_w * .35:.1f},{base})">{SKATER}</g>'
    best = s['best']
    try:
        best_label = dt.date.fromisoformat(best['date']).strftime('%d %b')
    except ValueError:
        best_label = best['date']
    body = f'''
<defs><linearGradient id="bg" x1="0" y1="0" x2="1" y2="1"><stop offset="0" stop-color="{BG0}"/><stop offset="1" stop-color="{BG1}"/></linearGradient></defs>
<rect width="{w}" height="{h}" rx="20" fill="url(#bg)"/>
<rect x=".5" y=".5" width="{w - 1}" height="{h - 1}" rx="20" fill="none" stroke="{VIOLET}" stroke-opacity=".3"/>
{stars_field(w, 120, 40, 3)}
<text x="{gx:.1f}" y="44" font-size="20" font-weight="800" fill="{TEXT}" {FONT}>commit skating</text>
<text x="{gx:.1f}" y="66" font-size="13" fill="{MUTED}" {MONO}>my real contribution graph · every active week is a ramp · redrawn daily</text>
<text x="{gx + grid_w:.1f}" y="44" text-anchor="end" font-size="20" font-weight="800" fill="{LIME}" {MONO}>{s['total']}<tspan font-size="13" fill="{MUTED}" font-weight="400"> contributions</tspan></text>
<text x="{gx + grid_w:.1f}" y="66" text-anchor="end" font-size="13" fill="{MUTED}" {MONO}>{s['active']} active days · best {best['count']} on {esc(best_label)}</text>
<line x1="{gx - 30:.1f}" y1="{base}" x2="{gx + grid_w + 30:.1f}" y2="{base}" stroke="#2f2f5e" stroke-width="2"/>
{ramps}
<path d="{path}" fill="none" stroke="{CYAN}" stroke-opacity=".25" stroke-width="2" stroke-dasharray="4 6"/>
{rider}
{''.join(cells)}'''
    style = '''
.tw { animation: tw 3s ease-in-out infinite alternate; opacity: .3 } @keyframes tw { to { opacity: .9 } }
.coin { animation: bob 1.6s ease-in-out infinite alternate } @keyframes bob { to { transform: translateY(-4px) } }'''
    return svg(w, h, body, style)


def stats(s, info):
    w, h = 1200, 210
    tiles = [
        ('contributions', f"{s['total']}", 'last 12 months', LIME),
        ('active days', f"{s['active']}", 'days with commits', CYAN),
        ('longest streak', f"{s['longest']}d", f"current: {s['current']}d", VIOLET),
        ('public repos', f"{info['count']}", f"{info['stars']} stars", GOLD),
    ]
    tw, gap = 270, 20
    x0 = (w - (tw * 4 + gap * 3)) / 2
    out = []
    for i, (k, v, sub, color) in enumerate(tiles):
        x = x0 + i * (tw + gap)
        out.append(f'''<g class="tile" style="animation-delay:{i * 0.15:.2f}s"><rect x="{x:.1f}" y="18" width="{tw}" height="104" rx="16" fill="#101030" stroke="{color}" stroke-opacity=".35"/>
<text x="{x + 22:.1f}" y="48" font-size="13" fill="{MUTED}" {MONO}>{esc(k)}</text>
<text x="{x + 22:.1f}" y="90" font-size="36" font-weight="800" fill="{color}" {FONT}>{esc(v)}</text>
<text x="{x + 22:.1f}" y="110" font-size="12" fill="{MUTED}" {MONO}>{esc(sub)}</text></g>''')
    total = sum(v for _, v in info['langs']) or 1
    info = {**info, 'langs': [(k, v) for k, v in info['langs'] if v * 100 / total >= 1]}
    total = sum(v for _, v in info['langs']) or 1
    colors = [CYAN, VIOLET, LIME, GOLD, PINK]
    bx, by, bw = x0, 150, tw * 4 + gap * 3
    bar, legend, cx, lx = [], [], bx, bx
    for i, (lang, v) in enumerate(info['langs']):
        seg = bw * v / total
        bar.append(f'<rect x="{cx:.1f}" y="{by}" width="{max(seg - 3, 2):.1f}" height="10" rx="5" fill="{colors[i]}"/>')
        cx += seg
        label = f'{lang} {v * 100 / total:.0f}%'
        legend.append(f'<circle cx="{lx + 6:.1f}" cy="{by + 34}" r="5" fill="{colors[i]}"/><text x="{lx + 16:.1f}" y="{by + 39}" font-size="13" fill="{TEXT}" {MONO}>{esc(label)}</text>')
        lx += 30 + len(label) * 8.2
    body = (f'<rect width="{w}" height="{h}" rx="20" fill="#0b0b22"/><rect x=".5" y=".5" width="{w - 1}" height="{h - 1}" rx="20" fill="none" stroke="#2c2c5a"/>'
            + ''.join(out) + ''.join(bar) + ''.join(legend))
    style = '.tile { opacity: 0; animation: in .5s ease forwards } @keyframes in { from { opacity: 0; transform: translateY(8px) } to { opacity: 1; transform: none } }'
    if STATIC:
        style += '.tile{opacity:1}'
    return svg(w, h, body, style)


def card(title, tagline, tags, accent, art, badge=None):
    w, h = 580, 300
    tag_rows = chips(26, 248, tags)
    badge_svg = ''
    if badge:
        bw = 20 + len(badge) * 8
        badge_svg = (f'<g class="pulse"><rect x="{w - bw - 22}" y="22" width="{bw}" height="28" rx="14" fill="{accent}"/>'
                     f'<text x="{w - 22 - bw / 2}" y="41" text-anchor="middle" font-size="13" font-weight="800" fill="#0b0b22" {FONT}>{esc(badge)}</text></g>')
    body = f'''
<defs><clipPath id="c"><rect width="{w}" height="{h}" rx="18"/></clipPath>
<linearGradient id="fade" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#0b0b22" stop-opacity="0"/><stop offset=".55" stop-color="#0b0b22" stop-opacity=".82"/><stop offset="1" stop-color="#0b0b22"/></linearGradient></defs>
<g clip-path="url(#c)"><rect width="{w}" height="{h}" fill="#0b0b22"/>{art}<rect width="{w}" height="{h}" fill="url(#fade)"/></g>
<rect x=".5" y=".5" width="{w - 1}" height="{h - 1}" rx="18" fill="none" stroke="{accent}" stroke-opacity=".45"/>
{badge_svg}
<text x="26" y="196" font-size="27" font-weight="800" fill="{TEXT}" {FONT}>{esc(title)}</text>
<text x="26" y="224" font-size="14" fill="{MUTED}" {FONT}>{esc(tagline)}</text>
{tag_rows}'''
    style = '''.pulse { animation: pulse 1.8s ease-in-out infinite } @keyframes pulse { 50% { opacity: .65 } }
.wave { animation: wave 1.1s ease-in-out infinite alternate; transform-box: fill-box; transform-origin: bottom }
@keyframes wave { from { transform: scaleY(.25) } to { transform: scaleY(1) } }
.bub { opacity: 0; animation: bub 9s infinite } @keyframes bub { 0%,4% { opacity: 0; transform: translateY(6px) } 10%,85% { opacity: 1; transform: none } 95%,100% { opacity: 0 } }
.move { animation: move 6s ease-in-out infinite } @keyframes move { 0%,15% { transform: none } 45%,60% { transform: translateX(176px) } 90%,100% { transform: translateX(352px) } }'''
    if STATIC:
        style += '.bub{opacity:1}'
    return svg(w, h, body, style)


def skate_card():
    with open(os.path.join(ASSETS, 'skate-shot.jpg'), 'rb') as f:
        img = base64.b64encode(f.read()).decode()
    art = f'<image href="data:image/jpeg;base64,{img}" x="-30" y="-20" width="640" height="331" preserveAspectRatio="xMidYMid slice"/>'
    return card('Skateboard Arena', 'A 3D multiplayer skating game that runs in the browser.',
                [('three.js', CYAN), ('WebGL', VIOLET), ('WebRTC 7-player', LIME), ('5 maps', GOLD)], LIME, art, '▶ PLAY LIVE')


def friday_card():
    bars = ''.join(
        f'<rect class="wave" x="{40 + i * 13}" y="{40 + abs(math.sin(i * .7)) * 30:.1f}" width="7" height="{110 - abs(math.sin(i * .7)) * 30:.1f}" rx="3.5" '
        f'fill="{VIOLET if i % 3 else CYAN}" style="animation-delay:{(i % 8) * 0.12:.2f}s"/>' for i in range(39))
    art = f'<rect width="580" height="300" fill="#140d34"/><g transform="translate(0,28)">{bars}</g><text x="40" y="50" font-size="30" font-weight="700" fill="{TEXT}" fill-opacity=".92" {FONT}>“Hey Friday…”</text>'
    return card('FRIDAY', 'An offline voice assistant for macOS. Nothing leaves the Mac.',
                [('Python', CYAN), ('whisper.cpp', VIOLET), ('Ollama', LIME), ('Swift', GOLD)], VIOLET, art, '100% OFFLINE')


def tutor_card():
    msgs = [(40, 'What happens to the search range after one guess?', '#1f2350', 0),
            (200, 'It halves! So I check the middle next?', '#3b2a7a', 3),
            (40, 'Exactly. Which half could still hold 31?', '#1f2350', 6)]
    art = '<rect width="580" height="300" fill="#0e1430"/>' + ''.join(
        f'<g class="bub" style="animation-delay:{d}s"><rect x="{x}" y="{24 + i * 46}" width="340" height="36" rx="14" fill="{c}"/>'
        f'<text x="{x + 16}" y="{47 + i * 46}" font-size="13" fill="{TEXT}" {FONT}>{esc(t)}</text></g>' for i, (x, t, c, d) in enumerate(msgs))
    return card('AI Learning Companion', 'A tutor that teaches with hints and questions, not answers.',
                [('Next.js', CYAN), ('TypeScript', VIOLET), ('Gemini', LIME), ('Tailwind', GOLD)], CYAN, art, 'LIVE')


def taskflow_card():
    cols = ''.join(
        f'<rect x="{30 + i * 176}" y="22" width="160" height="140" rx="12" fill="#141a3a"/>'
        f'<text x="{46 + i * 176}" y="46" font-size="13" font-weight="700" fill="{MUTED}" {MONO}>{t}</text>'
        f'<rect x="{42 + i * 176}" y="60" width="136" height="26" rx="7" fill="#1f2752"/>'
        for i, t in enumerate(['to do', 'doing', 'done']))
    mover = f'<g class="move"><rect x="42" y="96" width="136" height="30" rx="7" fill="{GOLD}"/><text x="54" y="116" font-size="13" font-weight="700" fill="#0b0b22" {FONT}>ship the profile</text></g>'
    art = f'<rect width="580" height="300" fill="#0d1028"/>{cols}{mover}'
    return card('TaskFlow Kanban', 'A drag-and-drop board for getting things to done.',
                [('JavaScript', GOLD), ('HTML', PINK), ('CSS', CYAN)], GOLD, art)


def button(label, color, icon):
    w, h = 40 + len(label) * 11.2 + 22, 44
    body = (f'<rect x="1" y="1" width="{w - 2}" height="{h - 2}" rx="22" fill="{color}" fill-opacity=".12" stroke="{color}" stroke-width="1.5"/>'
            f'<text x="20" y="28" font-size="15" fill="{color}" {FONT}>{icon}</text>'
            f'<text x="40" y="28" font-size="15" font-weight="800" letter-spacing=".6" fill="{color}" {FONT}>{esc(label)}</text>')
    return svg(int(w), h, body)


def avatar():
    w = h = 460
    body = f'''
<defs><radialGradient id="bg" cx=".5" cy=".38" r=".75"><stop offset="0" stop-color="#2a1a66"/><stop offset="1" stop-color="{BG0}"/></radialGradient>
<linearGradient id="ring" x1="0" x2="1"><stop offset="0" stop-color="{CYAN}"/><stop offset="1" stop-color="{PINK}"/></linearGradient>
<radialGradient id="planet" cx=".35" cy=".35"><stop offset="0" stop-color="#ffb26b"/><stop offset=".6" stop-color="#d9548f"/><stop offset="1" stop-color="#5a2a7a"/></radialGradient></defs>
<rect width="{w}" height="{h}" fill="url(#bg)"/>
{stars_field(w, 300, 60, 11)}
<circle cx="350" cy="110" r="40" fill="url(#planet)"/><ellipse cx="350" cy="114" rx="66" ry="12" fill="none" stroke="#ffd7a8" stroke-opacity=".6" stroke-width="3" transform="rotate(-14 350 114)"/>
<path d="M0 330 Q 230 290 460 320 V 460 H 0Z" fill="#2a2348"/><path d="M0 360 Q 230 336 460 352 V 460 H 0Z" fill="#1d1838"/>
<g transform="translate(205 318) rotate(-12) scale(5.2)">{SKATER}</g>
<circle cx="230" cy="230" r="224" fill="none" stroke="url(#ring)" stroke-width="10" stroke-opacity=".9"/>'''
    return svg(w, h, body, '.tw{opacity:.8}')


def footer():
    w, h = 1200, 140
    body = f'''
<defs><linearGradient id="f" x1="0" x2="1"><stop offset="0" stop-color="{CYAN}"/><stop offset=".5" stop-color="{VIOLET}"/><stop offset="1" stop-color="{PINK}"/></linearGradient></defs>
<path class="wv" d="M0 70 C 150 30 300 110 450 70 S 750 30 900 70 S 1200 110 1350 70 S 1650 30 1800 70 V 140 H 0Z" fill="url(#f)" fill-opacity=".28"/>
<path class="wv2" d="M0 86 C 150 56 300 116 450 86 S 750 56 900 86 S 1200 116 1350 86 S 1650 56 1800 86 V 140 H 0Z" fill="url(#f)" fill-opacity=".5"/>
<text x="{w / 2}" y="124" text-anchor="middle" font-size="14" fill="#fff" {MONO}>thanks for riding by · updated {dt.date.today().strftime('%d %b %Y')}</text>
<g class="ride"><g transform="translate(0,62)">{SKATER}</g></g>'''
    style = '''.wv { animation: wv 9s linear infinite } .wv2 { animation: wv 6s linear infinite reverse }
@keyframes wv { to { transform: translateX(-900px) } }
.ride { animation: ride 11s linear infinite } @keyframes ride { from { transform: translateX(-60px) } to { transform: translateX(1260px) } }'''
    return svg(w, h, body, style)


# ---------------------------------------------------------------- main

def main():
    os.makedirs(ASSETS, exist_ok=True)
    days = contributions()
    s = summarise(days)
    info = repo_info()
    write('hero.svg', hero(s, info))
    write('about.svg', about())
    write('typing.svg', typing())
    write('skate-graph.svg', skate_graph(days, s))
    write('stats.svg', stats(s, info))
    write('card-skateboard-arena.svg', skate_card())
    write('card-friday.svg', friday_card())
    write('card-ai-tutor.svg', tutor_card())
    write('card-taskflow.svg', taskflow_card())
    write('btn-play.svg', button('PLAY MY GAME', LIME, '▶'))
    write('btn-repos.svg', button('ALL MY REPOS', CYAN, '⌘'))
    write('footer.svg', footer())
    write('avatar.svg', avatar())
    print(f"rendered: {s['total']} contributions, {s['active']} active days, longest streak {s['longest']}, {info['count']} repos")


if __name__ == '__main__':
    main()
