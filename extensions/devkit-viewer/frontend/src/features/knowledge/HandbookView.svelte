<script lang="ts">
	import MarkdownArticle from '../document/MarkdownArticle.svelte';
	import { tick } from 'svelte';
	import type { RepositoryDataSource } from '../../api/repository';
	import type { RenderedDocument, RepositoryDocument } from '../../api/documents';
	import {
		HOME_PAGE,
		MANIFEST_PATH,
		fragmentTarget,
		initialLanguage,
		loadManifest,
		loadPage,
		loadVersion,
		pagePath,
		rememberLanguage,
		renderHandbookPage,
		staleness,
		type HandbookManifest
	} from '../../api/handbook';

	let {
		source,
		branch,
		theme,
		diagrams
	}: {
		source: RepositoryDataSource;
		branch: string;
		theme: string;
		diagrams: (node: HTMLElement) => { destroy: () => void };
	} = $props();

	type State =
		| { kind: 'loading' }
		| { kind: 'absent' }
		| { kind: 'error'; message: string }
		| { kind: 'ready'; manifest: HandbookManifest };
	let manifestState = $state.raw<State>({ kind: 'loading' });
	let version = $state<string | null>(null);
	let lang = $state('en');
	let page = $state(HOME_PAGE);
	let pending = '';
	let doc = $state.raw<RepositoryDocument | null>(null);
	let pageError = $state('');
	let pageLoading = $state(false);
	let content: HTMLElement | undefined = $state();

	const message = (error: unknown) => (error instanceof Error ? error.message : String(error));

	// The manifest decides the mode; VERSION is read only when it exists.
	$effect(() => {
		const repository = source;
		branch;
		const controller = new AbortController();
		manifestState = { kind: 'loading' };
		version = null;
		doc = null;
		void loadManifest(repository, controller.signal)
			.then((manifest) => {
				if (controller.signal.aborted) return;
				if (!manifest) {
					manifestState = { kind: 'absent' };
					return;
				}
				lang = initialLanguage(manifest.langs);
				page = HOME_PAGE;
				manifestState = { kind: 'ready', manifest };
				void loadVersion(repository, controller.signal).then((value) => {
					if (!controller.signal.aborted) version = value;
				});
			})
			.catch((error: unknown) => {
				if (!controller.signal.aborted) manifestState = { kind: 'error', message: message(error) };
			});
		return () => controller.abort();
	});

	const ready = $derived(manifestState.kind === 'ready');
	$effect(() => {
		const repository = source,
			currentLang = lang,
			currentPage = page;
		if (!ready) return;
		const controller = new AbortController();
		pageLoading = true;
		pageError = '';
		void loadPage(repository, currentLang, currentPage, controller.signal)
			.then(async (result) => {
				if (controller.signal.aborted) return;
				doc = result;
				pageLoading = false;
				await tick();
				if (controller.signal.aborted) return;
				const fragment = pending;
				pending = '';
				const target = content && fragmentTarget(content, fragment);
				if (target) target.scrollIntoView({ block: 'start', behavior: 'instant' });
				else content?.scrollTo?.({ top: 0 });
			})
			.catch((error: unknown) => {
				if (controller.signal.aborted) return;
				doc = null;
				pageLoading = false;
				pageError = `Failed to load ${pagePath(currentLang, currentPage)}: ${message(error)}`;
			});
		return () => controller.abort();
	});

	const rendered = $derived<RenderedDocument | null>(doc ? renderHandbookPage(doc, lang) : null);
	const subheadings = $derived(rendered?.headings.filter((h) => h.level > 1 && h.level <= 3) ?? []);
	const noteState = $derived(
		manifestState.kind === 'ready' ? staleness(manifestState.manifest.tag, version) : 'absent'
	);

	function open(target: string, fragment = '') {
		if (target === page && doc) {
			const element = content && fragmentTarget(content, fragment);
			element?.scrollIntoView({ block: 'start', behavior: 'instant' });
			return;
		}
		pending = fragment;
		page = target;
	}

	function switchLanguage(next: string) {
		rememberLanguage(next);
		lang = next;
	}

	function handbookLinks(node: HTMLElement) {
		node.addEventListener('click', followLink);
		return { destroy: () => node.removeEventListener('click', followLink) };
	}
	function followLink(event: MouseEvent) {
		const link = (event.target as Element).closest<HTMLAnchorElement>('a');
		if (!link || event.ctrlKey || event.metaKey || event.shiftKey || event.altKey) return;
		if (link.classList.contains('unavailable')) {
			event.preventDefault();
			return;
		}
		if (link.dataset.handbookPage === undefined) return;
		event.preventDefault();
		open(link.dataset.handbookPage, link.dataset.fragment ?? '');
	}
</script>

{#if manifestState.kind === 'loading'}
	<p role="status">Loading handbook…</p>
{:else if manifestState.kind !== 'ready'}
	<div class="handbook-missing">
		{#if manifestState.kind === 'absent'}
			<p class="handbook-absent">This repository has no <code>{MANIFEST_PATH}</code>.</p>
		{:else}
			<p class="handbook-error">Failed to read the handbook: {manifestState.message}</p>
		{/if}
	</div>
{:else}
	<div class="reading-layout">
		<aside class="outline" aria-label="Handbook contents">
			<h2>Handbook</h2>
			{#if manifestState.manifest.langs.length > 1}
				<div class="filters">
					<label>
						Language
						<select
							aria-label="Language"
							value={lang}
							onchange={(e) => switchLanguage((e.currentTarget as HTMLSelectElement).value)}
						>
							{#each manifestState.manifest.langs as option}
								<option value={option}>{option}</option>
							{/each}
						</select>
					</label>
				</div>
			{/if}
			<button
				aria-current={page === HOME_PAGE ? 'page' : undefined}
				onclick={() => open(HOME_PAGE)}
			>
				Handbook home
			</button>
			{#each subheadings as heading}
				<button
					class="subheading"
					style:padding-left={`${heading.level * 8}px`}
					onclick={() => open(page, heading.id)}
				>
					{heading.title}
				</button>
			{/each}
		</aside>
		<main class="reading-content handbook-content" bind:this={content}>
			<header class="handbook-header" data-staleness={noteState}>
				<p>
					{#if noteState === 'ahead'}
						Snapshot prepared for the upcoming release <code>{manifestState.manifest.tag}</code>
					{:else}
						Snapshot of <code>{manifestState.manifest.tag}</code>
					{/if}
					{#if manifestState.manifest.generated}
						· generated {manifestState.manifest.generated}
					{/if}
				</p>
				{#if noteState === 'behind'}
					<p class="handbook-note" role="note">
						This handbook describes <code>{manifestState.manifest.tag}</code>; this repository is at
						<code>{version}</code>. Files shows the current contracts under <code>docs/</code>.
					</p>
				{/if}
			</header>
			{#if pageLoading}
				<p role="status">Loading {pagePath(lang, page)}…</p>
			{:else if pageError}
				<p class="handbook-error">{pageError}</p>
				<button onclick={() => open(HOME_PAGE)}>Handbook home</button>
			{:else if doc && rendered}
				{#key `${doc.path}-${branch}-${theme}-${doc.raw}`}
					<div class="handbook-page" {lang} use:handbookLinks>
						<MarkdownArticle html={rendered.html} diagramAction={diagrams} />
					</div>
				{/key}
			{/if}
		</main>
	</div>
{/if}

<style>
	.reading-layout {
		display: grid;
		grid-template-columns: clamp(216px, 23%, 288px) minmax(0, 1fr);
		flex: 1;
		min-height: 0;
		height: 100%;
		overflow: hidden;
	}
	.reading-content {
		overflow-y: auto;
		padding: 28px clamp(16px, 4vw, 64px) 80px;
		font-size: 1rem;
		background: var(--bg-panel);
	}
	.outline {
		overflow: auto;
		padding: 20px 16px;
		border-right: 1px solid var(--border-panel);
	}
	h2 {
		font-size: 18px;
		font-weight: 600;
		letter-spacing: -0.02em;
		margin: 0 0 16px;
	}
	.filters {
		padding-bottom: 16px;
		border-bottom: 1px solid var(--border-panel);
		margin-bottom: 12px;
	}
	label {
		display: flex;
		align-items: center;
		gap: 12px;
		font-size: 13px;
		color: var(--text-secondary);
	}
	select {
		flex: 1;
		min-width: 0;
		padding: 6px 8px;
		min-height: 36px;
		font: inherit;
		color: var(--text-primary);
		border: 1px solid var(--border-input);
		background: var(--bg-input);
		border-radius: 6px;
		cursor: pointer;
	}
	button {
		cursor: pointer;
		font: inherit;
		font-size: 14px;
		color: var(--text-primary);
		border: 1px solid var(--border-panel);
		border-radius: 6px;
		background: var(--bg-panel);
		padding: 8px 12px;
		text-align: left;
		line-height: 1.45;
		overflow-wrap: anywhere;
	}
	.outline > button {
		display: block;
		width: 100%;
		border: 0;
		margin: 2px 0;
		background: transparent;
	}
	.subheading {
		font-size: 13px;
		color: var(--text-secondary);
	}
	.outline > button[aria-current] {
		background: var(--tree-selected-bg);
		color: var(--tree-selected-text);
		font-weight: 600;
	}
	.outline > button:hover,
	button:hover {
		background: var(--tree-hover-bg);
		color: var(--text-primary);
	}
	.handbook-missing,
	p[role='status'] {
		max-width: 640px;
		margin: 40px auto;
		padding: 0 16px;
		text-align: center;
		color: var(--text-secondary);
		overflow-wrap: anywhere;
	}
	.handbook-header {
		max-width: 74ch;
		margin: 0 auto 24px;
		padding-bottom: 16px;
		border-bottom: 1px solid var(--border-panel);
		color: var(--text-muted);
		overflow-wrap: anywhere;
	}
	.handbook-header p {
		font-size: 13px;
		line-height: 1.5;
		margin: 0;
	}
	.handbook-header .handbook-note {
		margin-top: 12px;
		color: var(--text-secondary);
	}
	.handbook-error {
		color: var(--danger);
		overflow-wrap: anywhere;
	}
	.handbook-page {
		max-width: 74ch;
		margin: auto;
	}
	@media (max-width: 760px) {
		.reading-layout {
			grid-template-columns: minmax(0, 1fr);
			grid-template-rows: min(30%, 164px) minmax(0, 1fr);
		}
		.outline {
			padding: 12px 16px;
			border: 0;
			border-bottom: 1px solid var(--border-panel);
		}
		h2 {
			display: inline-block;
			margin: 4px 0 12px;
		}
		.filters {
			float: right;
			margin: 0;
			padding: 0;
			border: 0;
		}
		.outline > button {
			clear: both;
		}
		.reading-content {
			padding: 16px 16px 48px;
		}
		.handbook-header {
			margin-bottom: 16px;
			padding-bottom: 12px;
		}
	}
</style>
