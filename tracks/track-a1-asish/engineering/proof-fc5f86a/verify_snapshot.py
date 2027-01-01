from pathlib import Path
import subprocess as sp, hashlib, json, tempfile, zipfile
def check(ok,msg):
    if not ok: raise SystemExit(msg)
def git(*args):return sp.check_output(['git',*args])
def sha(b):return hashlib.sha256(b).hexdigest()
def verify(folder,pub,head,base):
    meta=(folder/'candidate.json').read_bytes()
    sums=(folder/'SHA256SUMS').read_bytes()
    sig=(folder/'SHA256SUMS.sig').read_bytes()
    key=pub.read_text().split()
    check(key[0]=='ssh-ed25519','Expected Ed25519 public key')
    public=(' '.join(key[:2])+'\n').encode()
    check(public==(folder/"signer.pub").read_bytes(),"Trusted key mismatch")
    with tempfile.TemporaryDirectory() as t:
        allowed=Path(t)/'allowed'
        allowed.write_bytes(b'23035010036 '+public)
        signature=Path(t)/'proof.sig'
        signature.write_bytes(sig)
        sp.run(['ssh-keygen','-Y','verify','-f',str(allowed),'-I','23035010036','-n','cp00015-a1','-s',str(signature)],input=sums,check=True)
    obj=json.loads(meta)
    check(obj['snapshot']==head and obj['version']=='1.0.0-rc.1' and obj['latency_target_met'] is False,'Candidate metadata mismatch')
    paths=git('diff','--name-only',base,head).decode().splitlines()
    check(len(paths)==25,'Unexpected file count')
    hashes={}
    for path in paths:
        b=git('show',head+':'+path)
        hashes[path]=sha(b)
    check(hashes==obj['git_blob_sha256'],'Git hashes differ')
    hashes['candidate.json']=sha(meta)
    check(sums==''.join(hashes[n]+'  '+n+'\n' for n in sorted(hashes)).encode(),'Checksum list differs')
    return {'candidate.json':meta,'SHA256SUMS':sums,'SHA256SUMS.sig':sig,'signer.pub':public}
BASE='a5db81929f7ec05ceca01a8e875e88593b08768e'
if __name__=='__main__':
    import sys
    check(len(sys.argv)==2,'Pass an independently authenticated Ed25519 public key file')
    d=Path(__file__).resolve().parent
    commit=git('rev-parse','--verify','fc5f86a^{commit}').decode().strip()
    verify(d,Path(sys.argv[1]),commit,BASE)
    print('Signed manifest and 25 Git files verified at',commit)
