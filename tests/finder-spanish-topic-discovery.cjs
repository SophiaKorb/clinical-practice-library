'use strict';
const assert=require('node:assert/strict');
const fs=require('node:fs');
const expected=require('../docs/qa/2026-11-29-spanish-topic-discovery.json');
require('../resources/clinical-finder-data.js');
const engine=require('../resources/finder-lab-engine.js');
const data=globalThis.CPLFinderData;
const items=engine.index(data.resources);
assert.equal(items.length,813);
assert.equal(Object.keys(expected).length,26);
for(const [url,scope] of Object.entries(expected)){
 const item=items.find(x=>x.url===url);
 assert(item&&item.language==='es'&&!item.isExternal,url);
 assert.deepEqual(item.topicDiscovery,scope,url);
 for(const diagnosis of scope.diagnosis)assert(engine.matchesFilters(item,{advanced:{diagnosis}}),'Missing bilingual topic facet '+url);
 const wrong=data.facets.diagnosis.find(t=>!scope.diagnosis.includes(t)&&!item.original.tags.diagnosis.includes(t));
 assert(!engine.matchesFilters(item,{advanced:{diagnosis:wrong}}),'Unrelated diagnosis leaked '+url);
 assert(scope.aliases.length>0);
 assert(fs.existsSync(url.slice(1)));
}
console.log('CPL_SPANISH_TOPIC_DISCOVERY_PASS',Object.keys(expected).length,'existing resources; canonical identity unchanged');
