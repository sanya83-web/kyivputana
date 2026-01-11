<script lang="ts">
    import Button from '$lib/components/ui/button/button.svelte';
    import Select from '$lib/comps/Select.svelte';
    import { setCookie } from 'typescript-cookie';
    import '../app.css';
    import { goto } from '$app/navigation';
    import { page } from '$app/state';
    import Breadcrumbs from '$lib/comps/Breadcrumbs.svelte';

	let { children, data } = $props();

	const current_url_without_lang = $derived(
		page.url.pathname.replace(/^\/(ua|ru|en)/, '')
	);

	// $effect(() => {
	// 	setCookie('lang', data.lang);
	// 	console.log('change lang to:', data.lang);
	// });
</script>

<svelte:head>
	<link rel="alternate" href="/ru{current_url_without_lang}" hreflang="ru-UA">
	<link rel="alternate" href="/ua{current_url_without_lang}" hreflang="uk-UA">
	<link rel="alternate" href="/en{current_url_without_lang}" hreflang="en-UA">
	<link rel="alternate" href="/ru{current_url_without_lang}" hreflang="x-default">
	<link rel="canonical" href="{page.url.origin}{page.url.pathname}">
</svelte:head>

<div class="flex h-full flex-col">
	<header class="mx-auto mt-5 w-full max-w-6xl px-5">
		<div class="flex items-center justify-between">
            <a href="/{data.lang === 'uk' ? 'ua' : data.lang}/" class="cursor-pointer select-none">
                <img src="/logo.svg" alt="" class="h-16 md:h-20" />
            </a>

			<div class="flex gap-2">
				<Button
					href="https://t.me/PutankaBot"
					target="_blank"
					class="
                    border border-pink-500 bg-pink-900 text-white hover:bg-white hover:text-black [&:not(:hover)>img]:invert"
				>
					<img src="/tg.svg" alt="" class="size-5 transition-all" />
					<span class="max-md:hidden">Telegram Bot</span>
				</Button>

                <Select
                    onChange={async (lang) => {
                        setCookie('lang', lang);
                        const cur = page.url.pathname;
                        const hasPrefix = /^\/(ua|ru|en)(?:\/|$)/.test(cur);
                        const nextPrefix = lang === 'uk' ? 'ua' : lang;
                        const next = hasPrefix
                            ? cur.replace(/^\/(ua|ru|en)/, '/' + nextPrefix)
                            : `/${nextPrefix}/`;
                        await goto(next, { invalidateAll: true, noScroll: true });
                    }}
                    class={{
                        trigger: 'w-16',
                        content: ''
                    }}
                    value={data.lang}
					options={[
						{ label: '🇺🇦', value: 'uk', extraLable: 'Українська' },
						{ label: '🇷🇺', value: 'ru', extraLable: 'Русский' },
						{ label: '🇬🇧', value: 'en', extraLable: 'English' }
					]}
				/>
			</div>
		</div>
	</header>

	<main class="grow">
		<Breadcrumbs />
		{@render children()}
	</main>

	<footer class="mt-10 bg-pink-950/50">
		<div
			class="mx-auto flex max-w-6xl items-center justify-between px-5 py-5 max-md:flex-col md:py-10"
		>
			<a href="/" class="cursor-pointer select-none">
				<img src="/logo.svg" alt="" class="h-20" />
			</a>

			<div class="text-sm opacity-75">
				<p>Copyright © {new Date().getFullYear()} | All rights reserved</p>
				<div class="flex gap-2 justify-center mt-2">
					<a href="/ua{current_url_without_lang}" class="flex items-center" aria-label="UA">
						<svg class="w-4 h-4 mr-1" width="16" height="16" viewBox="0 0 6 4" xmlns="http://www.w3.org/2000/svg">
							<rect width="6" height="2" y="0" fill="#0057b7"/>
							<rect width="6" height="2" y="2" fill="#ffd700"/>
						</svg>
					</a>
					<a href="/ru{current_url_without_lang}" class="flex items-center" aria-label="RU">
						<svg class="w-4 h-4 mr-1" width="16" height="16" viewBox="0 0 6 4" xmlns="http://www.w3.org/2000/svg">
							<rect width="6" height="1.33" y="0" fill="#ffffff"/>
							<rect width="6" height="1.34" y="1.33" fill="#0039a6"/>
							<rect width="6" height="1.33" y="2.67" fill="#d52b1e"/>
						</svg>
					</a>
					<a href="/en{current_url_without_lang}" class="flex items-center" aria-label="EN">
						<svg class="w-4 h-4 mr-1" width="16" height="16" xmlns="http://www.w3.org/2000/svg" viewBox="0 0 50 30">
							<clipPath id="t">
								<path d="M25,15h25v15zv15h-25zh-25v-15zv-15h25z"/>
							</clipPath>
							<path d="M0,0v30h50v-30z" fill="#012169"/>
							<path d="M0,0 50,30M50,0 0,30" stroke="#fff" stroke-width="6"/>
							<path d="M0,0 50,30M50,0 0,30" clip-path="url(#t)" stroke="#C8102E" stroke-width="4"/>
							<path d="M-1 11h22v-12h8v12h22v8h-22v12h-8v-12h-22z" fill="#C8102E" stroke="#FFF" stroke-width="2"/>
						</svg>
					</a>
				</div>
			</div>

			<div class="flex flex-wrap items-end gap-2 text-sm underline max-md:mt-5 md:flex-col">
				<a href="tel:+380937205273">+380937205273</a>
				<a href="mailto:kyivputana@gmail.com">kyivputana@gmail.com</a>
				<a href="https://t.me/kyivputana">@kyivputana</a>
			</div>
		</div>
	</footer>
</div>

<style>
	:global(html, body) {
		height: 100%;
	}

	:global(body) {
		background-image: url(/bg.svg);
		background-size: cover;
		background-color: #1f0314;
	}
</style>
