import { svelte } from '@sveltejs/vite-plugin-svelte';
import { fileURLToPath } from 'node:url';
import { defineConfig } from 'vitest/config';

// The page devkit viewer serve ships: built into the Python package and committed (viewer-assets).
const outDir = fileURLToPath(new URL('../src/devkit_viewer/static', import.meta.url));

// Every rule-ID tag a frontend test may carry (CAP-VIEW-repository-viewer section 6.1). strictTags stays on, so a test
// with an undeclared or mistyped tag fails its file in every vitest run; `devkit docs evidence` resolves the IDs.
export const CONTRACT_RULES = [
	'CAP-VIEW-repository-viewer#surfaces',
	'CAP-VIEW-repository-viewer#derivation',
	'CAP-VIEW-repository-viewer#supersession-identity',
	'CAP-VIEW-repository-viewer#replacement-scope',
	'CAP-VIEW-repository-viewer#statement-text',
	'CAP-VIEW-repository-viewer#proposed-changes',
	'CAP-VIEW-repository-viewer#loading-and-uncertainty',
	'CAP-VIEW-repository-viewer#freshness',
	'CAP-VIEW-repository-viewer#read-budget',
	'CAP-VIEW-repository-viewer#navigation-and-safety',
	'CAP-VIEW-repository-viewer#identity',
	'CAP-VIEW-repository-viewer#independent-detail',
	'CAP-VIEW-repository-viewer#search',
	'CAP-VIEW-repository-viewer#retirement',
	'CAP-VIEW-repository-viewer#living-spec-status-labels',
	'CAP-VIEW-repository-viewer#direct-targets',
	'CAP-VIEW-repository-viewer#current-context',
	'CAP-VIEW-repository-viewer#uncertainty',
	'CAP-VIEW-repository-viewer#provenance',
	'CAP-VIEW-repository-viewer#source-controls',
	'CAP-VIEW-repository-viewer#supporting-reads',
	'CAP-VIEW-repository-viewer#bytes-and-formats',
	'CAP-VIEW-repository-viewer#image-bounds',
	'CAP-VIEW-repository-viewer#unavailable-files',
	'CAP-VIEW-repository-viewer#index-budget',
	'CAP-VIEW-repository-viewer#delivered-layout',
	'CAP-VIEW-repository-viewer#support-inventory',
	'CAP-VIEW-repository-viewer#support-identity-isolation',
	'CAP-VIEW-repository-viewer#inventory-budget',
	'CAP-VIEW-repository-viewer#archived-formal-documents',
	'CAP-VIEW-repository-viewer#frontend-contract-tags',
	'CAP-VIEW-repository-viewer#declared-contract-tags',
	'CAP-VIEW-repository-viewer#frontend-evidence-source',
	'CAP-VIEW-repository-viewer#no-focused-tests-in-evidence'
];

export default defineConfig({
	plugins: [svelte()],
	base: './',
	build: {
		outDir,
		emptyOutDir: true,
		chunkSizeWarningLimit: 4096,
		rollupOptions: {
			output: {
				// What the page and Mermaid's lazily loaded chunks share (the libraries and Vite's preload helper)
				// gets a chunk of its own, so an edit to the viewer's code rewrites the page's chunk only.
				manualChunks: (id) =>
					/node_modules\/(svelte|dompurify|marked|yaml)\/|vite\/preload-helper/.test(id)
						? 'vendor'
						: undefined
			}
		}
	},
	resolve: { conditions: ['browser'] },
	test: {
		environment: 'jsdom',
		include: ['src/**/*.test.ts'],
		strictTags: true,
		tags: CONTRACT_RULES.map((name) => ({ name }))
	}
});
