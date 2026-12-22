#!/usr/bin/env python3
"""Draw the blog covers and info graphics that have no position drawings in them.

    pip install pillow playwright
    npm i @fontsource-variable/fraunces   (optional; headlines fall back to a serif font)
    python3 ops/image-kit/graphics/render.py [path/to/node_modules]   (set CHROMIUM to use a browser you already have)

Writes WebP files to public/blog/images. Then run scripts/blog_build.py so the articles pick them up.
Text and numbers come from the articles, so change them here when an article changes.
"""
import base64, io, math, os, sys
from PIL import Image
from playwright.sync_api import sync_playwright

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


def robe(x, y, s, sy, main, trim, belt):
    """A bathrobe on a hanger. x, y is the peg."""
    return f'''<g transform="translate({x} {y})">
    <path d="M0 0 v22" stroke="{INK}" stroke-width="6" stroke-linecap="round"/>
    <g transform="translate(0 20) scale({s} {sy})">
      <path d="M-62 14 C-100 20 -122 44 -130 84 L-168 292 Q-170 308 -154 311 L-104 318 Q-90 319 -87 305 L-60 170 Z" fill="{main}"/>
      <path d="M62 14 C100 20 122 44 130 84 L168 292 Q170 308 154 311 L104 318 Q90 319 87 305 L60 170 Z" fill="{main}"/>
      <path d="M-166 280 L-170 298 Q-170 308 -154 311 L-104 318 Q-90 319 -87 305 L-84 290 Z" fill="{trim}"/>
      <path d="M166 280 L170 298 Q170 308 154 311 L104 318 Q90 319 87 305 L84 290 Z" fill="{trim}"/>
      <path d="M-66 12 Q0 -14 66 12 Q98 24 98 70 L88 240 Q92 380 122 520 Q124 534 108 535 L-108 535 Q-124 534 -122 520 Q-92 380 -88 240 L-98 70 Q-98 24 -66 12 Z" fill="{main}"/>
      <path d="M-34 2 Q0 -10 34 2 L6 150 Z" fill="{CREAM}"/>
      <path d="M-34 2 L-54 8 L-14 236 L18 236 Z" fill="{trim}"/>
      <path d="M34 2 L54 8 L18 236 L-14 236 Z" fill="{trim}"/>
      <path d="M2 262 L10 535" stroke="{trim}" stroke-width="9"/>
      <rect x="-91" y="230" width="182" height="32" rx="10" fill="{belt}"/>
      <path d="M-6 250 L-40 372 L-14 378 L10 254 Z M10 250 L34 352 L58 344 L26 246 Z" fill="{belt}"/>
      <rect x="-18" y="224" width="44" height="44" rx="13" fill="{belt}"/>
    </g></g>'''


def height_hero():
    heel = f'<path d="M0 0 C6 -30 22 -52 44 -54 C60 -38 86 -14 124 -10 Q142 -6 140 6 L92 6 C66 4 46 -12 30 -22 C20 -14 16 -4 14 34 L4 34 Z" fill="{CORAL}" transform="translate(0 -6)"/>'
    shoe = f'<path d="M0 0 L4 -62 Q36 -48 62 -66 Q84 -34 140 -28 Q176 -22 176 0 Z" fill="{PLUM}"/><rect x="-4" y="-4" width="184" height="16" rx="8" fill="{INK}"/><path d="M74 -50 l-14 14 M92 -40 l-13 14" stroke="{LAV}" stroke-width="6" stroke-linecap="round"/>'
    return svg(1600, 900, f'''
    <ellipse cx="1110" cy="838" rx="430" ry="20" fill="{INK}" opacity=".12"/>
    <rect x="740" y="92" width="740" height="30" rx="15" fill="{LAV}"/>
    <circle cx="935" cy="107" r="13" fill="{HONEY}"/><circle cx="1290" cy="107" r="13" fill="{HONEY}"/>
    {robe(935, 107, 1.1, 1.08, PLUM, LAV, HONEY)}
    {robe(1290, 107, .92, .84, CORAL, BLUSH, PLUM)}
    <g transform="translate(905 814)">{shoe}</g><g transform="translate(770 826)">{shoe}</g>
    <rect x="1170" y="720" width="250" height="28" rx="14" fill="{LAV}"/>
    <path d="M1196 746 h34 l-10 90 h-34 Z M1360 746 h34 l10 90 h-34 Z" fill="{LAV}"/>
    <rect x="1200" y="782" width="190" height="16" fill="{LAV}"/>
    <g transform="translate(1172 692) scale(.82) translate(0 7)">{heel}</g><g transform="translate(1298 692) scale(.82) translate(0 7)">{heel}</g>
    <path d="M0 26 C-46 -6 -24 -40 0 -18 C24 -40 46 -6 0 26 Z" fill="{HONEY}" transform="translate(1130 205)"/>''')


def fan(cx, cy, r, a0, a1, n, squash=1.0, bump=26):
    """Scallop shell outline from a hinge point: n rounded lobes between two angles."""
    pt = lambda a, q: (cx + q * math.cos(a), cy - q * squash * math.sin(a))
    step = (a1 - a0) / n
    d = f'M{cx} {cy} L' + '{:.1f} {:.1f}'.format(*pt(a0, r))
    for i in range(n):
        m, e = pt(a0 + step * (i + .5), r + bump * 2), pt(a0 + step * (i + 1), r)
        d += ' Q{:.1f} {:.1f} {:.1f} {:.1f}'.format(*m, *e)
    ribs = ''.join('M{:.1f} {:.1f} L{:.1f} {:.1f} '.format(*pt(a0 + step * i, r * .34), *pt(a0 + step * i, r * .95)) for i in range(1, n))
    return d + ' Z', ribs


def shell_hero():
    top, tr = fan(1140, 610, 400, math.radians(14), math.radians(166), 9)
    inner, ir = fan(1140, 600, 335, math.radians(17), math.radians(163), 9)
    wave = lambda y, c: f'<path d="M640 {y} q60 -34 120 0 t120 0 t120 0 t120 0 t120 0 t120 0 t120 0 t120 0" fill="none" stroke="{c}" stroke-width="12" stroke-linecap="round"/>'
    star = 'M' + ' L'.join('{:.1f} {:.1f}'.format((62 if i % 2 == 0 else 27) * math.sin(i * math.pi / 5), -(62 if i % 2 == 0 else 27) * math.cos(i * math.pi / 5)) for i in range(10)) + ' Z'
    bub = ''.join(f'<circle cx="{x}" cy="{y}" r="{r}" fill="none" stroke="{c}" stroke-width="7"/>' for x, y, r, c in
                  [(735, 300, 26, LAV), (790, 215, 14, BLUSH), (1530, 330, 20, BLUSH), (1490, 180, 30, LAV), (700, 420, 12, BLUSH)])
    return svg(1600, 900, f'''{bub}
    <ellipse cx="1140" cy="812" rx="400" ry="20" fill="{INK}" opacity=".12"/>
    <path d="{top}" fill="{PLUM}"/><path d="{inner}" fill="{LAV}"/>
    <path d="{ir}" stroke="{CREAM}" stroke-width="9" stroke-linecap="round"/>
    <path d="M742 598 Q1140 520 1538 598 Q1500 800 1140 806 Q780 800 742 598 Z" fill="{CORAL}"/>
    <ellipse cx="1140" cy="598" rx="398" ry="52" fill="{BLUSH}"/>
    <path d="M900 690 L972 776 M1020 704 L1060 792 M1140 708 V796 M1260 704 L1220 792 M1380 690 L1308 776" stroke="{BLUSH}" stroke-width="9" stroke-linecap="round"/>
    <ellipse cx="1140" cy="612" rx="104" ry="18" fill="{INK}" opacity=".12"/>
    <circle cx="1140" cy="520" r="92" fill="{HONEY}"/><circle cx="1106" cy="486" r="20" fill="{CREAM}"/>
    <path d="{star}" fill="{HONEY}" stroke="{HONEY}" stroke-width="22" stroke-linejoin="round" transform="translate(690 770) rotate(-14)"/>
    ''')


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


def main():
    jobs = {'hero-best-sex-positions-for-a-big-height-difference': (1600, 900, height_hero()),
            'hero-best-sex-positions-for-clit-stimulation': (1600, 900, shell_hero()),
            'first-time-checklist': checklist(), 'orgasm-gap-stats': gap()}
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
