import { getJson } from '$lib/api';
import type { GirlFullData } from '$lib/types.js';
import {error} from "@sveltejs/kit";

export const load = async (e) => {
    const routeLang = e.params.lang;
    const slugid = e.params.slugid || '';
    const match = slugid.match(/-(\d+)$/);
    const id = match ? match[1] : slugid; // fallback if only id is provided

    const apiLang = routeLang === 'ua' ? 'uk' : routeLang;
    const data = await getJson<GirlFullData>(`girls/${id}`, `lang=${apiLang}`);

    if (!data.name) throw error(404, 'Not found');

    return data;
};
