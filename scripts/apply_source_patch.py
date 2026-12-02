#!/usr/bin/env python3
"""Transplant the reviewed method bodies into this exact APK's decoded Smali tree."""
from pathlib import Path
import argparse, json, re, hashlib, sys
ROOT=Path(__file__).resolve().parent.parent
PLAN=json.loads((ROOT/'patches/plan.json').read_text())
def digest(data): return hashlib.sha256(data.encode()).hexdigest()
def find_method(s, signature):
    matches=list(re.finditer(r'^\.method [^\n]*\b'+re.escape(signature)+r'\s*\n.*?^\.end method[ \t]*\n?',s,re.M|re.S))
    if len(matches)!=1: raise ValueError(f'Expected one original method {signature}; got {len(matches)}')
    return matches[0]
def method_body(name):return (ROOT/'patches'/name).read_text()
def validate_labels(data):
    for m in re.finditer(r'^\.method .*?^\.end method',data,re.M|re.S):
        t=m.group(); defs=re.findall(r'^\s*(:[A-Za-z0-9_$.-]+)\s*$',t,re.M)
        if len(defs)!=len(set(defs)): raise ValueError('duplicate label: '+t.splitlines()[0])
        uses=re.findall(r'(?<![A-Za-z0-9_/])(:L[0-9a-f]+|:overlap_[A-Za-z0-9_]+|:try_start|:try_end|:catchall|:done)(?![A-Za-z0-9_])',t)
        if set(uses)-set(defs): raise ValueError(f'undefined labels: {set(uses)-set(defs)}')

def apply(root):
    pending=[]
    for cls,plan in PLAN.items():
        paths=list(root.rglob(cls+'.smali'))
        paths=[p for p in paths if 'com/retq/solitairebot/' in p.as_posix()]
        if len(paths)!=1: raise ValueError(f'{cls}: expected exactly one class, found {len(paths)}')
        p=paths[0]; before=p.read_text(); after=before
        for sig,patch in plan['replace'].items():
            m=find_method(after,sig); after=after[:m.start()]+method_body(patch)+after[m.end():]
        for patch in plan['append']:
            body=method_body(patch); new_sig=body.splitlines()[0].split()[-1]
            if re.search(r'^\.method [^\n]*\b'+re.escape(new_sig)+r'\s*$',after,re.M):raise ValueError(f'{cls}: duplicate method {new_sig}')
            after=after.rstrip()+'\n\n'+body
        if plan.get('field'):
            field=plan['field']; marker=re.search(r'^\.method ',after,re.M)
            if not marker or field in after:raise ValueError('field already present or no methods')
            after=after[:marker.start()]+field+'\n\n'+after[marker.start():]
        for patch in list(plan['replace'].values())+plan['append']:validate_labels(method_body(patch))
        pending.append((p,before,after))
    reports=[]
    for p,before,after in pending:
        p.write_text(after)
        reports.append({'path':str(p.relative_to(root)),'before_sha256':digest(before),'after_sha256':digest(after)})
    return reports
if __name__=='__main__':
    parser=argparse.ArgumentParser();parser.add_argument('decoded',type=Path);parser.add_argument('--report',type=Path);args=parser.parse_args()
    result=apply(args.decoded); report=json.dumps({'modified_classes':result},indent=2);print(report)
    if args.report:args.report.write_text(report+'\n')
