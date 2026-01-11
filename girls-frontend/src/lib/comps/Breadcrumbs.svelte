<script lang="ts">
	import { page } from '$app/state';
	import { createLocale } from '$lib/i18n';

	const t = $derived(createLocale(page.data.lang));
	const langPrefix = $derived(page.data.lang === 'uk' ? 'ua' : page.data.lang);

	const breadcrumbs = $derived.by(() => {
		const path = page.url.pathname;
		const segments = path.split('/').filter(Boolean);
		
		// Always start with Home
		const list = [
			{
				name: t('home'),
				href: `/${langPrefix}/`
			}
		];

		if (segments.length >= 2) {
			const type = segments[1];
			
			if (type === 'girls' && segments.length > 2) {
				// Girls specific hierarchy: Home / District / Metro / Name
				if (page.data.districts?.[0]) {
					const d = page.data.districts[0];
					list.push({
						name: d.name_localized + t('breadcrumb_district_suffix'),
						href: `/${langPrefix}/districts/${d.slug}`
					});
				}
				
				if (page.data.metros?.[0]) {
					const m = page.data.metros[0];
					list.push({
						name: t('breadcrumb_metro_prefix') + m.name_localized,
						href: `/${langPrefix}/metro/${m.slug}`
					});
				}

				list.push({
					name: ( t('prostitute') + ' ' + page.data.name) || segments[segments.length - 1],
					href: path
				});
			} else {
				// Other pages: Home / Current Page
				let leafName = page.data.detail?.name_localized 
								|| page.data.detail?.h1_localized
								|| page.data.name 
								|| segments[segments.length - 1];
				
				// Apply formatting based on type
				if (type === 'districts') {
					leafName += t('breadcrumb_district_suffix');
				} else if (type === 'metro') {
					leafName = t('breadcrumb_metro_prefix') + leafName;
				}

				list.push({
					name: leafName,
					href: path
				});
			}
		}

		return list;
	});
</script>

{#if breadcrumbs.length > 1}
	<nav aria-label="Breadcrumb" class="mx-auto mt-4 w-full max-w-6xl px-5">
		<ol
			class="flex flex-wrap items-center gap-2 text-sm text-white/60"
			itemscope
			itemtype="https://schema.org/BreadcrumbList"
		>
			{#each breadcrumbs as item, i}
				<li
					class="flex items-center gap-2"
					itemprop="itemListElement"
					itemscope
					itemtype="https://schema.org/ListItem"
				>
					{#if i > 0}
						<span class="select-none opacity-50">/</span>
					{/if}
					
					{#if i === breadcrumbs.length - 1}
						<span itemprop="name" class="text-pink-500 font-medium">{item.name}</span>
						<link itemprop="item" href={page.url.origin + item.href} />
					{:else}
						<a itemprop="item" href={item.href} class="hover:text-white transition-colors">
							<span itemprop="name">{item.name}</span>
						</a>
					{/if}
					<meta itemprop="position" content={(i + 1).toString()} />
				</li>
			{/each}
		</ol>
	</nav>
{/if}
