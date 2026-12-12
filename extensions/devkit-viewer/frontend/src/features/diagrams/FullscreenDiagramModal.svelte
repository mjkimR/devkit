<script lang="ts">
	import DOMPurify from 'dompurify';
	import { onMount } from 'svelte';

	let { svg, onclose }: { svg: string; onclose: () => void } = $props();

	let dialog: HTMLDialogElement;
	let zoomLevel = $state(1);
	const sanitized = $derived(
		DOMPurify.sanitize(svg, {
			USE_PROFILES: { svg: true, svgFilters: true }
		})
	);

	onMount(() => dialog.showModal());

	function changeZoom(delta: number) {
		zoomLevel = Math.max(0.3, Math.min(4, +(zoomLevel + delta).toFixed(2)));
	}

	function handleWheel(e: WheelEvent) {
		if (e.ctrlKey || e.metaKey) {
			e.preventDefault();
			changeZoom(e.deltaY < 0 ? 0.15 : -0.15);
		}
	}
</script>

<dialog
	bind:this={dialog}
	aria-label="Diagram Fullscreen View"
	{onclose}
	onpointerdown={(e) => {
		if (e.target === dialog) dialog.close();
	}}
>
	<div class="diagram-modal-window">
		<header class="modal-header">
			<strong>Mermaid Diagram</strong>
			<div class="modal-controls">
				<button
					onclick={() => changeZoom(-0.2)}
					disabled={zoomLevel <= 0.3}
					aria-label="Zoom out"
					title="Zoom out (Ctrl + wheel down)"
				>
					<svg width="16" height="16" viewBox="0 0 16 16" aria-hidden="true"
						><path d="M2 8h12" /></svg
					>
				</button>
				<output class="zoom-indicator" aria-label="Zoom level"
					>{Math.round(zoomLevel * 100)}%</output
				>
				<button
					onclick={() => changeZoom(0.2)}
					disabled={zoomLevel >= 4}
					aria-label="Zoom in"
					title="Zoom in (Ctrl + wheel up)"
				>
					<svg width="16" height="16" viewBox="0 0 16 16" aria-hidden="true"
						><path d="M2 8h12M8 2v12" /></svg
					>
				</button>
				<button onclick={() => (zoomLevel = 1)} title="Reset zoom (100%)">Reset</button>
			</div>
			<button class="close-btn" onclick={() => dialog.close()} title="Close (ESC)">
				<svg width="16" height="16" viewBox="0 0 16 16" aria-hidden="true"
					><path d="M3 3l10 10M13 3 3 13" /></svg
				>
				Close
			</button>
		</header>
		<div class="modal-content" onwheel={handleWheel}>
			<div class="modal-svg-canvas" style:width={`${zoomLevel * 100}%`} style:--zoom={zoomLevel}>
				{@html sanitized}
			</div>
		</div>
	</div>
</dialog>

<style>
	dialog {
		max-width: none;
		max-height: none;
		width: 100%;
		height: 100%;
		box-sizing: border-box;
		padding: 16px;
		background: transparent;
		color: var(--text-primary);
		border: 0;
	}
	dialog::backdrop {
		background: rgb(0 0 0 / 65%);
	}
	.diagram-modal-window {
		display: flex;
		flex-direction: column;
		box-sizing: border-box;
		height: 100%;
		background: var(--bg-panel);
		border: 1px solid var(--border-header);
		border-radius: 10px;
		overflow: hidden;
	}
	.modal-header {
		display: grid;
		grid-template-columns: 1fr auto auto;
		align-items: center;
		gap: 12px;
		padding: 10px 16px;
		background: var(--bg-header);
		border-bottom: 1px solid var(--border-header);
	}
	.modal-controls {
		display: flex;
		align-items: center;
		gap: 6px;
	}
	button {
		display: inline-flex;
		gap: 6px;
		align-items: center;
		justify-content: center;
		min-width: 40px;
		min-height: 40px;
		padding: 0 10px;
		color: var(--text-btn);
		font: inherit;
		font-size: 13px;
		font-weight: 500;
		background: var(--bg-btn);
		border: 1px solid var(--border-btn);
		border-radius: 6px;
		cursor: pointer;
	}
	button:hover:enabled {
		background: var(--btn-hover-bg);
	}
	button:disabled {
		cursor: default;
		color: var(--text-dim);
		background: var(--bg-sidebar);
	}
	button svg {
		stroke: currentColor;
		stroke-width: 1.6;
		stroke-linecap: round;
	}
	.zoom-indicator {
		font-size: 13px;
		min-width: 48px;
		text-align: center;
	}
	.modal-content {
		flex: 1;
		overflow: auto;
		padding: 20px;
		display: flex;
		overscroll-behavior: contain;
	}
	/* Auto margins center small diagrams and collapse on overflow so the origin stays reachable. */
	.modal-svg-canvas {
		margin: auto;
		flex: none;
	}
	.modal-svg-canvas :global(svg) {
		display: block;
		/* Mermaid supplies a natural max-width. Scale both it and the available space. */
		margin-inline: auto;
		width: 100%;
		zoom: var(--zoom);
		height: auto !important;
	}
	@media (max-width: 600px) {
		dialog {
			padding: 8px;
		}
		.modal-header {
			grid-template-columns: 1fr auto;
			gap: 8px;
			padding: 8px 12px;
		}
		.close-btn {
			grid-column: 2;
			grid-row: 1;
		}
		.modal-controls {
			grid-column: 1/-1;
			justify-content: center;
		}
		.modal-content {
			padding: 12px;
		}
	}
</style>
