<script lang="ts">
    import Button from '$lib/components/ui/button/button.svelte';
    import { createLocale } from '$lib/i18n';
    import { page } from '$app/state';

    let { status, error } = $props<{ status: number; error: Error & { message?: string } }>();

    const path = $derived(page.url.pathname);
    const matched = $derived(path.match(/^\/(ua|ru|en)(?:\/|$)/));
    const lang = $derived(matched ? (matched[1] === 'ua' ? 'uk' : matched[1]) : 'uk');
    const t = $derived(createLocale(lang));
    const home = $derived(`/${lang === 'uk' ? 'ua' : lang}/`);
</script>

<svelte:head>
    <title>{status === 404 ? '404 — Not Found' : `${status} — Error`}</title>
    <meta name="robots" content="noindex" />
</svelte:head>

<div class="mx-auto max-w-6xl px-5 py-16 text-center">
    <h1 class="text-5xl font-bold">{status}</h1>
    <p class="mt-3 text-lg opacity-80">
        {status === 404 ? 'Page not found' : (error?.message || 'Something went wrong')}
    </p>

    <div class="mt-8 flex justify-center">
        <Button href={home} variant="outline">{t('toMain')}</Button>
    </div>
</div>

