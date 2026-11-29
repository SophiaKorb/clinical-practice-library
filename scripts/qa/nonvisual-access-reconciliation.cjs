'use strict';
const assert=require('node:assert/strict'),fs=require('node:fs'),path=require('node:path');
const {chromium}=require('playwright');
const m=require('../../docs/qa/2026-11-29-access-reconciliation.json');
const base=process.env.CPL_QA_ORIGIN||'http://127.0.0.1:8765';
(async()=>{const browser=await chromium.launch({headless:true});const results=[];try{
 for(const width of [320,1280]){
 const page=await browser.newPage({viewport:{width,height:900},reducedMotion:'reduce'});
 for(const item of m.pages){
 const r=await page.goto(base+'/'+item.path,{waitUntil:'domcontentloaded'});assert.equal(r.status(),200,item.path);
 const skip=page.locator('a[href="#'+item.target+'"]').first();
 await page.keyboard.press('Tab');assert(await skip.evaluate(el=>document.activeElement===el),'First Tab not bypass '+item.path);
 const box=await skip.boundingBox();assert(box&&box.y>=0&&box.y<900,'Focused skip offscreen '+item.path);
 await page.keyboard.press('Enter');assert.equal(await page.evaluate(()=>document.activeElement.id),item.target,'Bypass failed '+item.path);
 const table=m.tables.find(t=>t.path===item.path);if(table)for(const label of table.labels){const region=page.getByRole('region',{name:label,exact:true});await region.focus();assert(await region.evaluate(el=>document.activeElement===el),'Unfocusable table '+label)}
 results.push({path:item.path,width,bypass:true});
 }
 await page.goto(base+'/resources/therapy/start-here-therapy-resource-shelves.html',{waitUntil:'domcontentloaded'});for(const row of m.shelves)for(const url of row){const link=page.locator('.shelf-actions a[href="'+url+'"]');assert.equal(await link.count(),1);await link.focus();assert(await link.evaluate(el=>document.activeElement===el));assert((await link.boundingBox()).height>=44)}
 await page.close();
 }
 fs.mkdirSync('qa-artifacts/nonvisual-access',{recursive:true});fs.writeFileSync('qa-artifacts/nonvisual-access/results.json',JSON.stringify(results,null,2));
 console.log('CPL_NONVISUAL_ACCESS_PASS',results.length,'keyboard viewport cases; 24 shelf links at both widths');
}finally{await browser.close()}})().catch(e=>{console.error(e);process.exitCode=1});
