'use client';

import { useEffect, useState } from 'react';

type Item = { id: string; label: string };

/** Reading progress bar plus a table of contents that marks the section on screen. */
export default function BlogToc({ items }: { items: Item[] }) {
  const [active, setActive] = useState(items[0]?.id ?? '');
  const [progress, setProgress] = useState(0);

  useEffect(() => {
    const els = items.map((i) => document.getElementById(i.id)).filter(Boolean) as HTMLElement[];
    const body = document.querySelector('.bp-body') as HTMLElement | null;
    let raf = 0;
    const onScroll = () => {
      cancelAnimationFrame(raf);
      raf = requestAnimationFrame(() => {
        const line = window.innerHeight * 0.3;
        let cur = els[0]?.id ?? '';
        for (const el of els) if (el.getBoundingClientRect().top <= line) cur = el.id;
        setActive(cur);
        if (body) {
          const r = body.getBoundingClientRect();
          const total = r.height - window.innerHeight * 0.6;
          setProgress(Math.min(1, Math.max(0, -r.top / Math.max(1, total))));
        }
      });
    };
    onScroll();
    window.addEventListener('scroll', onScroll, { passive: true });
    window.addEventListener('resize', onScroll);
    return () => {
      cancelAnimationFrame(raf);
      window.removeEventListener('scroll', onScroll);
      window.removeEventListener('resize', onScroll);
    };
  }, [items]);

  const list = (
    <ol className="bp-toc-list">
      {items.map((i) => (
        <li key={i.id}>
          <a href={`#${i.id}`} className={i.id === active ? 'is-on' : ''}>{i.label}</a>
        </li>
      ))}
    </ol>
  );

  return (
    <>
      <div className="bp-progress" aria-hidden="true"><span style={{ transform: `scaleX(${progress})` }} /></div>
      <nav className="bp-toc" aria-label="In this guide">
        <p className="bp-toc-title">In this guide</p>
        {list}
      </nav>
      <details className="bp-toc-mobile">
        <summary>In this guide</summary>
        {list}
      </details>
    </>
  );
}
