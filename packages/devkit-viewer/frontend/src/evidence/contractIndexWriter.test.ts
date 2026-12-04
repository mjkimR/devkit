// @vitest-environment node
// The real writer (contract-index.ts) over fixture test files: Vitest's Node API collects them without running a
// body, and a focused test or a missing index path writes no index.
import { spawnSync } from 'node:child_process';
import { existsSync, mkdtempSync, readFileSync, writeFileSync } from 'node:fs';
import { tmpdir } from 'node:os';
import { join } from 'node:path';
import { fileURLToPath } from 'node:url';
import { describe, expect, it } from 'vitest';

const FRONTEND = fileURLToPath(new URL('../..', import.meta.url));
const SCRIPT = join(FRONTEND, 'contract-index.ts');
const TAGS = ['CAP-A-x#first', 'CAP-A-x#second'];

function fixture(files: Record<string, string>): string {
	const dir = mkdtempSync(join(tmpdir(), 'viewer-contract-index-'));
	for (const [name, text] of Object.entries(files)) writeFileSync(join(dir, name), text);
	writeFileSync(
		join(dir, 'fixture.config.mts'),
		`const { default: base } = await import(${JSON.stringify(join(FRONTEND, 'vite.config.ts'))});
export default { ...base, root: ${JSON.stringify(FRONTEND)}, test: { ...base.test, environment: 'node',
	dir: ${JSON.stringify(dir)}, include: ['*.test.ts'], tags: ${JSON.stringify(TAGS.map((name) => ({ name })))} } };
`
	);
	return dir;
}

function write(dir: string, env: Record<string, string | undefined>) {
	const result = spawnSync(process.execPath, [SCRIPT, join(dir, 'fixture.config.mts')], {
		cwd: FRONTEND,
		encoding: 'utf8',
		env: { ...process.env, CI: '', ...env }
	});
	const index = join(dir, 'index.json');
	return { status: result.status, stderr: result.stderr, index: existsSync(index) ? index : null };
}

describe(
	'the contract index writer',
	{ tags: ['CAP-VIEW-repository-viewer#frontend-evidence-source'], timeout: 60_000 },
	() => {
		it('writes own and inherited rule tags with their modes and runs no test body', () => {
			const dir = fixture({
				'a.test.ts': `import { writeFileSync } from 'node:fs';
import { describe, it } from 'vitest';
const touch = () => writeFileSync(${JSON.stringify('BODY')}, 'ran');
describe('outer', { tags: ['CAP-A-x#first'] }, () => {
	it('runs', { tags: ['CAP-A-x#second'] }, touch);
	it.skip('skipped', touch);
	it.todo('todo');
	it.fails('failing', touch);
});
it('untagged', touch);
`
			});
			const result = write(dir, {
				DEVKIT_CONTRACT_INDEX: join(dir, 'index.json'),
				DEVKIT_WORKSPACE_ROOT: dir
			});
			expect(result.status, result.stderr).toBe(0);
			expect(existsSync(join(FRONTEND, 'BODY'))).toBe(false);
			const index = JSON.parse(readFileSync(result.index!, 'utf8'));
			const entry = (name: string, counted: boolean, reason: string | null) => ({
				node: `a.test.ts::outer > ${name}`,
				counted,
				reason,
				conditional: false
			});
			expect(index).toEqual({
				version: 1,
				collected: 5,
				rules: {
					'CAP-A-x#first': [
						entry('runs', true, null),
						entry('skipped', false, 'skip'),
						entry('todo', false, 'skip'),
						entry('failing', false, 'xfail')
					],
					'CAP-A-x#second': [entry('runs', true, null)]
				}
			});
		});

		it('exits 2 without the index path', () => {
			const dir = fixture({ 'a.test.ts': `import { it } from 'vitest';\nit('a', () => {});\n` });
			expect(write(dir, { DEVKIT_CONTRACT_INDEX: undefined }).status).toBe(2);
		});
	}
);

it.each([
	['it.only', `it.only('focused', () => {});\nit('sibling', () => {});`, 'a.test.ts::focused'],
	[
		'describe.only',
		`describe.only('block', () => { it('focused', () => {}); });\nit('sibling', () => {});`,
		'a.test.ts::block > focused'
	]
])(
	'refuses a focused test written with %s, naming it and writing no index',
	{ tags: ['CAP-VIEW-repository-viewer#no-focused-tests-in-evidence'], timeout: 60_000 },
	(_form, body, node) => {
		const dir = fixture({ 'a.test.ts': `import { describe, it } from 'vitest';\n${body}\n` });
		const result = write(dir, {
			DEVKIT_CONTRACT_INDEX: join(dir, 'index.json'),
			DEVKIT_WORKSPACE_ROOT: dir
		});
		expect(result.status).toBe(1);
		expect(result.stderr).toContain(node);
		expect(result.stderr).not.toContain('::sibling');
		expect(result.index).toBeNull();
	}
);
