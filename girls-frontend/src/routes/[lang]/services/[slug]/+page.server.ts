import { getJson, getServicesCached } from '$lib/api';
import { error } from '@sveltejs/kit';
import type { GirlsShortData, ServisesData } from '$lib/types.js';

export const load = async (e) => {
    const routeLang = e.params.lang;
    const apiLang = routeLang === 'ua' ? 'uk' : routeLang;
    const slug = e.params.slug;

    const services = (await getServicesCached<ServisesData>(apiLang)) as ServisesData;
    const service = services.find((s: any) => s.slug === slug);
    const serviceId = service?.id ?? (Number.isFinite(+slug) ? +slug : null);
    if (!serviceId) throw error(404, 'Service not found');

    const girlsParams = new URLSearchParams(e.url.searchParams);
    girlsParams.set('lang', apiLang);
    girlsParams.append('service_ids', String(serviceId));

    const girls = await getJson<GirlsShortData>('girls', girlsParams.toString());
    const detail = await getJson<any>(`services/${serviceId}`, new URLSearchParams({ lang: apiLang }).toString());

    return {
        services,
        girls,
        detail,
        params: {
            ...Object.fromEntries([...girlsParams.entries()].map(([k, v]) => [k, +v || v])),
            service_ids: [serviceId]
        }
    };
};
