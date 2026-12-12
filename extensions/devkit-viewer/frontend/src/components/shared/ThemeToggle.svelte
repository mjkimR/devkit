<script lang="ts">
	import Icon from './Icon.svelte';
	let { theme = 'dark', ontoggle }: { theme: 'dark' | 'light'; ontoggle: () => void } = $props();
	const label = $derived(theme === 'dark' ? 'Switch to light mode' : 'Switch to dark mode');
</script>

<button class="theme-toggle-btn" aria-label={label} title={label} onclick={ontoggle}>
	<Icon name={theme === 'dark' ? 'sun' : 'moon'} />
</button>

<style>
	button {
		display: grid;
		place-items: center;
		width: 40px;
		height: 40px;
		border-radius: 8px;
		border: 0;
		cursor: pointer;
		background: transparent;
		color: var(--text-secondary);
	}
	button:hover {
		background: var(--btn-hover-bg);
		color: var(--text-primary);
	}
</style>
