import { redirect } from '@sveltejs/kit';

export const load = async (e) => {
    const cookieLang = e.cookies.get('lang') || 'ru';
    const urlLang = cookieLang === 'uk' ? 'ua' : cookieLang;
    throw redirect(301, `/${urlLang}`);
};
