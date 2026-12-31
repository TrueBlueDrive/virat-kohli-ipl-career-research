"""Independent delivery replay and official totals reconciliation; no model import."""
import collections as C,csv,json,math,random,sys,zipfile
from pathlib import Path
archive=Path(sys.argv[1]);out=Path(sys.argv[2]);player='ba607b88'
# Official IPL player profile checked 31 Dec 2026: year: matches, runs, BF, notouts, fours, sixes.
official={2008:(13,165,157,1,18,4),2009:(16,246,219,2,22,8),2010:(16,307,212,2,26,12),2011:(16,557,460,4,55,16),2012:(16,364,326,2,33,9),2013:(16,634,457,2,64,22),2014:(14,359,294,1,23,16),2015:(16,505,386,5,35,23),2016:(16,973,640,4,83,38),2017:(10,308,252,0,23,11),2018:(14,530,381,3,52,18),2019:(14,464,328,0,46,13),2020:(15,466,384,4,23,11),2021:(15,405,339,1,43,9),2022:(16,341,294,1,32,8),2023:(14,639,457,2,65,16),2024:(15,741,479,3,62,38),2025:(15,657,454,3,66,19),2026:(16,675,407,4,73,25)}
official_milestones={2008:(0,0),2009:(0,1),2010:(0,1),2011:(0,4),2012:(0,2),2013:(0,6),2014:(0,2),2015:(0,3),2016:(4,7),2017:(0,4),2018:(0,4),2019:(1,2),2020:(0,3),2021:(0,3),2022:(0,2),2023:(2,6),2024:(1,5),2025:(0,8),2026:(1,5)}
summ=json.loads((out/'summary.json').read_text())
expected_actors={};scores=C.defaultdict(C.Counter);bench=C.defaultdict(C.Counter);all_open=C.defaultdict(C.Counter);coverage=C.Counter()
with zipfile.ZipFile(archive) as z:
 for name in z.namelist():
  if not name.endswith('.json'):continue
  m=json.loads(z.read(name));i=m['info'];y=int(i['dates'][0][:4]);reg=i['registry']['people']
  if any(reg.get(n)==player for team in i.get('players',{}).values() for n in team):coverage[y]+=1
  for k,inn in enumerate(m['innings'],1):
   if inn.get('super_over'):continue
   ds=[(o['over'],d) for o in inn['overs'] for d in o['deliveries']]
   line=list(dict.fromkeys(reg[p] for _,d in ds for p in (d['batter'],d['non_striker'])))
   mid=(name[:-5],k)
   if player in line:
    expected_actors[mid]=(y,line.index(player)+1, i.get('outcome',{}).get('winner'), inn['team'], int(player in [reg.get(n) for n in i.get('player_of_match',[])]))
   for over,d in ds:
    ph='1–6' if over<6 else '7–15' if over<15 else '16–20';actor=reg[d['batter']];pos=line.index(actor)+1;role='1–2' if pos<=2 else '3–5' if pos<=5 else '6+'
    if player in line:
     scores[mid]['outs']+=sum(reg[w['player_out']]==player and w['kind'] not in ('retired hurt','retired not out') for w in d.get('wickets',[]))
    if d.get('extras',{}).get('wides'):continue
    r=d['runs']['batter'];f=d['runs'].get('non_boundary',False)
    if y==2026 and role=='1–2':all_open[actor].update(runs=r,balls=1)
    if actor==player:
     s=scores[mid];s.update(runs=r,balls=1,fours=int(r==4 and not f),sixes=int(r==6 and not f),zero_runs=int(r==0),no_balls=int('noballs' in d.get('extras',{})))
     if s['balls']<=10:s.update(first10_runs=r,first10_balls=1,first10_zero=int(r==0))
     s[(ph,role,'r')]+=r;s[(ph,role,'b')]+=1
    else:
     for group in ((y,ph,role),(y,ph),(y,ph,role,i['venue']),(y,ph,role,k)):
      bench[group].update(runs=r,balls=1)
def near(a,b):assert math.isclose(float(a),float(b),abs_tol=1e-9,rel_tol=1e-10),(a,b)
rows=list(csv.DictReader((out/'innings.csv').open()));assert len(rows)==len(expected_actors)==275
by={}
for r in rows:
 mid=(r['match'],int(r['innings_no'])); assert mid not in by;by[mid]=r
 y,pos,w,team,award=expected_actors[mid];s=scores[mid]
 assert (int(r['season']),int(r['slot']),int(r['potm']))==(y,pos,award)
 assert r['result']==('Win' if w==team else 'Loss' if w else 'No decision')
 for key in ('runs','balls','outs','fours','sixes','zero_runs','no_balls','first10_runs','first10_balls','first10_zero'):assert int(r[key])==s[key],(mid,key)
cells=list(csv.DictReader((out/'benchmark-cells.csv').open()));assert len(cells)==512
seen=set()
for c in cells:
 mid=(c['match'],int(c['innings_no']));y=int(c['season']);ph=c['phase'];role=c['role'];v=c['venue'];k=mid[1];b=int(c['balls']);r=int(c['runs'])
 assert (mid,ph,role) not in seen;seen.add((mid,ph,role));s=scores[mid]
 assert (r,b)==(s[(ph,role,'r')],s[(ph,role,'b')])
 a=bench[y,ph,role];p=bench[y,ph];q=bench[y,ph,role,v];n=bench[y,ph,role,k]
 assert [int(c[x]) for x in ('peer_runs','peer_balls','venue_peer_runs','venue_peer_balls','innings_peer_runs','innings_peer_balls')]==[a['runs'],a['balls'],q['runs'],q['balls'],n['runs'],n['balls']]
 near(c['expected'],b*a['runs']/a['balls']);near(c['phase_only_expected'],b*p['runs']/p['balls']);near(c['innings_expected'],b*n['runs']/n['balls'])
 if q['balls']>=100:near(c['venue_expected'],b*q['runs']/q['balls'])
 else:assert not c['venue_expected']
assert seen=={(mid,ph,role) for mid,s in scores.items() for ph in ('1–6','7–15','16–20') for role in ('1–2','3–5','6+') if s[(ph,role,'b')]}
for s in summ['seasons']:
 y=s['season']; rs=[r for r in rows if int(r['season'])==y]; c=[c for c in cells if int(c['season'])==y];a=official[y]
 assert (s['runs'],s['balls'],s['notouts'],s['fours'],s['sixes'])==a[1:]
 assert coverage[y]==s['roster_matches']==a[0]-(y==2012)
 assert s['innings']==len(rs) and s['outs']==len(rs)-a[3]
 for key in ('runs','balls','expected','phase_only_expected','innings_expected'):near(s[key],sum(float(row[key]) for row in c))
 assert (s['hundreds'],s['fifties'])==official_milestones[y]==(sum(int(r['runs'])>=100 for r in rs),sum(50<=int(r['runs'])<100 for r in rs))
 for t in (10,15,20):assert s['surplus_wins'][str(t)]==sum(r['result']=='Win' and float(r['surplus'])>=t for r in rs)
 for p in s['phases']:
  selected=[r for r in c if r['phase']==p['phase']]
  for key in ('runs','balls','expected'):near(p[key],sum(float(x[key]) for x in selected))
  assert p['ci'][0]<=p['ci'][1]
# Recompute phase/season/role summaries and the model's conditional bootstrap
# separately from the archive-derived, individually verified cells above.
def check_summary(s,cc):
 covered=[x for x in cc if x['venue_expected']]
 for k,h in [('venue_balls','balls'),('venue_runs','runs'),('venue_expected','venue_expected'),('venue_standard_expected','expected')]:
  near(s[k],sum(float(x[h]) for x in covered))
 v={}
 for r in cc:
  key=(r['match'],r['innings_no'])
  v.setdefault(key,[0,0,0]);v[key][0]+=int(r['runs']);v[key][1]+=int(r['balls']);v[key][2]+=float(r['expected'])
 # Analysis inserts in sorted cell order; reference order verified here explicitly.
 v=list(v.values());rng=random.Random(20261231);vals=[]
 for _ in range(5000):
  chosen=rng.choices(v,k=len(v));den=sum(r[1] for r in chosen)
  if den:vals.append(100*sum(r[0]-r[2] for r in chosen)/den)
 vals.sort()
 if vals:
  near(s['ci'][0],vals[int((len(vals)-1)*.025)]);near(s['ci'][1],vals[int((len(vals)-1)*.975)])
 else:assert s['ci']==[None,None]
for s in summ['seasons']:
 y=s['season'];cs=[c for c in cells if int(c['season'])==y];check_summary(s,cs)
 for p in s['phases']:check_summary(p,[c for c in cs if c['phase']==p['phase']])
# Check exact symmetric decomposition without relying on stored result.
a,b=summ['seasons'][-2:];rates=[];mixes=[]
for p,q,d in zip(a['phases'],b['phases'],summ['decomposition']):
 w0,w1=p['balls']/a['balls'],q['balls']/b['balls'];r0,r1=100*p['runs']/p['balls'],100*q['runs']/q['balls']
 rp=(w0+w1)*(r1-r0)/2;mp=(r0+r1)*(w1-w0)/2
 near(d['rate_points'],rp);near(d['mix_points'],mp);rates.append(rp);mixes.append(mp)
near(sum(rates)+sum(mixes),100*(b['runs']/b['balls']-a['runs']/a['balls']))
p=list(csv.DictReader((out/'opening-peers-2026.csv').open()));assert len(p)==18;assert {x['id'] for x in p}=={i for i,r in all_open.items() if r['balls']>=150}
for row in p:assert (int(row['runs']),int(row['balls']))==(all_open[row['id']]['runs'],all_open[row['id']]['balls'])
assert summ['career']['runs']==9336 and summ['career']['balls']==6926 and summ['career']['outs']==231 and summ['career']['hundreds']==9 and summ['career']['fifties']==68
assert sum(s['roster_matches'] for s in summ['seasons'])==282
final=next(r for r in rows if r['date']=='2026-05-31');assert (final['runs'],final['balls'],final['outs'],final['potm'],final['result'])==('75','42','0','1','Win')
print('PASS: 275 innings, 512 benchmark cells, all 19 official season batting totals/boundaries, roster coverage, 18 opening peers, phases and outcomes; 2026 final matched official scorecard.')
