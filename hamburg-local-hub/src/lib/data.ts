import itemsJson from '../../data/items.json';
import archiveJson from '../../data/archive.json';
import statusJson from '../../data/source-status.json';
import sourcesJson from '../../config/sources.json';
import categoriesJson from '../../config/categories.json';
import districtsJson from '../../config/districts.json';

export interface ItemImage {
  url: string;
  credit: string | null;
  width: number | null;
  height: number | null;
}

export interface ItemEnclosure {
  url: string;
  type: string | null;
  length: number | null;
}

export interface Item {
  id: string;
  title: string;
  description: string | null;
  content_text?: string | null;
  images?: ItemImage[];
  image_width?: number | null;
  image_height?: number | null;
  authors?: string[];
  comments_url?: string | null;
  rights?: string | null;
  source_title?: string | null;
  enclosures?: ItemEnclosure[];
  category: string;
  subcategory: string | null;
  location: string | null;
  region: string | null;
  lat: number | null;
  lng: number | null;
  published_at: string | null;
  updated_at: string | null;
  event_start: string | null;
  event_end: string | null;
  address: string | null;
  price: string | null;
  image_url: string | null;
  image_credit: string | null;
  author: string | null;
  guid: string | null;
  tags: string[];
  archived?: boolean;
  language: string;
  source_id: string;
  source_name: string;
  source_url: string;
  fetched_at: string;
  expires_at: string | null;
  content_origin: string;
  content_hash: string;
  status: 'official' | 'source_only' | 'incomplete' | 'expired';
}

export interface Category {
  slug: string;
  label_de: string;
  label_pl: string;
  description_de: string;
  icon: string;
}

export const liveItems = itemsJson as Item[]; // aktuelle Live-Liste (retention-gefiltert)
export const archivedItemsRaw = archiveJson as Item[]; // Archiv-Datei (ältere Einträge)

/**
 * Portal-Sicht: ALLE Einträge – Live + Archiv als ein Verlauf (neueste zuerst).
 * Archivierte Einträge sind mit `archived: true` markiert und bekommen im UI
 * ein „Archiv"-Badge. Nichts verschwindet mehr aus dem Portal, nur weil die
 * Retention-Zeit abgelaufen ist – es wechselt in den Archiv-Bestand.
 */
const liveIds = new Set(liveItems.map((i) => i.id));
export const archivedItems = archivedItemsRaw.filter((i) => !liveIds.has(i.id));
const sortKey = (i: Item) => i.published_at ?? i.event_start ?? i.fetched_at ?? '';
export const items: Item[] = [
  ...liveItems.map((i) => ({ ...i, archived: false })),
  ...archivedItems.map((i) => ({ ...i, archived: true })),
].sort((a, b) => sortKey(b).localeCompare(sortKey(a)));
export const status = statusJson as any;
export const sources = sourcesJson.sources as any[];
export const categories = categoriesJson.categories as Category[];
export const places = districtsJson.places as any[];

export const isDemo = items.some((i) => i.content_origin === 'fixture');
export const lastUpdated: string | null = status?.generated_at ?? null;

export const categoriesBySlug = new Map(categories.map((c) => [c.slug, c]));
export const categoryLabel = (slug: string) =>
  categoriesBySlug.get(slug)?.label_de ?? slug;

export const byCategory = (slug: string) =>
  items.filter((i) => i.category === slug);

export const withCoords = items.filter((i) => i.lat != null && i.lng != null);

export const statusBySourceId = new Map<string, any>(
  (status?.sources ?? []).map((s: any) => [s.id, s]),
);

export const sourcesById = new Map<string, any>(sources.map((s: any) => [s.id, s]));
export const itemsBySource = (sourceId: string) =>
  items.filter((i) => i.source_id === sourceId);
export const sourceCount = (sourceId: string) => itemsBySource(sourceId).length;
export const sourceLiveCount = (sourceId: string) =>
  liveItems.filter((i) => i.source_id === sourceId).length;
export const sourceArchivedCount = (sourceId: string) => sourceCount(sourceId) - sourceLiveCount(sourceId);
export const sourceName = (sourceId: string) =>
  sourcesById.get(sourceId)?.name ?? items.find((i) => i.source_id === sourceId)?.source_name ?? sourceId;

export function formatDateTime(iso: string | null): string {
  if (!iso) return 'Datum nicht angegeben';
  try {
    return new Intl.DateTimeFormat('de-DE', {
      day: '2-digit', month: '2-digit', year: 'numeric',
      hour: '2-digit', minute: '2-digit',
      timeZone: 'Europe/Berlin',
    }).format(new Date(iso)) + ' Uhr';
  } catch {
    return iso;
  }
}

export function formatDate(iso: string | null): string {
  if (!iso) return '—';
  try {
    return new Intl.DateTimeFormat('de-DE', {
      day: '2-digit', month: '2-digit', year: 'numeric',
      timeZone: 'Europe/Berlin',
    }).format(new Date(iso));
  } catch {
    return iso;
  }
}

export const STATUS_LABELS: Record<string, string> = {
  official: 'Amtliche Quelle',
  source_only: 'Nur Quelle',
  incomplete: 'Unvollständig',
  expired: 'Abgelaufen',
};
