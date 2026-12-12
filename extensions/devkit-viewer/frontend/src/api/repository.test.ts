import { afterEach, describe, expect, it, vi } from 'vitest';
import { AreaRequestError, httpDataSource, normalizeTree } from './repository';

describe('normalizeTree', () => {
	it('keeps the server item types and lists directories before files by name', () => {
		const items = normalizeTree({
			items: [
				{ name: 'b.md', path: 'docs/b.md', type: 'blob' },
				{ name: 'z', path: 'docs/z', type: 'tree' },
				{ name: 'a.md', path: 'docs/a.md', type: 'blob' },
				{ name: 'c', path: 'docs/c', type: 'tree' }
			]
		});
		expect(items.map((item) => [item.name, item.type])).toEqual([
			['c', 'tree'],
			['z', 'tree'],
			['a.md', 'blob'],
			['b.md', 'blob']
		]);
	});

	it('accepts a single item and an empty response', () => {
		expect(normalizeTree({ items: [{ name: 'x', path: 'x', type: 'blob' }] })).toHaveLength(1);
		expect(normalizeTree({})).toEqual([]);
	});
});

describe('httpDataSource area members', () => {
	afterEach(() => vi.unstubAllGlobals());

	function answering(status: number, body: string) {
		const fetch = vi.fn(
			async (_url: string, _init: RequestInit) =>
				new Response(body, { status, statusText: status === 200 ? 'OK' : 'Error' })
		);
		vi.stubGlobal('fetch', fetch);
		return fetch;
	}

	it('requests the area list and resolves the answer', async () => {
		const fetch = answering(200, '{"areas": ["docs", "viewer"]}');
		const signal = new AbortController().signal;
		await expect(httpDataSource('/api/repos/r/').areas(signal)).resolves.toEqual({
			areas: ['docs', 'viewer']
		});
		expect(fetch).toHaveBeenCalledWith('/api/repos/r/areas', { signal });
	});

	it('requests one area by its encoded name and resolves the answer', async () => {
		const fetch = answering(200, '{"area": "a b&c", "summary": {"caps": 0}, "unknown": 1}');
		const signal = new AbortController().signal;
		const answer = await httpDataSource('/api/repos/r').area('a b&c', signal);
		expect(answer.area).toBe('a b&c');
		expect(fetch.mock.calls[0][0]).toBe('/api/repos/r/area?name=a+b%26c');
	});

	it('rejects an error answer with its status, code and message', async () => {
		answering(
			404,
			'{"error": {"code": "DOCS_AREA_UNKNOWN", "message": "no document has the area nowhere"}}'
		);
		const error = await httpDataSource('/api/repos/r')
			.area('nowhere', new AbortController().signal)
			.catch((caught: unknown) => caught);
		expect(error).toBeInstanceOf(AreaRequestError);
		expect(error).toMatchObject({
			status: 404,
			code: 'DOCS_AREA_UNKNOWN',
			message: 'no document has the area nowhere'
		});
	});

	it('keeps the status line when the error body is not JSON', async () => {
		answering(502, 'Bad gateway');
		const error = await httpDataSource('/api/repos/r')
			.areas(new AbortController().signal)
			.catch((caught: unknown) => caught);
		expect(error).toBeInstanceOf(AreaRequestError);
		expect(error).toMatchObject({ status: 502, code: '', message: 'HTTP 502: Error' });
	});

	it('keeps the HTTP status rejection of the other members', async () => {
		answering(404, '{"error": {"code": "VIEWER_NOT_FOUND", "message": "absent"}}');
		const error = await httpDataSource('/api/repos/r')
			.blob('docs/x.md', new AbortController().signal)
			.catch((caught: unknown) => caught);
		expect(error).not.toBeInstanceOf(AreaRequestError);
		expect((error as Error).message).toBe('HTTP 404: Error');
	});
});
