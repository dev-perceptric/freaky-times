#!/usr/bin/env python3
"""Draw the blog covers and info graphics that have no position drawings in them.

    pip install pillow playwright
    npm i @fontsource-variable/fraunces   (optional; headlines fall back to a serif font)
    python3 ops/image-kit/graphics/render.py [path/to/node_modules]   (set CHROMIUM to use a browser you already have)

Writes WebP files to public/blog/images. Then run scripts/blog_build.py so the articles pick them up.
Text and numbers come from the articles, so change them here when an article changes.
"""
import base64, io, math, os, re, sys
from PIL import Image
from playwright.sync_api import sync_playwright

from covers import COVERS

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), '..', '..', '..'))
OUT = os.path.join(ROOT, 'public', 'blog', 'images')
CORAL, PLUM, HONEY, CREAM = '#FF6B6B', '#5B2A86', '#F4B740', '#FFF6EC'
LAV, BLUSH, INK = '#E6DDF5', '#FFD6D0', '#2B1B3D'

FONT = ''
if len(sys.argv) > 1:
    p = os.path.join(sys.argv[1], '@fontsource-variable/fraunces/files/fraunces-latin-wght-normal.woff2')
    FONT = "@font-face{font-family:Fraunces;font-weight:100 900;src:url(data:font/woff2;base64," + base64.b64encode(open(p, 'rb').read()).decode() + ")}"


def svg(w, h, body):
    return f'<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}" viewBox="0 0 {w} {h}"><rect width="{w}" height="{h}" fill="{CREAM}"/>{body}</svg>'


# Two darker or lighter steps of each brand color, for flat shading
PLUM_D, PLUM_L, CORAL_D, CORAL_L = '#44206A', '#7C4BA8', '#E5505A', '#FF9189'
LAV_D, LAV_L, HONEY_D, HONEY_L, BLUSH_D = '#CDBDEA', '#F3EDFB', '#DB9623', '#FFD584', '#F7B9B2'


def height_hero():
    """A tall lamp and a short lamp on a step stool, so their shades meet. The pull cords make a heart."""
    def shade(x, y, rot, c, d, l, trim):
        return f'''<g transform="translate({x} {y}) rotate({rot})">
        <path d="M-66 -78 L66 -78 L124 82 Q0 104 -124 82 Z" fill="{c}"/>
        <path d="M-66 -78 L-34 -78 L-60 82 L-124 82 Z" fill="{l}"/>
        <path d="M30 -78 L66 -78 L124 82 L60 82 Z" fill="{d}"/>
        <path d="M-124 82 Q0 104 124 82 L119 67 Q0 89 -119 67 Z" fill="{trim}"/>
        <path d="M-66 -78 L66 -78 L70 -66 L-70 -66 Z" fill="{trim}"/>
        <rect x="-5" y="-98" width="10" height="22" fill="{HONEY_D}"/><circle cy="-102" r="11" fill="{HONEY}"/></g>'''
    glow = lambda x, y, r: f'<circle cx="{x}" cy="{y}" r="{r}" fill="#FFF1D2" opacity=".75"/><circle cx="{x}" cy="{y}" r="{r * .68}" fill="#FFE3A6" opacity=".7"/>'
    return svg(1600, 900, f'''
    <path d="M760 806 V390 A370 330 0 0 1 1500 390 V806 Z" fill="{LAV_L}"/>
    {glow(945, 300, 215)}{glow(1300, 300, 215)}
    <ellipse cx="1130" cy="812" rx="440" ry="44" fill="{BLUSH}"/><ellipse cx="1130" cy="808" rx="396" ry="33" fill="none" stroke="{BLUSH_D}" stroke-width="5" stroke-dasharray="18 14"/>
    <ellipse cx="930" cy="806" rx="120" ry="13" fill="{INK}" opacity=".14"/><ellipse cx="1318" cy="810" rx="176" ry="14" fill="{INK}" opacity=".14"/>
    <g stroke-linecap="round" fill="none">
      <path d="M930 560 L930 798" stroke="{PLUM_D}" stroke-width="15"/>
      <path d="M930 560 L846 800" stroke="{PLUM}" stroke-width="15"/><path d="M930 560 L1014 800" stroke="{PLUM}" stroke-width="15"/>
      <path d="M930 570 L936 330" stroke="{PLUM}" stroke-width="17"/><path d="M926 560 L932 390" stroke="{PLUM_L}" stroke-width="5"/>
    </g>
    <circle cx="930" cy="562" r="19" fill="{HONEY}"/><circle cx="925" cy="557" r="6" fill="{HONEY_L}"/>
    {shade(943, 262, 7, PLUM, PLUM_D, PLUM_L, LAV)}

    <path d="M1216 590 L1180 806 M1392 590 L1428 806" stroke="{HONEY_D}" stroke-width="20" stroke-linecap="round"/>
    <path d="M1240 590 L1216 806 M1368 590 L1392 806" stroke="{HONEY}" stroke-width="20" stroke-linecap="round"/>
    <rect x="1168" y="700" width="272" height="24" rx="12" fill="{HONEY}"/><rect x="1180" y="718" width="248" height="9" rx="4" fill="{HONEY_D}"/>
    <rect x="1188" y="576" width="232" height="26" rx="13" fill="{HONEY}"/><rect x="1200" y="595" width="208" height="9" rx="4" fill="{HONEY_D}"/>
    <rect x="1206" y="579" width="150" height="6" rx="3" fill="{HONEY_L}"/>
    <rect x="1296" y="340" width="16" height="90" fill="{HONEY_D}"/>
    <path d="M1284 414 H1324 Q1326 436 1350 456 Q1386 488 1378 526 Q1372 556 1344 566 L1344 577 H1264 L1264 566 Q1236 556 1230 526 Q1222 488 1258 456 Q1282 436 1284 414 Z" fill="{CORAL}"/>
    <path d="M1324 414 Q1326 436 1350 456 Q1386 488 1378 526 Q1372 556 1344 566 L1344 577 H1310 Q1352 530 1326 478 Q1310 446 1310 414 Z" fill="{CORAL_D}"/>
    <path d="M1252 488 Q1240 508 1248 530" stroke="{CORAL_L}" stroke-width="10" stroke-linecap="round" fill="none"/>
    <path d="M1236 540 Q1304 558 1372 540" stroke="{BLUSH}" stroke-width="7" fill="none"/>
    {shade(1300, 262, -7, CORAL, CORAL_D, CORAL_L, BLUSH)}
    <g fill="none" stroke-width="7" stroke-linecap="round">
      <path d="M1016 356 C1012 430 1060 500 1122 506 C1070 470 1036 430 1062 402 C1084 380 1114 392 1122 420" stroke="{PLUM}"/>
      <path d="M1228 356 C1232 430 1184 500 1122 506 C1174 470 1208 430 1182 402 C1160 380 1130 392 1122 420" stroke="{CORAL}"/>
    </g><circle cx="1122" cy="508" r="12" fill="{HONEY}"/>''')


def shell_hero():
    """An open scallop shell seen from the front, with a pearl in the lower half."""
    cx, hy = 1130, 560

    def half(up, r, sq, base, dark, light, n=11, spread=164, bump=1.07):
        """One half of the shell: n ribs from the hinge, each with a lit side and a shaded side."""
        a0, st = math.radians(90 - spread / 2), math.radians(spread) / n
        rad = lambda a: r * (.86 + .14 * math.sin(a))
        pt = lambda a, k: '{:.1f} {:.1f}'.format(cx + rad(a) * k * math.cos(a), hy - up * rad(a) * k * sq * math.sin(a))
        o = ''
        for i in range(n):
            a, m, b = a0 + st * i, a0 + st * (i + .5), a0 + st * (i + 1)
            c1, c2 = a + st * .12, b - st * .12
            o += f'<path d="M{cx} {hy} L{pt(a, .97)} C{pt(c1, bump)} {pt(c2, bump)} {pt(b, .97)} Z" fill="{base}" stroke="{base}" stroke-width="1.5"/>'
            q = a + st * .27
            o += f'<path d="M{cx} {hy} L{pt(a, .97)} Q{pt(a + st * .06, 1.02)} {pt(q, 1.035)} Z" fill="{dark}"/>'
            o += f'<path d="M{pt(b - st * .34, .52)} L{pt(b - st * .34, .93)}" stroke="{light}" stroke-width="7" stroke-linecap="round"/>'
        return o
    bubble = lambda x, y, r, c: f'<circle cx="{x}" cy="{y}" r="{r}" fill="{c}" opacity=".55"/><path d="M{x - r * .55} {y - r * .1} A{r * .56} {r * .56} 0 0 1 {x - r * .05} {y - r * .56}" stroke="{CREAM}" stroke-width="{max(3, r * .17)}" fill="none" stroke-linecap="round"/>'
    weed = lambda x, y, s, c, f=1: f'<g transform="translate({x} {y}) scale({s * f} {s})" stroke="{c}" fill="none" stroke-linecap="round"><path d="M0 0 C-6 -60 14 -110 0 -190" stroke-width="20"/><path d="M0 -50 C-30 -66 -48 -90 -50 -130 M5 -84 C34 -96 52 -120 54 -160 M4 -128 C-14 -142 -24 -160 -24 -186" stroke-width="16"/></g>'
    star = 'M' + ' L'.join('{:.1f} {:.1f}'.format((50 if i % 2 == 0 else 23) * math.sin(i * math.pi / 5), -(50 if i % 2 == 0 else 23) * math.cos(i * math.pi / 5)) for i in range(10)) + ' Z'
    dots = ''.join(f'<circle cx="{q * math.sin(k * math.pi * .4):.1f}" cy="{-q * math.cos(k * math.pi * .4):.1f}" r="4.5" fill="{HONEY_L}"/>' for k in range(5) for q in (16, 34))
    return svg(1600, 900, f'''
    <circle cx="{cx}" cy="455" r="395" fill="{LAV_L}"/>
    {weed(745, 800, 1.15, BLUSH_D)}{weed(806, 806, .8, BLUSH)}{weed(1520, 800, 1.2, LAV_D, -1)}{weed(1462, 806, .8, LAV, -1)}
    <path d="M640 806 Q760 770 900 786 Q1130 760 1370 786 Q1500 770 1600 800 V850 Q1130 880 640 850 Q610 826 640 806 Z" fill="{BLUSH}"/>
    <ellipse cx="{cx}" cy="806" rx="330" ry="22" fill="{INK}" opacity=".13"/>
    {half(1, 408, 1, PLUM, PLUM_D, PLUM)}
    {half(1, 352, 1, LAV, LAV_D, CREAM, spread=165)}
    <g transform="translate(0 34)">{half(-1, 408, .54, CORAL_D, '#C93F4C', CORAL_D)}</g>
    {half(-1, 408, .54, CORAL, CORAL_D, CORAL)}
    {half(-1, 350, .5, BLUSH, BLUSH_D, CREAM)}
    <path d="M1066 556 Q1130 532 1194 556 Q1206 574 1184 582 Q1130 594 1076 582 Q1054 574 1066 556 Z" fill="{PLUM_D}"/>
    <ellipse cx="{cx + 8}" cy="676" rx="88" ry="17" fill="{INK}" opacity=".16"/>
    <circle cx="{cx}" cy="592" r="88" fill="{HONEY}"/>
    <path d="M{cx + 44} 516 A88 88 0 1 1 {cx - 80} 629 A96 96 0 0 0 {cx + 44} 516 Z" fill="{HONEY_D}"/>
    <ellipse cx="{cx - 32}" cy="556" rx="25" ry="17" fill="#FFF3D6" transform="rotate(-38 {cx - 32} 556)"/><circle cx="{cx - 57}" cy="587" r="6" fill="#FFF3D6"/>
    <g transform="translate(870 812) rotate(-16)"><path d="{star}" fill="{HONEY}" stroke="{HONEY}" stroke-width="20" stroke-linejoin="round"/>{dots}</g>
    {bubble(730, 330, 30, LAV_D)}{bubble(782, 252, 15, BLUSH_D)}{bubble(690, 440, 13, LAV_D)}{bubble(1524, 380, 22, BLUSH_D)}{bubble(1490, 290, 13, LAV_D)}{bubble(1548, 236, 32, LAV_D)}''')


CSS = f'''{FONT}*{{margin:0;box-sizing:border-box}}body{{background:{CREAM};color:{INK};font-family:Inter,sans-serif;width:1200px}}
h1{{font:800 76px/1.05 Fraunces,Georgia,serif;letter-spacing:-.01em}}.page{{padding:76px 80px}}'''


def checklist():
    # From "Before you start" in best-positions-for-your-first-time.md
    items = [('Talk first', 'Say what you want, and agree that “stop” means stop right away.'),
             ('Pick a condom that fits', 'Check the date on the wrapper, and use it from the start.'),
             ('Ask about birth control', 'A doctor or clinic can help you choose before the day comes.'),
             ('Grab water-based lube', 'It’s safe with every condom, so keep it within reach.'),
             ('Leave time to warm up', 'Your body relaxes when you’re turned on, so there’s no rush.'),
             ('Go slow, and stop anytime', 'You can always try again another night.')]
    rows = ''.join(f'<li><i></i><div><b>{a}</b><p>{b}</p></div></li>' for a, b in items)
    return 1200, 1390, f'''<style>{CSS}ul{{list-style:none;padding:0;margin-top:48px;display:grid;gap:22px}}
    li{{display:flex;gap:34px;align-items:center;background:#fff9f3;border:4px solid {LAV};border-radius:32px;padding:26px 36px}}
    i{{flex:none;width:58px;height:58px;border:7px solid {CORAL};border-radius:16px}}b{{font-size:38px;font-weight:700}}
    p{{font-size:30px;line-height:1.35;margin-top:6px}}</style><div class="page"><h1>Before your first time</h1><ul>{rows}</ul></div>'''


def gap():
    # Frederick et al., 2018, as cited in best-sex-positions-for-women.md
    data = [('Straight men', 95, PLUM), ('Lesbian women', 86, PLUM), ('Straight women', 65, CORAL)]
    rows = ''.join(f'<div class="r"><b>{n}</b><div class="t"><div style="width:{v}%;background:{c}"></div><span>{v}%</span></div></div>' for n, v, c in data)
    return 1200, 1000, f'''<style>{CSS}.sub{{font-size:34px;line-height:1.4;margin-top:22px}}.r{{margin-top:50px}}.r b{{font-size:38px;font-weight:600}}
    .t{{display:flex;align-items:center;gap:22px;margin-top:14px;width:88%}}.t div{{height:74px;border-radius:0 12px 12px 0;flex:none}}
    .t span{{font-size:52px;font-weight:800}}.s{{font-size:26px;margin-top:64px;opacity:.8;line-height:1.45}}</style>
    <div class="page"><h1>The orgasm gap</h1><p class="sub">How often each group usually orgasms during sex</p>{rows}
    <p class="s">Source: Frederick et al., 2018, Archives of Sexual Behavior.<br>Rounded figures.</p></div>'''


def pillows():
    # From "Pillows and wedges" in best-sex-positions-for-plus-size-couples.md
    bed = f'<rect x="20" y="150" width="400" height="66" rx="22" fill="{LAV}"/><rect x="20" y="196" width="400" height="34" rx="14" fill="{PLUM}"/><path d="M50 228 v24 M390 228 v24" stroke="{HONEY}" stroke-width="16" stroke-linecap="round"/>'
    pil = lambda x, y, w, h, c, d, a=0: f'<g transform="translate({x} {y}) rotate({a})"><rect x="{-w / 2}" y="{-h / 2}" width="{w}" height="{h}" rx="{h * .46}" fill="{c}"/><path d="M{-w / 2 + h * .4} {h / 2 - 5} H{w / 2 - h * .4}" stroke="{d}" stroke-width="7" stroke-linecap="round"/></g>'
    head = pil(72, 134, 86, 38, BLUSH, BLUSH_D)
    items = [('Under your hips', 'A firm wedge lifts them, so the angle changes and stays put.', head + f'<path d="M172 152 L306 152 Q312 152 310 145 L292 92 Q288 84 280 87 L170 142 Q164 152 172 152 Z" fill="{CORAL}"/><path d="M280 87 Q288 84 292 92 L310 145 Q312 152 306 152 H288 Z" fill="{CORAL_D}"/>'),
             ('Under your chest', 'A pillow here holds you up, so your arms can rest.', pil(150, 130, 170, 46, CORAL, CORAL_D) + pil(154, 90, 150, 42, CORAL_L, CORAL)),
             ('Under your knees', 'Soft padding helps a lot when your knees get sore.', head + pil(250, 134, 84, 38, CORAL, CORAL_D) + pil(346, 134, 84, 38, CORAL, CORAL_D))]
    rows = ''.join(f'<li><svg width="440" height="264" viewBox="0 0 440 264">{bed}{a}</svg><div><b>{t}</b><p>{p}</p></div></li>' for t, p, a in items)
    return 1200, 1260, f'''<style>{CSS}ul{{list-style:none;padding:0;margin-top:44px;display:grid;gap:26px}}li{{display:flex;gap:44px;align-items:center;background:#fff9f3;border:4px solid {LAV};border-radius:32px;padding:18px 40px 18px 28px}}
    svg{{flex:none}}b{{font-size:42px}}p{{font-size:32px;line-height:1.35;margin-top:10px}}</style><div class="page"><h1>Where the pillows go</h1><ul>{rows}</ul></div>'''


def effort():
    # Dots are read from the score cards in best-sex-positions-for-women.md. Not in main() yet: several ranks there
    # don't match their dots (#50 has 15, #4 has 13), and the chart would show it. Add it once those are fixed.
    text = open(os.path.join(ROOT, 'content', 'blog', 'best-sex-positions-for-women.md'), encoding='utf-8').read()
    pos = []
    for m in re.finditer(r'^## (\d+)\. ([^\n]+)\n(.*?)(?=^## |\Z)', text, re.S | re.M):
        d = [x.count('●') for x in re.search(r'\*\*Clit:\*\*.*', m[3])[0].split('·')]
        pos.append((int(m[1]), sum(d[:4]), d[4]))
    assert len(pos) == 50, len(pos)
    lo, hi = min(p[1] for p in pos), max(p[1] for p in pos)
    X = lambda e: 150 + (e - .5) * 204
    Y = lambda s: 350 + (hi - s) * 780 / (hi - lo)
    o = ''.join(f'<rect x="{X(e) - 98}" y="300" width="196" height="880" rx="24" fill="{LAV_L if e % 2 else CREAM}"/><text x="{X(e)}" y="1226" class="t">{e}</text>' for e in range(1, 6))
    o += ''.join(f'<path d="M150 {Y(s):.0f} H1170" stroke="{LAV_D}" stroke-width="2"/><text x="126" y="{Y(s) + 10:.0f}" class="t" text-anchor="end" style="text-anchor:end">{s}</text>' for s in range(lo, hi + 1) if s % 2 == 0)
    cells = {}
    for n, s, e in pos:
        cells.setdefault((s, e), []).append(n)
    for (s, e), ns in cells.items():
        gap = min(47, 180 / len(ns))
        for i, n in enumerate(ns):
            x = X(e) + (i - (len(ns) - 1) / 2) * gap
            top = n <= 10
            o += f'<circle cx="{x:.1f}" cy="{Y(s):.1f}" r="22" fill="{PLUM if top else LAV_D}" stroke="{CREAM}" stroke-width="3"/><text x="{x:.1f}" y="{Y(s) + 8:.1f}" class="n" fill="{CREAM if top else INK}">{n}</text>'
    crowd = max(len(v) for v in cells.values())
    print('most positions in one spot:', crowd)
    return 1200, 1350, f'''<style>{CSS}h1{{font-size:68px}}.t{{font:600 28px Inter;fill:{INK};text-anchor:middle}}.n{{font:800 23px Inter;text-anchor:middle}}.a{{font:700 30px Inter;fill:{INK}}}</style>
    <svg width="1200" height="1350"><text x="60" y="108" style="font:800 68px Fraunces,serif" fill="{INK}">Pleasure vs. effort</text>
    <text x="60" y="164" style="font:400 31px Inter" fill="{INK}">Each number is a position’s rank on our list of 50.</text>
    <circle cx="76" cy="216" r="16" fill="{PLUM}"/><text x="104" y="226" class="t" style="text-anchor:start">Our top 10</text><circle cx="316" cy="216" r="16" fill="{LAV_D}"/><text x="344" y="226" class="t" style="text-anchor:start">Everything else</text>
    <text x="60" y="284" class="a">↑ Pleasure dots (out of 20)</text>{o}<text x="660" y="1290" class="a" text-anchor="middle">Effort dots: more dots means more work →</text></svg>'''


def main():
    jobs = {'hero-best-sex-positions-for-a-big-height-difference': (1600, 900, height_hero()),
            'hero-best-sex-positions-for-clit-stimulation': (1600, 900, shell_hero()),
            **{'hero-' + k: (1600, 900, svg(1600, 900, f())) for k, f in COVERS.items()},
            'first-time-checklist': checklist(), 'orgasm-gap-stats': gap(), 'pillow-placement': pillows()}
    with sync_playwright() as p:
        b = p.chromium.launch(executable_path=os.environ.get('CHROMIUM'))
        for name, (w, h, markup) in jobs.items():
            pg = b.new_page(viewport={'width': w, 'height': h})
            pg.set_content('<!doctype html><meta charset="utf-8"><style>body{margin:0}svg{display:block}</style>' + markup)
            pg.evaluate('document.fonts.ready')
            over = pg.evaluate('document.documentElement.scrollHeight')
            assert over <= h, f'{name} is {over}px tall, over {h}'
            Image.open(io.BytesIO(pg.screenshot())).convert('RGB').save(os.path.join(OUT, name + '.webp'), quality=84, method=6)
            print(name, w, h)
        b.close()


if __name__ == '__main__':
    main()
