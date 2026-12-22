"""Blog covers built from Fluent Emoji shapes (fluent/, MIT) recolored to the brand palette, with drawn scenery.

Objects only, no people. prop() places a Fluent drawing and adds one shaded edge and one lit edge, so every object
in the set is lit from the top left.
"""
import itertools, math, os, random, re

HERE = os.path.dirname(os.path.abspath(__file__))
CORAL, CORAL_D, CORAL_L = '#FF6B6B', '#E5505A', '#FF9189'
PLUM, PLUM_D, PLUM_L = '#5B2A86', '#44206A', '#7C4BA8'
HONEY, HONEY_D, HONEY_L = '#F4B740', '#DB9623', '#FFD584'
LAV, LAV_D, LAV_L = '#E6DDF5', '#CDBDEA', '#F3EDFB'
BLUSH, BLUSH_D, CREAM, INK = '#FFD6D0', '#F7B9B2', '#FFF6EC', '#2B1B3D'
PALETTE = [CORAL, CORAL_D, CORAL_L, PLUM, PLUM_D, PLUM_L, HONEY, HONEY_D, HONEY_L, LAV, LAV_D, BLUSH, BLUSH_D, CREAM, INK]
_n = itertools.count()


def _lab(h):
    r, g, b = [(c / 12.92 if c <= .04045 else ((c + .055) / 1.055) ** 2.4) for c in (int(h[i:i + 2], 16) / 255 for i in (1, 3, 5))]
    l, m, s = (.4122 * r + .5363 * g + .0515 * b) ** (1 / 3), (.2119 * r + .6807 * g + .1074 * b) ** (1 / 3), (.0883 * r + .2817 * g + .63 * b) ** (1 / 3)
    return .2105 * l + .7936 * m - .0041 * s, 1.978 * l - 2.4286 * m + .4506 * s, .0259 * l + .7828 * m - .8087 * s


def nearest(h):
    a = _lab(h)
    return min(PALETTE, key=lambda p: sum((x - y) ** 2 * w for x, y, w in zip(a, _lab(p), (1.6, 1, 1))))


def lit(body, box, dx, dy, dark=.2, light=.3):
    """body plus a shaded lower-right edge and a lit upper-left edge, cut from its own outline."""
    i = next(_n)
    x, y, w, h = box
    r = f'x="{x}" y="{y}" width="{w}" height="{h}"'
    m = lambda k, sx, sy: f'<mask id="m{k}{i}" maskUnits="userSpaceOnUse" {r}><g filter="url(#w{i})">{body}</g><g transform="translate({sx} {sy})" filter="url(#k{i})">{body}</g></mask>'
    tint = lambda k, c: f'<filter id="{k}{i}" filterUnits="userSpaceOnUse" {r} color-interpolation-filters="sRGB"><feColorMatrix values="0 0 0 0 {c} 0 0 0 0 {c} 0 0 0 0 {c} 0 0 0 1 0"/></filter>'
    return (f'<defs>{tint("w", 1)}{tint("k", 0)}{m("d", -dx, -dy)}{m("l", dx * .6, dy * .6)}</defs>{body}'
            f'<rect {r} fill="{INK}" opacity="{dark}" mask="url(#md{i})"/><rect {r} fill="#fff" opacity="{light}" mask="url(#ml{i})"/>')


def prop(name, x, y, size, colors=None, rot=0, flip=False, edge=1.5):
    """A Fluent drawing, size px wide, centered on x with its box bottom at y. colors overrides the nearest-color pick."""
    s = open(os.path.join(HERE, 'fluent', name + '.svg')).read()
    c = {k.upper(): v for k, v in (colors or {}).items()}
    s = re.sub(r'"white"', '"#FFFFFF"', s)
    s = re.sub(r'#[0-9A-Fa-f]{6}\b', lambda m: c.get(m[0].upper()) or nearest(m[0]), s)
    k = f'p{next(_n)}_'
    s = re.sub(r'id="', f'id="{k}', s)
    s = re.sub(r'url\(#', f'url(#{k}', s)
    s = re.sub(r'^.*?<svg[^>]*>|</svg>\s*$', '', s, flags=re.S)
    f = -1 if flip else 1
    return f'<g transform="translate({x} {y}) rotate({rot}) scale({f * size / 32} {size / 32}) translate(-16 -32)">{lit(s, (-1, -1, 34, 34), edge * f, edge * .7)}</g>'


shadow = lambda x, y, rx, ry=14: f'<ellipse cx="{x}" cy="{y}" rx="{rx}" ry="{ry}" fill="{INK}" opacity=".15"/>'
heart = lambda x, y, s, c, r=0: f'<path d="M0 30 C-52 -6 -30 -44 0 -20 C30 -44 52 -6 0 30 Z" fill="{c}" transform="translate({x} {y}) rotate({r}) scale({s})"/>'
star = lambda x, y, s, c: f'<path d="M0 -20 Q3 -3 20 0 Q3 3 0 20 Q-3 3 -20 0 Q-3 -3 0 -20 Z" fill="{c}" transform="translate({x} {y}) scale({s})"/>'
arch = lambda c=LAV_L, y=800: f'<path d="M740 {y} V430 A390 370 0 0 1 1520 430 V{y} Z" fill="{c}"/>'
table = lambda y=770, x=680, w=900: f'<rect x="{x}" y="{y}" width="{w}" height="34" rx="17" fill="{HONEY}"/><rect x="{x + 16}" y="{y + 22}" width="{w - 32}" height="12" rx="6" fill="{HONEY_D}"/><rect x="{x + 40}" y="{y + 7}" width="{w * .4}" height="6" rx="3" fill="{HONEY_L}"/>'


def confetti(seed, n, box, avoid):
    r, o, pts = random.Random(seed), '', []
    while len(pts) < n:
        x, y = r.uniform(box[0], box[2]), r.uniform(box[1], box[3])
        if any(a < x < c and b < y < d for a, b, c, d in avoid) or any((x - p) ** 2 + (y - q) ** 2 < 75 ** 2 for p, q in pts):
            continue
        pts.append((x, y))
        c, t = r.choice([CORAL, PLUM_L, HONEY, LAV_D, BLUSH_D]), len(pts) % 3
        o += (f'<circle cx="{x:.0f}" cy="{y:.0f}" r="9" fill="{c}"/>' if t == 0 else
              f'<rect x="-6" y="-14" width="12" height="28" rx="5" fill="{c}" transform="translate({x:.0f} {y:.0f}) rotate({r.uniform(0, 180):.0f})"/>' if t == 1 else heart(f'{x:.0f}', f'{y:.0f}', .38, c, r.uniform(-30, 30)))
    return o


def sixtynine():
    num = lambda t, x, y, c, d, l, r: f'<g transform="translate({x} {y}) rotate({r})">' + lit(
        f'<text text-anchor="middle" font-family="Inter" font-weight="900" font-size="470" fill="{c}" stroke="{c}" stroke-width="22" stroke-linejoin="round">{t}</text>', (-230, -420, 460, 480), 15, 12) + \
        f'<path d="M{-112 if t == "6" else -106} {-140 if t == "6" else -262} q{4 if t == "6" else 12} -44 {34 if t == "6" else 46} -{80 if t == "6" else 54}" stroke="#fff" opacity=".7" stroke-width="15" stroke-linecap="round" fill="none"/></g>'
    string = lambda x, y, c, b: f'<path d="M{x} {y} C{x + b} {y + 110} {1130 - b} 690 1130 770" stroke="{c}" stroke-width="6" fill="none"/>'
    knot = lambda x, y, c: f'<path d="M{x} {y - 14} l-17 30 h34 Z" fill="{c}" stroke="{c}" stroke-width="7" stroke-linejoin="round"/>'
    return f'''<circle cx="1130" cy="430" r="372" fill="{LAV_L}"/>{confetti(9, 20, (690, 70, 1560, 720), [(790, 90, 1470, 600), (1000, 560, 1260, 800)])}
    {shadow(1130, 818, 120)}{string(985, 512, PLUM_D, -30)}{string(1285, 499, CORAL_D, 40)}
    {knot(985, 517, PLUM_D)}{knot(1285, 504, CORAL_D)}{num('6', 975, 478, PLUM, PLUM_D, PLUM_L, -7)}{num('9', 1285, 464, CORAL, CORAL_D, CORAL_L, 7)}
    <g transform="translate(1130 772)">{lit(heart(0, 0, 1.55, HONEY), (-80, -80, 160, 160), 8, 6)}</g>'''


def treasure():
    y = lambda i: 250 if i % 2 else 200
    xs = [730, 925, 1120, 1315, 1510]
    pan = ''.join(f'<path d="M{xs[i]} {y(i)} L{xs[i + 1]} {y(i + 1)} V{y(i + 1) + 470} L{xs[i]} {y(i) + 470} Z" fill="{HONEY_L if i % 2 else "#FFE7B8"}"/>' for i in range(4))
    return f'''<circle cx="1120" cy="440" r="380" fill="{LAV_L}"/><path d="M738 716 L925 766 L1120 716 L1315 766 L1518 716 L1500 756 L1315 796 L1120 756 L925 796 L750 756 Z" fill="{INK}" opacity=".13"/>
    <g transform="rotate(-3 1120 440)">{lit(pan, (690, 150, 860, 620), 9, 9, .16, .5)}
    <path d="M782 330 Q842 268 912 312 Q952 352 900 392 Q842 432 796 396 Q760 370 782 330 Z" fill="{BLUSH_D}"/><path d="M1164 560 Q1240 508 1300 566 Q1346 628 1280 668 Q1200 690 1160 640 Q1134 600 1164 560 Z" fill="{LAV_D}"/>
    <path d="M956 610 l42 -78 l42 78 Z M1008 610 l32 -58 l34 58 Z" fill="{PLUM_L}"/><path d="M998 532 l-13 24 l13 -6 l13 6 Z" fill="{CREAM}"/>
    <path d="M790 600 q18 -16 36 0 t36 0 M800 636 q18 -16 36 0 t36 0 M1190 290 q18 -16 36 0 t36 0" stroke="{HONEY_D}" stroke-width="7" fill="none" stroke-linecap="round"/>
    <path d="M846 372 C900 520 1010 430 1080 460 C1160 500 1140 380 1230 390 C1290 396 1330 440 1392 372" stroke="{PLUM}" stroke-width="13" stroke-dasharray="4 29" stroke-linecap="round" fill="none"/>
    <circle cx="840" cy="352" r="17" fill="{PLUM}"/><path d="M1372 296 l72 72 M1444 296 l-72 72" stroke="{CORAL_D}" stroke-width="27" stroke-linecap="round"/><path d="M1370 292 l72 72 M1442 292 l-72 72" stroke="{CORAL}" stroke-width="20" stroke-linecap="round"/></g>
    {shadow(1432, 806, 92, 13)}{prop('compass', 1420, 810, 250, {'#9B9B9B': PLUM, '#D3D3D3': LAV_D, '#F4F4F4': CREAM}, 8)}{star(760, 180, 1.4, HONEY)}{star(1490, 120, 1, CORAL_L)}{star(700, 520, .8, PLUM_L)}'''


def window(x, y, w, h, night, hills):
    p = lambda o: f'M{x - o} {y + h} V{y + w / 2} A{w / 2 + o} {w / 2 + o} 0 0 1 {x + w + o} {y + w / 2} V{y + h} Z'
    return (f'<clipPath id="glass"><path d="{p(0)}"/></clipPath><path d="{p(18)}" fill="{LAV_D if night else BLUSH}"/><path d="{p(0)}" fill="{PLUM if night else LAV}"/>'
            f'<g clip-path="url(#glass)">{hills}</g>')


def bars(x, y, w, h, c):
    return f'<path d="M{x + w / 2} {y} V{y + h} M{x} {y + h * .56} H{x + w}" stroke="{c}" stroke-width="15"/><rect x="{x - 48}" y="{y + h + 4}" width="{w + 96}" height="26" rx="13" fill="{c}"/>'


def flowers():
    leaf = {'#86D72F': PLUM_L}
    vase = lit(f'<path d="M1052 560 H1188 Q1184 604 1218 640 Q1254 690 1226 744 Q1216 772 1180 772 H1060 Q1024 772 1014 744 Q986 690 1022 640 Q1056 604 1052 560 Z" fill="{LAV}"/><path d="M1002 684 Q1120 716 1238 684 L1238 712 Q1120 744 1002 712 Z" fill="{HONEY}"/><rect x="1040" y="546" width="160" height="26" rx="13" fill="{LAV}"/>', (980, 530, 280, 250), 15, 8)
    bloom = lambda x, y, r, c, d, l: f'<g transform="translate({x} {y}) rotate({r})">' + lit(f'<path d="M0 95 C-100 95 -112 0 -92 -92 Q-52 -72 -40 -44 Q-22 -92 0 -116 Q22 -92 40 -44 Q52 -72 92 -92 C112 0 100 95 0 95 Z" fill="{c}"/><path d="M0 95 C-52 60 -50 -40 0 -116 C50 -40 52 60 0 95 Z" fill="{l}"/>', (-130, -140, 260, 260), 14, 8) + '</g>'
    return f'''{window(850, 92, 540, 560, False, f'<circle cx="1330" cy="330" r="50" fill="{HONEY_L}"/><path d="M850 560 Q980 480 1120 540 T1390 520 V652 H850 Z" fill="{LAV_D}"/>')}{bars(850, 92, 540, 560, BLUSH)}
    {table(768)}{shadow(1130, 772, 150, 10)}
    <g fill="none" stroke="{PLUM_L}" stroke-width="16" stroke-linecap="round"><path d="M1104 570 C1096 480 1060 420 1034 372"/><path d="M1136 570 C1144 470 1180 400 1208 338"/></g>
    <path d="M1092 540 C1010 540 940 500 910 424 C1000 420 1076 456 1092 540 Z" fill="{PLUM_L}"/><path d="M1148 540 C1230 550 1306 510 1340 440 C1250 430 1168 462 1148 540 Z" fill="{PLUM_L}"/><path d="M1090 538 Q1000 500 924 432 M1150 538 Q1240 510 1328 446" stroke="{PLUM}" stroke-width="5" fill="none"/>
    {bloom(1018, 300, 14, CORAL, CORAL_D, CORAL_L)}{bloom(1226, 262, -14, PLUM, PLUM_D, PLUM_L)}{vase}{heart(1122, 160, .9, HONEY)}
    {prop('candle', 1420, 783, 190)}{prop('books', 800, 783, 210, {'#86D72F': HONEY, '#44911B': HONEY_D})}'''


def spa():
    towel = lambda y, c, d, w=330: lit(f'<rect x="{1290 - w / 2}" y="{y}" width="{w}" height="74" rx="37" fill="{c}"/>', (1090, y - 10, 400, 94), 10, 10) + f'<path d="M{1290 - w / 2 + 60} {y + 37} H{1290 + w / 2 - 40}" stroke="{d}" stroke-width="6" stroke-linecap="round"/><path d="M{1290 - w / 2 + 62} {y + 20} q-34 17 0 34" stroke="{d}" stroke-width="6" fill="none" stroke-linecap="round"/>'
    bub = lambda x, y, r, c: f'<circle cx="{x}" cy="{y}" r="{r}" fill="{c}" opacity=".6"/><path d="M{x - r * .55} {y} A{r * .55} {r * .55} 0 0 1 {x} {y - r * .55}" stroke="#fff" stroke-width="{max(4, r * .15):.0f}" fill="none" stroke-linecap="round"/>'
    return f'''{arch(LAV_L, 770)}{table(768)}{bub(760, 250, 34, LAV_D)}{bub(830, 170, 18, BLUSH_D)}{bub(1500, 200, 40, LAV_D)}{bub(1440, 130, 16, BLUSH_D)}{bub(1180, 150, 24, BLUSH_D)}{bub(1250, 235, 13, LAV_D)}
    {prop('potted-plant', 1330, 566, 280, {'#86D72F': PLUM_L, '#44911B': PLUM, '#F3AD61': HONEY, '#D3883E': HONEY_D, '#6D4534': PLUM_D})}
    {shadow(1290, 772, 190, 10)}{towel(694, LAV, LAV_D)}{towel(620, CORAL, CORAL_D, 312)}{towel(546, BLUSH, BLUSH_D, 294)}
    {shadow(980, 772, 140, 10)}{prop('lotion-bottle', 975, 786, 480, {'#FBB8AB': PLUM, '#F8312F': HONEY_D, '#FF8687': HONEY, '#F3EEF8': HONEY_L})}{prop('candle', 770, 783, 190)}'''


def mugs():
    def mug(x, c, d, l, f):
        return f'<g transform="translate({x} 772) scale({f} 1)">' + lit(f'<path d="M94 -168 H118 Q176 -168 176 -108 Q176 -46 108 -42 L98 -42 V-74 Q142 -76 142 -108 Q142 -136 116 -136 H94 Z" fill="{c}"/><path d="M-104 -206 H104 V-52 Q104 0 52 0 H-52 Q-104 0 -104 -52 Z" fill="{c}"/>', (-120, -220, 310, 230), 14 * f, 8) + f'<ellipse cy="-206" rx="104" ry="21" fill="{l}"/><ellipse cy="-203" rx="86" ry="14" fill="{PLUM_D}"/></g>' + heart(x, 690, 1.15, l)
    steam = lambda x: f'<path d="M{x} 530 q-26 -34 0 -68 t0 -68" stroke="{CREAM}" stroke-width="13" fill="none" stroke-linecap="round" opacity=".85"/>'
    return f'''{window(860, 80, 540, 580, True, f'<path d="M860 540 Q980 480 1110 540 T1400 520 V660 H860 Z" fill="{PLUM_D}"/>')}{prop('crescent-moon', 1256, 330, 190)}{star(960, 270, 1.3, HONEY_L)}{star(1060, 180, .9, CREAM)}{star(1180, 410, .7, CREAM)}{star(920, 420, .8, CREAM)}{star(1340, 440, .9, HONEY_L)}
    {bars(860, 80, 540, 580, LAV_D)}{table(768)}
    {steam(1000)}{steam(1040)}{steam(1240)}{steam(1280)}{shadow(1020, 773, 130, 10)}{shadow(1262, 773, 130, 10)}{mug(1024, CORAL, CORAL_D, BLUSH, -1)}{mug(1256, PLUM_L, PLUM_D, LAV, 1)}{prop('candle', 1510, 783, 190)}{prop('rose', 790, 780, 240, {'#86D72F': PLUM_L, '#CA0B4A': CORAL_D, '#F8312F': CORAL})}'''


def hourglass():
    return f'''{arch(LAV_L, 770)}<circle cx="1130" cy="420" r="262" fill="#FFE9BE"/>{star(810, 250, 1.3, HONEY)}{star(1460, 280, 1, CORAL_L)}{star(890, 150, .8, PLUM_L)}{table(768)}
    {shadow(1130, 773, 230, 11)}{prop('hourglass-not-done', 1130, 808, 640, {'#D3D3D3': PLUM, '#83CBFF': LAV_D, '#FFB02E': CORAL}, edge=.9)}
    {prop('alarm-clock', 1446, 786, 230, {'#212121': PLUM_D, '#F8312F': CORAL, '#D3D3D3': CORAL_D})}{prop('books', 806, 784, 230, {'#86D72F': HONEY, '#44911B': HONEY_D})}{prop('crescent-moon', 1400, 230, 130)}'''


def ocean():
    wave = lambda y, c, a=26: f'<path d="M680 {y} q56 -{a} 112 0 t112 0 t112 0 t112 0 t112 0 t112 0 t112 0 t112 0 V900 H680 Z" fill="{c}"/>'
    bub = ''.join(f'<circle cx="{x}" cy="{y}" r="{r}" fill="{LAV}" opacity=".5"/>' for x, y, r in [(1010, 470, 13), (1034, 430, 8), (1390, 610, 11), (1412, 568, 7), (850, 640, 9), (868, 600, 6)])
    return f'''<defs><clipPath id="sea"><rect x="720" y="70" width="820" height="760" rx="120"/></clipPath></defs><g clip-path="url(#sea)"><rect x="700" y="60" width="860" height="800" fill="{BLUSH}"/>
    <circle cx="1350" cy="190" r="72" fill="{HONEY_L}"/><path d="M790 180 q10 -40 50 -34 q22 -36 62 -12 q44 -4 42 46 Z M1090 130 q8 -28 38 -24 q18 -26 46 -8 q32 -2 30 32 Z" fill="{CREAM}"/>
    {prop('sailboat', 1010, 352, 240, {'#00A6ED': LAV_D, '#FFB02E': HONEY, '#FCD53F': CREAM})}{wave(300, LAV_D)}{wave(392, '#A98BD0')}{wave(506, PLUM_L)}{wave(630, PLUM)}
    <path d="M700 800 Q860 744 1040 786 T1380 776 T1580 790 V880 H700 Z" fill="{PLUM_D}"/>{prop('coral', 830, 800, 170, {'#9B9B9B': PLUM_D, '#636363': PLUM_D})}{prop('coral', 1452, 800, 140, {'#9B9B9B': PLUM_D, '#636363': PLUM_D}, flip=True)}</g>
    {bub}{prop('spouting-whale', 1160, 760, 380, {'#00A6ED': CORAL, '#AEDDFF': BLUSH, '#26EAFC': LAV, '#1C1C1C': INK})}{prop('jellyfish', 1420, 580, 130, {'#3F5FFF': HONEY, '#1345B7': HONEY_D, '#0074BA': HONEY_D, '#5092FF': HONEY_L, '#92A1E3': HONEY_L})}{prop('tropical-fish', 850, 560, 120)}'''


def sofa():
    pil = lambda x, y, w, h, c, d, r: f'<g transform="translate({x} {y}) rotate({r})">' + lit(f'<path d="M{-w} {-h} Q0 {-h * 1.32} {w} {-h} Q{w * 1.24} 0 {w} {h} Q0 {h * 1.24} {-w} {h} Q{-w * 1.24} 0 {-w} {-h} Z" fill="{c}" stroke="{c}" stroke-width="18" stroke-linejoin="round"/>', (-w * 1.5, -h * 1.6, w * 3, h * 3.2), 11, 9) + f'<path d="M{-w * .5} {-h * .5} L{w * .5} {h * .5} M{w * .5} {-h * .5} L{-w * .5} {h * .5}" stroke="{d}" stroke-width="5" stroke-linecap="round" opacity="{0 if r > 5 else 1}"/></g>'
    s = lambda d, box, a=14: lit(d, box, a, 9)
    return f'''{arch(LAV_L, 800)}<ellipse cx="1120" cy="806" rx="470" ry="46" fill="{BLUSH}"/>{shadow(1100, 804, 370, 16)}
    <circle cx="1366" cy="350" r="150" fill="#FFE9BE" opacity=".8"/><path d="M1488 800 V300 Q1488 218 1410 218 Q1366 218 1366 262" stroke="{HONEY_D}" stroke-width="14" fill="none" stroke-linecap="round"/><ellipse cx="1488" cy="804" rx="56" ry="13" fill="{HONEY_D}"/>{lit(f'<path d="M1330 262 H1402 Q1448 290 1452 356 H1280 Q1284 290 1330 262 Z" fill="{HONEY}"/>', (1270, 250, 200, 120), 12, 6)}
    <path d="M832 770 v34 M1380 770 v34" stroke="{HONEY_D}" stroke-width="24" stroke-linecap="round"/>
    {s(f'<path d="M838 700 V500 Q838 410 930 410 H1280 Q1372 410 1372 500 V700 Z" fill="{PLUM}"/>', (800, 390, 620, 330))}<path d="M1105 420 V640" stroke="{PLUM_D}" stroke-width="7"/>
    {pil(960, 540, 84, 76, CORAL, CORAL_D, -10)}{pil(1246, 540, 84, 76, HONEY, HONEY_D, -4)}{pil(1100, 556, 88, 70, BLUSH, BLUSH_D, 4)}
    {s(f'<rect x="850" y="622" width="258" height="84" rx="34" fill="{PLUM_L}"/>', (840, 610, 280, 110))}{s(f'<rect x="1102" y="622" width="258" height="84" rx="34" fill="{PLUM_L}"/>', (1090, 610, 280, 110))}
    {s(f'<path d="M790 696 H1420 V740 Q1420 780 1380 780 H830 Q790 780 790 740 Z" fill="{PLUM}"/>', (780, 680, 660, 110))}
    {s(f'<path d="M752 600 Q752 548 806 548 Q860 548 860 600 V780 H792 Q752 780 752 740 Z" fill="{PLUM_L}"/>', (740, 530, 130, 260))}{s(f'<path d="M1350 600 Q1350 548 1404 548 Q1458 548 1458 600 V740 Q1458 780 1418 780 H1350 Z" fill="{PLUM_L}"/>', (1340, 530, 130, 260))}
    {prop('potted-plant', 700, 812, 230, {'#86D72F': CORAL, '#44911B': CORAL_D, '#F3AD61': HONEY, '#D3883E': HONEY_D, '#6D4534': PLUM_D})}<path d="M880 186 h150 v130 h-150 Z" fill="{HONEY}"/><path d="M896 202 h118 v98 h-118 Z" fill="{CREAM}"/>{heart(955, 256, 1, CORAL)}'''


def podium():
    step = lambda x, y, w, c, l: lit(f'<path d="M{x} {y} H{x + w} V806 H{x} Z" fill="{c}"/>', (x, y, w, 810 - y), 20, 0) + f'<rect x="{x - 10}" y="{y - 8}" width="{w + 20}" height="26" rx="13" fill="{l}"/>'
    return f'''<circle cx="1120" cy="420" r="375" fill="{LAV_L}"/>{''.join(f'<path d="M1120 400 L{1120 + 375 * math.cos(a / 57.3 - .09):.0f} {400 + 375 * math.sin(a / 57.3 - .09):.0f} L{1120 + 375 * math.cos(a / 57.3 + .09):.0f} {400 + 375 * math.sin(a / 57.3 + .09):.0f} Z" fill="#fff" opacity=".6"/>' for a in range(180, 361, 20))}
    {confetti(50, 22, (680, 60, 1560, 520), [(930, 40, 1310, 560), (770, 420, 960, 600), (1290, 440, 1500, 640)])}{shadow(1120, 812, 420, 16)}
    {step(1250, 690, 230, CORAL, CORAL_L)}{step(770, 640, 230, PLUM_L, LAV_D)}{step(990, 560, 270, PLUM, PLUM_L)}
    {heart(1125, 690, 1.7, HONEY)}{prop('trophy', 1125, 584, 390, {'#6D4534': CORAL_D, '#D3883E': HONEY_D})}{prop('hibiscus', 885, 650, 190, {'#86D72F': PLUM_L, '#44911B': PLUM})}{prop('crown', 1365, 716, 190, {'#00A6ED': PLUM_L, '#F8312F': CORAL})}'''


def gift():
    box = lit(f'<path d="M900 520 H1360 V770 Q1360 796 1334 796 H926 Q900 796 900 770 Z" fill="{CORAL}"/>', (890, 510, 480, 300), 22, 8) + f'<rect x="1090" y="520" width="80" height="276" fill="{HONEY}"/><rect x="1144" y="520" width="26" height="276" fill="{HONEY_D}"/>'
    lid = lit(f'<rect x="-262" y="-42" width="524" height="84" rx="16" fill="{CORAL_L}"/>', (-275, -55, 550, 110), 14, 10) + f'<rect x="-40" y="-42" width="80" height="84" fill="{HONEY}"/>' + lit(f'<path d="M0 -40 C-40 -140 -160 -150 -150 -84 C-144 -44 -60 -36 0 -40 C60 -36 144 -44 150 -84 C160 -150 40 -140 0 -40 Z" fill="{HONEY}"/>', (-170, -160, 340, 130), 9, 8) + f'<path d="M-20 -50 C-50 -100 -110 -110 -112 -84 C-110 -62 -60 -52 -20 -50 Z M20 -50 C50 -100 110 -110 112 -84 C110 -62 60 -52 20 -50 Z" fill="{HONEY_D}"/><rect x="-24" y="-66" width="48" height="40" rx="14" fill="{HONEY_L}"/>'
    hs = ''.join(f'<g transform="translate({x} {y}) rotate({r})">{lit(heart(0, 0, s, c), (-90, -90, 180, 180), 6 * s, 5 * s)}</g>' for x, y, s, c, r in [(1040, 450, 1.5, PLUM, -14), (1160, 390, 1.9, CORAL, 6), (1270, 460, 1.3, PLUM_L, 18), (960, 350, 1, HONEY, -20), (1090, 270, 1.1, PLUM_L, -6), (1300, 330, .9, CORAL_L, 16)])
    return f'''<circle cx="1130" cy="440" r="380" fill="{LAV_L}"/><path d="M930 510 L820 170 Q1130 60 1440 170 L1330 510 Z" fill="#FFF1D2" opacity=".85"/>{shadow(1130, 806, 330, 16)}
    <path d="M900 520 Q1130 470 1360 520 Q1130 566 900 520 Z" fill="{PLUM_D}"/>{hs}{box}<g transform="translate(1370 236) rotate(24) scale(.8)">{lid}</g>
    {star(850, 250, 1.4, HONEY)}{star(1010, 160, 1, CORAL_L)}{star(790, 430, .9, PLUM_L)}{star(1480, 470, 1.2, HONEY)}
    <g transform="translate(1000 640) rotate(-12)"><path d="M-62 -34 H40 L70 0 L40 34 H-62 Z" fill="{CREAM}"/><circle cx="44" r="8" fill="{HONEY_D}"/>{heart(-14, 0, .62, CORAL)}</g>'''


COVERS = {'best-69-variations': sixtynine, 'best-g-spot-sex-positions': treasure, 'best-lesbian-sex-positions': flowers, 'best-positions-for-anal-beginners': spa,
          'best-positions-for-your-first-time': mugs, 'best-positions-if-he-finishes-too-fast': hourglass, 'best-sex-positions-for-deep-penetration': ocean,
          'best-sex-positions-for-plus-size-couples': sofa, 'best-sex-positions-for-women': podium, 'best-strap-on-positions': gift}
