#!/usr/bin/env python3
"""Copies Williams Trading photos into the freaky-times R2 bucket with ready-made WebP sizes, like Blazed Kitty.

For each photo this writes w/wt/<sku>/<id>-<width>.webp at 200, 480, 828 and 1200 px (never upscaled), plus the
original for each product's first photo (used for social previews and the Google feed). lib/img.ts sees the R2
address and links straight to the ready-made files, so the server never resizes photos.

    python3 scripts/wt_photos.py                 # main photo of every product, then the hover photo
    python3 scripts/wt_photos.py --max-index 5   # every photo (up to 6 per product)
    python3 scripts/wt_photos.py --limit 50      # try a few first

The Cloudflare API allows 1,200 calls every 5 minutes, so this paces itself (about 4 files a second).
Safe to stop and run again: lib/wt-photos.json remembers what is done, and scripts/wt_catalog.py reads it so a
catalog refresh keeps the R2 photos.
"""
import hashlib
import io
import json
import os
import re
import sys
import threading
import time
import urllib.error
import urllib.parse
import urllib.request
from concurrent.futures import ThreadPoolExecutor, as_completed

from PIL import Image, ImageOps

ACCOUNT = '8954ffc36634674f7163d2a03600e7fb'
BUCKET = 'freaky-times'
TOKEN = os.environ.get('CLOUDFLARE_API_TOKEN', 'dummy')
# Must match IMG in lib/img.ts.
IMG = 'https://img.freakytimes.com'
SIZES = (200, 480, 828, 1200)
QUALITY = 75
CACHE = 'public, max-age=31536000, immutable'
API = f'https://api.cloudflare.com/client/v4/accounts/{ACCOUNT}/r2/buckets/{BUCKET}/objects/'

REPO = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
PRODUCTS = os.path.join(REPO, 'lib', 'wt-products.json')
MANIFEST = os.path.join(REPO, 'lib', 'wt-photos.json')
# R2 keys that also have the full-size JPEG (needed for each product's first photo).
ORIGINALS = os.path.join(REPO, 'lib', 'wt-photo-originals.json')
ORIG_LOCK = threading.Lock()
HAVE_ORIGINAL = set()

# Cloudflare API limit: 1,200 calls per 5 minutes for the whole token. Stay a little under it.
LIMIT, WINDOW = 1150, 300


class Pacer:
    def __init__(self):
        self.lock = threading.Lock()
        self.times = []

    def wait(self):
        while True:
            with self.lock:
                now = time.time()
                self.times = [t for t in self.times if now - t < WINDOW]
                if len(self.times) < LIMIT:
                    self.times.append(now)
                    return
                sleep = WINDOW - (now - self.times[0]) + 0.05
            time.sleep(sleep)


PACE = Pacer()


def request(url, data=None, method='GET', headers=None, timeout=60, paced=False):
    for attempt in range(8):
        if paced:
            PACE.wait()
        try:
            req = urllib.request.Request(url, data=data, method=method, headers={'User-Agent': 'Mozilla/5.0 ft-sizes', **(headers or {})})
            with urllib.request.urlopen(req, timeout=timeout) as r:
                return r.read()
        except urllib.error.HTTPError as e:
            if e.code not in (408, 429, 500, 502, 503, 504) or attempt == 7:
                raise
            wait = int(e.headers.get('Retry-After') or 0) or min(60, 2 ** attempt)
        except (urllib.error.URLError, TimeoutError, ConnectionError):
            if attempt == 7:
                raise
            wait = min(60, 2 ** attempt)
        time.sleep(wait)


def put(key, body, ctype):
    request(API + urllib.parse.quote(key), data=body, method='PUT', timeout=120, paced=True,
            headers={'Authorization': f'Bearer {TOKEN}', 'Content-Type': ctype, 'Cache-Control': CACHE})


def key_for(sku, url):
    ext = os.path.splitext(urllib.parse.urlparse(url).path)[1].lower()
    ext = ext if ext in ('.jpg', '.jpeg', '.png', '.webp', '.gif') else '.jpg'
    safe = re.sub(r'[^A-Za-z0-9_-]+', '-', sku)
    return f'wt/{safe}/{hashlib.md5(url.encode()).hexdigest()[:12]}{ext}'


def sized_key(key, w):
    """wt/SKU/abc.jpg -> w/wt/SKU/abc-480.webp (same rule as lib/img.ts)."""
    return f"w/{re.sub(r'\.[A-Za-z]+$', '', key)}-{w}.webp"


def upload_original(key, im):
    buf = io.BytesIO()
    im.convert('RGB').save(buf, 'JPEG', quality=85)
    put(key, buf.getvalue(), 'image/jpeg')
    with ORIG_LOCK:
        HAVE_ORIGINAL.add(key)


def original_only(sku, url):
    """For a photo already on R2 that became a product's first photo: add its full-size JPEG."""
    key = key_for(sku, url)
    upload_original(key, ImageOps.exif_transpose(Image.open(io.BytesIO(request(url, timeout=60)))))
    return f'{IMG}/{key}'


def process(sku, url, first):
    key = key_for(sku, url)
    original = request(url, timeout=60)
    im = ImageOps.exif_transpose(Image.open(io.BytesIO(original)))
    alpha = im.mode in ('RGBA', 'LA') or (im.mode == 'P' and 'transparency' in im.info)
    im = im.convert('RGBA' if alpha else 'RGB')
    for w in SIZES:
        copy = im.copy()
        if copy.width > w:
            copy = copy.resize((w, round(copy.height * w / copy.width)), Image.LANCZOS)
        buf = io.BytesIO()
        copy.save(buf, 'WEBP', quality=QUALITY, method=4)
        put(sized_key(key, w), buf.getvalue(), 'image/webp')
    if first:
        # The original, as a JPEG, for social previews and the Google feed.
        upload_original(key, im)
    return f'{IMG}/{key}'


def load_manifest():
    try:
        return json.load(open(MANIFEST))
    except FileNotFoundError:
        return {}


def save(products, done):
    with ORIG_LOCK, open(ORIGINALS + '.tmp', 'w') as f:
        json.dump(sorted(HAVE_ORIGINAL), f, separators=(',', ':'))
    os.replace(ORIGINALS + '.tmp', ORIGINALS)
    tmp = MANIFEST + '.tmp'
    with open(tmp, 'w') as f:
        json.dump(done, f, separators=(',', ':'))
    os.replace(tmp, MANIFEST)
    for p in products:
        for ph in p.get('photos', []):
            if ph['src'] in done:
                ph['src'] = done[ph['src']]
    tmp = PRODUCTS + '.tmp'
    with open(tmp, 'w') as f:
        json.dump(products, f, separators=(',', ':'), ensure_ascii=False)
    os.replace(tmp, PRODUCTS)


def main():
    arg = lambda name, default: int(sys.argv[sys.argv.index(name) + 1]) if name in sys.argv else default
    limit, max_index, workers = arg('--limit', None), arg('--max-index', 1), arg('--workers', 8)
    products = json.load(open(PRODUCTS))
    done = load_manifest()
    try:
        HAVE_ORIGINAL.update(json.load(open(ORIGINALS)))
    except FileNotFoundError:
        pass
    save(products, done)  # point the catalog at anything finished earlier

    # First photos already on R2 but without their full-size JPEG (photo order changed): check, then add it.
    wt_url = {v: k for k, v in done.items()}
    check = [p for p in products if p.get('photos') and p['photos'][0]['src'].startswith(IMG)
             and p['photos'][0]['src'][len(IMG) + 1:] not in HAVE_ORIGINAL]

    def exists(p):
        try:
            request(p['photos'][0]['src'], method='HEAD', timeout=30)
            return True
        except Exception:  # noqa: BLE001
            return False
    with ThreadPoolExecutor(32) as ex:
        found = list(ex.map(exists, check))
    missing = []
    for p, ok in zip(check, found):
        key = p['photos'][0]['src'][len(IMG) + 1:]
        if ok:
            HAVE_ORIGINAL.add(key)
        elif p['photos'][0]['src'] in wt_url:
            missing.append((p['wt']['sku'], wt_url[p['photos'][0]['src']]))
    if missing:
        print(f'adding the full-size JPEG for {len(missing)} first photos', flush=True)
        with ThreadPoolExecutor(workers) as ex:
            list(ex.map(lambda t: original_only(*t), missing))
    save(products, done)

    todo = []
    for i in range(max_index + 1):
        for p in products:
            photos = p.get('photos', [])
            if i < len(photos) and not photos[i]['src'].startswith(IMG):
                todo.append((p['wt']['sku'], photos[i]['src'], i == 0))
    if limit:
        todo = todo[:limit]
    print(f'{len(todo)} photos to copy, {workers} at a time', flush=True)

    failed, start = {}, time.time()
    with ThreadPoolExecutor(workers) as ex:
        jobs = {ex.submit(process, *t): t for t in todo}
        for n, job in enumerate(as_completed(jobs), 1):
            url = jobs[job][1]
            try:
                done[url] = job.result()
            except Exception as e:  # noqa: BLE001
                failed[url] = str(e)[:200]
            if n % 100 == 0 or n == len(todo):
                rate = n / (time.time() - start)
                print(f'  {n}/{len(todo)} ({len(failed)} failed), {rate:.2f}/s, ~{(len(todo) - n) / rate / 60:.0f} min left', flush=True)
            if n % 500 == 0:
                save(products, done)
    save(products, done)
    print(f'Done: {len(done)} on R2, {len(failed)} failed', flush=True)
    for url, err in list(failed.items())[:20]:
        print(f'  failed {url}: {err}')


if __name__ == '__main__':
    main()
