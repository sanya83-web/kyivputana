import { getJson, getServicesCached } from '$lib/api';
import { error } from '@sveltejs/kit';
import type { GirlsShortData, ServisesData } from '$lib/types.js';

export const load = async (e) => {
    const routeLang = e.params.lang;
    const apiLang = routeLang === 'ua' ? 'uk' : routeLang;
    const slug = e.params.slug;

    const [services, parent] = await Promise.all([
        getServicesCached<ServisesData>(apiLang),
        e.parent()
    ]);

    const category = await getJson<any>(`categories/${slug}`, new URLSearchParams({ lang: apiLang }).toString());
    
    if (!category) throw error(404, 'Category not found');

    const girlsParams = new URLSearchParams(e.url.searchParams);
    girlsParams.set('lang', apiLang);
    girlsParams.append('categories', slug);

    const girls = await getJson<GirlsShortData>('girls', girlsParams.toString());
    const detail = category;

    return {
        services: services as ServisesData,
        girls,
        params: {
            ...Object.fromEntries([...girlsParams.entries()].map(([k, v]) => [k, +v || v])),
            categories: [slug]
        },
        detail
    };
};
