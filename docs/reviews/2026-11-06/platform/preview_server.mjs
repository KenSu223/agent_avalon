// Temporary local software-test preview. All responses are AUTOMATION TEST DATA.
// Uses the real Pages handler with a local SQLite implementation of the D1 calls.
import fs from 'node:fs';
import path from 'node:path';
import http from 'node:http';
import { DatabaseSync } from 'node:sqlite';
import { fileURLToPath } from 'node:url';

const here = path.dirname(fileURLToPath(import.meta.url));
const root = path.resolve(here, '../../../..');
const app = path.join(root, 'human_validation/review_app');
const original = JSON.parse(fs.readFileSync(path.join(app, 'data/bundle.json'), 'utf8'));
const sample = structuredClone(Object.values(original.reviewers)[0]);
sample.reviewer = 'AUTOMATION_TEST_ONLY';
const bundle = { ...original, reviewers: { 'local-review-test': sample } };
const source = fs.readFileSync(path.join(app, 'functions/api/[[path]].js'), 'utf8')
  .replace('import bundle from "../../data/bundle.json";', `const bundle = ${JSON.stringify(bundle)};`);
const handler = (await import('data:text/javascript;base64,' + Buffer.from(source).toString('base64'))).onRequest;
const sqlite = new DatabaseSync(path.join(here, 'AUTOMATION_ONLY.sqlite'));
sqlite.exec(fs.readFileSync(path.join(app, 'schema.sql'), 'utf8'));
const db = {
  prepare(sql) {
    const statement = sqlite.prepare(sql);
    return { bind(...args) {
      const params = Object.fromEntries(args.map((v, i) => [String(i + 1), v]));
      return {
        run: async () => statement.run(params),
        first: async () => statement.get(params) ?? null,
        all: async () => ({ results: statement.all(params) }),
      };
    }};
  },
  async batch(statements) {
    sqlite.exec('BEGIN');
    try { const out = []; for (const s of statements) out.push(await s.run()); sqlite.exec('COMMIT'); return out; }
    catch (e) { sqlite.exec('ROLLBACK'); throw e; }
  },
};
const server = http.createServer(async (req, res) => {
  const url = new URL(req.url, 'http://127.0.0.1:8798');
  if (url.pathname.startsWith('/api/')) {
    const chunks = []; for await (const chunk of req) chunks.push(chunk);
    const request = new Request(url, { method: req.method, headers: req.headers,
      ...(req.method === 'GET' ? {} : { body: Buffer.concat(chunks) }) });
    const result = await handler({ request, env: { DB: db }, params: { path: url.pathname.slice(5).split('/') } });
    res.writeHead(result.status, Object.fromEntries(result.headers)); res.end(await result.text()); return;
  }
  const name = url.pathname === '/' ? 'index.html' : url.pathname.slice(1);
  if (!['index.html', 'app.js', 'style.css'].includes(name)) { res.writeHead(404); res.end(); return; }
  res.writeHead(200, { 'content-type': name.endsWith('.js') ? 'text/javascript' : name.endsWith('.css') ? 'text/css' : 'text/html', 'cache-control': 'no-store' });
  res.end(fs.readFileSync(path.join(app, 'public', name)));
});
server.listen(8798, '127.0.0.1', () => console.log('AUTOMATION ONLY preview http://127.0.0.1:8798/?r=local-review-test'));
