// Gemeinsame Helfer für die AI-MEDIA-NETWORK-Testmarken (AUTO FUTURE, AI WORLD):
// stabile Slugs aus Titeln, Teaser-Auszug und Absatzaufteilung der Artikeltexte.

export interface BrandArticle {
  source: string;
  lang: string;
  title: string;
  url: string;
  published: string;
  image: string | null;
  text: string;
}

export interface BrandArticleWithSlug extends BrandArticle {
  slug: string;
}

export function slugifyTitle(title: string): string {
  const ascii = title
    .replace(/ß/g, 'ss')
    .replace(/ẞ/g, 'SS')
    .normalize('NFD')
    .replace(/[\u0300-\u036f]/g, '');
  const slug = ascii
    .toLowerCase()
    .replace(/[^a-z0-9]+/g, '-')
    .replace(/^-+|-+$/g, '');
  return slug.slice(0, 80).replace(/-+$/g, '');
}

export function assignSlugs(articles: BrandArticle[]): BrandArticleWithSlug[] {
  const seen = new Map<string, number>();
  return articles.map((a) => {
    const baseSlug = slugifyTitle(a.title) || 'artikel';
    const n = (seen.get(baseSlug) ?? 0) + 1;
    seen.set(baseSlug, n);
    return { ...a, slug: n === 1 ? baseSlug : `${baseSlug}-${n}` };
  });
}

export function teaser(text: string): string {
  const first = text.split(/\n\s*\n/).map((s) => s.trim()).filter(Boolean)[0] ?? text;
  const clean = first.replace(/\s+/g, ' ');
  return clean.length > 280 ? clean.slice(0, 280).replace(/\s+\S*$/, '') + '…' : clean;
}

export function paragraphs(text: string): string[] {
  const parts = text.split(/\n\s*\n/).map((s) => s.trim()).filter(Boolean);
  if (parts.length > 1) return parts;
  return text.split(/\n+/).map((s) => s.trim()).filter(Boolean);
}
