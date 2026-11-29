'use strict';
const assert=require('node:assert/strict'),fs=require('node:fs');
const files=["resources/clinical-depth/index.html","resources/clinical-depth/assessment-decision-report-planner.html","resources/clinical-depth/complex-dissociation-functional-care.html","resources/clinical-depth/complex-personality-longitudinal-care.html","resources/clinical-depth/dissociation-function-observation.html","resources/clinical-depth/neuropsych-evaluation-access-validity.html","resources/clinical-depth/self-harm-safety-continuity.html"];
for(const p of files){const s=fs.readFileSync(p,'utf8');assert(!s.includes('Phase 8B'),p+' contains internal phase label');assert(/Independent (?:specialist clinical|assessment-specialist) review has not yet been completed/.test(s),p+' lost independent review disclosure');}
const s=p=>fs.readFileSync('resources/clinical-depth/'+p+'.html','utf8');
assert(s('index').includes('have not undergone qualified specialty approval, formal instrument validation or full accessibility testing'));
assert(s('assessment-decision-report-planner').includes('has not been validated and has not received qualified clinical review'));
assert(s('complex-dissociation-functional-care').includes('disability assessment, consent/identity and accessibility review have not yet been completed'));
assert(s('complex-personality-longitudinal-care').includes('Independent specialty clinical and lived-experience review has not yet been completed'));
assert(s('neuropsych-evaluation-access-validity').includes('cultural and accessibility review, have not yet been completed'));
assert(s('self-harm-safety-continuity').includes('Independent professional and organizational review has not yet been completed'));
console.log('CPL_DEPTH_EDITORIAL_GUARDS_PASS',files.length);
