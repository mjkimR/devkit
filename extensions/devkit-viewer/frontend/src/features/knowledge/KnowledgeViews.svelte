<script lang="ts">
	import { ID_PATTERN, identityResolver, isArtifactPath, isProposalPath } from '../../api/identity';
	import SupportingArtifact from '../document/SupportingArtifact.svelte';
	import { tick, untrack } from 'svelte';
	import { clearRepositoryCache } from '../../api/cache';
	import type { FileSource, RepositoryDataSource, TreeItem } from '../../api/repository';
	import {
		indexDocuments,
		taskProgress,
		renderDocument,
		documentAnchor,
		namespaceOf,
		idIndex,
		type RepositoryDocument
	} from '../../api/documents';
	import KnowledgeSidebar from './KnowledgeSidebar.svelte';
	import BundleHeader from './BundleHeader.svelte';
	import ChapterSection from './ChapterSection.svelte';

	let {
		view,
		source,
		branch,
		theme,
		requestedPath,
		requestedAnchor,
		onOpen,
		diagrams
	}: {
		view: 'proposals' | 'specs';
		theme: string;
		requestedPath: string;
		requestedAnchor: string;
		source: RepositoryDataSource | null;
		branch: string;
		onOpen: (path: string) => void;
		diagrams: (node: HTMLElement) => { destroy: () => void };
	} = $props();

	let documents = $state<RepositoryDocument[]>([]);
	let inventory = $state<TreeItem[]>([]);
	let relationDocuments = $state<RepositoryDocument[]>([]);
	let errors = $state<string[]>([]);
	let loading = $state(false);
	let relationLoading = $state(false);
	let relationReload = $state(0);
	let loadedContext = $state.raw<{ source: RepositoryDataSource; branch: string } | null>(null);
	let query = $state('');
	let status = $state('');
	let priority = $state('');
	let size = $state('');
	let area = $state('');
	let namespace = $state('all');
	let includeCompleted = $state(false);
	let requestError = $state('');
	let activePath = $state('');
	let history = $state<
		{
			path: string;
			anchor: string;
			namespace: string;
			query: string;
			scroll: number;
		}[]
	>([]);
	let artifactFragment = $state('');
	let artifact = $state.raw<{
		path: string;
		parent: string;
		source: FileSource;
		label: string;
		scroll: number;
	} | null>(null);
	$effect(() => {
		source;
		branch;
		artifact = null;
		history = [];
		requestError = '';
		activePath = '';
	});
	let selectedPath = $state('');
	let detailPath = $state('');
	let currentAnchor = $state('');
	let root: HTMLElement;
	let resolvedRequest = '';

	// Proposals and Specs index the checkout; a switch between them keeps the loaded index.
	$effect(() => {
		const repository = source,
			currentBranch = branch;
		relationReload;
		const keep = untrack(
			() =>
				repository && loadedContext?.source === repository && loadedContext.branch === currentBranch
		);
		const controller = new AbortController();
		if (!keep) {
			documents = [];
			relationDocuments = [];
			inventory = [];
			errors = [];
			resolvedRequest = '';
			selectedPath = '';
			detailPath = '';
			currentAnchor = '';
			loadedContext = null;
		}
		loading = Boolean(repository) && !keep;
		relationLoading = Boolean(repository);
		if (repository)
			void indexDocuments(repository, currentBranch, controller.signal)
				.then((result) => {
					if (controller.signal.aborted) return;
					const subjects = keep ? untrack(() => documents) : [];
					relationDocuments = result.documents;
					inventory = result.files ?? [];
					documents = [
						...result.documents.map(
							(doc) => subjects.find((subject) => subject.path === doc.path) ?? doc
						),
						...subjects.filter(
							(subject) => !result.documents.some((doc) => doc.path === subject.path)
						)
					];
					errors = result.errors;
					loading = false;
					relationLoading = false;
					loadedContext = { source: repository, branch: currentBranch };
				})
				.catch((error: unknown) => {
					if (!controller.signal.aborted) {
						errors = [String(error)];
						loadedContext = { source: repository, branch: currentBranch };
						loading = false;
						relationLoading = false;
					}
				});
		return () => controller.abort();
	});
	function reloadRelations() {
		resolvedRequest = '';
		requestError = '';
		if (source) clearRepositoryCache(source);
		relationReload++;
	}

	$effect(() => {
		view;
		query = '';
		status = '';
		priority = '';
		size = '';
		area = '';
		selectedPath = '';
		detailPath = '';
		currentAnchor = '';
	});

	const namespaces = $derived([...new Set(documents.map(namespaceOf))].sort());
	const scoped = $derived(
		documents.filter(
			(d) => namespace === 'all' || namespaceOf(d) === namespace || namespaceOf(d) === 'global'
		)
	);
	const ids = $derived(idIndex(documents));
	const candidates = $derived(
		scoped.filter((d) =>
			view === 'proposals'
				? isProposalPath(d.path)
				: /^specs\/\d{4}-\d{2}\/[^/]+\/spec\.md$/.test(d.path)
		)
	);
	const statuses = $derived(
		[...new Set(candidates.map((d) => String(d.meta.status ?? 'unknown')))].sort()
	);
	const areas = $derived(
		[...new Set(candidates.map((d) => String(d.meta.target_area ?? '')).filter(Boolean))].sort()
	);
	const entries = $derived(
		candidates.filter(
			(d) =>
				(view !== 'specs' || includeCompleted || d.meta.status !== 'completed') &&
				(!status || String(d.meta.status ?? 'unknown') === status) &&
				(!priority || d.meta.priority === priority) &&
				(!size || d.meta.size === size) &&
				(!area || d.meta.target_area === area) &&
				(!query ||
					`${d.title} ${d.meta.id ?? ''} ${d.meta.target_area ?? ''}`
						.toLowerCase()
						.includes(query.toLowerCase()))
		)
	);
	const selected = $derived(entries.find((d) => d.path === selectedPath));
	const bundle = $derived(
		selected
			? documents
					.filter((d) =>
						d.path.startsWith(selected.path.slice(0, selected.path.lastIndexOf('/') + 1))
					)
					.sort((a, b) => {
						const order = [
							'proposal.md',
							'spec.md',
							'target-docs.md',
							'plan.md',
							'tasks.md',
							'reconcile.md'
						];
						const rank = (d: RepositoryDocument) => {
							const i = order.indexOf(d.path.split('/').at(-1)!);
							return i < 0 ? 99 : i;
						};
						return rank(a) - rank(b) || a.path.localeCompare(b.path);
					})
			: []
	);
	const detail = $derived(bundle.find((d) => d.path === detailPath) ?? selected);
	const visibleDocs = $derived(detail ? [detail] : []);
	const rendered = $derived(
		new Map(visibleDocs.map((doc) => [doc.path, renderDocument(doc, documents)]))
	);
	const taskDoc = $derived(bundle.find((d) => d.path.endsWith('/tasks.md')));
	const taskChecks = $derived(taskProgress(taskDoc?.body ?? ''));
	const relations = $derived(
		selected
			? ['related_capabilities', 'related_usecases'].flatMap((key) =>
					Array.isArray(selected.meta[key]) ? selected.meta[key] : []
				)
			: []
	);

	// A request resolves once; a reloaded index retries only a request no document matched yet.
	$effect(() => {
		const path = requestedPath,
			anchor = requestedAnchor,
			currentView = view,
			available = documents;
		if (loading || relationLoading || !loadedContext) return;
		untrack(() => {
			const key = `${currentView}\n${path}\n${anchor}`;
			if (resolvedRequest === key) return;
			const result = identityResolver(available).resolve(path);
			const doc = available.find((d) => d.path === path) ?? result.document;
			if (!doc) {
				if (path) {
					const reason = ID_PATTERN.test(path) ? result.unavailable : 'missing';
					requestError = `${path} — unavailable (${reason === 'missing' && errors.length ? 'index incomplete' : reason})`;
				}
				return;
			}
			requestError = '';
			resolvedRequest = key;
			// An ID request names no directory: match the bundle that holds the resolved document.
			const entry = candidates.find((d) =>
				doc.path.startsWith(d.path.slice(0, d.path.lastIndexOf('/') + 1))
			);
			if (!entry) return;
			if (entry.meta.status === 'completed') includeCompleted = true;
			namespace = 'all';
			status = '';
			query = '';
			priority = '';
			size = '';
			area = '';
			selectedPath = entry.path;
			detailPath = doc.path;
			// Keep the list return and bundle controls visible when opening the entry itself.
			if (!anchor && entry.path === doc.path) {
				activePath = doc.path;
				currentAnchor = documentAnchor(doc.path);
				return;
			}
			// A tab switch before the next tick cancels the jump, so it never resolves in another view.
			void tick().then(() => {
				if (view === currentView) void jump(doc.path, anchor || documentAnchor(doc.path), false);
			});
		});
	});

	function lazyDiagrams(node: HTMLElement) {
		let cleanup: { destroy: () => void } | undefined;
		const observer = new IntersectionObserver(
			(entries) => {
				if (entries.some((e) => e.isIntersecting)) {
					cleanup = diagrams(node);
					observer.disconnect();
				}
			},
			{ root: root?.querySelector('.reading-content'), rootMargin: '200px' }
		);
		observer.observe(node);
		return {
			destroy() {
				observer.disconnect();
				cleanup?.destroy();
			}
		};
	}

	function trackHeading(node: HTMLElement) {
		const observer = new IntersectionObserver(
			(entries) => {
				const visible = entries.filter((e) => e.isIntersecting);
				if (visible.length) currentAnchor = visible[0].target.id;
			},
			{ root: root?.querySelector('.reading-content'), rootMargin: '0px 0px -70% 0px' }
		);
		node.querySelectorAll('[id]').forEach((heading) => observer.observe(heading));
		return {
			destroy() {
				observer.disconnect();
			}
		};
	}

	const findDocument = (path: string) =>
		bundle.find((d) => d.path === path) ?? documents.find((d) => d.path === path);

	async function jump(
		path: string,
		anchor = documentAnchor(path),
		remember = true,
		originPath = activePath
	) {
		if (remember && originPath && originPath !== path)
			history.push({
				path: originPath,
				anchor: currentAnchor.startsWith(documentAnchor(originPath))
					? currentAnchor
					: documentAnchor(originPath),
				namespace,
				query,
				scroll: root?.querySelector('.reading-content')?.scrollTop ?? 0
			});
		requestError = '';
		activePath = path;
		if (!visibleDocs.some((d) => d.path === path)) {
			const target = findDocument(path);
			if (!target) return;
			if (selected && path.startsWith(selected.path.slice(0, selected.path.lastIndexOf('/') + 1)))
				detailPath = path;
			else {
				onOpen(path);
				return;
			}
			await tick();
		}
		const element = root.querySelectorAll<HTMLElement>('[id]');
		const destination = [...element].find((el) => el.id === anchor);
		if (!destination) return;
		destination.scrollIntoView({ block: 'start', behavior: 'instant' });
		currentAnchor = anchor;
	}

	function linkNavigation(node: HTMLElement) {
		node.addEventListener('click', followLink);
		return {
			destroy() {
				node.removeEventListener('click', followLink);
			}
		};
	}

	async function back() {
		const prior = history.pop();
		if (!prior) return;
		namespace = prior.namespace;
		query = prior.query;
		await jump(prior.path, prior.anchor || documentAnchor(prior.path), false);
		await tick();
		const content = root.querySelector('.reading-content');
		if (content) content.scrollTop = prior.scroll;
	}
	function openArtifact(path: string, origin: string, fragment = '') {
		if (!source) return;
		artifactFragment = fragment;
		artifact = {
			path,
			parent: String(documents.find((doc) => doc.path === origin)?.meta.id ?? origin),
			source,
			label: branch,
			scroll: root.querySelector('.reading-content')?.scrollTop ?? 0
		};
	}
	function followLink(event: MouseEvent) {
		if (event.defaultPrevented) return;
		const link = (event.target as Element).closest<HTMLAnchorElement>(
			'a[data-doc-path],a[data-repo-path]'
		);
		if (!link || event.ctrlKey || event.metaKey || event.shiftKey || event.altKey) return;
		event.preventDefault();
		if (link.dataset.repoPath)
			openArtifact(
				link.dataset.repoPath,
				link.dataset.originPath ?? activePath,
				link.dataset.fragment
			);
		else
			void jump(
				link.dataset.docPath!,
				link.getAttribute('href')!.slice(1),
				true,
				link.dataset.originPath ?? activePath
			);
	}

	async function select(doc: RepositoryDocument) {
		selectedPath = doc.path;
		detailPath = '';
		currentAnchor = '';
		await tick();
		const reader = root.querySelector<HTMLElement>('.reading-content');
		if (reader) {
			reader.scrollTop = 0;
			reader.focus({ preventScroll: true });
		}
	}

	async function showList() {
		const entry = root.querySelector<HTMLButtonElement>('.entry[aria-current]');
		selectedPath = '';
		detailPath = '';
		activePath = '';
		history = [];
		await tick();
		entry?.focus();
	}
</script>

<div class="knowledge" bind:this={root}>
	{#if errors.length}
		<details class="index-errors">
			<summary>{errors.length} documents failed to load</summary>
			{#each errors as error}
				<p>{error}</p>
			{/each}
		</details>
	{/if}
	{#if loading}
		<p role="status">Loading documents…</p>
	{:else if !source}
		<p>Connect a repository to browse documents.</p>
	{:else}
		<div class="reading-layout" class:list-only={!selected && !artifact && !requestError}>
			<KnowledgeSidebar
				{view}
				bind:namespace
				{namespaces}
				bind:query
				bind:status
				{statuses}
				bind:priority
				bind:size
				bind:area
				{areas}
				bind:includeCompleted
				{entries}
				{selected}
				onSelect={select}
			/>
			<main class="reading-content" tabindex="-1" use:linkNavigation>
				{#if artifact}<SupportingArtifact
						source={artifact.source}
						{branch}
						path={artifact.path}
						parent={artifact.parent}
						sourceLabel={artifact.label}
						fragment={artifactFragment}
						{documents}
						{diagrams}
						onBack={async () => {
							const scroll = artifact?.scroll ?? 0;
							artifact = null;
							await tick();
							const node = root.querySelector('.reading-content');
							if (node) node.scrollTop = scroll;
						}}
						onOpen={(path, fragment) => {
							if (documents.some((doc) => doc.path === path && !isArtifactPath(path))) {
								artifact = null;
								void jump(path, documentAnchor(path) + (fragment ? '--' + fragment : ''));
							} else if (artifact) {
								artifactFragment = fragment ?? '';
								if (path !== artifact.path) artifact = { ...artifact, path };
							}
						}}
					/>{/if}
				<div class="reader" class:artifact-hidden={Boolean(artifact)}>
					{#if selected}
						<button class="list-back" onclick={showList}
							><svg
								aria-hidden="true"
								width="16"
								height="16"
								viewBox="0 0 24 24"
								stroke="currentColor"
								fill="none"
								stroke-width="1.8"
								stroke-linejoin="round"
								stroke-linecap="round"><path d="m10 5-7 7 7 7 M3 12h18" /></svg
							>
							All {view}</button
						>
					{/if}
					{#if requestError}<p role="status">{requestError}</p>
						<button onclick={() => (requestError = '')}>Back to documents</button><button
							onclick={reloadRelations}>Reload documents</button
						>{/if}
					{#if history.length}<button onclick={back}>Back to previous document</button>{/if}
					{#if selected}
						<BundleHeader
							{selected}
							{bundle}
							{detail}
							{taskChecks}
							{relations}
							{ids}
							{rendered}
							{onOpen}
							onJump={(path, headingId) => jump(path, headingId)}
							onSelectDetail={(path) => {
								detailPath = path;
								currentAnchor = '';
							}}
						/>
					{/if}
					{#each visibleDocs as doc (doc.path)}
						<ChapterSection
							titleInBody={rendered.get(doc.path)?.headings[0]?.level === 1 &&
								rendered.get(doc.path)?.headings[0]?.title === doc.title}
							{doc}
							{source}
							html={rendered.get(doc.path)?.html ?? ''}
							{branch}
							{theme}
							{lazyDiagrams}
							{trackHeading}
							{onOpen}
							documents={relationDocuments}
							files={inventory}
							onSupportingOpen={(path) => openArtifact(path, doc.path)}
							{relationLoading}
							relationErrors={errors}
							onReloadRelations={reloadRelations}
						/>
					{/each}
				</div>
			</main>
		</div>
	{/if}
</div>

<style>
	.artifact-hidden,
	.list-only .reading-content {
		display: none;
	}
	.knowledge {
		display: flex;
		flex-direction: column;
		min-height: 0;
		height: 100%;
		color: var(--text-primary);
		container-type: inline-size;
		overflow-wrap: anywhere;
	}
	.knowledge > p {
		padding: 12px 24px;
		color: var(--text-muted);
	}
	.reading-layout {
		display: grid;
		grid-template-columns: clamp(280px, 27%, 340px) minmax(0, 1fr);
		flex: 1;
		min-height: 0;
		overflow: hidden;
	}
	.reading-layout.list-only {
		grid-template-columns: minmax(0, 1fr);
	}
	.list-only :global(.outline) {
		padding: 16px clamp(16px, 4vw, 56px);
		border: 0;
		background: var(--bg-viewport);
	}
	.reading-content {
		overflow: auto;
		padding: 24px clamp(16px, 3vw, 48px) 80px;
		scroll-behavior: auto;
	}
	.reader {
		max-width: 74ch;
		font-size: 1rem;
		margin: auto;
	}
	.reader > button {
		font: inherit;
		font-size: 13px;
		cursor: pointer;
		color: var(--text-primary);
		background: var(--bg-btn);
		border: 1px solid var(--border-btn);
		border-radius: 6px;
		padding: 8px 12px;
		margin: 0 8px 16px 0;
	}
	.reader > .list-back {
		display: inline-flex;
		align-items: center;
		gap: 6px;
		border: none;
		background: transparent;
		color: var(--text-secondary);
		padding: 8px 0;
	}
	.reader > button:hover {
		text-decoration: underline;
		text-underline-offset: 3px;
	}
	.index-errors {
		overflow: auto;
		max-height: 30%;
		padding: 12px 16px;
		color: var(--danger);
		font-size: 13px;
	}
	.index-errors summary {
		cursor: pointer;
	}
	@container (max-width: 46rem) {
		.reading-layout {
			grid-template-columns: minmax(0, 1fr);
		}
		.reading-layout:not(.list-only) :global(.outline) {
			display: none;
		}
		.reading-content {
			padding: 12px 16px 48px;
		}
	}
</style>
