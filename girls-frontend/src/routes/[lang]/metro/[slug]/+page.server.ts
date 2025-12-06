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
    const metros = parent.metros as any[];
    const metro = metros.find((m: any) => m.slug === slug);
    const metroId = metro?.id ?? (Number.isFinite(+slug) ? +slug : null);
    if (!metroId) throw error(404, 'Metro not found');

    const girlsParams = new URLSearchParams(e.url.searchParams);
    girlsParams.set('lang', apiLang);
    girlsParams.append('metro_ids', String(metroId));

    const girls = await getJson<GirlsShortData>('girls', girlsParams.toString());
    const detail = await getJson<any>(`metros/${metroId}`, new URLSearchParams({ lang: apiLang }).toString());

    return {
        services: services as ServisesData,
        girls,
        params: {
            ...Object.fromEntries([...girlsParams.entries()].map(([k, v]) => [k, +v || v])),
            metro_ids: [metroId]
        },
        detail
    };
};
