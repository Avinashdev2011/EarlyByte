# EarlyByte — Automated Tech News Blog

An SEO-ready, ad-ready, fast static tech news blog built with **Astro**, **Python 3** (automated RSS/Atom news collector), **GitHub Actions**, and **Cloudflare Pages** (\$0 hosting).

## Features
- **Fast Static Architecture:** Built with Astro (near-zero JS, high Core Web Vitals).
- **SEO & Discovery:** `NewsArticle` & `WebSite` JSON-LD structured data, OpenGraph/Twitter cards, auto-generated `/sitemap-index.xml`, `/robots.txt`, and `/rss.xml`.
- **Monetization Ready:** Reusable `<AdSlot />` components + `/about/`, `/contact/`, and `/privacy-policy/` pages for Google AdSense readiness.
- **Automated News Pipeline:** `scripts/fetch_news.py` collects updates from `scripts/feeds.json` and deduplicates via `scripts/seen_items.json`.
- **Scheduled GitHub Actions:** `.github/workflows/auto-news-and-deploy.yml` runs every 6 hours, commits new briefs, and builds the site.

## Local Development

```bash
npm install
npm run dev
```

To fetch news manually:
```bash
# Creates drafts (recommended if reviewing before publishing for AdSense quality)
python scripts/fetch_news.py --limit 2

# Or auto-publish directly
python scripts/fetch_news.py --publish --limit 2
```

## Free Deployment on Cloudflare Pages
1. Push this folder to a **GitHub** repository.
2. Go to **Cloudflare Dashboard → Workers & Pages → Create → Pages → Connect to Git**.
3. Select your repository and set:
   - **Build command:** `npm run build`
   - **Build output directory:** `dist`
4. Every time GitHub Actions commits new articles (or you push changes), Cloudflare Pages automatically rebuilds and deploys for free.

## Enabling Ads & Newsletter
1. Open `src/site.config.ts`.
2. Update `url` (and `site` in `astro.config.mjs` and `public/robots.txt`) to your real domain.
3. Add your Google AdSense publisher ID to `adsenseClientId` (e.g., `ca-pub-XXXXXXXXXXXXXXXX`).
4. Add your newsletter form endpoint (e.g., Buttondown) to `newsletterActionUrl`.
