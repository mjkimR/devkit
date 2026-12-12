<script lang="ts">
	const paths = {
		layers: 'M2 7 12 2l10 5-10 5L2 7Zm0 5 10 5 10-5M2 17l10 5 10-5',
		dashboard: 'M3 3h7v9H3zM14 3h7v5h-7zM3 16h7v5H3zM14 12h7v9h-7z',
		read: 'M12 6c-3-2-6-2-10-1v14c4-1 7-1 10 1 3-2 6-2 10-1V5c-4-1-7-1-10 1Zm0 0v14',
		proposals: 'M9 17c0-4-4-4-4-9a7 7 0 0 1 14 0c0 5-4 5-4 9H9Zm1 4h4',
		specs:
			'M9 5H6a1 1 0 0 0-1 1v14a1 1 0 0 0 1 1h12a1 1 0 0 0 1-1V6a1 1 0 0 0-1-1h-3M9 3h6v4H9zM9 14l2 2 4-5',
		roadmap: 'M3 5l6-2 6 2 6-2v16l-6 2-6-2-6 2V5Zm6-2v16m6-14v16',
		areas: 'M12 2l9 5v10l-9 5-9-5V7l9-5ZM3 7l9 5 9-5M12 12v10',
		files: 'M2 6a2 2 0 0 1 2-2h5l3 3h8a2 2 0 0 1 2 2v9a2 2 0 0 1-2 2H4a2 2 0 0 1-2-2V6Z',
		branch:
			'M6 3v12m3 3a3 3 0 1 1-6 0 3 3 0 1 1 6 0Zm12-12a3 3 0 1 1-6 0 3 3 0 1 1 6 0ZM9 18c5 0 9-3 9-9',
		sun: 'M16 12a4 4 0 1 1-8 0 4 4 0 1 1 8 0ZM12 2v2m0 16v2M2 12h2m16 0h2M5 5l1.5 1.5m11 11L19 19M5 19l1.5-1.5m11-11L19 5',
		moon: 'M20.8 14a9 9 0 0 1-10.8-10.8A9 9 0 1 0 20.8 14Z',
		repository: 'M5 18V5a3 3 0 0 1 3-3h11v14H8a3 3 0 0 0 0 6h11v-6M9 6v6',
		chevron: 'm6 9 6 6 6-6'
	};
	let { name, size = 18 }: { name: keyof typeof paths; size?: number } = $props();
</script>

<svg
	aria-hidden="true"
	width={size}
	height={size}
	viewBox="0 0 24 24"
	fill="none"
	stroke="currentColor"
	stroke-width="1.75"
	stroke-linejoin="round"
	stroke-linecap="round"><path d={paths[name]} /></svg
>

<style>
	svg {
		flex: none;
	}
</style>
