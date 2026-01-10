import { getCategoriesCached, getDistrictsCached, getMetrosCached } from '$lib/api';

export const load = async (e) => {
    const routeLang = /** @type {string | undefined} */ (e.params?.lang);
    const cookieLang = e.cookies.get('lang') || 'uk';
    const normalize = (l) => (l === 'ua' ? 'uk' : l);

    const lang = routeLang ? normalize(routeLang) : normalize(cookieLang);
    const apiLang = lang;

    const [metros, districts, categories] = await Promise.all([
        getMetrosCached(apiLang),
        getDistrictsCached(apiLang),
        getCategoriesCached(apiLang)
    ]);

    return {
        lang,
        metros,
        districts,
        categories,
        params: {
            ...Object.fromEntries([...e.url.searchParams.entries()].map(([k, v]) => [k, +v || v])),
            service_ids: e.url.searchParams.getAll('service_ids').map((e) => +e),
            metro_ids: e.url.searchParams.getAll('metro_ids').map((e) => +e),
            district_ids: e.url.searchParams.getAll('district_ids').map((e) => +e),
            categories: e.url.searchParams.getAll('categories')
        } as {
            min_age: number;
            max_age: number;
            min_height: number;
            max_height: number;
            min_weight: number;
            max_weight: number;
            min_breast: number;
            max_breast: number;
            min_price: number;
            max_price: number;
            sort_by: string;
            service_ids: number[];
            metro_ids: number[];
            district_ids: number[];
            categories: string[];
        }
    };
};
