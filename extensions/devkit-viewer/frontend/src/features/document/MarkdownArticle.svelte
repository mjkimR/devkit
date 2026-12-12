<script lang="ts">
	let {
		html,
		diagramAction
	}: {
		html: string;
		diagramAction?: (node: HTMLElement) => { destroy: () => void };
	} = $props();

	function actionProxy(node: HTMLElement) {
		return diagramAction?.(node);
	}
</script>

<article class="markdown-body" use:actionProxy>
	{@html html}
</article>

<style>
	.markdown-body {
		font-size: 1rem;
		line-height: 1.75;
		color: var(--text-secondary);
		overflow-wrap: anywhere;
		word-break: keep-all;
	}
	.markdown-body :global([id]) {
		scroll-margin-top: 16px;
	}
	.markdown-body :global(:is(h1, h2, h3, h4, h5, h6)) {
		font-weight: 600;
		color: var(--text-primary);
		line-height: 1.35;
		letter-spacing: -0.02em;
		margin: 28px 0 12px;
		text-wrap: balance;
	}
	.markdown-body :global(h1) {
		font-size: 1.75rem;
		margin-top: 20px;
	}
	.markdown-body :global(h2) {
		font-size: 1.375rem;
		margin-top: 36px;
		padding-bottom: 8px;
		border-bottom: 1px solid var(--border-panel);
	}
	.markdown-body :global(h3) {
		font-size: 1.125rem;
	}
	.markdown-body :global(p) {
		margin: 0 0 16px;
		text-wrap: pretty;
	}
	.markdown-body :global(a) {
		color: var(--link);
		text-underline-offset: 3px;
	}
	.markdown-body :global(a.unavailable) {
		color: var(--text-muted);
		text-decoration: line-through dotted;
		cursor: not-allowed;
	}
	.markdown-body :global(:is(ul, ol)) {
		padding-left: 24px;
		margin-bottom: 16px;
	}
	.markdown-body :global(li) {
		margin-bottom: 6px;
	}
	.markdown-body :global(code) {
		font: 0.875em/1.55 var(--mono);
		background: var(--code-bg);
		color: var(--code-color);
		padding: 2px 4px;
		border-radius: 4px;
	}
	.markdown-body :global(pre) {
		background: var(--pre-bg);
		border: 1px solid var(--pre-border);
		border-radius: 8px;
		padding: 16px;
		overflow: auto;
		margin-bottom: 16px;
		line-height: 1.5;
	}
	.markdown-body :global(pre code) {
		background: none;
		color: var(--pre-text);
		padding: 0;
	}
	.markdown-body :global(table) {
		display: block;
		overflow: auto;
		border-collapse: collapse;
		margin-bottom: 20px;
	}
	.markdown-body :global(:is(th, td)) {
		border: 1px solid var(--table-border);
		padding: 8px 12px;
		font-size: 14px;
		line-height: 1.5;
		vertical-align: top;
		min-width: 7ch;
	}
	.markdown-body :global(th) {
		background: var(--th-bg);
		color: var(--th-text);
		font-weight: 600;
	}
	.markdown-body :global(img),
	.markdown-body :global(svg) {
		max-width: 100%;
		height: auto;
	}
	.markdown-body :global(blockquote) {
		border-left: 3px solid var(--border-btn);
		padding-left: 16px;
		margin: 20px 0;
		color: var(--text-muted);
	}
	@media (max-width: 600px) {
		.markdown-body :global(h1) {
			font-size: 1.5rem;
		}
		.markdown-body :global(h2) {
			font-size: 1.25rem;
		}
	}
	/* Mermaid Diagram Container */
	.markdown-body :global(.mermaid-diagram) {
		position: relative;
		display: flex;
		flex-direction: column;
		margin: 24px 0;
		padding: 12px 16px 16px;
		border-radius: 8px;
		background-color: var(--bg-panel);
		border: 1px solid var(--border-panel);
		transition: border-color 0.15s ease;
	}

	.markdown-body :global(.mermaid-diagram:hover) {
		border-color: var(--border-btn);
	}

	.markdown-body :global(.diagram-toolbar) {
		display: flex;
		justify-content: flex-end;
		margin-bottom: 8px;
	}

	.markdown-body :global(.diagram-action-btn) {
		background-color: var(--bg-btn);
		border: 1px solid var(--border-btn);
		color: var(--text-btn);
		padding: 8px 12px;
		border-radius: 5px;
		font-size: 12px;
		font-weight: 500;
		cursor: pointer;
		display: inline-flex;
		align-items: center;
		gap: 4px;
		transition: all 0.15s ease;
	}

	.markdown-body :global(.mermaid-diagram:hover .diagram-action-btn) {
		opacity: 1;
	}

	.markdown-body :global(.diagram-action-btn:hover) {
		background-color: var(--btn-hover-bg);
		color: var(--text-primary);
	}

	.markdown-body :global(.diagram-svg-wrap) {
		display: flex;
		justify-content: center;
		overflow-x: auto;
		width: 100%;
	}

	.markdown-body :global(.diagram-svg-wrap svg) {
		max-width: 100%;
		height: auto;
	}
</style>
