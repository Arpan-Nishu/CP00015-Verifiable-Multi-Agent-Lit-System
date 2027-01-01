from pathlib import Path
import hashlib, csv, sys, statistics
d=Path(sys.argv[1])
def require(ok,label):
    if not ok:
        raise ValueError(label)
files={'tests.log','summary.csv','coverage.csv','environment.csv','phase1_latency_profile.csv','memory.csv'}
for line in (d/'SHA256SUMS').read_text().splitlines():
    h,name=line.split('  ')
    files.remove(name)
    require(hashlib.sha256((d/name).read_bytes()).hexdigest()==h,name)
require(not files,'missing entries')
def read(name):
    with (d/(name+'.csv')).open(encoding='utf8') as f:
        return list(csv.DictReader(f))
rows=read('phase1_latency_profile')
papers={r['paper'] for r in rows}
require(len(papers)==len(rows)==44,'paper count')
for name in ['coverage','memory']:
    r=read(name)
    require(len(r)==44 and {x['paper'] for x in r}==papers,name)
for r in rows:
    require(statistics.median(float(r['ms_'+str(i)]) for i in range(1,4))==float(r['median_ms']),r['paper'])
for r in read('summary'):
    group=[x for x in read('coverage') if r['scope']=='all' or x['split']==r['scope']]
    ids={x['paper'] for x in group}
    t=[float(x['median_ms']) for x in rows if x['paper'] in ids]
    require(int(r['papers'])==len(ids) and sum(int(x['exact_chunks']) for x in group)==int(r['exact_chunks']),'coverage')
    require(statistics.median(t)==float(r['median_ms']),'median')
    for limit in (50,500):
        require(sum(v<limit for v in t)==int(r['under'+str(limit)]),'threshold')
print('Checksums, paper sets, medians and threshold counts verified.')
