<script lang="ts">
	import Checkbox from '$lib/components/ui/checkbox/checkbox.svelte';

	interface Props {
		title: string;
		value: boolean;
		class?: string;
		onChange?: (value: boolean) => void;
	}

	let { title, value = $bindable(), class: className, onChange }: Props = $props();

	function handleClick() {
		const newValue = !value;
		console.log(`${title}: manual toggle from ${value} to ${newValue}`);
		// Сначала обновляем состояние
		value = newValue;
		// Потом вызываем onChange
		onChange?.(newValue);
	}
</script>

<!-- Убираем все автоматические привязки и контролируем клик вручную -->
<label class={['flex items-center gap-2 cursor-pointer', className]} on:click|preventDefault={handleClick}>
	<Checkbox checked={value} />
	<span>{title}</span>
</label>