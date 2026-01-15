import { getJson } from '$lib/api';
import type { GirlFullData, GirlsShortData } from '$lib/types.js';
import {error} from "@sveltejs/kit";

export const load = async (e) => {
    const routeLang = e.params.lang;
    const slugid = e.params.slugid || '';
    const match = slugid.match(/(.+)-(\d+)$/);
    const id = match ? match[2] : slugid; // fallback if only id is provided
    const slug_str = match ? match[1] : slugid;

    const apiLang = routeLang === 'ua' ? 'uk' : routeLang;
    const data = await getJson<GirlFullData>(`girls/${id}`, `lang=${apiLang}`);

    if (!data.name || data.slug !== slug_str) throw error(404, 'Not found');

    // Get girls from the same districts
    let sameDistrictGirls: GirlsShortData = [];
    if (data.districts && data.districts.length > 0) {
        const districtIds = data.districts.map(d => d.id).join(',');
        const sameDistrictParams = new URLSearchParams({
            lang: apiLang,
            district_ids: districtIds,
            limit: '5'
        });
        sameDistrictGirls = await getJson<GirlsShortData>('girls', sameDistrictParams.toString());

        // Filter out the current girl and limit to 4
        sameDistrictGirls = sameDistrictGirls
            .filter(girl => girl.id !== parseInt(id))
            .slice(0, 4);
    }

    return {
        ...data,
        sameDistrictGirls
    };
};
