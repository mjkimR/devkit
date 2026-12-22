<script lang="ts">
	let { message }: { message: string } = $props();
</script>

<div class="error-banner" role="alert">
	<span>{message}</span>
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
