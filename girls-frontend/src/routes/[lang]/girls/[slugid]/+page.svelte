<script lang="ts">
    import Button from '$lib/components/ui/button/button.svelte';
    import { createLocale } from '$lib/i18n';
    import Check from '@lucide/svelte/icons/check';
    import Verified from '@lucide/svelte/icons/verified';
    import X from '@lucide/svelte/icons/x';
    import Slider from './Slider.svelte';
    import Card from '$lib/comps/Card.svelte';

    let { data } = $props();

    let showNumber = $state(true);

    const t = $derived(createLocale(data.lang));

    function getHourKey(hours: number) {
        const lastTwo = hours % 100;
        const lastOne = hours % 10;

        if (lastTwo >= 11 && lastTwo <= 14) return 'hoursMany';
        if (lastOne === 1) return 'hoursOne';
        if (lastOne >= 2 && lastOne <= 4) return 'hoursFew';
        return 'hoursMany';
    }
</script>

<svelte:head>
    {#if data.meta_title_localized}
        <title>{data.meta_title_localized}</title>
    {/if}
    {#if data.meta_description_localized}
        <meta name="description" content={data.meta_description_localized} />
    {/if}
</svelte:head>

<div>
    <div class="mx-auto mt-5 max-w-6xl px-5">
        <div class="flex gap-10 max-md:flex-col">
            <div class="relative shrink-0 md:w-1/2">
                <Slider items={data.photos?.map((e) => e.file_url) || []} />
            </div>

            <div class="grow">
                <div class="flex justify-between gap-5 max-md:flex-col md:items-center">
                    <h1 class="flex items-center gap-1 text-2xl font-semibold">
                        {data.name}
                        {#if data.is_verified}
                            <Verified class="mt-1 text-pink-500" />
                        {/if}
                    </h1>

                    <div class="flex items-center gap-2">
                        <Button
                            href={showNumber ? `tel:${data.phone}` : undefined}
                            onclick={() => (showNumber = true)}
                            variant="outline"
                            class="h-10 !font-['Chivo_Mono'] text-lg"
                        >
                            {#if showNumber}
                                {data.phone}
                            {:else}
                                {data.phone.slice(0, 4)}{'*'.repeat(7)}{data.phone.slice(6, 8)}
                            {/if}
                        </Button>

                        {#if data.telegram}
                            <Button class="size-10 p-0" variant="outline" target="_blank" href={data.telegram}>
                                <img src="/tg.svg" class="w-5 invert" alt="" />
                            </Button>
                        {/if}

                        {#if data.whatsapp}
                            <Button class="size-10 p-0" variant="outline" target="_blank" href={data.whatsapp}>
                                <img src="/whatsapp.svg" class="w-5 invert" alt="" />
                            </Button>
                        {/if}
                    </div>
                </div>

                <div class="mt-5 flex divide-x rounded-md bg-white/10">
                    <h4 class="params_main">
                        <div class="title">{t('age')}</div>
                        <p>{data.age}</p>
                    </h4>
                    <h4 class="params_main">
                        <div class="title">{t('height')}</div>
                        <p>{data.height} cm.</p>
                    </h4>
                    <h4 class="params_main">
                        <div class="title">{t('weight')}</div>
                        <p>{data.weight} kg.</p>
                    </h4>
                    <h4 class="params_main">
                        <div class="title">{t('bustSize')}</div>
                        <p>{data.breast_size} ({data.breast_type_localized})</p>
                    </h4>
                </div>

                <div class="mt-2 flex flex-wrap gap-2">
                    {#snippet chip(text: string)}
                        <div class="rounded-sm bg-white/10 px-3 py-2 text-sm font-semibold text-white/75">
                            {text}
                        </div>
                    {/snippet}

                    {#if data.categories && data.categories.length > 0}
                        {#each data.categories as cat (cat.slug)}
                            <a
                                href={`/${data.lang === 'uk' ? 'ua' : data.lang}/categories/${cat.slug}`}
                                class="rounded-sm bg-pink-500/20 px-3 py-2 text-sm font-semibold text-pink-300 hover:bg-pink-500/30 transition-colors"
                            >
                                {cat.name_localized}
                            </a>
                        {/each}
                    {/if}

                    {#if data.has_piercing}
                        {@render chip(t('hasPiercing'))}
                    {/if}
                    {#if data.has_tattoo}
                        {@render chip(t('hasTattoo'))}
                    {/if}
                    {#if data.ethnicity_localized}
                        {@render chip(data.ethnicity_localized)}
                    {/if}
                    {#if data.body_type_localized}
                        {@render chip(data.body_type_localized)}
                    {/if}
                </div>

                <div class="mt-2 flex flex-wrap gap-2 items-center">

                    {#if data.districts.length > 0}
                        <strong>{t('district')}</strong>
                        <div class="rounded-sm bg-white/10 px-3 py-2 text-sm font-semibold text-white/75">
                            <div class="flex gap-1">
                                {#each data.districts as item (item)}
                                    <a href={`/${data.lang === 'uk' ? 'ua' : data.lang}/districts/${item.slug}`} class="text-white/75 underline">{item.name_localized}</a>
                                {/each}
                            </div>
                        </div>
                    {/if}

                    {#if data.metros.length > 0}
                        <strong>{t('metro')}</strong>
                        <div class="rounded-sm bg-white/10 px-3 py-2 text-sm font-semibold text-white/75">
                            <div class="flex gap-1">
                                {#each data.metros as item (item)}
                                    <a href={`/${data.lang === 'uk' ? 'ua' : data.lang}/metro/${item.slug}`} class="text-white/75 underline">{item.name_localized}</a>
                                {/each}
                            </div>
                        </div>
                    {/if}
                </div>

                <h2 class="mt-5 text-lg font-semibold">{t('prices')}</h2>

                <div class="mt-2 flex divide-x rounded-md bg-white/10">
                    {#each data.prices as item}
                        <h4 class="params_main">
                            <div class="title">
                                {#if item.hours == 8}
                                    {t('night')}
                                {:else}
                                    {item.hours} {t(getHourKey(item.hours))}
                                {/if}
                            </div>

                            {#if item.old_cost}
                                <p>{item.current_cost} {t('uah')}</p>
                                <p class="text-xs line-through opacity-60">{item.old_cost} {t('uah')}</p>
                            {:else}
                                <p>{item.current_cost} {t('uah')}</p>
                            {/if}
                        </h4>
                    {/each}
                </div>

                {#if data.description_localized}
                    <p class="mt-2">{data.description_localized}</p>
                {/if}

                {#if data.services.length}
                    <h2 class="mt-5 text-lg font-semibold">{t('services')}</h2>

                    <table class="mt-2 w-full overflow-hidden rounded-md outline outline-white/20">
                        <thead>
                            <tr class="bg-white/10 *:px-2 *:py-3 max-md:text-xs">
                                <th class="border-b border-white/20 text-left">{t('service')}</th>
                                <th class="border-b border-white/20 text-center">{t('included')}</th>
                                <th class="border-b border-white/20 text-center">{t('extra')}</th>
                            </tr>
                        </thead>
                        <tbody>
                            {#each data.services as item}
                                <tr class="border-t border-white/10">
                                    <td class="border-r border-white/10 px-3 py-2 text-left">{item.name_localized}</td>
                                    <td class=" h-full border-r border-white/10 px-3 py-2">
                                        {#if !item.additional_cost}
                                            <Check class="mx-auto" />
                                        {:else}
                                            <X class="mx-auto opacity-50" />
                                        {/if}
                                    </td>
                                    <td
                                        class="md px-3 py-2 text-center font-semibold whitespace-nowrap max-md:text-sm"
                                    >
                                        {#if item.additional_cost}
                                            {item.additional_cost}
                                            {t('uah')}
                                        {:else}
                                            <X class="mx-auto opacity-50" />
                                        {/if}
                                    </td>
                                </tr>
                            {/each}
                        </tbody>
                    </table>
                {/if}
            </div>
        </div>
    </div>

    <!-- Same girls from same district block -->
    {#if data.sameDistrictGirls && data.sameDistrictGirls.length > 0}
        <div class="mx-auto mt-10 max-w-6xl px-5">
            <h2 class="mb-6 text-xl font-semibold text-white">
                {t('sameDistrictGirls')}
            </h2>
            <div class="grid grid-cols-2 gap-4 md:grid-cols-4">
                {#each data.sameDistrictGirls as girl (girl.id)}
                    <Card
                        id={girl.id}
                        main_photo={girl.main_photo}
                        name={girl.name}
                        is_verified={girl.is_verified}
                        age={girl.age}
                        height={girl.height}
                        weight={girl.weight}
                        min_price={girl.min_price}
                        slug={girl.slug}
                    />
                {/each}
            </div>
        </div>
    {/if}
</div>

<style lang="postcss">
    @reference "../../../../app.css";

    .params_main {
        @apply flex grow flex-col items-center justify-center max-md:py-2 md:p-5;
    }
    .params_main .title {
        @apply text-xs font-semibold opacity-60 md:text-sm;
    }

    .params_main p {
        @apply max-md:text-sm;
    }
</style>

