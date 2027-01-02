from pathlib import Path
import hashlib,subprocess as sp,sys,tempfile,json
def check(test,msg):
    if not test: raise SystemExit(msg)
def git(*args): return sp.check_output(['git',*args])
def sha(data): return hashlib.sha256(data).hexdigest()
eng='tracks/track-a1-asish/engineering/'
def pub(path):
    fields=Path(path).read_bytes().split()
    check(len(fields)>=2 and fields[0]==b'ssh-ed25519','Expected Ed25519 public key')
    return b' '.join(fields[:2])
def snapshot(commit):
    check(commit.startswith('2379974') and git('rev-parse',commit+'^').strip()==b'b42d92a5726f7aa8b0ea933bacbbd7c541532751','Unexpected RC2 revision')
    files=sorted(git('ls-tree','-r','--name-only',commit,'--','code/src/corpus_parser.py','code/tests/test_corpus_parser.py','tracks/track-a1-asish/WEEKLY_LOG.md',eng).decode().splitlines())
    files=[f for f in files if not f.startswith(eng+'proof-')]
    blobs={p:git('cat-file','blob',commit+':'+p) for p in files}
    check(blobs[eng+'VERSION'].strip()==b'1.0.0-rc.2','Version mismatch')
    folder=eng+'evidence-b42d92a/'
    rows=[line.split('  ',1) for line in blobs[folder+'SHA256SUMS'].decode().splitlines()]
    check(len(rows)==8 and len({n for h,n in rows})==8 and all(sha(blobs[folder+n])==h for h,n in rows),'Evidence mismatch')
    meta=json.dumps(dict(version='1.0.0-rc.2',commit=commit,branch='track-a1-asish',files=files),indent=2).encode()+b'\n'
    blobs['candidate.json']=meta
    return meta,''.join(sha(b)+'  '+n+'\n' for n,b in sorted(blobs.items())).encode()
def verify(d,key):
    trusted=pub(key)
    check(trusted==pub(d/'signer.pub'),'Signer mismatch')
    b=(d/'SHA256SUMS').read_bytes()
    with tempfile.TemporaryDirectory() as tmp:
        f=Path(tmp)/'allowed'
        f.write_bytes(b'23035010036 '+trusted+b'\n')
        cmd=['ssh-keygen','-Y','verify','-f',str(f),'-I','23035010036','-n','cp00015-a1','-s',str(d/'SHA256SUMS.sig')]
        sp.run(cmd,input=b,check=True)
        check(sp.run(cmd,input=b+b'X',capture_output=True).returncode!=0,'Tamper check failed')
    meta=(d/'candidate.json').read_bytes()
    commit=json.loads(meta)['commit']
    check(snapshot(commit)==(meta,b),'Snapshot mismatch')
    print('Signature and tamper checks passed.',len(json.loads(meta)['files']),'Git files verified at',commit)
if __name__=='__main__': verify(Path(__file__).resolve().parent,sys.argv[1])
