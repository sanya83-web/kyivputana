import { getJson } from '$lib/api';
import type { GirlsShortData, ServisesData } from '$lib/types.js';
import {error} from "@sveltejs/kit";

export const load = async (e) => {
    const routeLang = e.params.lang;

    if (!['ua', 'ru', 'en'].includes(routeLang)) throw error(404, 'Not found');

    const apiLang = routeLang === 'ua' ? 'uk' : routeLang;

    const servicesParams = new URLSearchParams();
    servicesParams.append('lang', apiLang);

    const girlsParams = new URLSearchParams(e.url.searchParams);
    girlsParams.append('lang', apiLang);

    const services = await getJson(`services`, servicesParams.toString());
    const girls = await getJson(`girls`, girlsParams.toString());

    return {
        services: services as ServisesData,
        girls: girls as GirlsShortData
    };
};
