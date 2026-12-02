import type { APIRoute } from 'astro';
import { categoryToSlug, getMainCategory } from '../utils/transliterate';
import { getProductImage } from '../utils/image-loader';
import { u } from '../utils/urls';
import partsData from '../data/catalog/parts_and_accessories.json';

// Загружаем технику напрямую из technique
const techniqueBlobs = import.meta.glob('/src/data/technique/*.json', {
  eager: true,
  import: 'default'
}) as Record<string, any[]>;

export const GET: APIRoute = async () => {
  const techniqueList: any[] = Object.values(techniqueBlobs).flat();

  const techniqueIndex = techniqueList.map((p) => {
    const mainCat = getMainCategory(p.category) || p.category || 'Техника';
    const brandSlug = p.brandSlug || '';
    const modelSlug = p.modelSlug || '';

    const firstPhoto = Array.isArray(p.photo) && p.photo.length > 0 ? p.photo[0] : '';
    const photoUrl = firstPhoto ? (getProductImage(firstPhoto, 'technique') || firstPhoto) : '';

    const url = (p.category && brandSlug && modelSlug)
      ? u(`/catalog/${categoryToSlug(p.category)}/${brandSlug}/${modelSlug}`)
      : u('/catalog');

    return {
      t: p.title || '',
      c: mainCat,
      b: p.brand || '',
      a: String(p.article || ''),
      k: String(p.code || p.id || ''),
      p: Number(p.price || 0),
      u: url,
      img: typeof photoUrl === 'string' ? photoUrl : (photoUrl?.src || ''),
      isPart: false
    };
  });

  const partsIndex = (partsData as any[]).map((it) => {
    const targetUrl = u(`/parts/${encodeURIComponent(it.slug || it.code || '')}`);
    const isPart = it.section === 'Запчасти';
    const catName = isPart ? `Запчасти ${it.brand || ''}`.trim() : (it.section || 'Аксессуары');

    return {
      t: it.title || '',
      c: catName,
      b: it.brand || '',
      a: String(it.article || ''),
      k: String(it.code || ''),
      p: Number(it.price || 0),
      u: targetUrl,
      img: Array.isArray(it.photos) && it.photos.length > 0 ? it.photos[0] : '',
      isPart: true
    };
  });

  const fullIndex = [...techniqueIndex, ...partsIndex];

  return new Response(JSON.stringify(fullIndex), {
    headers: {
      'Content-Type': 'application/json; charset=utf-8',
      'Cache-Control': 'public, max-age=3600'
    }
  });
};
