'use strict';
const assert=require('node:assert/strict'),fs=require('node:fs'),path=require('node:path');
const m=require('../docs/qa/2026-11-29-access-reconciliation.json');
for(const {path:p,target} of m.pages){
 const s=fs.readFileSync(p,'utf8');
 assert(s.includes('href="#'+target+'"'),'Missing bypass '+p);
 assert(new RegExp('id="'+target+'"[^>]*tabindex="-1"').test(s),'Nonfocusable bypass target '+p);
}
for(const {path:p,labels} of m.tables){const s=fs.readFileSync(p,'utf8');for(const label of labels)assert(s.includes('role="region" tabindex="0" aria-label="'+label+'"'),'Missing accessible table region '+p)}
const shelf=fs.readFileSync('resources/therapy/start-here-therapy-resource-shelves.html','utf8');
for(const row of m.shelves)for(const url of row){assert(fs.existsSync(path.join(process.cwd(),url.slice(1))),'Broken shelf route '+url);assert(shelf.includes('href="'+url+'"'),'Missing shelf route '+url)}
assert.equal(m.shelves.length,12);
console.log('CPL_ACCESS_RECONCILIATION_PASS',m.pages.length,'bypass targets',m.shelves.length*2,'direct shelf routes');
