import { getCollection } from 'astro:content';
import { SITE } from '../site.config';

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
  const now = Date.now();
  const fortyEightHoursMs = 48 * 60 * 60 * 1000;

  const allPosts = (await getCollection('news', ({ data }) => !data.draft)).sort(
    (a, b) => b.data.pubDate.valueOf() - a.data.pubDate.valueOf()
  );

  // Google News sitemaps target articles published within the last 48 hours
  const recentPosts = allPosts.filter(
    (post) => now - post.data.pubDate.valueOf() <= fortyEightHoursMs
  );
  const postsToInclude = recentPosts.length > 0 ? recentPosts : allPosts.slice(0, 10);

  const body = `<?xml version="1.0" encoding="UTF-8"?>
<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9"
        xmlns:news="http://www.google.com/schemas/sitemap-news/0.9">
${postsToInclude
  .map(
    (post) => `  <url>
    <loc>${escapeXml(`${baseUrl}/news/${post.id}/`)}</loc>
    <news:news>
      <news:publication>
        <news:name>${escapeXml(SITE.name)}</news:name>
        <news:language>en</news:language>
      </news:publication>
      <news:publication_date>${escapeXml(post.data.pubDate.toISOString())}</news:publication_date>
      <news:title>${escapeXml(post.data.title)}</news:title>
    </news:news>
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
