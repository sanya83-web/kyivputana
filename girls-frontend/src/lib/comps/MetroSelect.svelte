<script lang="ts">
    import { onMount, createEventDispatcher } from "svelte";
    import { createLocale } from '$lib/i18n.js';
    import {page} from "$app/state";

    type Station = { id: string; name: string };
    type Line = { id: string; name: string; color: string; stations: Station[] };

    const t = createLocale(page.data.lang);

    export let lines: Line[] = [];
    let placeholder = t('metroSelectPlaceholder');
    export let value: string | null = null;
    export let disabled = false;
    export let clearable = true;

    const dispatch = createEventDispatcher<{ change: { id: string | null } }>();

    let open = false;
    let query = "";
    let buttonEl: HTMLButtonElement;
    let listEl: HTMLDivElement;
    let activeIndex = 0;

    type Row =
        | { type: "header"; lineId: string; label: string; color: string }
        | { type: "station"; lineId: string; color: string; station: Station };

    $: filteredRows = buildRows(lines, query);

    $: {
        const i = filteredRows.findIndex(r => r.type === "station");
        activeIndex = i >= 0 ? i : 0;
    }

    function buildRows(lines: Line[], q: string): Row[] {
        const rows: Row[] = [];
        const needle = q.trim().toLowerCase();
        for (const ln of lines) {
            const matches = ln.stations.filter(s =>
                !needle || s.name.toLowerCase().includes(needle)
            );
            if (!matches.length) continue;
            rows.push({ type: "header", lineId: ln.id, label: ln.name, color: ln.color });
            for (const st of matches) {
                rows.push({ type: "station", lineId: ln.id, color: ln.color, station: st });
            }
        }
        return rows;
    }

    function pick(stationId: string) {
        value = stationId;
        dispatch("change", { id: value });
        open = false;
        query = "";
        buttonEl?.focus();
    }

    function clearSelection(focusBtn = true) {
        value = null;
        dispatch("change", { id: null });
        query = "";
        if (open) {
            // остаёмся в текущем состоянии
        }
        if (focusBtn) buttonEl?.focus();
    }

    // Экспортируем метод для родителя: ref.reset()
    export function reset() {
        clearSelection();
    }

    function onKey(e: KeyboardEvent) {
        // Быстрый сброс при закрытом меню
        if (!open && (e.key === "Backspace" || e.key === "Delete")) {
            if (value && !disabled) {
                clearSelection();
                e.preventDefault();
            }
            return;
        }

        if (!open) {
            if (e.key === "ArrowDown" || e.key === "Enter" || e.key === " ") {
                open = true;
                e.preventDefault();
            }
            return;
        }
        const max = filteredRows.length - 1;
        if (e.key === "ArrowDown") {
            do { activeIndex = Math.min(max, activeIndex + 1); } while (filteredRows[activeIndex]?.type === "header" && activeIndex < max);
            e.preventDefault();
            scrollActiveIntoView();
        } else if (e.key === "ArrowUp") {
            do { activeIndex = Math.max(0, activeIndex - 1); } while (filteredRows[activeIndex]?.type === "header" && activeIndex > 0);
            e.preventDefault();
            scrollActiveIntoView();
        } else if (e.key === "Enter") {
            const row = filteredRows[activeIndex];
            if (row?.type === "station") pick(row.station.id);
            e.preventDefault();
        } else if (e.key === "Escape") {
            open = false;
            buttonEl?.focus();
        }
    }

    function scrollActiveIntoView() {
        const el = listEl?.querySelector<HTMLElement>('[data-active="true"]');
        el?.scrollIntoView({ block: "nearest" });
    }

    $: selectedStation = lines.flatMap(l => l.stations).find(s => s.id === value);
    $: selectedLineColor = (() => {
        for (const l of lines) if (l.stations.some(s => s.id === value)) return l.color;
        return null;
    })();

    function onDocumentClick(ev: MouseEvent) {
        if (!open) return;
        const path = ev.composedPath() as Element[];
        if (!path.includes(buttonEl) && !path.includes(listEl)) {
            open = false;
            query = "";
        }
    }
    onMount(() => {
        document.addEventListener("click", onDocumentClick);
        return () => document.removeEventListener("click", onDocumentClick);
    });

    function onClearClick(e: MouseEvent) {
        e.stopPropagation();
        if (!disabled) clearSelection();
    }
</script>

<button
        class="mx-select"
        bind:this={buttonEl}
        aria-haspopup="listbox"
        {disabled}
        aria-expanded={open}
        on:click={() => (open = !open)}
        on:keydown={onKey}
>
    {#if selectedStation}
        <span class="dot" style={`--dot:${selectedLineColor ?? "#888"}`}></span>
        <span class="label">{selectedStation.name}</span>
    {:else}
        <span class="placeholder">{placeholder}</span>
    {/if}

    <svg class="chev" viewBox="0 0 24 24" aria-hidden="true"><path d="M7 10l5 5 5-5"/></svg>
</button>

{#if open}
    <div class="mx-popover" role="dialog">
        <div class="mx-topbar">
            {#if clearable && (selectedStation || query)}
                <div class="flex justify-center">
                    <button
                            class="mx-top-clear"
                            type="button"
                            on:click={() => clearSelection(false)}
                            title="{t('metroSelectClearAria')}"
                            aria-label="{t('metroSelectClearAria')}"
                    >
                        {t('metroSelectClear')}
                    </button>
                </div>
            {/if}
        </div>

        <div
                class="mx-list"
                bind:this={listEl}
                role="listbox"
                aria-activedescendant={"opt-" + activeIndex}
                tabindex="-1"
                on:keydown={onKey}
        >
            {#if !filteredRows.length}
                <div class="mx-empty">{t('metroSelectEmpty')}</div>
            {:else}
                {#each filteredRows as row, i}
                    {#if row.type === "header"}
                        <div class="mx-header" style={`--line:${row.color}`}>{row.label}</div>
                    {:else}
                        <div
                                id={"opt-" + i}
                                role="option"
                                class="mx-option {i===activeIndex?'active':''} {row.station.id===value?'selected':''}"
                                data-active={i===activeIndex}
                                aria-selected={row.station.id === value}
                                on:mousemove={() => (activeIndex = i)}
                                on:click={() => pick(row.station.id)}
                        >
                            <span class="dot" style={`--dot:${row.color}`}></span>
                            <span>{row.station.name}</span>
                        </div>
                    {/if}
                {/each}
            {/if}
        </div>
    </div>
{/if}

<style>
    .mx-select {
        display: flex;
        align-items: center;
        gap: .5rem;
        min-width: 15rem;
        padding: .4rem .75rem;
        border: 1px solid var(--color-pink-500);
        border-radius: 14px;
        background: var(--color-pink-900);
        cursor: pointer;
        position: relative;
        font-size: 14px;
    }

    .mx-select:focus-visible {
        outline: 2px solid #7aa7ff;
        outline-offset: 2px;
    }

    .mx-select[aria-expanded="true"] {
        border-color: #9aa4ff;
        box-shadow: 0 2px 12px rgba(0, 0, 0, .06);
    }

    .placeholder {
        color: #ffffff;
    }

    .label {
        white-space: nowrap;
        overflow: hidden;
        text-overflow: ellipsis;
    }

    .chev {
        margin-left: auto;
        width: 1rem;
        height: 1rem;
        fill: none;
        stroke: var(--color-pink-100);
        stroke-width: 2;
        opacity: 0.5;
    }

    .dot {
        width: .75rem;
        height: .75rem;
        border-radius: 999px;
        background: var(--dot, #888);
        display: inline-block;
    }

    .mx-popover {
        position: absolute;
        z-index: 30;
        margin-top: .5rem;
        width: max-content;
        min-width: 20rem;
        background: var(--color-pink-900);
        border: 1px solid var(--color-pink-500);
        border-radius: .75rem;
        box-shadow: 0 10px 30px rgba(0, 0, 0, .12);
    }

    .mx-list {
        max-height: 280px;
        overflow: auto;
        padding: .25rem 0;
    }

    .mx-header {
        position: sticky;
        top: 0;
        background: var(--color-pink-900);
        font-size: .8rem;
        font-weight: 700;
        letter-spacing: .01em;
        padding: .5rem .75rem;
        margin: .25rem 0 .25rem 0;
        border-left: .25rem solid var(--line, #000);
        background: var(--line);
    }

    .mx-option {
        display: flex;
        align-items: center;
        gap: .5rem;
        padding: .5rem .75rem;
        cursor: pointer;
    }

    .mx-option.active {
        background: var(--primary);
    }

    .mx-option.selected {
        font-weight: 600;
    }

    .mx-empty {
        padding: 1rem .75rem;
        color: #7a7a86;
    }

    .mx-top-clear{
        cursor:pointer;
        padding: 5px 10px;
        margin-top: 10px;
        background-color: var(--primary);
        border-radius: 14px;
    }

    /* тонкий скролл для Firefox */
    .mx-list{
        scrollbar-width: thin;                 /* тоньше */
        scrollbar-color: #c7cad6 transparent;  /* цвет ползунка/трек */
    }

    /* тонкий скролл для Chromium/WebKit */
    .mx-list::-webkit-scrollbar{
        width: 6px;           /* толщина */
    }
    .mx-list::-webkit-scrollbar-track{
        background: transparent;
    }
    .mx-list::-webkit-scrollbar-thumb{
        background-color: #c7cad6;
        border-radius: 999px;
        border: 2px solid transparent;  /* делает «таблетку» */
        background-clip: padding-box;
    }
    .mx-list:hover::-webkit-scrollbar-thumb{
        background-color: #a9adbc;      /* чуть контрастнее по ховеру */
    }

    /* анимация открытия поповера */
    .mx-popover{
        opacity: 0;
        transform: translateY(10px) scale(.96);
        transform-origin: top center;
        animation: mx-pop-in 200ms cubic-bezier(.16,.84,.24,1) forwards;
        will-change: opacity, transform;
    }

    @keyframes mx-pop-in{
        from{ opacity:0; transform: translateY(10px) scale(.96); }
        to  { opacity:1; transform: translateY(0)   scale(1); }
    }

    /* Мобильная «шторка» — отдельная анимация */
    @media (max-width: 520px){
        .mx-popover{
            transform-origin: bottom center;
            animation: mx-sheet-in 220ms cubic-bezier(.16,.84,.24,1) forwards;
        }
    }
    @keyframes mx-sheet-in{
        from{ opacity:0; transform: translateY(16px); }
        to  { opacity:1; transform: translateY(0); }
    }

    @media (max-width: 520px) {
        .mx-popover {
            position: fixed;
            inset: auto 0 0 0;
            width: auto;
            border-radius: 1rem 1rem 0 0;
        }

        .mx-list {
            max-height: 50vh;
        }
    }
</style>
