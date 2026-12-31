import { getCollection } from 'astro:content';
import { CATEGORIES, SITE } from '../site.config';

function escapeXml(str) {
  return String(str)
    .replace(/&/g, '&amp;')
    .replace(/</g, '&lt;')
    .replace(/>/g, '&gt;')
    .replace(/"/g, '&quot;')
    .replace(/'/g, '&apos;');
}

export async function GET() {
  const baseUrl = SITE.url.replace(/\/$/, '');
  const posts = (await getCollection('news', ({ data }) => !data.draft)).sort(
    (a, b) => b.data.pubDate.valueOf() - a.data.pubDate.valueOf()
  );

  const staticRoutes = [
    { path: '/', changefreq: 'hourly', priority: '1.0' },
    { path: '/search/', changefreq: 'daily', priority: '0.6' },
    { path: '/about/', changefreq: 'monthly', priority: '0.4' },
    { path: '/contact/', changefreq: 'monthly', priority: '0.4' },
    { path: '/privacy-policy/', changefreq: 'yearly', priority: '0.3' },
  ];

  const categoryRoutes = Object.keys(CATEGORIES).map((slug) => ({
    path: `/category/${slug}/`,
    changefreq: 'daily',
    priority: '0.8',
  }));

  const postRoutes = posts.map((post) => ({
    path: `/news/${post.id}/`,
    lastmod: (post.data.updatedDate ?? post.data.pubDate).toISOString(),
    changefreq: 'weekly',
    priority: '0.9',
  }));

  const allUrls = [...staticRoutes, ...categoryRoutes, ...postRoutes];

  const body = `<?xml version="1.0" encoding="UTF-8"?>
<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">
${allUrls
  .map(
    (u) => `  <url>
    <loc>${escapeXml(`${baseUrl}${u.path}`)}</loc>${
      u.lastmod ? `\n    <lastmod>${escapeXml(u.lastmod)}</lastmod>` : ''
    }
    <changefreq>${u.changefreq}</changefreq>
    <priority>${u.priority}</priority>
  </url>`
  )
  .join('\n')}
</urlset>
`;

  return new Response(body, {
    headers: {
      'Content-Type': 'application/xml; charset=utf-8',
    },
  });
}
