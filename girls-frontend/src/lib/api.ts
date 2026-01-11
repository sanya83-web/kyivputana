export const BACKEND_URL = 'http://195.189.227.62:8080';
const BASE = BACKEND_URL;

export async function getJson<T>(path: string, params?: string): Promise<T> {
	const url = `${BASE}/${path}?${params}`;
	console.log('start getting', url);
	const response = await fetch(url);
	console.log('end getting', url);
	const data = await response.json();
	return data;
}

// Simple in-memory cache for dictionaries (per lang)
const dictCache = new Map<string, any>();

async function getCachedList<T>(key: string, path: string, lang: string): Promise<T> {
	const cacheKey = `${key}:${lang}`;
	if (dictCache.has(cacheKey)) return dictCache.get(cacheKey);
	const data = await getJson<T>(path, new URLSearchParams({ lang }).toString());
	dictCache.set(cacheKey, data);
	return data;
}

export function getServicesCached<T = unknown>(lang: string) {
	return getCachedList<T>('services', 'services', lang);
}

export function getMetrosCached<T = unknown>(lang: string) {
	return getCachedList<T>('metros', 'metros', lang);
}

export function getDistrictsCached<T = unknown>(lang: string) {
	return getCachedList<T>('districts', 'districts', lang);
}

export function getCategoriesCached<T = unknown>(lang: string) {
	return getCachedList<T>('categories', 'categories', lang);
}
