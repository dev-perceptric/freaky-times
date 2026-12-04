// The store's collections: every page under /collections/<slug>. One collection per line (Vibrators, Lingerie...)
// and one per category inside it, all read from lib/wt-taxonomy.json, plus vibe and "new" collections.
// FreakyTimes has no department pages (DEPTS is empty; the types stay for old code).
import { PRODUCTS, type Product } from './products';
import { vibeMatches } from './filters';
import { CATEGORIES, LINES } from './taxonomy';

export type DeptId = 'womens' | 'mens';
export const DEPTS: { id: DeptId; label: string; short: string; blurb: string }[] = [];
export const getDept = (id?: string) => DEPTS.find((d) => d.id === id);
export const inDept = (p: Product, d?: DeptId) => !d || p.depts.includes(d === 'womens' ? 'women' : 'men');

/** A line id, or one of the extra groups. */
export type GroupId = string;

export const GROUPS: { id: GroupId; label: string }[] = LINES.map((l) => ({ id: l.id, label: l.label }));

export interface CollectionDef {
  slug: string;
  title: string;
  group: GroupId;
  /** The group's main collection ("All Vibrators"). */
  parent?: boolean;
  blurb: string;
  test: (p: Product) => boolean;
  /** Sort the list (default: store order). */
  order?: 'new';
  /** Kept for old code. */
  womenOnly?: boolean;
}

const named = (re: RegExp) => (p: Product) => re.test(p.name);
const and = (...fs: ((p: Product) => boolean)[]) => (p: Product) => fs.every((f) => f(p));
const or = (...fs: ((p: Product) => boolean)[]) => (p: Product) => fs.some((f) => f(p));
const vibe = (id: string) => (p: Product) => vibeMatches(p, id);
const mat = (id: string) => (p: Product) => !!p.attrs?.material?.includes(id);
const lingerie = (p: Product) => p.line === 'lingerie';

/** lingerie--bra-sets -> lingerie-bra-sets */
const catSlug = (id: string) => id.replace('--', '-');

export const COLLECTIONS: CollectionDef[] = [
  ...LINES.flatMap((l): CollectionDef[] => [
    { slug: l.id, title: l.label, group: l.id, parent: true, test: (p) => p.line === l.id, blurb: l.blurb },
    ...CATEGORIES.filter((c) => c.line === l.id).map((c) => ({
      slug: catSlug(c.id), title: c.label, group: l.id, test: (p: Product) => p.category === c.id, blurb: `${c.label} from our ${l.label.toLowerCase()} range.`,
    })),
  ]),

  // Vibes (lingerie only)
  { slug: 'lace-lingerie', title: 'Lace Lingerie', group: 'themes', test: and(lingerie, or(mat('lace'), vibe('lace'))), blurb: 'Lace on lace on lace.' },
  { slug: 'sheer-lingerie', title: 'Sheer & Mesh', group: 'themes', test: and(lingerie, or(mat('mesh'), vibe('sheer'))), blurb: 'See-through on purpose.' },
  { slug: 'satin-silk', title: 'Satin & Silk', group: 'themes', test: and(lingerie, or(mat('satin'), vibe('satin'))), blurb: 'Smooth, shiny and soft to the touch.' },
  { slug: 'leather-latex', title: 'Leather & Latex', group: 'themes', test: and(lingerie, or(mat('faux-leather'), mat('latex'), vibe('leather'))), blurb: 'Faux leather, vinyl and wet look.' },
  { slug: 'strappy-lingerie', title: 'Strappy & Cut-Out', group: 'themes', test: and(lingerie, vibe('strappy')), blurb: 'Straps, cut-outs and open backs.' },
  { slug: 'bridal-lingerie', title: 'Bridal & White', group: 'themes', test: and(lingerie, vibe('bridal')), blurb: 'White lace for the big night, or any night.' },
  { slug: 'plus-size-lingerie', title: 'Plus Size', group: 'themes', test: and(lingerie, or(vibe('plus'), named(/\b(queen|1x|2x|3x|q\/s)\b/i))), blurb: 'Curves welcome.' },
  { slug: 'red-lingerie', title: 'Red Lingerie', group: 'themes', test: and(lingerie, named(/\b(red|wine|burgundy)\b/i)), blurb: 'Red means go.' },
  { slug: 'black-lingerie', title: 'Black Lingerie', group: 'themes', test: and(lingerie, named(/\b(black|blk)\b/i)), blurb: 'Always in style, never innocent.' },

  // New
  { slug: 'new-in', title: 'New In', group: 'new', order: 'new', test: () => true, blurb: 'The latest arrivals. Get them before they sell out.' },
  { slug: 'trending', title: 'Trending Now', group: 'new', test: () => true, blurb: 'What everyone is adding to their bag right now.' },
  { slug: 'under-20', title: 'Under $20', group: 'new', test: (p) => p.price < 20, blurb: 'Freaky on a budget.' },
];

/** Everything shoppers can browse (After Dark pieces and extras stay out of collections). */
export const SHOP = PRODUCTS.filter((p) => !p.afterDark && p.category !== 'extras');
const ORDER = new Map(SHOP.map((p, i) => [p.slug, i]));
/** The most recently imported pieces get a "New" badge. */
const NEW_FROM = SHOP.length - 200;
export const isNew = (p: Product) => (ORDER.get(p.slug) ?? -1) >= NEW_FROM;

export const ALL: CollectionDef = { slug: 'all', title: 'Shop All', group: 'hidden', test: () => true, blurb: 'Everything in the store: couples toys, vibrators, lube, lingerie, games and more.' };
export const getCollection = (slug: string) => (slug === 'all' ? ALL : COLLECTIONS.find((c) => c.slug === slug));

/** Categories in menu order, so mixed rows lead with couples toys and vibrators. */
const MIX_ORDER = CATEGORIES.map((c) => c.id);

/** Newest pieces first, taking one from each category in turn so no one category takes over. */
export function mixed(list: Product[], rank: (a: Product, b: Product) => number = (a, b) => ORDER.get(b.slug)! - ORDER.get(a.slug)!) {
  const byCat = new Map<string, Product[]>(MIX_ORDER.map((c) => [c, []]));
  for (const p of [...list].sort(rank)) {
    if (byCat.has(p.category)) byCat.get(p.category)!.push(p);
  }
  const out: Product[] = [];
  for (let i = 0; ; i++) {
    let added = false;
    for (const l of byCat.values()) if (l[i]) { out.push(l[i]); added = true; }
    if (!added) break;
  }
  return out;
}

const cache = new Map<string, Product[]>();
/** Products in a collection. */
export function productsIn(c: CollectionDef, dept?: DeptId): Product[] {
  const key = `${c.slug}/${dept ?? ''}`;
  if (cache.has(key)) return cache.get(key)!;
  let list = SHOP.filter((p) => inDept(p, dept) && c.test(p));
  if (c.order === 'new') list = [...list].sort((a, b) => ORDER.get(b.slug)! - ORDER.get(a.slug)!);
  // Trending: the items Williams Trading stocks most of (usually their best sellers), mixed across categories.
  if (c.slug === 'trending') list = mixed(list, (a, b) => (b.wt?.stock ?? 0) - (a.wt?.stock ?? 0) || ORDER.get(b.slug)! - ORDER.get(a.slug)!);
  cache.set(key, list);
  return list;
}

export function collectionHref(slug: string, dept?: DeptId) {
  return `/collections/${slug}${dept ? `/${dept}` : ''}`;
}

export function collectionTitle(c: CollectionDef, dept?: DeptId) {
  const d = getDept(dept);
  return d ? `${c.title} for ${d.label}` : c.title;
}

/** Every /collections path that has products, for static generation and the sitemap. */
export function allCollectionPaths(): { slug: string; dept?: DeptId }[] {
  return [ALL, ...COLLECTIONS].filter((c) => productsIn(c).length).map((c) => ({ slug: c.slug }));
}

/** The main collection for a category, used for breadcrumbs and old links. */
export const CATEGORY_COLLECTION: Record<string, string> = Object.fromEntries(CATEGORIES.map((c) => [c.id, catSlug(c.id)]));

export interface Crumb { label: string; href: string }

/** Breadcrumbs for a product: Home / Lingerie / Lingerie Sets. */
export function productTrail(p: Product): Crumb[] {
  const own = getCollection(CATEGORY_COLLECTION[p.category] ?? '');
  const parent = own && COLLECTIONS.find((c) => c.group === own.group && c.parent);
  const trail: Crumb[] = [{ label: 'Home', href: '/' }];
  if (parent && parent !== own) trail.push({ label: parent.title, href: collectionHref(parent.slug) });
  if (own) trail.push({ label: own.title, href: collectionHref(own.slug) });
  return trail;
}

// ---------- menus ----------

export interface MenuLink { label: string; href: string; count: number }
export interface MenuGroup { id: GroupId; label: string; href: string; links: MenuLink[] }
export interface MenuDept { id: DeptId; label: string; href: string; groups: MenuGroup[]; cover?: string }
export interface Menu { all: MenuGroup[]; depts: MenuDept[]; themes: MenuLink[]; fresh: MenuLink[] }

/** First photo of a list, for tiles and menu covers. */
export function coverOf(list: Product[], skip = 0) {
  const withPhotos = list.filter((p) => p.photos?.length);
  return (withPhotos[skip] ?? withPhotos[0])?.photos?.[0]?.src;
}

function menuGroups(): MenuGroup[] {
  return GROUPS.map((g) => {
    const cols = COLLECTIONS.filter((c) => c.group === g.id);
    const parent = cols.find((c) => c.parent);
    const links = cols.filter((c) => !c.parent).map((c) => ({ label: c.title, href: collectionHref(c.slug), count: productsIn(c).length }))
      .filter((l) => l.count >= 1);
    return { id: g.id, label: g.label, href: parent ? collectionHref(parent.slug) : '#', links, count: parent ? productsIn(parent).length : 0 };
  }).filter((g) => g.count > 0).map(({ count: _c, ...g }) => g);
}

export function buildMenu(): Menu {
  const links = (group: GroupId, min = 3) => COLLECTIONS.filter((c) => c.group === group)
    .map((c) => ({ label: c.title, href: collectionHref(c.slug), count: productsIn(c).length }))
    .filter((l) => l.count >= min);
  return { all: menuGroups(), depts: [], themes: links('themes'), fresh: links('new', 1) };
}

// ---------- old /shop links ----------

/** Where an old /shop/... link goes now. */
export function legacyHref(path: string[] = [], query: Record<string, string | undefined> = {}): string {
  const q = new URLSearchParams(Object.entries(query).filter(([k, v]) => v && k !== 'c') as [string, string][]);
  if (q.has('q')) return `/search?${q}`;
  const tail = q.toString() ? `?${q}` : '';
  const [a, b] = path;
  if (!a) return `/collections/all${tail}`;
  if (a === 'new') return `/collections/new-in${tail}`;
  const slug = (b && CATEGORY_COLLECTION[b]) || CATEGORY_COLLECTION[a] || (getCollection(a) ? a : 'all');
  return `${collectionHref(slug)}${tail}`;
}
