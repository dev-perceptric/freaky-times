// Variant and stock checks. These only read the product passed in, so browser code can use them
// without loading the whole catalog (lib/products imports the JSON files).
import type { Product } from './products';

/** The CJ variant for a color and size, if CJ stocks that combo. */
export function cjVariant(p: Product, color: string, size: string) {
  return p.cj?.variants.find((v) => v.color === color && v.size === size);
}

/** The AliExpress variant for a color and size, if that combo exists. */
export function aeVariant(p: Product, color: string, size: string) {
  return p.ae?.variants.find((v) => v.color === color && v.size === size);
}

/** Dropship items only come in the combos the supplier stocks. Printful pieces come in all of them. */
/** The Williams Trading SKU and stock for a size (or the product's own SKU when it has one size). */
export function wtVariant(p: Product, size: string) {
  if (!p.wt) return undefined;
  if (!p.wt.variants?.length) return p.sizes.includes(size) ? { size, sku: p.wt.sku, stock: p.wt.stock, cost: p.wt.cost, slug: p.slug } : undefined;
  return p.wt.variants.find((v) => v.size === size);
}

export function inStock(p: Product, color: string, size: string) {
  if (p.wt) return (wtVariant(p, size)?.stock ?? 0) > 0 && p.colors.some((c) => c.name === color);
  if (p.cj) return !!cjVariant(p, color, size);
  if (p.ae) return !!aeVariant(p, color, size);
  return true;
}
