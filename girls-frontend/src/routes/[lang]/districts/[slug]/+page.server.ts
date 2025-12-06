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
    const districts = parent.districts as any[];
    const district = districts.find((d: any) => d.slug === slug);
    const districtId = district?.id ?? (Number.isFinite(+slug) ? +slug : null);
    if (!districtId) throw error(404, 'District not found');

    const girlsParams = new URLSearchParams(e.url.searchParams);
    girlsParams.set('lang', apiLang);
    girlsParams.append('district_ids', String(districtId));

    const girls = await getJson<GirlsShortData>('girls', girlsParams.toString());
    const detail = await getJson<any>(`districts/${districtId}`, new URLSearchParams({ lang: apiLang }).toString());

    return {
        services: services as ServisesData,
        girls,
        params: {
            ...Object.fromEntries([...girlsParams.entries()].map(([k, v]) => [k, +v || v])),
            district_ids: [districtId]
        },
        detail
    };
};
