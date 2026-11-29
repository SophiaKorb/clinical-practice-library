'use strict';
const assert=require('node:assert/strict'),fs=require('node:fs');
const m=require('../docs/qa/2026-11-29-inventory-restoration.json');
const s=fs.readFileSync('resources/complete-resource-inventory.html','utf8');
const urls=[...s.matchAll(/<li class="resource-entry"[^>]*><a href="([^"]+)"/g)].map(x=>x[1]);
assert.equal(urls.length,m.resultCount);assert.equal(new Set(urls).size,urls.length);
for(const u of m.restored){assert(urls.includes(u),u);assert(fs.existsSync(u.slice(1)),u)}
assert(s.includes('href="#main-content"'));assert(s.includes('id="main-content" tabindex="-1"'));
assert(s.includes("normalize('NFD')"));
const sleep=fs.readFileSync(m.heldClinicalEvidence.path,'utf8');assert(!sleep.includes('s44470-025-00038-8'));assert(sleep.includes('PMC7853203'));
console.log('CPL_INVENTORY_RESTORATION_PASS',urls.length,m.restored.length,'existing routes restored; gated insomnia source excluded');
