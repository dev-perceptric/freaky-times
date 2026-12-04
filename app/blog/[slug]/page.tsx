import type { Metadata } from 'next';
import { notFound } from 'next/navigation';
import Crumbs from '@/components/Crumbs';
import BlogGate from '@/components/BlogGate';
import BlogToc from '@/components/BlogToc';
import { Heat, PostCard, ShopTheMood } from '@/components/BlogParts';
import { BLOG, formatDate, getPost, relatedPosts } from '@/lib/blog';
import { SITE_URL, STORE_NAME } from '@/lib/site';

export const dynamicParams = false;

export function generateStaticParams() {
  return BLOG.map((p) => ({ slug: p.slug }));
}

export function generateMetadata({ params }: { params: { slug: string } }): Metadata {
  const post = getPost(params.slug);
  if (!post) return {};
  return {
    title: post.seoTitle,
    description: post.description,
    alternates: { canonical: `/blog/${post.slug}` },
    openGraph: {
      type: 'article',
      title: post.title,
      description: post.description,
      url: `/blog/${post.slug}`,
      images: post.hero ? [{ url: post.hero, width: 1600, height: 900 }] : undefined,
    },
    twitter: { card: 'summary_large_image', title: post.title, description: post.description },
  };
}

export default function BlogPostPage({ params }: { params: { slug: string } }) {
  const post = getPost(params.slug);
  if (!post) notFound();
  const updated = formatDate(post.updated);
  const ld = [
    {
      '@context': 'https://schema.org',
      '@type': 'Article',
      headline: post.title,
      description: post.description,
      image: post.hero ? [`${SITE_URL}${post.hero}`] : undefined,
      dateModified: post.updated,
      datePublished: post.updated,
      author: { '@type': 'Organization', name: `${STORE_NAME} Team` },
      publisher: { '@type': 'Organization', name: STORE_NAME },
      mainEntityOfPage: `${SITE_URL}/blog/${post.slug}`,
    },
    ...(post.faq.length
      ? [{
          '@context': 'https://schema.org',
          '@type': 'FAQPage',
          mainEntity: post.faq.map((f) => ({ '@type': 'Question', name: f.q, acceptedAnswer: { '@type': 'Answer', text: f.a } })),
        }]
      : []),
  ];
  return (
    <article className="bp">
      <script type="application/ld+json" dangerouslySetInnerHTML={{ __html: JSON.stringify(ld) }} />
      <BlogGate />
      <header className={`bp-hero${post.hero ? ' has-img' : ''}`}>
        <div className="wrap">
          <Crumbs items={[{ label: 'Home', href: '/' }, { label: 'Blog', href: '/blog' }, { label: post.title, href: `/blog/${post.slug}` }]} />
          <div className="bp-hero-grid">
          <div>
          <div className="bp-hero-tags">
            <span className="bl-kicker">{post.category}</span>
            <Heat level={post.heat} />
          </div>
          <h1>{post.title}</h1>
          <p className="bp-dek">{post.description}</p>
          <ul className="bp-meta">
            <li>{post.readingTime} read</li>
            {post.positions > 0 && <li>{post.positions} positions</li>}
            {updated && <li>Updated {updated}</li>}
            <li>By the {STORE_NAME} Team</li>
          </ul>
          </div>
          {post.hero && <div className="bp-hero-art"><img src={post.hero} alt="" width={1600} height={900} /></div>}
          </div>
        </div>
      </header>
      <div className="wrap bp-wrap">
        {post.hero && <img className="bp-hero-img" src={post.hero} alt={post.title} width={1600} height={900} />}
        <div className="bp-layout">
          <aside className="bp-side">
            <div className="bp-side-inner">
              <BlogToc items={post.toc} />
              <ShopTheMood compact />
            </div>
          </aside>
          <div className="bp-main">
            <div className="bp-body" dangerouslySetInnerHTML={{ __html: post.html }} />
            <p className="bp-disclaimer">For adults 18+. This guide is general information, not medical advice. If sex hurts or something feels wrong, talk to a doctor.</p>
            <ShopTheMood />
          </div>
        </div>
        <aside className="bp-more">
          <div className="bl-section-head"><h2>Keep reading</h2></div>
          <div className="bl-grid">
            {relatedPosts(post.slug).map((p) => <PostCard key={p.slug} post={p} />)}
          </div>
        </aside>
      </div>
    </article>
  );
}
