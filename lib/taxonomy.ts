// How the store is organized: lines (Vibrators, Couples Toys, Lingerie...), the categories inside them, plus vibes
// for browsing and filtering. Lines and categories come from Williams Trading's category tree and are written to
// lib/wt-taxonomy.json by scripts/wt_catalog.py, so a new catalog run updates the menus on its own.
import WT from './wt-taxonomy.json';

/** Kept for the import scripts and the hidden Printful catalog, which still list departments. */
export type Dept = 'women' | 'men';

export type LineId = string;
export type CategoryId = string;

export const CDN = 'https://img.freakytimes.com';

export interface LineDef {
  id: LineId;
  label: string;
  blurb: string;
}

type WtLine = { id: string; label: string; blurb: string; categories: { id: string; label: string }[] };
const WT_LINES = (WT as { lines: WtLine[] }).lines;

export const LINES: LineDef[] = WT_LINES.map(({ id, label, blurb }) => ({ id, label, blurb }));

export interface CategoryDef {
  id: CategoryId;
  label: string;
  line: LineId;
  /** Kept so the import scripts can read this file; always women. */
  depts: Dept[];
}

const W: Dept[] = ['women'];

export const CATEGORIES: CategoryDef[] = WT_LINES.flatMap((l) => l.categories.map((c) => ({ id: c.id, label: c.label, line: l.id, depts: W })));

export const getLine = (id: string) => LINES.find((l) => l.id === id);
export const getCategory = (id: string) => CATEGORIES.find((c) => c.id === id);

/** Categories in a line. */
export function categoriesFor(line: LineId) {
  return CATEGORIES.filter((c) => c.line === line);
}

// ---------- vibes (a second way to browse) ----------

export interface VibeDef {
  id: string;
  label: string;
  blurb: string;
  match: RegExp;
}

/** Read from the words in each product name ("Red Lace Bra Set") and its #tags. */
export const VIBES: VibeDef[] = [
  { id: 'lace', label: 'Lace', blurb: 'Lace on lace on lace.', match: /\blace\b/i },
  { id: 'sheer', label: 'Sheer & Mesh', blurb: 'See-through on purpose.', match: /\b(sheer|mesh|see[- ]through|transparent|fishnet)\b/i },
  { id: 'satin', label: 'Satin & Silk', blurb: 'Smooth, shiny and soft to the touch.', match: /\b(satin|silk|silky)\b/i },
  { id: 'leather', label: 'Leather & Latex', blurb: 'Faux leather, vinyl and wet look.', match: /\b(leather|latex|vinyl|pvc|wet look|patent)\b/i },
  { id: 'strappy', label: 'Strappy & Cut-Out', blurb: 'Straps, cut-outs and open backs.', match: /\b(strappy|cut[- ]?out|caged|open|harness|bandage)\b/i },
  { id: 'cute', label: 'Cute & Coquette', blurb: 'Bows, ruffles and a sweet face.', match: /\b(bow|bows|ruffle|ruffled|coquette|kawaii|heart|hearts|cherry|frill)\b/i },
  { id: 'bridal', label: 'Bridal & White', blurb: 'White lace for the big night (or any night).', match: /\b(bridal|bride|wedding|honeymoon)\b/i },
  { id: 'dark', label: 'Goth & Dark', blurb: 'Black lace, crosses and a little danger.', match: /\b(goth|gothic|punk|dark|spike|spiked|studded|chain)\b/i },
  { id: 'plus', label: 'Plus Size', blurb: 'Curves welcome. Sizes up to 5XL.', match: /\b(plus size|plus|curvy|5xl|4xl)\b|#plus\b/i },
];

export const getVibe = (id: string) => VIBES.find((v) => v.id === id);

/** Text vibes match against: the name plus #tags. */
export const vibeText = (p: { name: string; tags?: string[] }) => [p.name, ...(p.tags ?? []).map((t) => `#${t}`)].join(' ');

// ---------- filters ----------

export interface TagDef {
  id: string;
  label: string;
  match: RegExp;
}

/** Basic color families, read from each product's color options. */
export const COLOR_FAMILIES: TagDef[] = [
  { id: 'black', label: 'Black', match: /black|charcoal|ink/i },
  { id: 'white', label: 'White', match: /white|ivory|cream|off white/i },
  { id: 'red', label: 'Red', match: /\bred\b|burgundy|wine|claret|maroon|scarlet/i },
  { id: 'pink', label: 'Pink', match: /pink|rose|fuchsia|magenta|blush/i },
  { id: 'purple', label: 'Purple', match: /purple|violet|lavender|lilac/i },
  { id: 'blue', label: 'Blue', match: /blue|navy|sky/i },
  { id: 'green', label: 'Green', match: /green|olive|mint|sage|emerald/i },
  { id: 'nude', label: 'Nude & Beige', match: /nude|skin|beige|khaki|apricot|champagne|tan\b|brown|coffee/i },
  { id: 'grey', label: 'Grey & Silver', match: /gr[ae]y|silver/i },
  { id: 'yellow', label: 'Yellow & Gold', match: /yellow|orange|gold/i },
];

export const SIZE_ORDER = ['XXS', 'XS', 'S', 'M', 'L', 'XL', '2XL', '3XL', '4XL', '5XL', 'One Size'];

export const PRICE_RANGES = [
  { id: 'under-20', label: 'Under $20', min: 0, max: 20 },
  { id: '20-30', label: '$20 to $30', min: 20, max: 30 },
  { id: '30-40', label: '$30 to $40', min: 30, max: 40 },
  { id: '40-up', label: '$40 and up', min: 40, max: Infinity },
];
