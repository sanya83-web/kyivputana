<script lang="ts">
  import { page } from '$app/state';
  import { createLocale } from '$lib/i18n';
  import BadgeCheck from '@lucide/svelte/icons/badge-check';

  interface Props {
    id: number;
    main_photo: string | null;   // тут ожидаем "/photos/..."
    name: string;
    is_verified: boolean;
    age: number;
    height: number;
    weight: number;
    min_price: number | null;
    slug?: string;
  }

  let props: Props = $props();
  const { id, main_photo, name, is_verified, age, height, weight, min_price, slug } = props;

  const t = $derived(createLocale(page.data.lang));
  const urlLang = $derived(page.data.lang === 'uk' ? 'ua' : page.data.lang);

  // якщо з бека інколи приходить повний URL з IP — нормалізуємо до домену
  function norm(u: string | null | undefined) {
    if (!u) return '/no_image.jpg';

    let host = typeof window !== 'undefined' ? window.location.origin : 'https://kyivputana.com';
    if (host.startsWith('http://localhost')) host = 'https://kyivputana.com';
    // якщо вже /photos/ — залишаємо
    if (u.startsWith('/photos/')) return `${host}${u}`;
    // якщо http(s)://.../photos/..., перетворимо на домен
    const i = u.indexOf('/photos/');
    return i >= 0 ? `${host}${u.slice(i)}` : u;
  }
</script>

<a href={`/${urlLang}/girls/${slug ? `${slug}-` : ''}${id}`} id="card"
   class="relative cursor-pointer overflow-hidden rounded-md select-none max-w-75 sm:max-w-none mx-auto">
  <div class="absolute top-0 flex w-full justify-between pt-2">
    <div class="rounded-r-sm bg-pink-900/50 p-1 px-3 shadow-md">
      <span class="font-semibold text-white">{name}</span>
    </div>
    {#if is_verified}
      <div class="rounded-l-sm bg-pink-900/50 p-1 px-3 shadow-md">
        <BadgeCheck class="text-white" />
      </div>
    {/if}
  </div>
  <img
    src={norm(main_photo)}
    alt={`${t('prostitute')} ${name}`}
    class="aspect-square w-full object-cover"
    onerror={(e) => 'src' in e.currentTarget && (e.currentTarget.src = '/no_image.jpg')}
  />

  <div class="absolute bottom-0 w-full bg-pink-800/50 p-2 card-bottom">
    <div class="flex justify-between">
      {#snippet item(prop: string, value: number)}
        <p class="flex grow gap-1 rounded-sm py-1 text-xs sm:text-sm">
          <span>{prop}</span><span class="font-semibold">{value}</span>
        </p>
      {/snippet}
      <div>
        <p>{min_price} {t('uah')}</p>
        {@render item(`${t('height')}:`, height)}
      </div>
      <div>
        <p class="flex grow gap-1 rounded-sm py-1 text-xs sm:text-sm">
          <span class="font-semibold">{age} {t.p(age, 'years')}</span>
        </p>
        {@render item(`${t('weight')}:`, weight)}
      </div>
    </div>
  </div>
</a>
