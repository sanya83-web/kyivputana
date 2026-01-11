<script lang="ts">
    import Button from '$lib/components/ui/button/button.svelte';
    import FilterCheckbox from '$lib/comps/FilterCheckbox.svelte';
    import FilterSlider from '$lib/comps/FilterSlider.svelte';
    import Select from '$lib/comps/Select.svelte';
    import MetroSelect from '$lib/comps/MetroSelect.svelte';
    import ChevronDown from '@lucide/svelte/icons/chevron-down';
    import ChevronUp from '@lucide/svelte/icons/chevron-up';
    import { slide } from 'svelte/transition';
    import { createLocale } from '$lib/i18n.js';
    import { goto } from '$app/navigation';
    import { removeFalsy } from '$lib/helpers.js';
    import { page } from '$app/state';
    import { onMount } from 'svelte';

    interface Params {
        min_age?: number; max_age?: number;
        min_weight?: number; max_weight?: number;
        min_height?: number; max_height?: number;
        min_breast?: number; max_breast?: number;
        min_price?: number; max_price?: number;
        sort_by?: string;
        service_ids?: number[];
        metro_ids?: number[];
        district_ids?: number[];
        categories?: string[];
    }

    interface ServiceItem { id: number; order: number; name_localized: string; slug?: string }

    interface Props { services: ServiceItem[]; params: Params }
    let { services, params }: Props = $props();

    const t = $derived(createLocale(page.data.lang));

    // Metro lines data for MetroSelect built from layout-provided metros
    type MetroLine = { id: string; name: string; color: string; stations: { id: string; name: string }[] };
    const branchColors: Record<string, string> = {
        blue: '#1e3a8a',
        red: '#b91c1c',
        green: '#065f46'
    };

    // Localized display names for metro lines (branches)
    const LINE_NAMES: Record<string, { uk: string; ru: string; en: string }> = {
        blue: { uk: 'Синя линія', ru: 'Синяя линия', en: 'Blue line' },
        red: { uk: 'Червона линія', ru: 'Красная линия', en: 'Red line' },
        green: { uk: 'Зелена линія', ru: 'Зеленая линия', en: 'Green line' }
    };

    function lineNameFor(branch: string, lang: string) {
        const key = (branch || '').toLowerCase();
        const names = LINE_NAMES[key];
        if (names) {
            const l = lang === 'ru' || lang === 'en' ? lang : 'uk';
            return names[l];
        }
        // Fallback: capitalize unknown branch
        return branch ? branch.charAt(0).toUpperCase() + branch.slice(1) : 'Metro';
    }
    let lines = $state<MetroLine[]>([]);
    $effect(() => {
        const list = ((page.data.metros as any[]) || []).slice().sort((a, b) => (a.order ?? 0) - (b.order ?? 0));
        const groups = new Map<string, MetroLine>();
        for (const m of list) {
            const stationId = String(m.id);
            const stationName = m.name_localized ?? m.name ?? m.slug ?? `#${m.id}`;
            const branch: string = (m.branch ?? 'other') as string;
            const lineId = branch;
            const lineName = lineNameFor(branch, page.data.lang);
            const lineColor = branchColors[branch] ?? '#888';
            if (!groups.has(lineId)) groups.set(lineId, { id: lineId, name: lineName, color: lineColor, stations: [] });
            groups.get(lineId)!.stations.push({ id: stationId, name: stationName });
        }
        lines = Array.from(groups.values());
    });
    let selectedMetro = $state<string | null>((params.metro_ids?.length ?? 0) > 0 ? String(params.metro_ids![0]) : null);
    $effect(() => { selectedMetro = (params.metro_ids?.length ?? 0) > 0 ? String(params.metro_ids![0]) : null; });

    // Districts select state (single select, using Select.svelte as reference)
    type DistrictItem = { id: number; order?: number; name_localized: string; slug?: string };
    const ALL_DISTRICTS = '__all__';
    let selectedDistrict = $state<string>(
        (params.district_ids?.length ?? 0) > 0 ? String(params.district_ids![0]) : ALL_DISTRICTS
    );
    $effect(() => {
        selectedDistrict = (params.district_ids?.length ?? 0) > 0
            ? String(params.district_ids![0])
            : ALL_DISTRICTS;
    });

    const districtOptions = $derived(
        (((page.data as any).districts as DistrictItem[]) || [])
            .slice()
            .sort((a, b) => (a.order ?? 0) - (b.order ?? 0))
            .map((d) => ({ label: d.name_localized, value: String(d.id) }))
    );

    function formatServices(active?: number[]) {
        return Object.fromEntries(
            services
                .slice()
                .sort((a, b) => a.order - b.order)
                .map((e) => [e.id, active?.includes(e.id) || false])
        );
    }

    function formatCategories(active?: string[]) {
        return Object.fromEntries(
            page.data.categories
                .slice()
                .map((e) => [e.slug, active?.includes(e.slug) || false])
        );
    }

    function getFilters() {
        return {
            params: {
                age: [params.min_age || 18, params.max_age || 50],
                weight: [params.min_weight || 40, params.max_weight || 100],
                height: [params.min_height || 150, params.max_height || 200],
                bust: [params.min_breast || 1, params.max_breast || 7]
            },
            prices: [params.min_price || 1000, params.max_price || 15000],
            services: formatServices(params.service_ids),
            categories: formatCategories(params.categories),
            sort: params.sort_by || 'default'
        };
    }

    let filters = $state(getFilters());
    $effect(() => {
        filters = getFilters();
        if ((params.service_ids?.length ?? 0) > 0) {
            showServices = true;
            animateServices = false;
            setTimeout(() => (animateServices = true), 0);
        } else {
            showServices = false;
        }
    });

    function formatFilters(f: typeof filters) {
        return {
            ...f,
            services: Object.entries(f.services)
                .filter((e) => e[1])
                .map((e) => +e[0]),
            categories: Object.entries(f.categories)
                .filter((e) => e[1])
                .map((e) => e[0])
        };
    }

    function isDefaults(f: typeof filters) {
        return (
            f.params.age[0] === 18 && f.params.age[1] === 50 &&
            f.params.weight[0] === 40 && f.params.weight[1] === 100 &&
            f.params.height[0] === 150 && f.params.height[1] === 200 &&
            f.params.bust[0] === 1 && f.params.bust[1] === 7 &&
            f.prices[0] === 1000 && f.prices[1] === 15000 &&
            f.sort === 'default' &&
            (!(params.metro_ids?.length)) &&
            (!(params.district_ids?.length)) &&
            (!(params.categories?.length))
        );
    }

    // Base defaults (ignores service/metro/district selections)
    function isBaseDefaults(f: typeof filters) {
        return (
            f.params.age[0] === 18 && f.params.age[1] === 50 &&
            f.params.weight[0] === 40 && f.params.weight[1] === 100 &&
            f.params.height[0] === 150 && f.params.height[1] === 200 &&
            f.params.bust[0] === 1 && f.params.bust[1] === 7 &&
            f.prices[0] === 1000 && f.prices[1] === 15000 &&
            f.sort === 'default'
        );
    }

    function buildSearch(formated: ReturnType<typeof formatFilters>) {
        const search = new URLSearchParams(
            removeFalsy({
                min_age: formated.params.age[0],
                max_age: formated.params.age[1],
                min_height: formated.params.height[0],
                max_height: formated.params.height[1],
                min_weight: formated.params.weight[0],
                max_weight: formated.params.weight[1],
                min_breast: formated.params.bust[0],
                max_breast: formated.params.bust[1],
                min_price: formated.prices[0],
                max_price: formated.prices[1],
                sort_by: formated.sort
            } as Record<string, any>)
        );
        formated.services.forEach((e) => search.append('service_ids', String(e)));
        formated.categories.forEach((e) => search.append('categories', String(e)));
        if (selectedMetro) search.append('metro_ids', String(selectedMetro));
        if (selectedDistrict && selectedDistrict !== ALL_DISTRICTS) search.append('district_ids', String(selectedDistrict));
        return search;
    }

    function redirectTarget(formated: ReturnType<typeof formatFilters>): string | null {
        if (!isBaseDefaults(filters)) return null;
        const hasOneService = formated.services.length === 1;
        const hasOneCategory = formated.categories.length === 1;
        const hasMetro = !!selectedMetro;
        const hasDistrict = !!(selectedDistrict && selectedDistrict !== ALL_DISTRICTS);
        const activeCount = [hasOneService, hasOneCategory, hasMetro, hasDistrict].filter(Boolean).length;
        if (activeCount !== 1) return null;

        const urlLang = page.data.lang === 'uk' ? 'ua' : page.data.lang;

        if (hasOneService) {
            const svc = services.find((s) => s.id === formated.services[0]);
            if (svc?.slug) return `/${urlLang}/services/${svc.slug}`;
            return null;
        }
        if (hasOneCategory) {
            const categories = (page.data.categories as any[]) || [];
            const cat = categories.find((c) => c.slug === formated.categories[0]);
            if (cat?.slug) return `/${urlLang}/categories/${cat.slug}`;
            return null;
        }
        if (hasMetro && selectedMetro) {
            const metros = (page.data.metros as any[]) || [];
            const m = metros.find((x) => String(x.id) === String(selectedMetro));
            const slug = m?.slug ? m.slug : String(selectedMetro);
            return `/${urlLang}/metro/${slug}`;
        }
        if (hasDistrict && selectedDistrict && selectedDistrict !== ALL_DISTRICTS) {
            const districts = (page.data.districts as any[]) || [];
            const d = districts.find((x) => String(x.id) === String(selectedDistrict));
            const slug = d?.slug ? d.slug : String(selectedDistrict);
            return `/${urlLang}/districts/${slug}`;
        }
        return null;
    }

    async function navigateWithFilters() {
        const formated = formatFilters(filters);
        const urlLang = page.data.lang === 'uk' ? 'ua' : page.data.lang;
        const target = redirectTarget(formated);
        if (target) {
            await goto(target, { invalidateAll: true, noScroll: true });
            return;
        }
        const search = buildSearch(formated);
        await goto(`/${urlLang}/?` + search.toString(), { invalidateAll: true, noScroll: true });
    }

    async function onFilterChange() {
        await navigateWithFilters();
    }

    async function onMetroChange(id: string | null) {
        selectedMetro = id;
        await navigateWithFilters();
    }

    async function onDistrictChange(id: string) {
        selectedDistrict = id;
        await navigateWithFilters();
    }

    let showServices = $state(false);
    let animateServices = $state(true);
    const STORAGE_KEY = 'filters_show_services';

    const urlLang = page.data.lang === 'uk' ? 'ua' : page.data.lang;

    onMount(() => {
        try {
            const v = localStorage.getItem(STORAGE_KEY);
            if (v !== null) {
                showServices = v === '1';
                if (showServices) {
                    animateServices = false;
                    setTimeout(() => (animateServices = true), 0);
                }
            } else if ((params.service_ids?.length ?? 0) > 0) {
                showServices = true;
                animateServices = false;
                setTimeout(() => (animateServices = true), 0);
            } else {
                showServices = false;
            }
        } catch {
            // Fallback to params if storage unavailable
            showServices = (params.service_ids?.length ?? 0) > 0;
        }
    });

    $effect(() => {
        try {
            const v = localStorage.getItem(STORAGE_KEY);
            if (v !== null) {
                showServices = v === '1';
                if (showServices) {
                    animateServices = false;
                    setTimeout(() => (animateServices = true), 0);
                }
            } else if ((params.service_ids?.length ?? 0) > 0) {
                showServices = true;
                animateServices = false;
                setTimeout(() => (animateServices = true), 0);
            } else {
                showServices = false;
            }
        } catch {
            // Fallback to params if storage unavailable
            showServices = (params.service_ids?.length ?? 0) > 0;
        }
    });

    function toggleServices() {
        showServices = !showServices;
        try {
            localStorage.setItem(STORAGE_KEY, showServices ? '1' : '0');
        } catch {}
    }

    const categoriesForFilter = $derived(
        ((page.data.categories as any[]) || [])
            .slice()
            .sort((a, b) => {
                const order = ['cheap', 'young', 'mature', 'old'];
                const aIndex = order.indexOf(a.slug);
                const bIndex = order.indexOf(b.slug);
                return aIndex - bIndex;
            })
    );
    
</script>

<div class="mx-auto mt-5 max-w-6xl px-5">
    <div class="rounded-md bg-white/10 p-5">
        <div class="flex gap-5 md:gap-10">
            <div id="sliders" class="flex w-full items-center gap-5 max-md:flex-col md:gap-10">
                <div class="flex w-full flex-col gap-5 text-white md:gap-10">
                    <FilterSlider name={t('age')} bind:value={filters.params.age} min={18} max={50} onChange={onFilterChange} />
                    <FilterSlider name={t('weight')} bind:value={filters.params.weight} min={40} max={100} onChange={onFilterChange} />
                </div>
                <div class="flex w-full flex-col gap-5 text-white md:gap-10">
                    <FilterSlider name={t('height')} bind:value={filters.params.height} min={150} max={200} onChange={onFilterChange} />
                    <FilterSlider name={t('bust')} bind:value={filters.params.bust} min={1} max={7} step={0.5} onChange={onFilterChange} />
                </div>
            </div>
        </div>

        <div id="price" class="mt-10">
            <FilterSlider name={t('price')} bind:value={filters.prices} min={1000} max={15000} step={500} onChange={onFilterChange} />
        </div>

        <div>
            <div class="flex justify-center">
                <Button class="mt-4 w-full" variant="ghost" onclick={toggleServices}>
                    <span>{showServices ? t('hideServices') : t('showServices')}</span>
                    {#if showServices}
                        <ChevronUp />
                    {:else}
                        <ChevronDown />
                    {/if}
                </Button>
            </div>
            {#if showServices}
                <div transition:slide={animateServices ? {} : { duration: 0 }}>
                    <div class="mt-4 grid grid-cols-2 gap-2 md:grid-cols-4">
                    {#each services as item (item.id)}
                        <FilterCheckbox
                                title={item.name_localized}
                                value={filters.services[item.id]}
                                url={`/${urlLang}/services/${item.slug}`}
                                onChange={(v) => {
                                    filters.services[item.id] = v;   // явное обновление
                                    onFilterChange();                 // навигация/апдейт URL
                                }}
                        />
                    {/each}
                    </div>
                    <hr class="mt-4" />
                    <div class="mt-4 grid grid-cols-2 gap-2 md:grid-cols-4">
                    {#each categoriesForFilter as item (item.slug)}
                        <FilterCheckbox
                                title={item.name_localized}
                                value={filters.categories[item.slug]}
                                url={`/${urlLang}/categories/${item.slug}`}
                                onChange={(v) => {
                                filters.categories[item.slug] = v;   // явное обновление
                                onFilterChange();                 // навигация/апдейт URL
                            }}
                        />
                    {/each}
                    </div>
                </div>
            {/if}
        </div>
    </div>

    <div class="mb-5 mt-5 flex items-center justify-center sm:justify-between flex-col sm:flex-row gap-3">
        
        <ul class="hidden">
            {#each page.data.metros as m}
                <li><a href={`/${urlLang}/metro/${m.slug}`}>{m.name_localized}</a></li>
            {/each}

            {#each page.data.districts as m}
                <li><a href={`/${urlLang}/districts/${m.slug}`}>{m.name_localized}</a></li>
            {/each}
        </ul>
        
        <MetroSelect lines={lines} bind:value={selectedMetro} on:change={(e) => onMetroChange(e.detail.id)} />
        <Select
            class={{ trigger: '', content: '' }}
            onChange={(v) => onDistrictChange(v)}
            bind:value={selectedDistrict}
            options={[{ label: t('allDistricts'), value: ALL_DISTRICTS }, ...districtOptions]}
        />

        <Select
            class={{ trigger: '', content: '' }}
            onChange={(v) => { filters.sort = v; onFilterChange(); }}
            bind:value={filters.sort}
            options={[
                { label: t('sortDefault'), value: 'default' },
                { label: t('sortPriceUp'), value: 'price_up' },
                { label: t('sortPriceDown'), value: 'price_down' },
                { label: t('sortAgeUp'), value: 'age_up' },
                { label: t('sortAgeDown'), value: 'age_down' },
                { label: t('sortWeightUp'), value: 'weight_up' },
                { label: t('sortWeightDown'), value: 'weight_down' },
                { label: t('sortBustUp'), value: 'bust_up' },
                { label: t('sortBustDown'), value: 'bust_down' }
            ]}
        />
    </div>
</div>
