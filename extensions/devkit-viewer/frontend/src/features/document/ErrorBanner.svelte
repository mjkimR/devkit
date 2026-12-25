<script lang="ts">
	import type { Snippet } from 'svelte';

	// [SHARED: ErrorBanner topic=viewer kind=component summary="Show an error message, or richer error content, as an alert"]
	// [USE_WHEN: "showing a failed read in a view"]
	// [NOT_WHEN: "showing an empty result, or a notice that is no error"]
	let {
		message,
		children
	}: { message: string; children?: undefined } | { message?: undefined; children: Snippet } =
		$props();
</script>

<div class="error-banner" role="alert">
	{#if children}{@render children()}{:else}<span>{message}</span>{/if}
</div>

<style>
	.error-banner {
		padding: 12px 16px;
		border: 1px solid var(--danger);
		border-radius: 6px;
		color: var(--danger);
		font-size: 14px;
		margin-bottom: 20px;
		overflow-wrap: anywhere;
	}
</style>
