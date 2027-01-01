import sys, csv, json, hashlib, tempfile, subprocess, statistics
from pathlib import Path
from collections import Counter
from unittest.mock import patch
sys.dont_write_bytecode=True
def check(x,msg):
    if not x: raise ValueError(msg)
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def run(repo,papers,out):
    sys.path.insert(0,str(repo/'code/src'))
    import corpus_parser as c
    check(hashlib.sha256(Path(c.__file__).read_bytes().replace(b'\r\n',b'\n')).hexdigest()=='d5fc2abd961790fcb0186bb49d6477de43e46b14450c6e14a78148bfb50ccb83','Parser mismatch')
    records=json.loads((repo/'tracks/track-a1-asish/engineering/pilot.json').read_bytes())
    order=c.reconstruct_boxes_reading_order
    pages=[]; totals=[]; streams=[]
    def save(name,header,rows):
        with (out/name).open('w',encoding='utf8',newline='') as f:
            w=csv.writer(f,lineterminator='\n');w.writerow(header.split());w.writerows(rows)
    for r in records:
        k=r['id']; path=papers/(k+'.pdf')
        check(sha(path)==r['sha256'],k)
        with c.pymupdf.open(path) as doc:
            for i,pg in enumerate(doc,1):
                lines=c.extract_page_lines(pg,pg.get_text('dict',flags=c._DICT_FLAGS))
                width=float(pg.cropbox.width)
                raw=[x[4] for x in lines]
                sorted_lines=[x[4] for x in order(list(lines),width=width)]
                check(Counter(raw)==Counter(sorted_lines),'Line loss')
                pages.append([k,i,len(raw),sum(a!=b for a,b in zip(raw,sorted_lines)),int(raw!=sorted_lines)])
        gamma=[]
        def record(boxes,*args,**kwargs):
            gamma.append(c.gutter_separation_index(boxes,width=kwargs['width']))
            return order(boxes,*args,**kwargs)
        for mode,fn in [('stream',lambda boxes,*args,**kwargs:list(boxes)),('banner',record)]:
            with patch.object(c,'reconstruct_boxes_reading_order',fn):
                res=c.parse_pdf_to_chunks(path,k,measure_memory=False)
            chunks=res['chunks']; s=res['canonical_text']
            ok=sum(s[x.char_start:x.char_end]==x.text for x in chunks)
            check(ok==len(chunks)>0,'Offset failure')
            totals.append([k,mode,len(chunks),ok,ok/len(chunks),round(c.wilson_lower_95(ok,len(chunks)),8),json.dumps(res['section_counts'],sort_keys=True)])
            if mode=='banner':streams.append(''.join(x.model_dump_json()+'\n' for x in chunks))
        rows=[x for x in pages if x[0]==k]
        check(len(rows)==len(gamma),'Page mismatch')
        for row,g in zip(rows,gamma): row.append(round(g,8))
    _,a=c.seal_streams(streams)
    check(a['count']==279 and a['root']=='34d209c9f07c9ded14422ead683ca3dbf46ae7948335d077b547f21bb05ac050','Pilot drift')
    save('pages.csv','paper page raw_lines changed_positions changed_page gamma_kept_lines',pages)
    save('metrics.csv','paper order chunks exact fidelity wilson_lower95 sections',totals)
    changed=sum(x[4] for x in pages)
    print(len(pages),'pages,',changed,'with changed line sequence')
    for m in ('stream','banner'):
        n=sum(x[2] for x in totals if x[1]==m)
        print(m,n,'exact, Wilson lower',round(c.wilson_lower_95(n,n),6))
    print('Pilot root verified',a['root'])
    svg=['<svg xmlns="http://www.w3.org/2000/svg" width="7in" height="4in" viewBox="0 0 1680 960"><rect width="1680" height="960" fill="#ffffff"/><g font-family="Arial,sans-serif" fill="#17365D" font-size="32">']
    def label(x,y,t,size=32):svg.append(f'<text x="{x}" y="{y}" font-size="{size}">{t}</text>')
    label(65,90,'How often did banner-aware sorting change PDF line order?',52)
    label(65,160,f'{changed} of {len(pages)} pilot pages changed. All extracted lines were preserved, including duplicates.')
    for i,r in enumerate(records):
        rows=[x for x in pages if x[0]==r['id']]
        y=240+i*92; count=sum(x[4] for x in rows)
        label(65,y+31,r['id'])
        for j,row in enumerate(rows):
            color='#254E91' if row[4] else '#D9E3F2'
            svg.append(f'<rect x="{350+j*int(1010/max(sum(p[0]==q["id"] for p in pages) for q in records))}" y="{y}" width="{int(1010/max(sum(p[0]==q["id"] for p in pages) for q in records))-5}" height="43" fill="{color}"/>')
        label(1400,y+32,f'{count} / {len(rows)}')
    label(65,840,'Each square represents one page in PDF order. Dark blue indicates a changed sequence.')
    label(65,905,'A change measures disagreement with the original order. Reading accuracy requires human review.',29)
    (out/'order.svg').write_bytes((''.join(svg)+'</g></svg>').encode())
    (out/'README.md').write_bytes(b'# Pilot order comparison\n\nPages compare unfiltered PDF line text with the same lines sorted. Gamma uses the production filtered lines. The paired parser runs vary only the ordering function, with downstream processing retained. Sections are parser labels. Fidelity measures exact slices within each variant. Wilson bounds are nominal because overlapping chunks are dependent. Vector artwork uses 1680 by 960 units at 7 by 4 inches.\n')
    (out/'SHA256SUMS').write_bytes(''.join(sha(p)+'  '+p.name+'\n' for p in sorted(out.iterdir(), key=lambda f: f.name)).encode())
if __name__=='__main__':
    if len(sys.argv)!=3: raise SystemExit('Run from repo root with PDF directory and new output directory')
    out=Path(sys.argv[2]).resolve()
    out.mkdir()
    run(Path.cwd(),Path(sys.argv[1]).resolve(),out)
