#!/usr/bin/env python3
"""Reconcile #7 by exact three-way source blobs; do not edit the working tree."""
import collections, hashlib, json, pathlib, re, subprocess
ROOT=pathlib.Path(__file__).resolve().parents[2]
def git(*args):
    return subprocess.check_output(['git',*args],cwd=ROOT)
head=git('rev-parse','HEAD').decode().strip()
pin=next(x for x in json.loads((ROOT/'docs/qa/2026-11-29-reconciliation-pins.json').read_text())['branches'] if x['pr']==7)
base=git('merge-base',pin['base'],pin['head']).decode().strip()
oldname=b'Sophia Cohon, PhD'; newname=b'Sophia Korb Cohon, PhD'
def blob_id(data):
    return hashlib.sha1(b'blob '+str(len(data)).encode()+b'\0'+data).hexdigest()
def read(ref,path):
    try: return git('show',ref+':'+path)
    except subprocess.CalledProcessError: return None
inventory=(ROOT/'resources/complete-resource-inventory.html').read_text()
archived=set(re.findall(r'<li class="resource-entry" data-legacy="true"><a href="/([^"]+)"',inventory))
paths=[p.decode() for p in git('diff','--name-only','-z',base,pin['head']).split(b'\0') if p]
rows=[]
for p in paths:
    row={'path':p}
    if p.startswith('legacy/') or p in archived:
        row['disposition']='preserve-archive'
        rows.append(row);continue
    b=read(base,p); n=read(pin['head'],p); c=read(head,p)
    if None in (b,n,c):
        row['disposition']='hold-missing-path';rows.append(row);continue
    row.update(base=blob_id(b),review=blob_id(n),candidate=blob_id(c))
    # Preserve retained translated copies even when they occupy active URL paths.
    if re.search(r'Versi[oó]n anterior conservada|Earlier version retained|Retained original version|Older version retained',c.decode('utf-8',errors='replace'),re.I):
        row['disposition']='preserve-retained-version';rows.append(row);continue
    has_author=b.count(oldname)>n.count(oldname) and n.count(newname)>b.count(newname)
    author_only=b.replace(oldname,newname)==n
    row['historical_change']='author-only' if author_only else 'mixed-author-and-wording' if has_author else 'wording-or-code'
    row['remaining_wording']='none' if author_only else 'already-exact' if c==n else 'retain-current-wording; independent clinical/rights/editorial review before historical wording changes'
    if not has_author:
        row['disposition']='already-exact' if c==n else 'retain-current-wording';rows.append(row);continue
    if oldname not in c:
        row['disposition']='author-already-current' if newname in c else 'author-absent-hold';rows.append(row);continue
    if not p.endswith('.html'):
        row['disposition']='hold-non-html';rows.append(row);continue
    proposed=c.replace(oldname,newname)
    row['expected']=blob_id(proposed)
    row['disposition']='copy-existing-review-blob' if proposed==n else 'replace-author-only'
    rows.append(row)
    print('CPL_PR7_AUTHOR '+json.dumps(row,separators=(',',':')),flush=True)
out=ROOT/'qa-artifacts/nonvisual-reconciliation'
out.mkdir(parents=True,exist_ok=True)
report={'candidate':head,'base':base,'review':pin['head'],'total':len(rows),'counts':dict(collections.Counter(x['disposition'] for x in rows)),'historicalCounts':dict(collections.Counter(x.get('historical_change','archive-or-held') for x in rows)),'rows':rows}
(out/'pr7-editorial-disposition.json').write_text(json.dumps(report,indent=2)+'\n')
print('CPL_PR7_EDITORIAL '+json.dumps({k:v for k,v in report.items() if k!='rows'},separators=(',',':')),flush=True)
