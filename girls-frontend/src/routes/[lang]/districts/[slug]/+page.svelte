<script lang="ts">
    import Filters from '$lib/comps/Filters.svelte';
    import Card from '$lib/comps/Card.svelte';
    import { createLocale } from '$lib/i18n.js';
    import { goto } from '$app/navigation';
    import { removeFalsy } from '$lib/helpers.js';
    import { page } from '$app/state';

    const { data } = $props();

    $effect(() => {
        console.log('data changed', data);
    });

    const t = $derived(createLocale(data.lang));
</script>

<svelte:head>
    {#if data.detail?.meta_title_localized}
        <title>{data.detail.meta_title_localized}</title>
    {/if}
    {#if data.detail?.meta_description_localized}
        <meta name="description" content={data.detail.meta_description_localized} />
    {/if}
</svelte:head>

<Filters services={data.services} params={data.params} />

<div id="content" class="mx-auto mt-5 max-w-6xl px-5">
    <div class="mb-5 flex justify-between gap-5 max-md:flex-col-reverse md:items-center">
        <p class="font-medium md:text-lg">
            {t('totalFound')}: <span class="font-bold"> {data.girls.length}</span>
        </p>
    </div>

    {#if data.detail?.h1_localized}
        <h1 class="text-4xl font-bold text-center mb-6">{data.detail.h1_localized}</h1>
    {/if}

    <div class="grid gap-4 md:grid-cols-4">
        {#each data.girls as item (item.id)}
            <Card {...item} />
        {/each}
    </div>

    {#if data.detail?.text_localized}
        <div class="mx-auto mt-8 text-white/90 text-seo">
            {@html data.detail.text_localized}
        </div>
    {/if}
</div>