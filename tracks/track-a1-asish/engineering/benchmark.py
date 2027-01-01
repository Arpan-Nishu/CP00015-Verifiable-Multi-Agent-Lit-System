import csv, hashlib, json, platform, random, statistics, subprocess, sys, time, tracemalloc
from pathlib import Path
from collections import defaultdict

home=Path(__file__).resolve().parent
stage=home.parents[2]
import os
papers=Path(os.environ['A1_PAPERS'])
sys.path.insert(0,str(stage/'code/src'))
import corpus_parser as cp

out=Path(os.environ['A1_RESULTS'])
def write(name,header,rows):
    with (out/name).open('x',encoding='utf8',newline='') as f:
        w=csv.writer(f)
        w.writerow(header.split())
        w.writerows(rows)

def peak():
    if sys.platform=='win32':
        import psutil
        return psutil.Process().memory_info().peak_wset/1e6
    import resource
    return resource.getrusage(resource.RUSAGE_SELF).ru_maxrss*(1 if sys.platform=='darwin' else 1024)/1e6

def sha(data):
    return hashlib.sha256(data).hexdigest()

def run(k):
    path=papers/(k+'.pdf')
    start=time.perf_counter()
    r=cp.parse_pdf_to_chunks(path,k,measure_memory=False)
    s=r['canonical_text']
    if not r['chunks'] or any(not 0<=x.char_start<x.char_end<=len(s) or s[x.char_start:x.char_end]!=x.text for x in r['chunks']):
        raise ValueError('Slice failure '+k)
    data=''.join(x.model_dump_json()+'\n' for x in r['chunks'])
    elapsed=(time.perf_counter()-start)*1000
    if r['sha256']!=docs[k]['sha256']:
        raise ValueError('PDF drift '+k)
    return elapsed,data,r

def memory():
    rows=[]
    for k in sorted(docs):
        tracemalloc.start()
        _,data,r=run(k)
        heap=tracemalloc.get_traced_memory()[1]/1e6
        tracemalloc.stop()
        rows.append([k,heap,peak(),sha(data.encode())])
        del data,r
    write('memory.csv','paper traced_MB process_high_water_MB output_sha256',rows)

def main():
    out.mkdir()
    with (out/'tests.log').open('wb') as log:
        subprocess.run([sys.executable,'-B','-X','utf8','-m','pytest','--disable-socket','-v','-p','no:cacheprovider','code/tests'],cwd=stage,stdout=log,stderr=subprocess.STDOUT,check=True)
    print((out/'tests.log').read_text(encoding='utf8').strip().splitlines()[-1],flush=True)
    print('Measuring memory in a separate process...',flush=True)
    subprocess.run([sys.executable,'-B','-X','utf8',str(Path(__file__).resolve()),'--memory'],check=True)
    with (out/'memory.csv').open() as f:
        mem={r['paper']:r for r in csv.DictReader(f)}
    rng=random.Random(2026)
    times=defaultdict(list)
    streams={}
    detail=[]
    for rep in range(3):
        order=sorted(docs)
        rng.shuffle(order)
        for k in order:
            ms,data,r=run(k)
            if sha(data.encode())!=mem[k]['output_sha256']:
                raise ValueError('Output drift '+k)
            streams[k]=data
            times[k].append(ms)
            if rep==0:
                detail.append([k,docs[k]['split'],r['pages'],len(r['chunks']),r['mid_word_splits'],r['silent_body_loss_chars'],json.dumps(r['section_counts'],sort_keys=True)])
            del r
        print('Timing pass',rep+1,'of 3 complete',flush=True)
    _,audit=cp.seal_streams(list(streams.values()))
    if audit['root']!='22f713aca9b4ce2fd571c06df2494096b7cccfa40787fecc2f8813ab4ba8becc':
        raise ValueError('Unexpected Merkle root')
    write('coverage.csv','paper split pages exact_chunks splits loss sections',sorted(detail))
    med={k:statistics.median(t) for k,t in times.items()}
    write('phase1_latency_profile.csv','paper ms_1 ms_2 ms_3 median_ms below50 below500',[[k,*times[k],med[k],med[k]<50,med[k]<500] for k in sorted(med)])
    summary=[]
    for label in ['pilot_gpt_6','all']:
        ids=[k for k in docs if label=='all' or docs[k]['split']==label]
        n=sum(row[3] for row in detail if row[0] in ids)
        t=[med[k] for k in ids]
        row=[label,len(ids),n,n/(n+1.96**2),statistics.median(t),sum(x<50 for x in t),sum(x<500 for x in t)]
        summary.append(row)
        print(label,n,'exact passages, median %.3f ms, under 50 / 500 ms:'%row[4],*row[5:])
    write('summary.csv','scope papers exact_chunks wilson_lower95 median_ms under50 under500',summary)
    heap=max(float(r['traced_MB']) for r in mem.values())
    ospeak=max(float(r['process_high_water_MB']) for r in mem.values())
    print('Peak MB (traced, process)',heap,ospeak)
    print('Root verified',audit['root'])
    write('environment.csv','OS Python PyMuPDF parser_sha256 seed root traced_MB process_MB',[[platform.system(),platform.python_version(),cp.pymupdf.VersionBind,sha(Path(cp.__file__).read_bytes()),2026,audit['root'],heap,ospeak]])
    (out/'SHA256SUMS').write_text(''.join(sha(p.read_bytes())+'  '+p.name+'\n' for p in sorted(out.iterdir())),encoding='ascii')

docs={d['id']:d for d in json.loads((stage/'tracks/track-a1-asish/engineering/all.json').read_bytes())}
if __name__=='__main__':
    if sys.argv[1:]==['--memory']:
        memory()
    else:
        main()
