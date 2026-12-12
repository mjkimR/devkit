// @vitest-environment node
import { readdirSync, readFileSync } from 'node:fs';
import { join } from 'node:path';
import { fileURLToPath } from 'node:url';
import { expect, it } from 'vitest';
import config, { CONTRACT_RULES } from '../../vite.config';

const SRC = fileURLToPath(new URL('..', import.meta.url));
const RULE_TAG = /'(CAP-[A-Z]+-[a-z0-9-]+#[a-z0-9-]+)'/g;

function testFiles(dir: string): string[] {
	return readdirSync(dir, { withFileTypes: true }).flatMap((entry) =>
		entry.isDirectory()
			? testFiles(join(dir, entry.name))
			: entry.name.endsWith('.test.ts')
				? [join(dir, entry.name)]
				: []
	);
}

it(
	'declares every rule-ID tag the tests write and keeps strictTags on',
	{ tags: ['CAP-VIEW-repository-viewer#declared-contract-tags'] },
	() => {
		const test = (config as { test: { strictTags?: boolean; tags: { name: string }[] } }).test;
		expect(test.strictTags).not.toBe(false);
		expect(test.tags.map((tag) => tag.name)).toEqual(CONTRACT_RULES);
		const written = new Set(
			testFiles(SRC).flatMap((file) =>
				[...readFileSync(file, 'utf8').matchAll(RULE_TAG)].map((match) => match[1])
			)
		);
		const fixture = new Set(['CAP-A-x#first', 'CAP-A-x#second', 'CAP-A-x#nope']);
		expect(
			[...written].filter((tag) => !fixture.has(tag) && !CONTRACT_RULES.includes(tag))
		).toEqual([]);
	}
);
