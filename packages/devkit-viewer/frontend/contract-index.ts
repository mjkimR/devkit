// scripts/viewer.sh contract-index [CONFIG]: write the frontend suite's contract index to DEVKIT_CONTRACT_INDEX
// (CAP-VIEW-repository-viewer section 6.1). Vitest's CLI list mode calls no reporter, so the collected tree comes from
// its Node API: collect with staticParse off imports each test file and runs no test body (ADR-vitest-rule-tags).
import { writeFileSync } from 'node:fs';
import { createVitest } from 'vitest/node';
import { buildContractIndex, type CollectedModule } from './src/evidence/contractIndex.ts';

const output = process.env.DEVKIT_CONTRACT_INDEX;
const root = process.env.DEVKIT_WORKSPACE_ROOT;
if (!output || !root) {
	console.error(
		'error: DEVKIT_CONTRACT_INDEX and DEVKIT_WORKSPACE_ROOT must name the index file and workspace'
	);
	process.exit(2);
}

// Vitest resolves a focused test into mode run and its siblings into skip at collection, so focus shows only on the
// file task's containsOnly flag, which the public TestModule type does not declare (probed on Vitest 5.0.5).
function containsOnly(module: object): boolean {
	return (module as { task?: { containsOnly?: boolean } }).task?.containsOnly === true;
}

// An optional Vitest config path replaces vite.config.ts (the writer's own tests collect fixture files with it).
const config = process.argv[2];
const vitest = await createVitest('test', {
	watch: false,
	reporters: [],
	...(config ? { config } : {})
});
let modules: CollectedModule[];
let unhandled: string[];
try {
	const { testModules, unhandledErrors } = await vitest.collect(undefined, { staticParse: false });
	unhandled = unhandledErrors.map((error) => String((error as Error)?.message ?? error));
	modules = testModules.map((module) => ({
		moduleId: module.moduleId,
		containsOnly: containsOnly(module),
		errors: module.errors().map((error) => error.message),
		tests: [...module.children.allTests()].map((test) => ({
			fullName: test.fullName,
			tags: test.tags,
			mode: test.options.mode,
			fails: test.options.fails
		}))
	}));
} finally {
	await vitest.close();
}

if (unhandled.length > 0) {
	console.error(`error: the collection raised unhandled errors:\n${unhandled.join('\n')}`);
	process.exit(1);
}
const result = buildContractIndex(root, modules);
if (!result.ok) {
	console.error(`error: ${result.message}`);
	process.exit(1);
}
writeFileSync(output, `${JSON.stringify(result.index)}\n`, 'utf8');
