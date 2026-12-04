import type { Metadata } from 'next';
import Crumbs from '@/components/Crumbs';
import { PostCard, ShopTheMood } from '@/components/BlogParts';
import { BLOG } from '@/lib/blog';

export const metadata: Metadata = {
  title: 'The FreakyTimes Blog: Sex Positions, Tips & Pleasure Guides',
  description: 'Honest, fun guides to sex positions, pleasure and confidence, written for women. From the best positions for her to first-time tips.',
  alternates: { canonical: '/blog' },
};

export default function BlogIndex() {
  const [pillar, ...rest] = BLOG;
  const positions = BLOG.reduce((n, p) => n + p.positions, 0);
  const firstRow = rest.slice(0, 6);
  const more = rest.slice(6);
  return (
    <div className="bl-index">
      <section className="bl-hero">
        <div className="wrap">
          <Crumbs items={[{ label: 'Home', href: '/' }, { label: 'Blog', href: '/blog' }]} />
          <p className="bl-hero-kicker">The Freaky Blog · 18+</p>
          <h1 className="bl-hero-title">Sex, <em>after dark.</em></h1>
          <p className="bl-hero-lede">Positions, pleasure and real talk for women who want more. No shame, no fluff, just what actually feels good.</p>
          <ul className="bl-hero-stats">
            <li><b>{BLOG.length}</b> guides</li>
            <li><b>{positions}+</b> positions</li>
            <li><b>Her</b> pleasure first</li>
          </ul>
        </div>
      </section>

      <div className="wrap bl-index-body">
        {pillar && <PostCard post={pillar} big />}

        <div className="bl-section-head">
          <h2>Fresh guides</h2>
          <p>Pick a mood. Every guide has step-by-step positions and tips that work.</p>
        </div>
        <div className="bl-grid">
          {firstRow.map((p) => <PostCard key={p.slug} post={p} />)}
        </div>

        <ShopTheMood />

        {more.length > 0 && (
          <>
            <div className="bl-section-head">
              <h2>Keep exploring</h2>
            </div>
            <div className="bl-grid">
              {more.map((p) => <PostCard key={p.slug} post={p} />)}
            </div>
          </>
        )}
      </div>
    </div>
  );
}
