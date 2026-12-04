// Williams Trading orders. Until the dealer account and its order API are set up, paid Williams Trading items are
// emailed to ORDER_EMAIL (through Resend) so they can be placed by hand on williams-trading.com, and noted on the
// Stripe payment. Server only.
import type { Product } from './products';
import { wtVariant } from './stock';

export interface WtLine { product: Product; size: string; slug: string; quantity: number; unitCents: number | null }

/** The SKU for a paid line: by size, or by the old per-size web address for orders paid before sizes were merged. */
export function skuFor(l: WtLine) {
  const v = wtVariant(l.product, l.size) ?? l.product.wt!.variants?.find((x) => x.slug === l.slug);
  return v ?? { sku: l.product.wt!.sku, cost: l.product.wt!.cost, size: l.size };
}

export interface WtAddress {
  name: string; address1: string; address2?: string; city: string; state?: string; zip: string; country: string; email?: string; phone?: string;
}

export interface WtOrderResult { status: 'emailed' | 'logged'; items: string }

const esc = (s: string) => s.replace(/[&<>"]/g, (c) => ({ '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;' })[c]!);

/** "SKU x2, SKU x1": short enough for Stripe metadata (500 characters). */
export const wtItemsText = (lines: WtLine[]) => lines.map((l) => `${skuFor(l).sku} x${l.quantity}`).join(', ').slice(0, 500);

export async function sendWt(orderId: string, to: WtAddress, lines: WtLine[]): Promise<WtOrderResult> {
  const items = wtItemsText(lines);
  const key = process.env.RESEND_API_KEY;
  const email = process.env.ORDER_EMAIL;
  const from = process.env.ORDER_FROM;
  console.log(`williams-trading: order ${orderId} needs placing: ${items}`);
  if (!key || !email || !from) return { status: 'logged', items };

  const rows = lines.map((l) => {
    const v = skuFor(l);
    const name = l.size && l.size !== 'One Size' ? `${l.product.name} (${l.size})` : l.product.name;
    return `<tr><td>${esc(v.sku)}</td><td>${esc(name)}</td><td>${l.quantity}</td><td>$${v.cost.toFixed(2)}</td><td>$${((l.unitCents ?? 0) / 100).toFixed(2)}</td></tr>`;
  }).join('');
  const addr = [to.name, to.address1, to.address2, `${to.city}${to.state ? `, ${to.state}` : ''} ${to.zip}`, to.country, to.phone, to.email]
    .filter(Boolean).map((x) => esc(String(x))).join('<br>');
  const html = `<p>Place this order on Williams Trading (dropship to the customer).</p>
<p><strong>Order:</strong> ${esc(orderId)}</p>
<p><strong>Ship to:</strong><br>${addr}</p>
<table border="1" cellpadding="6" cellspacing="0"><tr><th>SKU</th><th>Item</th><th>Qty</th><th>Our cost</th><th>Paid</th></tr>${rows}</table>`;

  const res = await fetch('https://api.resend.com/emails', {
    method: 'POST',
    headers: { Authorization: `Bearer ${key}`, 'Content-Type': 'application/json', 'Idempotency-Key': `wt-${orderId}` },
    body: JSON.stringify({ from, to: [email], subject: `Williams Trading order ${orderId}`, html }),
  });
  if (!res.ok) throw new Error(`Resend refused the order email for ${orderId}: ${res.status} ${await res.text()}`);
  return { status: 'emailed', items };
}
