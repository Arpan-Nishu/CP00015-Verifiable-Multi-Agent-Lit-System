import matplotlib as m
m.use('Agg')
import matplotlib.pyplot as p
import csv,json
from PIL import Image
from pathlib import Path
navy,blue,gold,grey='#152D50','#254F99','#AD7221','#526982'
m.rcParams.update({'text.color':navy,'svg.hashsalt':'rc2','font.size':10})
rows=list(csv.DictReader(open('pilot.csv')))
def start(i,title,sub):
 global f
 f=p.figure(figsize=(10,6))
 f.text(.06,.91,'CP00015    /    A1     •     RC2 PILOT                                          PHASE I     /     0'+str(i),color=blue,weight='bold')
 f.text(.06,.81,title,fontsize=19,weight='bold')
 f.text(.06,.75,sub,color=grey)
def save(name,note):
 f.text(.06,.05,note,color=grey,fontsize=9)
 for fmt in ('png','svg'):
  f.savefig(name+'.'+fmt,dpi=240,metadata={'Date':None} if fmt=='svg' else {})
 svg=Path(name+'.svg')
 svg.write_bytes(b'\n'.join(s.rstrip() for s in svg.read_bytes().splitlines())+b'\n')
 im=Image.open(name+'.png')
 assert (0,0,0) not in set(im.convert('RGB').getdata()) and '#000000' not in Path(name+'.svg').read_text()
def box(rect,x,y):
 a=f.add_axes(rect);a.set(xlim=x,ylim=y);a.axis('off');return a
start(1,'From PDF pages to verified passages','Six papers  /  75 pages  /  285 passages')
for i,(title,lines) in enumerate([('Validate','Check PDF hashes|Match DOI records'),('Order','Separate floats|Detect gutters|Order by column'),('Segment','Normalize text|Assign sections|Record offsets'),('Verify','Match exact slices|Seal JSONL streams')]):
 x=.06+i*.226
 f.text(x,.58,str(i+1).zfill(2),color=gold,weight='bold')
 f.text(x,.49,title,weight='bold',size=14)
 f.text(x,.42,lines.replace('|','\n'),va='top',linespacing=1.65)
 if i<3:f.text(x+.17,.49,'→',color=gold,size=15)
f.text(.06,.15,'All ten shuffled CRLF stream comparisons reproduced the LF seal.',weight='bold')
save('architecture','The replay varies document order and line endings within one runtime.')
k,page,b,r=json.load(open('geometry.json'))
start(2,'How layout sorting changes reading order',f'{k}   /   page {page}   /   {len(b)} retained lines   /   earlier lines in gold, later lines in navy')
for i,seq in enumerate([list(range(len(b))),r]):
 a=box([.07+i*.46,.13,.40,.51],(0,620),(850,0))
 a.set_title(['PDF stream order','Banner-aware column order'][i],color=blue,fontsize=11,weight='bold')
 for j,h in enumerate(seq):
  x,y,u,v=b[h];a.plot([x,u],[y,y],lw=1.6,color=m.colors.to_hex(m.colors.LinearSegmentedColormap.from_list('seq',[gold,navy])(j/(len(b)-1))))
save('order','25 of 64 lines changed rank on this selected page. Both views use the same filtered lines. Rank changes do not prove accuracy.')
start(3,'All 285 passages matched their source spans','Dots show observed fidelity. Lines extend to the descriptive 95% Wilson lower bound.')
a=box([.06,.13,.88,.55],(85,104),(-1,7))
for i,x in enumerate(rows+[dict(paper='Pooled',passages=285,wilson_lower95=1/(1+1.96**2/285))]):
 y=6-i;l=float(x['wilson_lower95'])*100
 a.text(85,y,x['paper'],va='center',weight='bold');a.text(89,y,str(x['passages']),ha='right',va='center')
 a.plot([l,100],[y,y],color=blue,lw=2);a.scatter([100],[y],color=gold);a.text(101,y,f'{l:.2f}%',va='center')
for x,t in [(89,'Spans'),(100,'100%'),(103,'Lower')]:a.text(x,6.7,t,ha='right',size=9,color=grey)
save('fidelity','Overlapping spans limit independence. Exact matches measure consistency with canonical text. Omitted PDF content is outside this test.')
g=list(csv.DictReader(open('gamma.csv')))
start(4,'Gutter separation across 75 pages','20 pages scored zero, 5 scored between zero and one, and 50 scored one.')
a=box([.06,.15,.9,.53],(-4,16.6),(-1,6))
for i,x in enumerate(rows):
 a.text(-4,5-i,x['paper'],va='center',weight='bold')
 for z in g:
  if z['paper']==x['paper']:
   v=float(z['gamma_col']);j=int(z['page']);a.scatter(j,5-i,s=510,marker='s',color=blue if v==1 else '#E6EDF7' if not v else gold)
   a.text(j,5-i,str(int(v)) if v in (0,1) else f'{v:.2f}',color='white' if v else navy,ha='center',va='center',size=8)
for j in range(1,17):a.text(j,5.75,str(j),ha='center',color=grey)
a.text(-4,5.75,'Page',color=grey)
save('gutter','Scores use filtered lines and are rounded to two decimals. Blank cells indicate pages beyond the end of a paper.')
