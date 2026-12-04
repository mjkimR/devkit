import { describe, expect, it } from 'vitest';
import { buildContractIndex, type CollectedModule } from './contractIndex';

const ROOT = '/work/repo';
const FILE = '/work/repo/packages/web/src/a.test.ts';

function module(
	tests: CollectedModule['tests'],
	extra: Partial<CollectedModule> = {}
): CollectedModule {
	return { moduleId: FILE, containsOnly: false, errors: [], tests, ...extra };
}

describe(
	'frontend contract index',
	{ tags: ['CAP-VIEW-repository-viewer#frontend-evidence-source'] },
	() => {
		it(
			'lists each rule-ID tag, own or inherited, with the workspace-relative node',
			{ tags: ['CAP-VIEW-repository-viewer#frontend-contract-tags'] },
			() => {
				const result = buildContractIndex(ROOT, [
					module([
						{
							fullName: 'outer > inner',
							tags: ['CAP-A-x#first', 'CAP-A-x#second', 'slow'],
							mode: 'run'
						},
						{ fullName: 'outer > plain', tags: ['slow'], mode: 'run' }
					])
				]);
				expect(result).toEqual({
					ok: true,
					index: {
						version: 1,
						collected: 2,
						rules: {
							'CAP-A-x#first': [
								{
									node: 'packages/web/src/a.test.ts::outer > inner',
									counted: true,
									reason: null,
									conditional: false
								}
							],
							'CAP-A-x#second': [
								{
									node: 'packages/web/src/a.test.ts::outer > inner',
									counted: true,
									reason: null,
									conditional: false
								}
							]
						}
					}
				});
			}
		);

		it('maps skip and todo to skip and fails to xfail, never conditional', () => {
			const result = buildContractIndex(ROOT, [
				module([
					{ fullName: 'skipped', tags: ['CAP-A-x#first'], mode: 'skip' },
					{ fullName: 'todo', tags: ['CAP-A-x#first'], mode: 'todo' },
					{ fullName: 'failing', tags: ['CAP-A-x#first'], mode: 'run', fails: true }
				])
			]);
			expect(result.ok && result.index.rules['CAP-A-x#first']).toEqual([
				{
					node: 'packages/web/src/a.test.ts::skipped',
					counted: false,
					reason: 'skip',
					conditional: false
				},
				{
					node: 'packages/web/src/a.test.ts::todo',
					counted: false,
					reason: 'skip',
					conditional: false
				},
				{
					node: 'packages/web/src/a.test.ts::failing',
					counted: false,
					reason: 'xfail',
					conditional: false
				}
			]);
		});

		it('writes nothing when a test file failed to collect', () => {
			const result = buildContractIndex(ROOT, [
				module([], { errors: ['The tag "CAP-A-x#nope" is not defined in the configuration.'] })
			]);
			expect(result).toEqual({
				ok: false,
				message:
					'test files failed to collect:\npackages/web/src/a.test.ts: The tag "CAP-A-x#nope" is not defined in the configuration.'
			});
		});
	}
);

it(
	'refuses a focused test and names it, so focus never turns siblings into excluded evidence',
	{ tags: ['CAP-VIEW-repository-viewer#no-focused-tests-in-evidence'] },
	() => {
		const result = buildContractIndex(ROOT, [
			module(
				[
					{ fullName: 'focused', tags: ['CAP-A-x#first'], mode: 'run' },
					{ fullName: 'sibling', tags: ['CAP-A-x#first'], mode: 'skip' }
				],
				{ containsOnly: true }
			)
		]);
		expect(result.ok).toBe(false);
		expect(!result.ok && result.message).toContain('packages/web/src/a.test.ts::focused');
		expect(!result.ok && result.message).not.toContain('::sibling');
	}
);
