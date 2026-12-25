// Run from a clean checkout with npm test. No third-party packages are needed.
import assert from 'node:assert/strict';
import { readFileSync, statSync } from 'node:fs';
import { join, resolve } from 'node:path';
import { fileURLToPath } from 'node:url';

const root = fileURLToPath(new URL('../', import.meta.url));
const read = path => readFileSync(join(root, path), 'utf8');
const html = read('index.html');
const css = read('static/css/index.css');
const ids = [...html.matchAll(/\bid="([^"]+)"/g)].map(m => m[1]);
assert.equal(ids.length, new Set(ids).size, 'Duplicate HTML IDs');
const checked = new Set();
function checkFile(file) {
  const stat = statSync(file);
  assert(stat.isFile() && stat.size > 0, 'Missing or empty file ' + file);
  checked.add(file);
}
for (const [, ref] of html.matchAll(/(?:src|href)="([^"]+)"/g)) {
  if (ref.startsWith('#')) {
    assert(ids.includes(ref.slice(1)), 'Broken anchor ' + ref);
  } else if (!/^(?:https:|mailto:)/.test(ref)) {
    assert(!ref.startsWith('/'), 'Use a project-relative URL for GitHub Pages');
    checkFile(resolve(root, ref.split('#')[0]));
  }
}
for (const [, path] of css.matchAll(/url\(([^)]+)\)/g)) {
  checkFile(resolve(root, 'static/css', path.replace(/['"]/g, '')));
}
for (const [, target] of html.matchAll(/aria-(?:controls|labelledby)="(.+?)"/g)) {
  assert(ids.includes(target), 'Missing accessibility target ' + target);
}
const figures = JSON.parse(read('static/pdfs/figures/sources.json'));
assert.equal(figures.length, 11);
for (const {file, source, source_page} of figures) {
  assert(html.includes('href="' + file + '"'), 'No PDF link for ' + file);
  checkFile(resolve(root, source));
  assert(Number.isInteger(source_page) && source_page >= 1);
}
const article = JSON.parse(html.match(/<script type="application\/ld\+json">([\s\S]*?)<\/script>/)[1]);
assert.equal(article.author.length, 6);
assert(html.includes('<title>' + article.headline + '</title>'));
const bib = html.match(/<pre id="bibtex-code"[^>]*><code>([\s\S]*?)<\/code>/)[1];
assert.equal(bib.trim(), read('static/pdfs/cyberclear.bib').trim(), 'BibTeX copies disagree');

const results = read('static/js/results.js').split('window.CYBERCLEAR_RESULTS = ')[1].trim();
const {rows, metrics, models} = JSON.parse(results.replace(/;$/, ''));
const csv = read('static/data/results.csv').trim().split(/\r?\n/);
assert.deepEqual(csv.shift().split(','), ['Framework', 'Backbone', ...metrics]);
assert.deepEqual(csv.map(line => line.split(',')), rows);
assert.deepEqual([rows.length, models.length, metrics.length], [33, 3, 9]);
assert.equal(new Set(rows.map(([method]) => method)).size, 11);
for (const model of models) {
  assert(html.includes('>' + model + '</button>'), 'Missing selector for ' + model);
  const values = rows.filter(row => row[1] === model);
  assert.equal(values.length, 11);
  assert.equal(new Set(values.map(([method]) => method)).size, 11);
}
for (const [, , ...values] of rows) {
  assert.equal(values.length, 9);
  assert(values.every(v => /^(?:0\.\d{4}|1\.0000)$/.test(v)));
}
console.log('Verified %d files, internal links, citation, 10 figures and 297 scores.', checked.size);
