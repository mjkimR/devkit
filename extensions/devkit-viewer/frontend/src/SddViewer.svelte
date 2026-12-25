<script lang="ts">
	import SupportingArtifact from './features/document/SupportingArtifact.svelte';
	import { hasFormalContext, isArtifactPath } from './api/identity';
	import {
		evidenceAnchor,
		unindexedEvidence,
		indexDocuments,
		parseBlob,
		renderDocument,
		documentAnchor,
		type DocumentIndex
	} from './api/documents';
	import { clearRepositoryCache } from './api/cache';
	import { tick, untrack, type Snippet } from 'svelte';

	import KnowledgeViews from './features/knowledge/KnowledgeViews.svelte';
	import HandbookView from './features/knowledge/HandbookView.svelte';
	import RoadmapView from './features/roadmap/RoadmapView.svelte';
	import DashboardView from './features/dashboard/DashboardView.svelte';
	import AreasView from './features/areas/AreasView.svelte';
	import ViewerHeader from './components/shared/ViewerHeader.svelte';
	import NavigationRail from './components/shared/NavigationRail.svelte';
	import FileExplorer from './features/explorer/FileExplorer.svelte';
	import DocumentViewer from './features/document/DocumentViewer.svelte';
	import FullscreenDiagramModal from './features/diagrams/FullscreenDiagramModal.svelte';
	import { createDiagramRenderer } from './features/diagrams/mermaid';
	import { parseFrontmatter, type Frontmatter } from './api/frontmatter';
	import { ThemeState } from './state/theme.svelte';
	import {
		decodeBlobText,
		normalizeTree,
		type TreeItem,
		type RepositoryDataSource,
		type RepositoryInfo
	} from './api/repository';

	let {
		repoId = '',
		branch = 'main',
		theme,
		dataSource,
		picker = undefined
	}: {
		repoId?: string;
		branch?: string;
		/** An explicit theme wins; without it the stored `sdd-theme`, else dark. */
		theme?: string;
		dataSource: RepositoryDataSource;
		picker?: Snippet;
	} = $props();

	const themeState = new ThemeState();

	$effect(() => {
		themeState.sync(theme);
	});

	$effect(() => {
		if (hostEl) {
			hostEl.setAttribute('data-theme', themeState.current);
		}
	});

	// The page opens on the Dashboard; `read` is the Read tab (the release handbook).
	type ViewerView = 'dashboard' | 'files' | 'read' | 'proposals' | 'specs' | 'roadmap' | 'areas';
	let view = $state<ViewerView>('dashboard');
	let currentPath = $state('docs/');

	let treeItems = $state<TreeItem[]>([]);
	/** The folder `treeItems` lists, or null when no list is shown. */
	let listedFolder: string | null = null;
	let currentBlob = $state<{
		path: string;
		content: string;
		frontmatter: Frontmatter | null;
	} | null>(null);
	let loading = $state(false);
	let error = $state<string | null>(null);
	let rawMode = $state(false);
	let fileAnchor = $state('');
	let hostEl: HTMLElement | null = null;
	let generation = 0;
	let repoInfo = $state<RepositoryInfo | null>(null);
	let fullscreenSvg = $state<string | null>(null);

	let fileSupport = $state<{
		path: string;
		parent: string;
		fragment: string;
		scroll?: number;
	} | null>(null);
	let relationIndex = $state<DocumentIndex>({ documents: [], errors: [] });
	let relationLoading = $state(false);
	let relationReload = $state(0);
	const relationSubject = $derived(
		currentBlob ? parseBlob(currentBlob.path, currentBlob.content, 'utf-8') : null
	);
	$effect(() => {
		const repository = source,
			currentBranch = branch,
			subject = relationSubject;
		const wanted =
			view === 'files' &&
			!rawMode &&
			!currentBlob?.path.startsWith('handbook/') &&
			hasFormalContext(subject);
		relationReload;
		const controller = new AbortController();
		relationIndex = { documents: [], errors: [] };
		relationLoading = Boolean(repository && wanted);
		if (repository && wanted)
			void indexDocuments(repository, currentBranch, controller.signal)
				.then((result) => {
					if (!controller.signal.aborted) {
						relationIndex = result;
						relationLoading = false;
					}
				})
				.catch((error: unknown) => {
					if (!controller.signal.aborted) {
						relationIndex = { documents: [], errors: [String(error)] };
						relationLoading = false;
					}
				});
		return () => controller.abort();
	});
	function reloadRelations() {
		if (source) clearRepositoryCache(source);
		relationReload++;
	}

	function openFullscreen(svg: string) {
		fullscreenSvg = svg;
	}

	function closeFullscreen() {
		fullscreenSvg = null;
	}

	const source = $derived(dataSource);

	$effect(() => {
		const repository = source;
		const controller = new AbortController();
		repoInfo = null;
		if (repository) {
			void repository
				.info(controller.signal)
				.then((info) => {
					if (!controller.signal.aborted) repoInfo = info;
				})
				.catch((err: unknown) => {
					if (!controller.signal.aborted)
						error = `Failed to load repository info: ${err instanceof Error ? err.message : err}`;
				});
		}
		return () => controller.abort();
	});

	// The Areas tab's selected area, kept across tabs so Back to area selects it again; the area whose row opened
	// the current Files document names the Back control until the page leaves Files.
	let areaSelection = $state('');
	let areaBack = $state('');
	$effect(() => {
		source;
		areaSelection = '';
		areaBack = '';
	});
	$effect(() => {
		if (view !== 'files') areaBack = '';
	});

	// The document a Dashboard card opens; it applies to its own tab only.
	let knowledgeRequest = $state<{ path: string; anchor: string; view?: string }>({
		path: '',
		anchor: ''
	});
	const requestFor = (current: string) =>
		!knowledgeRequest.view || knowledgeRequest.view === current
			? knowledgeRequest
			: { path: '', anchor: '' };

	let fileSignal: AbortSignal;
	// Only the current request may publish state.
	$effect(() => {
		const path = currentPath;
		const repository = source;
		branch;
		const id = ++generation;
		const controller = new AbortController();
		fileSignal = controller.signal;
		fileSupport = null;
		if (repository && view === 'files') {
			if (path.endsWith('/') || path === '') {
				void loadTree(path, repository, id, controller.signal);
			} else if (!/\.(?:md|markdown)$/i.test(path) || isArtifactPath(path)) {
				currentBlob = null;
				error = null;
				loading = false;
				fileSupport = { path, parent: '', fragment: untrack(() => fileAnchor) };
				const folder = parentFolder(path);
				void listFolder(folder, repository, id, controller.signal).catch((err: unknown) => {
					if (id === generation && !controller.signal.aborted)
						error = `Failed to load tree (${folder}/): ${err instanceof Error ? err.message : err}`;
				});
			} else {
				void loadBlob(path, repository, id, controller.signal);
			}
		}
		return () => controller.abort();
	});

	const parentFolder = (path: string) => path.split('/').slice(0, -1).join('/');

	function clearList() {
		treeItems = [];
		listedFolder = null;
	}

	/** Lists `folder` in the explorer. A failed read clears the list and rejects; a replaced read changes nothing. */
	async function listFolder(
		folder: string,
		repository: RepositoryDataSource,
		id: number,
		signal: AbortSignal
	) {
		try {
			const items = normalizeTree(await repository.tree(folder, signal));
			if (id !== generation || signal.aborted) return;
			treeItems = items;
			listedFolder = folder;
		} catch (err: unknown) {
			if (id === generation && !signal.aborted) clearList();
			throw err;
		}
	}

	async function loadTree(
		path: string,
		repository: RepositoryDataSource,
		id: number,
		signal: AbortSignal
	) {
		loading = true;
		error = null;
		currentBlob = null;
		try {
			await listFolder(path.replace(/\/+$/, ''), repository, id, signal);
		} catch (err: unknown) {
			if (id !== generation || signal.aborted) return;
			error = `Failed to load tree (${path}): ${err instanceof Error ? err.message : err}`;
		} finally {
			if (id === generation) loading = false;
		}
	}

	async function loadBlob(
		path: string,
		repository: RepositoryDataSource,
		id: number,
		signal: AbortSignal
	) {
		loading = true;
		error = null;
		currentBlob = null;
		const folder = parentFolder(path);
		try {
			const data = await repository.blob(path, signal);
			await listFolder(folder, repository, id, signal);
			if (id !== generation || signal.aborted) return;
			const rawContent = decodeBlobText(data.content, data.encoding);
			currentBlob = { path, content: rawContent, frontmatter: parseFrontmatter(rawContent).meta };
		} catch (err: unknown) {
			if (id !== generation || signal.aborted) return;
			if (listedFolder !== folder) clearList();
			error = `Failed to load file (${path}): ${err instanceof Error ? err.message : err}`;
		} finally {
			if (id === generation) loading = false;
		}
	}

	const diagramRenderer = $derived(
		createDiagramRenderer(
			() => themeState.current,
			openFullscreen,
			(msg) => {
				error = msg;
			}
		)
	);

	function navigateTo(path: string, isTree: boolean) {
		fileAnchor = '';
		currentPath = isTree ? (path.endsWith('/') ? path : path + '/') : path;
	}

	function navigateParent() {
		fileAnchor = '';
		const parts = currentPath.replace(/\/+$/, '').split('/');
		if (parts.length > 1) {
			parts.pop();
			currentPath = parts.join('/') + '/';
		} else {
			currentPath = '';
		}
	}

	const renderedFile = $derived(
		relationSubject
			? renderDocument(
					relationSubject,
					[
						relationSubject,
						...relationIndex.documents.filter((doc) => doc.path !== relationSubject.path)
					],
					relationIndex.files
				)
			: null
	);
	async function scrollFileFragment(fragment: string) {
		if (!fragment) return;
		const path = currentPath,
			currentBranch = branch,
			repository = source;
		await tick();
		if (
			view !== 'files' ||
			rawMode ||
			fileSupport ||
			path !== currentPath ||
			currentBranch !== branch ||
			repository !== source ||
			fragment !== fileAnchor
		)
			return;
		const target = [
			...(hostEl?.querySelectorAll<HTMLElement>('.content-viewport [id]') ?? [])
		].find((node) => node.id === fragment || node.id === documentAnchor(path) + '--' + fragment);
		target?.scrollIntoView({ block: 'start', behavior: 'instant' });
	}
	async function followDocument(path: string, fragment = '') {
		const origin = relationSubject;
		const anchor = origin && evidenceAnchor(origin.path, path);
		if (origin && anchor && !relationIndex.files) {
			const signal = fileSignal;
			path = await unindexedEvidence(source, signal, origin, anchor, path);
			if (signal.aborted) return;
		}
		navigateDocument(path, fragment);
	}
	function navigateDocument(path: string, fragment = '') {
		fileAnchor = fragment;
		currentPath = path;
		void scrollFileFragment(fragment);
	}
	$effect(() => {
		renderedFile;
		currentBlob;
		fileAnchor;
		view;
		rawMode;
		if (currentBlob && fileAnchor && view === 'files' && !rawMode)
			void scrollFileFragment(fileAnchor);
	});
	const breadcrumbs = $derived(currentPath ? currentPath.split('/').filter(Boolean) : []);
</script>

<div class="sdd-viewer-root" class:theme-light={themeState.current === 'light'} bind:this={hostEl}>
	<ViewerHeader
		{repoId}
		{repoInfo}
		{branch}
		{view}
		{breadcrumbs}
		{currentPath}
		hasCurrentBlob={Boolean(currentBlob) && !fileSupport}
		bind:rawMode
		theme={themeState.current}
		{picker}
		onnavigate={navigateTo}
		ontoggletheme={() => themeState.toggle()}
	/>

	<div class="viewer-body">
		<NavigationRail bind:view />

		<div class="view-stage">
			{#if view === 'dashboard'}
				<div class="knowledge-host">
					<DashboardView
						{source}
						{branch}
						{repoId}
						onNavigate={(targetView, targetPath) => {
							if (targetPath) currentPath = targetPath;
							if (targetPath && targetView !== 'files')
								knowledgeRequest = { path: targetPath, anchor: '', view: targetView };
							view = targetView;
						}}
					/>
				</div>
			{:else if view === 'roadmap'}
				<div class="knowledge-host">
					<RoadmapView
						{source}
						{branch}
						onOpen={(path) => {
							currentPath = path;
							view = 'files';
						}}
					/>
				</div>
			{:else if view === 'areas'}
				<div class="knowledge-host">
					<AreasView
						{source}
						{branch}
						bind:selected={areaSelection}
						onOpen={(path) => {
							fileAnchor = '';
							currentPath = path;
							areaBack = areaSelection;
							view = 'files';
						}}
					/>
				</div>
			{:else if view === 'read'}
				<div class="knowledge-host read-host">
					{#if source}
						<HandbookView {source} {branch} theme={themeState.current} diagrams={diagramRenderer} />
					{:else}
						<p>Connect a repository to browse documents.</p>
					{/if}
				</div>
			{:else if view !== 'files'}
				<div class="knowledge-host">
					<KnowledgeViews
						{view}
						{source}
						{branch}
						theme={themeState.current}
						requestedPath={requestFor(view).path}
						requestedAnchor={requestFor(view).anchor}
						diagrams={diagramRenderer}
						onOpen={(path) => {
							currentPath = path;
							view = 'files';
						}}
					/>
				</div>
			{/if}

			{#if view === 'files' && areaBack}
				<div class="area-back">
					<button class="nav-btn" onclick={() => (view = 'areas')}>Back to area {areaBack}</button>
				</div>
			{/if}
			<div
				class="viewer-layout"
				class:browsing={!currentBlob && !fileSupport && !loading && !error}
				class:hidden={view !== 'files'}
			>
				<FileExplorer
					{treeItems}
					{currentPath}
					currentBlobPath={currentBlob?.path ?? ''}
					{loading}
					onnavigate={navigateTo}
					onparent={navigateParent}
				/>
				{#if fileSupport}
					<SupportingArtifact
						{source}
						{branch}
						path={fileSupport.path}
						parent={fileSupport.parent}
						fragment={fileSupport.fragment}
						viewerError={error}
						documents={relationIndex.documents}
						diagrams={diagramRenderer}
						onBack={async () => {
							if (fileSupport?.parent) {
								const scroll = fileSupport.scroll ?? 0;
								fileSupport = null;
								await tick();
								const node = hostEl?.querySelector('.content-viewport');
								if (node) node.scrollTop = scroll;
							} else navigateParent();
						}}
						onOpen={(path, fragment) => {
							if (
								relationIndex.documents.some((doc) => doc.path === path && !isArtifactPath(path))
							) {
								fileSupport = null;
								navigateDocument(path, fragment ?? '');
							} else if (fileSupport) {
								fileSupport.path = path;
								fileSupport.fragment = fragment ?? '';
							}
						}}
					/>
				{:else}
					<DocumentViewer
						{currentBlob}
						{source}
						{branch}
						renderedHtml={renderedFile?.html ?? ''}
						firstHeading={renderedFile?.headings[0]}
						onSupportingOpen={(path, fragment) =>
							(fileSupport = {
								path,
								parent: currentBlob?.frontmatter?.id ?? currentPath,
								fragment,
								scroll: hostEl?.querySelector('.content-viewport')?.scrollTop ?? 0
							})}
						{loading}
						{error}
						{rawMode}
						theme={themeState.current}
						diagramAction={diagramRenderer}
						{relationSubject}
						relationDocuments={relationIndex.documents}
						relationFiles={relationIndex.files ?? []}
						{relationLoading}
						relationErrors={relationIndex.errors}
						onRelationOpen={followDocument}
						onReloadRelations={reloadRelations}
					/>
				{/if}
			</div>
		</div>
	</div>

	{#if fullscreenSvg}
		<FullscreenDiagramModal svg={fullscreenSvg} onclose={closeFullscreen} />
	{/if}
</div>

<style>
	*,
	*::before,
	*::after {
		box-sizing: border-box;
	}

	.sdd-viewer-root {
		color-scheme: dark;
		--nav-width: 180px;
		--mono: ui-monospace, 'SFMono-Regular', Consolas, monospace;
		--bg-header: #19191b;
		--border-header: var(--border-panel);
		--bg-sidebar: #171719;
		--border-sidebar: var(--border-panel);
		--bg-viewport: #121214;
		--bg-panel: #1d1d20;
		--border-panel: #353538;
		--text-primary: #f5f5f6;
		--text-secondary: #d6d6da;
		--text-muted: #b2b2b9;
		--text-dim: #a9a9b1;
		--bg-input: var(--bg-viewport);
		--border-input: #535359;
		--bg-btn: var(--bg-panel);
		--border-btn: #45454a;
		--text-btn: var(--text-primary);
		--btn-hover-bg: #333336;
		--tree-hover-bg: #262629;
		--tree-selected-bg: #323236;
		--tree-selected-text: var(--text-primary);
		--code-bg: #2b2b30;
		--code-color: var(--text-primary);
		--pre-bg: var(--bg-sidebar);
		--pre-border: var(--border-panel);
		--pre-text: var(--text-primary);
		--table-border: var(--border-panel);
		--th-bg: var(--bg-sidebar);
		--th-text: var(--text-primary);
		--badge-bg: var(--tree-hover-bg);
		--badge-text: var(--text-secondary);
		--branch-bg: var(--bg-sidebar);
		--branch-text: var(--text-muted);
		--danger: #ffa09a;
		--success: #80d5b0;
		--attention: #efba74;
		--link: #a8ccf3;
		font-size: 14px;
		font-variant-numeric: tabular-nums;
		caret-color: var(--text-primary);

		display: flex;
		flex-direction: column;
		height: 100%;
		width: 100%;
		background-color: var(--bg-viewport);
		color: var(--text-secondary);
		scrollbar-width: thin;
		scrollbar-color: var(--border-btn) transparent;
	}

	.sdd-viewer-root :global(*)::-webkit-scrollbar {
		width: 8px;
		height: 8px;
	}

	.sdd-viewer-root :global(*)::-webkit-scrollbar-track {
		background: transparent;
	}

	.sdd-viewer-root :global(*)::-webkit-scrollbar-thumb {
		background-color: var(--border-btn);
		border-radius: 4px;
	}

	.sdd-viewer-root :global(*)::-webkit-scrollbar-thumb:hover {
		background-color: var(--btn-hover-bg);
	}

	.sdd-viewer-root.theme-light {
		color-scheme: light;
		--bg-header: #fff;
		--bg-sidebar: #f6f6f7;
		--bg-viewport: #fafafa;
		--bg-panel: #fff;
		--border-panel: #e1e1e4;
		--text-primary: #19191b;
		--text-secondary: #39393f;
		--text-muted: #56565e;
		--text-dim: #606068;
		--bg-input: #fff;
		--border-input: #b8b8bf;
		--border-btn: #d2d2d7;
		--btn-hover-bg: #ededf0;
		--tree-hover-bg: #ededf0;
		--tree-selected-bg: #e4e4e8;
		--code-bg: #efeff2;
		--danger: #ab2926;
		--success: #146a4d;
		--attention: #894a0c;
		--link: #285a90;
	}

	.sdd-viewer-root :global(:focus-visible) {
		outline: 2px solid var(--text-primary);
		outline-offset: -2px;
	}
	.sdd-viewer-root :global(::selection) {
		background: var(--text-primary);
		color: var(--bg-panel);
	}
	.sdd-viewer-root :global(a) {
		text-underline-offset: 0.18em;
	}
	.sdd-viewer-root :global(::placeholder) {
		color: var(--text-muted);
		opacity: 1;
	}

	.viewer-body {
		display: flex;
		flex: 1;
		min-height: 0;
		height: 100%;
		overflow: hidden;
	}

	.view-stage {
		flex: 1;
		min-width: 0;
		min-height: 0;
		height: 100%;
		display: flex;
		flex-direction: column;
		overflow: hidden;
	}

	.knowledge-host {
		flex: 1;
		min-height: 0;
		height: 100%;
		display: flex;
		flex-direction: column;
		overflow: hidden;
	}

	.read-host {
		color: var(--text-primary);
	}

	.viewer-layout {
		display: flex;
		flex: 1;
		min-height: 0;
		height: 100%;
		overflow: hidden;
	}

	.area-back {
		padding: 8px 16px;
		border-bottom: 1px solid var(--border-panel);
		background: var(--bg-panel);
	}

	.area-back .nav-btn {
		padding: 6px 12px;
		font: inherit;
		font-size: 12px;
		border: 1px solid var(--border-btn);
		border-radius: 6px;
		background: var(--bg-btn);
		color: var(--text-btn);
		cursor: pointer;
	}

	.area-back .nav-btn:hover {
		background: var(--btn-hover-bg);
	}

	.viewer-layout.hidden {
		display: none;
	}
	@media (max-width: 920px) {
		.viewer-body {
			flex-direction: column;
		}
	}
	@media (max-width: 760px) {
		.viewer-layout {
			flex-direction: column;
		}
		.viewer-layout.browsing :global(.sidebar-explorer) {
			height: 100%;
		}
		.viewer-layout.browsing :global(.content-viewport) {
			display: none;
		}
	}
</style>
