// The contract index of the frontend suite (CAP-VIEW-repository-viewer section 6.1): the rule-ID tags of Vitest's
// collected tests in the index format of CAP-DOCS-contract-evidence section 4.5. contract-index.ts collects the tree
// through Vitest's Node API, which runs no test body, and writes what this module builds.

/** A collected test as Vitest reports it: its full name, own and inherited tags, mode and `fails` flag. */
export interface CollectedTest {
	fullName: string;
	tags: readonly string[];
	mode: string;
	fails?: boolean;
}

/** A collected test file: its absolute path, whether it holds a focused test, its collection errors and tests. */
export interface CollectedModule {
	moduleId: string;
	containsOnly: boolean;
	errors: readonly string[];
	tests: readonly CollectedTest[];
}

export interface IndexTest {
	node: string;
	counted: boolean;
	reason: 'skip' | 'xfail' | null;
	conditional: false;
}

export interface ContractIndex {
	version: 1;
	collected: number;
	rules: Record<string, IndexTest[]>;
}

export type ContractIndexResult =
	{ ok: true; index: ContractIndex } | { ok: false; message: string };

/** A tag that contains `#` names a rule; other tags are not evidence. */
export function isRuleTag(tag: string): boolean {
	return tag.includes('#');
}

/** The path of `file` relative to the workspace root, with `/` separators. */
export function workspacePath(root: string, file: string): string {
	const base = root.replace(/\\/g, '/').replace(/\/+$/, '');
	const path = file.replace(/\\/g, '/');
	return path.startsWith(`${base}/`) ? path.slice(base.length + 1) : path;
}

function entry(node: string, test: CollectedTest): IndexTest {
	if (test.mode === 'skip' || test.mode === 'todo')
		return { node, counted: false, reason: 'skip', conditional: false };
	if (test.fails) return { node, counted: false, reason: 'xfail', conditional: false };
	return { node, counted: true, reason: null, conditional: false };
}

/**
 * The index of `modules`, or the reason none may be written: a file that failed to collect, or a focused test (a
 * focused test turns its siblings into skipped tests, so the evidence would depend on it).
 */
export function buildContractIndex(
	root: string,
	modules: readonly CollectedModule[]
): ContractIndexResult {
	const failed = modules.filter((module) => module.errors.length > 0);
	if (failed.length > 0) {
		const lines = failed.map(
			(module) => `${workspacePath(root, module.moduleId)}: ${module.errors.join('; ')}`
		);
		return { ok: false, message: `test files failed to collect:\n${lines.join('\n')}` };
	}
	const focused = modules.flatMap((module) =>
		module.containsOnly
			? module.tests
					.filter((test) => test.mode === 'run')
					.map((test) => `${workspacePath(root, module.moduleId)}::${test.fullName}`)
			: []
	);
	if (focused.length > 0) {
		return {
			ok: false,
			message: `focused tests (only) make their siblings skipped; remove only from:\n${focused.join('\n')}`
		};
	}
	const rules: Record<string, IndexTest[]> = {};
	let collected = 0;
	for (const module of modules) {
		for (const test of module.tests) {
			collected += 1;
			const node = `${workspacePath(root, module.moduleId)}::${test.fullName}`;
			for (const tag of new Set(test.tags)) {
				if (isRuleTag(tag)) (rules[tag] ??= []).push(entry(node, test));
			}
		}
	}
	return { ok: true, index: { version: 1, collected, rules } };
}
