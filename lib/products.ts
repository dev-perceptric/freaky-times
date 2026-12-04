import fs from 'fs';
import path from 'path';
import type { CategoryId, Dept, LineId } from './taxonomy';
import type { Attrs } from './tags';
import CJ_PRODUCTS from './cj-products.json';
import AE_PRODUCTS from './ae-products.json';
import AE_LIVE from './ae-live.json';

export interface Color {
  name: string;
  hex: string;
  /** Small photo for the swatch when the option is a print or finish, not a plain color (CJ). */
  image?: string;
}

export interface CjVariant {
  color: string;
  size: string;
  vid: string;
  /** What CJ charges us, in USD, before shipping. */
  cost: number;
}

export interface CjInfo {
  pid: string;
  /** Warehouse country CJ ships from (US or CN). */
  from: string;
  /** Typical delivery time shown on the product page, e.g. "5-9 business days". */
  delivery?: string;
  variants: CjVariant[];
}

export interface AeVariant {
  color: string;
  size: string;
  /** AliExpress sku_attr, e.g. "14:193#Black;5:100014064". Needed to order this exact variant. */
  skuAttr: string;
  skuId: string;
  cost: number;
}

export interface AeInfo {
  productId: string;
  delivery?: string;
  variants: AeVariant[];
}

/** Williams Trading item. One product per Williams Trading SKU. */
export interface WtInfo {
  sku: string;
  /** What Williams Trading charges us, in USD, before shipping. */
  cost: number;
  /** Units in stock at the last catalog run. */
  stock: number;
  brand: string;
  barcode: string;
  /** Set when Williams Trading sells each size as its own SKU. One entry per size in `sizes`. */
  variants?: WtVariant[];
}

export interface WtVariant {
  size: string;
  sku: string;
  stock: number;
  cost: number;
  /** The size's old web address, from before sizes were merged. */
  slug: string;
}

export interface Product {
  slug: string;
  code: string;
  name: string;
  /** Departments this piece is listed under. Unisex pieces list both. */
  depts: Dept[];
  line: LineId;
  category: CategoryId;
  /** Printed edge to edge (swim, AOP). One "Full print" color, no color picker. */
  allOver?: boolean;
  design: string;
  drop: string;
  price: number;
  colors: Color[];
  sizes: string[];
  blurb: string;
  afterDark?: boolean;
  /** Set when Printful prints and ships this piece. */
  printful?: { productId: number; syncProductId: number; blank: string };
  /** Set when CJ Dropshipping ships this piece. One entry per color and size. */
  cj?: CjInfo;
  /** Set when AliExpress ships this piece. */
  ae?: AeInfo;
  /** Set when Williams Trading ships this piece. */
  wt?: WtInfo;
  /** Photos for products that don't use mockups.json (CJ). color '*' means every color. */
  photos?: { src: string; color: string }[];
  details: string[];
  /** Long description, one paragraph per entry. */
  description?: string[];
  /** Earlier web addresses, so orders paid under an old one can still be fulfilled. Not redirected. */
  oldSlugs?: string[];
  /** Theme tags such as 'anime', used by theme collections. */
  tags?: string[];
  /** Detailed tags read from the photos (lib/tags.ts). */
  attrs?: Attrs;
}

// Williams Trading products, written by scripts/wt_catalog.py. The file is large (about 20 MB), so it is read from
// disk when the server starts instead of being bundled. next.config.mjs and the Dockerfile ship it with the server.
function loadWt(): Product[] {
  try {
    return JSON.parse(fs.readFileSync(path.join(process.cwd(), 'lib', 'wt-products.json'), 'utf8')) as Product[];
  } catch (e) {
    console.error('products: could not read lib/wt-products.json', e);
    return [];
  }
}
const WT_PRODUCTS = loadWt();

/** Everything we've ever listed, hidden or not. Old AliExpress and CJ items stay here so orders already paid for still go out. */
export const ALL_PRODUCTS: Product[] = [...WT_PRODUCTS, ...(AE_PRODUCTS as Product[]), ...(CJ_PRODUCTS as Product[])];

/** AliExpress items shown in the store: the ids in lib/ae-live.json. Older AliExpress items stay hidden. */
const LIVE_AE = new Set(AE_LIVE as string[]);

/** What the store shows and sells: Williams Trading plus the live AliExpress items. */
export const PRODUCTS: Product[] = [...WT_PRODUCTS, ...(AE_PRODUCTS as Product[]).filter((p) => p.ae && LIVE_AE.has(p.ae.productId))];

const BY_SLUG = new Map(PRODUCTS.map((p) => [p.slug, p]));
const ANY_BY_SLUG = new Map<string, Product>();
for (const p of [...ALL_PRODUCTS].reverse()) {
  for (const s of p.oldSlugs ?? []) ANY_BY_SLUG.set(s, p);
  ANY_BY_SLUG.set(p.slug, p);
}

export function getProduct(slug: string) {
  return BY_SLUG.get(slug);
}

/** Finds a product even if it's hidden from the store. */
export function findAnyProduct(slug: string) {
  return ANY_BY_SLUG.get(slug);
}

export { cjVariant, aeVariant, wtVariant, inStock } from './stock';
export { formatPrice } from './money';
