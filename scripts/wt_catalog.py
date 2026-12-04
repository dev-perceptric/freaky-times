#!/usr/bin/env python3
"""Builds the store catalog from Williams Trading's public feeds.

    python3 scripts/wt_catalog.py            # download the feeds and write the catalog
    python3 scripts/wt_catalog.py --cached   # reuse feeds already downloaded to /tmp/wt-feeds

Writes:
    lib/wt-products.json   every active, in-stock product that has a photo
    lib/wt-taxonomy.json   the lines (top categories) and categories the store shows

Feeds (public, no account needed):
    products_categories.csv  sku, name, descriptions, type, vendor, price (our cost), stock, active, barcode, categories
    product_images.csv       sku, url (several rows per sku)
    categories.csv           id, name, parent id
    vendors.csv              code, brand name

Retail price = cost x 2 + $4, ending in .99 (at least $9.99). Change PRICE below to use another rule.
Run it again any time to refresh stock and prices, then commit and push to deploy.
"""
import csv
import html
import io
import json
import math
import os
import re
import sys
import urllib.request
from concurrent.futures import ThreadPoolExecutor

from PIL import ImageFile

FEEDS = 'https://downloads.williams-trading.com/export/williams'
FILES = ['products_categories.csv', 'product_images.csv', 'categories.csv', 'vendors.csv']
CACHE = '/tmp/wt-feeds'
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT_PRODUCTS = os.path.join(ROOT, 'lib', 'wt-products.json')
OUT_TAXONOMY = os.path.join(ROOT, 'lib', 'wt-taxonomy.json')
MAX_PHOTOS = 6
MAX_DESC = 1200

csv.field_size_limit(10 ** 9)


def PRICE(cost: float) -> float:
    p = cost * 2 + 4
    return max(9.99, math.ceil(p) - 0.01)


# Top-level Williams Trading categories -> store line (id, label, blurb), in menu order.
# A product in several top categories goes to the first one listed here.
LINES = [
    ('Sextoys for Couples', 'couples', 'Couples Toys', 'Toys made for two: wearables, remote and app toys, rings and more.'),
    ('Vibrators', 'vibrators', 'Vibrators', 'Wands, rabbits, bullets, G-spot and suction toys.'),
    ('Sextoys for Women ', 'for-her', 'For Her', 'Toys, kits and extras made for her.'),
    ('Dildos & Dongs', 'dildos', 'Dildos', 'Realistic, glass, double and strap-on dildos.'),
    ('Anal Toys', 'anal', 'Anal Toys', 'Plugs, beads, prostate toys and beginner kits.'),
    ('Sextoys for Men', 'for-him', 'For Him', 'Strokers, cock rings, pumps and prostate toys.'),
    ('Bondage, Fetish & Kink', 'kink', 'Bondage & Kink', 'Restraints, blindfolds, paddles and starter kits.'),
    ('Lingerie & Clothing', 'lingerie', 'Lingerie', 'Lingerie, costumes, hosiery and clubwear.'),
    ('Lubricants', 'lube', 'Lube', 'Water, silicone, warming, flavored and anal lube.'),
    ('Condoms', 'condoms', 'Condoms', 'Condoms and safer sex.'),
    ('Erotic Body Lotions', 'massage', 'Massage & Body', 'Massage oils, candles, body paints and arousal gels.'),
    ('Health & Beauty', 'wellness', 'Wellness', 'Kegel trainers, cleaners, hygiene and body care.'),
    ('Meds & Supplements', 'supplements', 'Supplements', 'Supplements and enhancers.'),
    ('Party Games, Gifts & Supplies', 'games', 'Games & Gifts', 'Couples games, party supplies and gag gifts.'),
    ('Books, Adult Games & Music', 'books', 'Books & Games', 'Books, card games and dice for two.'),
    ('Holiday Items', 'holiday', 'Holiday', 'Valentine, bachelorette and holiday gifts.'),
    ('Sex Dolls', 'dolls', 'Dolls', 'Dolls and inflatables.'),
    ('Sex Machines', 'machines', 'Machines', 'Sex machines and mounts.'),
    ('Luxury Items', 'luxury', 'Luxury', 'Premium toys and gifts.'),
    ('Batteries, Storage, & Odds & Ends', 'extras', 'Batteries & Storage', 'Batteries, chargers, storage bags and extras.'),
    ('DVD and Video', 'video', 'Video', 'DVDs and video.'),
    ('Sales & Closeouts', 'sale', 'Sale', 'Closeouts and deals.'),
]
# Which line wins when a product sits in several: clear-cut types (lube, condoms, massage, clothing) first, so a lube
# filed under both Lubricants and Couples lands in Lube. Lines not listed follow in menu order.
ASSIGN_FIRST = ['Lubricants', 'Condoms', 'Erotic Body Lotions', 'Meds & Supplements', 'Lingerie & Clothing', 'Sextoys for Couples']
# Store supplies, not things shoppers buy.
SKIP_TOPS = {'Catalogs, Sales Tools & Promotional Items', 'Point of Purchase Displays'}


def fetch(name: str, cached: bool) -> str:
    path = os.path.join(CACHE, name)
    if not (cached and os.path.exists(path)):
        os.makedirs(CACHE, exist_ok=True)
        print(f'downloading {name}...', file=sys.stderr)
        req = urllib.request.Request(f'{FEEDS}/{name}', headers={'User-Agent': 'catalog-sync'})
        with urllib.request.urlopen(req, timeout=600) as r, open(path, 'wb') as f:
            f.write(r.read())
    with open(path, 'rb') as f:
        raw = f.read()
    # The feeds are UTF-8 with a few Windows-1252 lines mixed in: decode line by line so "customer’s" stays readable.
    out = []
    for line in raw.split(b'\n'):
        try:
            out.append(line.decode('utf-8'))
        except UnicodeDecodeError:
            out.append(line.decode('cp1252', errors='replace'))
    return '\n'.join(out)


def rows(text: str):
    return csv.reader(io.StringIO(text))


def slugify(s: str) -> str:
    return re.sub(r'[^a-z0-9]+', '-', s.lower()).strip('-')


SMALL = {'a', 'an', 'and', 'or', 'of', 'the', 'with', 'for', 'in', 'on', 'to', 'by', 'w'}
KEEP_UPPER = {'oz', 'ml', 'xl', 'xxl', 'xs', 'os', 'qs', 'g', 'usb', 'led', 'diy', 'bdsm', 'pvc', 'tpe', 'tpr', 'abs', 'cbd',
              'ii', 'iii', 'iv', 'vi', 'usa', 'uk', 'fl', 'lb', 'lbs', 'mm', 'cm', 'in', 'pk', 'p', 's', 'm', 'l', '1x', '2x', '3x', '4x', 'o/s', 'q/s'}
UNITS = {'oz': 'oz', 'ml': 'ml', 'fl': 'fl', 'lb': 'lb', 'lbs': 'lbs', 'mm': 'mm', 'cm': 'cm', 'g': 'g', 'pk': 'pk'}


def mostly_upper(s: str) -> bool:
    letters = [c for c in s if c.isalpha()]
    return bool(letters) and sum(c.isupper() for c in letters) / len(letters) > 0.7


def nice_name(raw: str) -> str:
    s = fix_mojibake(html.unescape(raw)).strip()
    s = re.sub(r'^\((D|WD|DC|S|N)\)\s*', '', s)       # (D) discontinued, (WD) etc.
    s = re.sub(r'\s+', ' ', s)
    if not mostly_upper(s):                            # already mixed case
        return s
    out = []
    for i, w in enumerate(s.split(' ')):
        lw = w.lower()
        if lw in UNITS:
            out.append(UNITS[lw])
        elif lw in KEEP_UPPER and lw not in ('in', 'p', 's', 'm', 'l'):
            out.append(w.upper())
        elif i > 0 and lw in SMALL:
            out.append(lw)
        elif re.match(r"^[a-z]+'[a-z]+$", lw):
            out.append(lw.capitalize())
        else:
            out.append('-'.join(p[:1].upper() + p[1:] for p in lw.split('-')))
    return ' '.join(out)


def fix_mojibake(s: str) -> str:
    """Repairs text that was turned into "customerâ€™s" somewhere along the way."""
    s = s.replace('â€\ufffd', '”').replace('Â\xa0', ' ')

    def fix(m):
        try:
            return m.group(0).encode('cp1252').decode('utf-8')
        except (UnicodeEncodeError, UnicodeDecodeError):
            return m.group(0)
    return re.sub('[\u00c2-\u00f4][\u0080-\u00bf\u0152-\u2122]{1,3}', fix, s)


def clean_text(s: str) -> str:
    s = fix_mojibake(html.unescape(s or ''))
    s = re.sub(r'<br\s*/?>', '\n', s, flags=re.I)
    s = re.sub(r'<[^>]+>', ' ', s)
    s = s.replace('\r', '')
    return s.strip()


def paragraphs(s: str) -> list:
    s = clean_text(s)
    if len(s) > MAX_DESC:
        cut = s[:MAX_DESC]
        s = cut[: cut.rfind('.') + 1] or cut
    return [re.sub(r'[ \t]+', ' ', p).strip() for p in re.split(r'\n\s*\n|\n', s) if p.strip()]


def first_sentence(s: str) -> str:
    s = re.sub(r'\s+', ' ', clean_text(s))
    if mostly_upper(s):
        return ''
    m = re.match(r'(.{20,180}?[.!?])(\s|$)', s)
    return (m.group(1) if m else s[:160]).strip()


# Size at the end of a product name ("Halter Teddy Periwinkle L/xl") -> the label shoppers see.
SIZE_LABELS = [
    (r'o/?s|one size', 'One Size'), (r'q/?s|osq|os/?q|queen|plus', 'Queen'),
    (r'2xl/3xl|2x/3x', '2XL/3XL'), (r'1x/2x', '1X/2X'), (r'3x/4x', '3X/4X'), (r'xl/2xl|xl/xxl|xl/2x', 'XL/2XL'),
    (r's/m|sm', 'S/M'), (r'm/l|ml', 'M/L'), (r'l/xl|lxl|l/x', 'L/XL'),
    (r'xs', 'XS'), (r'small|s', 'S'), (r'medium|m', 'M'), (r'large|l', 'L'), (r'xl', 'XL'),
    (r'2xl|xxl|2x', '2XL'), (r'3xl|3x', '3XL'), (r'4xl|4x', '4XL'),
]
SIZE_ORDER = ['XS', 'S', 'S/M', 'M', 'M/L', 'L', 'L/XL', 'XL', 'XL/2XL', '1X/2X', '2XL', '2XL/3XL', '3XL', '3X/4X', '4XL', 'One Size', 'Queen']
SIZE_AT_END = re.compile(r'^(.*?)[\s,-]+(' + '|'.join(f'(?:{a})' for a, _ in SIZE_LABELS) + r')\s*$', re.I)


def split_size(name):
    """("Halter Teddy Periwinkle", "L/XL") or (name, None)."""
    m = SIZE_AT_END.match(name)
    if not m:
        return name, None
    word = m.group(2).lower()
    for pattern, label in SIZE_LABELS:
        if re.fullmatch(pattern, word):
            return m.group(1).strip(' -,'), label
    return name, None


def merge_sizes(products):
    """One product per item, with a size picker, where Williams Trading lists each size as its own SKU."""
    groups = {}
    for p in products:
        base, size = split_size(p['name'])
        key = (p['line'], p['wt']['brand'], base.lower(), bool(size))
        groups.setdefault(key, []).append((size, p))
    out, merged = [], 0
    for (_, _, _, sized), items in groups.items():
        sizes = [s for s, _ in items]
        if not sized or len(items) < 2 or len(set(sizes)) < len(sizes):
            out.extend(p for _, p in items)
            continue
        items.sort(key=lambda t: SIZE_ORDER.index(t[0]) if t[0] in SIZE_ORDER else 99)
        first = items[0][1]
        base = split_size(first['name'])[0]
        product = dict(first)
        product['name'] = base
        product['slug'] = f"{slugify(base)[:70].strip('-')}-{slugify(first['wt']['sku'])}"
        product['oldSlugs'] = [p['slug'] for _, p in items if p['slug'] != product['slug']]
        product['sizes'] = [s for s, _ in items]
        product['price'] = max(p['price'] for _, p in items)
        product['details'] = [d for d in first['details'] if not d.startswith('Item ')] + \
            [f"Item {', '.join(p['wt']['sku'] for _, p in items)}"]
        product['wt'] = dict(first['wt'], stock=sum(p['wt']['stock'] for _, p in items), variants=[
            {'size': s, 'sku': p['wt']['sku'], 'stock': p['wt']['stock'], 'cost': p['wt']['cost'], 'slug': p['slug']} for s, p in items])
        out.append(product)
        merged += len(items) - 1
    print(f'merged sizes: {merged} listings folded into other products', file=sys.stderr)
    return out


PHOTO_SIZES = os.path.join(ROOT, 'lib', 'wt-photo-sizes.json')


def photo_size(url):
    """(width, height) of a photo, reading only its first bytes when possible."""
    for limit in (65535, None):
        try:
            headers = {'User-Agent': 'catalog-sync'}
            if limit:
                headers['Range'] = f'bytes=0-{limit}'
            with urllib.request.urlopen(urllib.request.Request(url, headers=headers), timeout=60) as r:
                data = r.read()
            parser = ImageFile.Parser()
            parser.feed(data)
            if parser.image:
                return list(parser.image.size)
        except Exception:  # noqa: BLE001
            pass
    return [0, 0]


def sharpest_first(images):
    """Sorts each product's photos so the biggest (sharpest) one leads. Sizes are remembered in lib/wt-photo-sizes.json."""
    try:
        with open(PHOTO_SIZES) as f:
            sizes = json.load(f)
    except FileNotFoundError:
        sizes = {}
    todo = [u for urls in images.values() for u in urls if u not in sizes]
    if todo:
        print(f'measuring {len(todo)} photos...', file=sys.stderr)
        with ThreadPoolExecutor(48) as ex:
            for u, size in zip(todo, ex.map(photo_size, todo)):
                sizes[u] = size
        with open(PHOTO_SIZES, 'w') as f:
            json.dump(sizes, f, separators=(',', ':'))
    for sku, urls in images.items():
        # Biggest first; keep the feed's order between photos of about the same size.
        images[sku] = sorted(urls, key=lambda u: -(min(sizes.get(u, [0, 0])) // 100))


def main():
    cached = '--cached' in sys.argv
    data = {n: fetch(n, cached) for n in FILES}

    cats = {}
    for r in rows(data['categories.csv']):
        if len(r) >= 2 and r[0].strip().isdigit():
            cats[r[0].strip()] = (r[1].strip(), (r[2].strip() if len(r) > 2 else ''))

    def chain(cid):
        """[top, ..., cid] as (id, name) from the root down."""
        out, seen = [], set()
        while cid and cid in cats and cid not in seen:
            seen.add(cid)
            out.append((cid, cats[cid][0]))
            cid = cats[cid][1]
        return list(reversed(out))

    vendors = {}
    for r in rows(data['vendors.csv']):
        if len(r) >= 2:
            vendors[r[0].strip()] = r[1].strip()

    images = {}
    it = rows(data['product_images.csv'])
    next(it, None)
    for r in it:
        if len(r) >= 2 and r[1].strip():
            url = r[1].strip().replace('http://', 'https://', 1)
            images.setdefault(r[0].strip(), [])
            if url not in images[r[0].strip()]:
                images[r[0].strip()].append(url)

    sharpest_first(images)

    line_by_top = {t: (lid, label, blurb) for t, lid, label, blurb in LINES}
    top_order = ASSIGN_FIRST + [t for t, *_ in LINES if t not in ASSIGN_FIRST]

    products, used_slugs = [], set()
    cat_defs = {}  # category id -> {id,label,line}
    skipped = {'inactive': 0, 'no_stock': 0, 'no_photo': 0, 'no_category': 0, 'store_supplies': 0}

    reader = csv.DictReader(io.StringIO(data['products_categories.csv']))
    for r in reader:
        sku = (r.get('sku') or '').strip()
        if not sku:
            continue
        if r.get('active') != '1':
            skipped['inactive'] += 1
            continue
        try:
            stock = int(float(r.get('stock') or 0))
            cost = float(r.get('price') or 0)
        except ValueError:
            continue
        if stock <= 0 or cost <= 0:
            skipped['no_stock'] += 1
            continue
        photos = images.get(sku, [])
        if not photos:
            skipped['no_photo'] += 1
            continue

        chains = [chain(c.strip()) for c in re.split(r'[,|]', r.get('categories') or '') if c.strip()]
        chains = [c for c in chains if c]
        tops = {c[0][1] for c in chains}
        if tops and tops <= SKIP_TOPS:
            skipped['store_supplies'] += 1
            continue
        # Pick the chain under the highest-priority top category, deepest first.
        best = None
        for c in chains:
            top = c[0][1]
            if top not in line_by_top:
                continue
            # A real subcategory beats a bare top category ("Couples" alone), then menu order, then depth.
            key = (len(c) < 2, top_order.index(top), -len(c))
            if best is None or key < best[0]:
                best = (key, c)
        if not best:
            skipped['no_category'] += 1
            continue
        c = best[1]
        line_id, line_label, _ = line_by_top[c[0][1]]
        if len(c) >= 2:
            cat_label = c[1][1]
            cat_id = f'{line_id}--{slugify(cat_label)}'
        else:
            cat_label = f'More {line_label}'
            cat_id = f'{line_id}--more'
        cat_defs.setdefault(cat_id, {'id': cat_id, 'label': cat_label, 'line': line_id, 'count': 0})
        cat_defs[cat_id]['count'] += 1

        name = nice_name(r.get('name') or sku)
        base = slugify(name)[:70].strip('-') or 'item'
        slug = f'{base}-{slugify(sku)}'
        n = 2
        while slug in used_slugs:
            slug = f'{base}-{slugify(sku)}-{n}'
            n += 1
        used_slugs.add(slug)

        brand = vendors.get((r.get('vendor') or '').strip(), '')
        desc = paragraphs(r.get('longdesc') or r.get('shortdesc') or '')
        details = [d for d in [
            f'Brand: {brand}' if brand else '',
            f'Item {sku}',
            'Ships from the USA in plain, discreet packaging',
        ] if d]
        products.append({
            'slug': slug,
            'code': f'WT-{sku}',
            'name': name,
            'depts': ['women'],
            'line': line_id,
            'category': cat_id,
            'design': 'wt',
            'drop': 'wt',
            'price': round(PRICE(cost), 2),
            'colors': [{'name': 'Default', 'hex': '#000000'}],
            'sizes': ['One Size'],
            'blurb': first_sentence(r.get('shortdesc') or r.get('longdesc') or '') or (f'{line_label} from {brand}.' if brand else f'{line_label}.'),
            'details': details,
            'description': desc,
            'photos': [{'src': u, 'color': '*'} for u in photos[:MAX_PHOTOS]],
            'tags': [slugify(brand)] if brand else [],
            'wt': {'sku': sku, 'cost': cost, 'stock': stock, 'brand': brand, 'barcode': (r.get('barcode') or '').strip()},
        })

    products = merge_sizes(products)

    # Photos already copied to R2 by scripts/wt_photos.py keep their R2 address.
    try:
        with open(os.path.join(ROOT, 'lib', 'wt-photos.json')) as f:
            on_r2 = json.load(f)
    except FileNotFoundError:
        on_r2 = {}
    for p in products:
        for ph in p['photos']:
            ph['src'] = on_r2.get(ph['src'], ph['src'])

    lines_out = []
    for t, lid, label, blurb in LINES:
        cs = sorted((d for d in cat_defs.values() if d['line'] == lid), key=lambda d: (d['id'].endswith('--more'), -d['count']))
        if cs:
            lines_out.append({'id': lid, 'label': label, 'blurb': blurb,
                              'categories': [{'id': d['id'], 'label': d['label']} for d in cs]})

    with open(OUT_PRODUCTS, 'w') as f:
        json.dump(products, f, separators=(',', ':'), ensure_ascii=False)
    with open(OUT_TAXONOMY, 'w') as f:
        json.dump({'lines': lines_out}, f, indent=1, ensure_ascii=False)

    print(f'wrote {len(products)} products, {len(lines_out)} lines, {len(cat_defs)} categories', file=sys.stderr)
    print(f'skipped: {skipped}', file=sys.stderr)


if __name__ == '__main__':
    main()
