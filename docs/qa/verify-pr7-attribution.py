#!/usr/bin/env python3
"""Prove the attribution update is byte-exact, not a clinical-content rewrite."""
import hashlib,json,pathlib,subprocess
root=pathlib.Path(__file__).resolve().parents[2]
m=json.loads((root/'docs/qa/2026-11-29-pr7-author-reconciliation.json').read_text())
def blob(data): return hashlib.sha1(b'blob '+str(len(data)).encode()+b'\0'+data).hexdigest()
assert len(m['changed'])==232
assert len({r['path'] for r in m['changed']})==232
for row in m['changed']:
    p=row['path']; assert p.endswith('.html') and not p.startswith('legacy/')
    old=subprocess.check_output(['git','show',m['baseline']+':'+p],cwd=root)
    new=(root/p).read_bytes()
    assert blob(old)==row['before'],p
    assert blob(new)==row['after'],p
    assert new==old.replace(b'Sophia Cohon, PhD',b'Sophia Korb Cohon, PhD'),p
print('CPL_PR7_ATTRIBUTION_BYTES_PASS',len(m['changed']),flush=True)
