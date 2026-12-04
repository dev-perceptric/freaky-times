import Link from 'next/link';
import type { BlogPost } from '@/lib/blog';

const HEAT: Record<string, number> = { mild: 1, spicy: 2, 'extra spicy': 3 };

/** Chili meter for a post's heat level. */
export function Heat({ level, label = true }: { level: string; label?: boolean }) {
  const n = HEAT[level] ?? 2;
  return (
    <span className="bl-heat" aria-label={`Heat: ${level || 'spicy'}`}>
      {[1, 2, 3].map((i) => (
        <svg key={i} viewBox="0 0 24 24" className={i <= n ? 'on' : ''} aria-hidden="true">
          <path d="M14.5 2.5c-.4 1.6.3 2.6 1.2 3.2 3 .9 5.3 3.6 5.3 7.3 0 5-4.6 8.5-9.5 8.5-3.6 0-7-2-7-5.2 0-3.4 3.3-4 5.6-5.6 2-1.4 2.7-3.6 2.2-6 .8-.9 1.4-1.9 2.2-2.2Z" />
        </svg>
      ))}
      {label && <span>{level || 'spicy'}</span>}
    </span>
  );
}

/** Magazine card for the blog index and "keep reading" rows. */
export function PostCard({ post, big = false }: { post: BlogPost; big?: boolean }) {
  return (
    <Link href={`/blog/${post.slug}`} className={`bl-card${big ? ' bl-card-big' : ''}`}>
      <div className="bl-card-img">
        {post.hero ? <img src={post.hero} alt="" width={1600} height={900} loading={big ? undefined : 'lazy'} /> : <div className="bl-card-fallback" aria-hidden="true">{post.positions || '18+'}</div>}
        {post.positions > 0 && <span className="bl-card-count">{post.positions} positions</span>}
      </div>
      <div className="bl-card-text">
        <div className="bl-card-top">
          <span className="bl-kicker">{big ? 'Start here' : post.category}</span>
          <Heat level={post.heat} label={false} />
        </div>
        <h3>{post.title}</h3>
        <p>{post.description}</p>
        <span className="bl-card-meta">{post.readingTime} read <b aria-hidden="true">→</b></span>
      </div>
    </Link>
  );
}

const SHOP = [
  { href: '/collections/lingerie', label: 'Lingerie' },
  { href: '/collections/couples', label: 'Couples toys' },
  { href: '/collections/vibrators', label: 'Vibrators' },
  { href: '/collections/lube', label: 'Lube' },
];

/** Dark "shop the mood" card that sits between reading and buying. */
export function ShopTheMood({ compact = false }: { compact?: boolean }) {
  return (
    <div className={`bl-shop${compact ? ' bl-shop-compact' : ''}`}>
      <p className="bl-shop-kicker">Set the mood</p>
      <p className="bl-shop-title">Read it. <em>Then wear it.</em></p>
      {!compact && <p className="bl-shop-copy">Lingerie, toys and lube picked to make every position in this guide feel even better. Shipped in plain packaging.</p>}
      <div className="bl-shop-links">
        {SHOP.map((s) => <Link key={s.href} href={s.href}>{s.label}</Link>)}
      </div>
    </div>
  );
}
