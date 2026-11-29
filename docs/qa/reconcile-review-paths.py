#!/usr/bin/env python3
"""Read-only exact-tree/patch reconciliation; never applies patches or changes refs."""
import collections, json, pathlib, subprocess
ROOT=pathlib.Path(__file__).resolve().parents[2]
spec=json.loads((ROOT/'docs/qa/2026-11-29-reconciliation-pins.json').read_text())
def run(*args, data=None, check=True):
    return subprocess.run(['git',*args],cwd=ROOT,input=data,stdout=subprocess.PIPE,stderr=subprocess.PIPE,check=check)
def ensure(ref):
    if run('cat-file','-e',ref+'^{commit}',check=False).returncode:
        run('fetch','--no-tags','origin',ref)
    assert run('rev-parse',ref).stdout.decode().strip()==ref
def tree(ref):
    result={}
    for row in run('ls-tree','-r','-z',ref).stdout.split(b'\0'):
        if row:
            meta,p=row.split(b'\t',1)
            mode,kind,sha=meta.decode().split()
            result[p.decode()]=(mode,kind,sha)
    return result
candidate=run('rev-parse','HEAD').stdout.decode().strip()
ensure(spec['production'])
prod=tree(spec['production'])
current=tree(candidate)
report={'candidate':candidate,'production':spec['production'],'heldClinicalTools':spec['heldClinicalTools'],'branches':[]}
for src in spec['branches']:
    ensure(src['base']);ensure(src['head'])
    base=run('merge-base',src['base'],src['head']).stdout.decode().strip()
    before=tree(base);after=tree(src['head'])
    paths=sorted(p for p in before.keys()|after.keys() if before.get(p)!=after.get(p))
    rows=[]
    for p in paths:
        b,a,c,prodvalue=before.get(p),after.get(p),current.get(p),prod.get(p)
        if c==a: status='exact-review-content'
        elif c==b: status='candidate-still-at-source-base'
        else:
            patch=run('diff','--binary','--no-renames',base,src['head'],'--',p).stdout
            reverse=bool(patch) and run('apply','--check','--reverse','--binary','-',data=patch,check=False).returncode==0
            forward=bool(patch) and run('apply','--check','--binary','-',data=patch,check=False).returncode==0
            status='review-patch-present' if reverse else 'clean-forward-patch' if forward else 'diverged-requires-semantic-review'
        rows.append(dict(path=p,status=status,base=b,review=a,candidate=c,production=prodvalue))
    counts=dict(collections.Counter(row['status'] for row in rows))
    report['branches'].append(dict(**src,merge_base=base,counts=counts,paths=rows))
    print('CPL_RECONCILE',src['pr'],len(rows),json.dumps(counts,sort_keys=True),flush=True)
    if len(rows)<=35:
        print('CPL_UNRESOLVED',src['pr'],json.dumps([[x['path'],x['status']] for x in rows if x['status'] not in ('exact-review-content','review-patch-present')]),flush=True)
out=ROOT/'qa-artifacts/nonvisual-reconciliation'
out.mkdir(parents=True,exist_ok=True)
(out/'path-disposition.json').write_text(json.dumps(report,indent=2)+'\n')
print('CPL_RECONCILIATION_COMPLETE',len(report['branches']),sum(len(x['paths']) for x in report['branches']),candidate,flush=True)
assert run('status','--porcelain','--untracked-files=no').stdout==b'', 'Tracked files modified during read-only audit'
