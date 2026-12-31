"""Original CricketDream IPL innings-level descriptive research. Python 3.10+."""
import collections as C, csv, hashlib, json, random, statistics, sys, zipfile
from pathlib import Path

PLAYER='ba607b88'
PHASES=('1–6','7–15','16–20')
ROLES=('1–2','3–5','6+')
ARCHIVE=Path(sys.argv[1]); OUT=Path(sys.argv[2]); OUT.mkdir(parents=True,exist_ok=True)
def keyslot(n): return ROLES[0] if n<=2 else ROLES[1] if n<=5 else ROLES[2]
def keyphase(o): return PHASES[0] if o<6 else PHASES[1] if o<15 else PHASES[2]
def count(): return C.defaultdict(lambda:[0,0])
ref=count(); phase_ref=count(); venue_ref=count(); inning_ref=count(); opening=count()
rows=[]; cells=[]; appearances=C.Counter(); dates=[]
with zipfile.ZipFile(ARCHIVE) as z:
    for filename in sorted(z.namelist()):
        if not filename.endswith('.json'): continue
        game=json.loads(z.read(filename)); info=game['info']; day=info['dates'][0]; season=int(day[:4]); dates.append(day)
        reg=info['registry']['people']; venue=info['venue']
        if any(reg.get(x)==PLAYER for p in info.get('players',{}).values() for x in p): appearances[season]+=1
        winner=info.get('outcome',{}).get('winner')
        award=int(any(reg.get(x)==PLAYER for x in info.get('player_of_match',[])))
        for innings_no,inn in enumerate(game['innings'],1):
            if inn.get('super_over'):continue
            order=[]; target=count(); faced=C.Counter(); runs=balls=outs=zero=fours=sixes=nb=first10=first10_b=first10_zero=0
            for over in inn['overs']:
                phase=keyphase(over['over'])
                for d in over['deliveries']:
                    batter=d['batter']; pid=reg[batter]; extras=d.get('extras',{})
                    for name in (batter,d['non_striker']):
                        if name not in order:order.append(name)
                    role=keyslot(order.index(batter)+1)
                    outs+=sum(reg[w['player_out']]==PLAYER and w['kind'] not in ('retired hurt','retired not out') for w in d.get('wickets',[]))
                    if 'wides' in extras:continue
                    r=d['runs']['batter']
                    if pid!=PLAYER:
                        for table,k in ((ref,(season,phase,role)),(phase_ref,(season,phase)),(venue_ref,(season,phase,role,venue)),(inning_ref,(season,phase,role,innings_no))):
                            table[k][0]+=r;table[k][1]+=1
                    if season==2026 and role==ROLES[0]:
                        opening[(pid,batter)][0]+=r;opening[(pid,batter)][1]+=1
                    faced[pid]+=1
                    if pid!=PLAYER:continue
                    runs+=r;balls+=1;zero+=r==0;nb+='noballs' in extras
                    fours+=r==4 and not d['runs'].get('non_boundary',False);sixes+=r==6 and not d['runs'].get('non_boundary',False)
                    if balls<=10:first10+=r;first10_b+=1;first10_zero+=r==0
                    target[(phase,role)][0]+=r;target[(phase,role)][1]+=1
            name=next((x for x in order if reg[x]==PLAYER),None)
            if name is None:continue
            slot=order.index(name)+1
            opponent=next(t for t in info['teams'] if t!=inn['team'])
            result='Win' if winner==inn['team'] else 'Loss' if winner else 'No decision'
            match=filename[:-5]
            rows.append(dict(match=match,date=day,season=season,venue=venue,team=inn['team'],opponent=opponent,innings_no=innings_no,slot=slot,role=keyslot(slot),runs=runs,balls=balls,outs=outs,zero_runs=zero,fours=fours,sixes=sixes,no_balls=nb,first10_runs=first10,first10_balls=first10_b,first10_zero=first10_zero,result=result,potm=award))
            for (ph,role),(r,b) in target.items():cells.append(dict(match=match,innings_no=innings_no,season=season,phase=ph,role=role,venue=venue,runs=r,balls=b))
for c in cells:
    y,p,r,v,n,b=(c[k] for k in ('season','phase','role','venue','innings_no','balls'))
    pr,pb=ref[(y,p,r)]; vr,vb=venue_ref[(y,p,r,v)]; fr,fb=phase_ref[(y,p)]; ir,ib=inning_ref[(y,p,r,n)]
    assert pb>0 and fb>0 and ib>0
    c.update(peer_runs=pr,peer_balls=pb,expected=b*pr/pb,phase_only_expected=b*fr/fb,venue_peer_runs=vr,venue_peer_balls=vb,venue_expected=b*vr/vb if vb>=100 else None,innings_peer_runs=ir,innings_peer_balls=ib,innings_expected=b*ir/ib)
groups=C.defaultdict(list)
for c in cells:groups[(c['match'],c['innings_no'])].append(c)
for r in rows:
    cc=groups[(r['match'],r['innings_no'])]
    assert sum(c['runs'] for c in cc)==r['runs'] and sum(c['balls'] for c in cc)==r['balls']
    r['expected']=sum(c['expected'] for c in cc);r['surplus']=r['runs']-r['expected']
rows.sort(key=lambda r:(r['date'],r['match'],r['innings_no']))
cells.sort(key=lambda c:(c['season'],c['match'],c['innings_no'],PHASES.index(c['phase'])))
def csvfile(filename,s):
    with (OUT/filename).open('w') as f:
        w=csv.DictWriter(f,fieldnames=list(s[0]),lineterminator='\n');w.writeheader();w.writerows(s)
csvfile('innings.csv',rows);csvfile('benchmark-cells.csv',cells)
peers=[dict(id=pid,player=name,runs=r,balls=b,sr=100*r/b) for (pid,name),(r,b) in opening.items() if b>=150]
# Aliases should not split eligible player totals. This sample uses a distinct name per stable ID.
assert len({r['id'] for r in peers})==len(peers)
peers.sort(key=lambda r:-r['sr']);csvfile('opening-peers-2026.csv',peers)

def interval(innings):
    # Cluster bootstrap: conditional on these observed innings and fixed reference rates.
    first=random.Random(20261231); vals=[]
    for j in range(5000):
        draw=first.choices(innings,k=len(innings));b=sum(x[1] for x in draw)
        if b:vals.append(100*sum(x[0]-x[2] for x in draw)/b)
    vals.sort()
    return [vals[int((len(vals)-1)*.025)],vals[int((len(vals)-1)*.975)]] if vals else [None,None]

def summarize(rr,cc=None,ci=True):
    ids={(r['match'],r['innings_no']) for r in rr}
    if cc is None:cc=[c for c in cells if (c['match'],c['innings_no']) in ids]
    r=sum(c['runs'] for c in cc);b=sum(c['balls'] for c in cc);e=sum(c['expected'] for c in cc)
    covered=[c for c in cc if c['venue_expected'] is not None]
    clustered=C.defaultdict(lambda:[0,0,0])
    for c in cc:
        q=clustered[(c['match'],c['innings_no'])];q[0]+=c['runs'];q[1]+=c['balls'];q[2]+=c['expected']
    return dict(runs=r,balls=b,expected=e,phase_only_expected=sum(c['phase_only_expected'] for c in cc),innings_expected=sum(c['innings_expected'] for c in cc),
        venue_balls=sum(c['balls'] for c in covered),venue_runs=sum(c['runs'] for c in covered),venue_expected=sum(c['venue_expected'] for c in covered),venue_standard_expected=sum(c['expected'] for c in covered),ci=interval(list(clustered.values())) if ci else None)
def innings_summary(rr):
    vals=summarize(rr); vals.update(innings=len(rr),outs=sum(r['outs'] for r in rr),first10_runs=sum(r['first10_runs'] for r in rr),first10_balls=sum(r['first10_balls'] for r in rr),first10_zero=sum(r['first10_zero'] for r in rr),zero_runs=sum(r['zero_runs'] for r in rr),fours=sum(r['fours'] for r in rr),sixes=sum(r['sixes'] for r in rr),no_balls=sum(r['no_balls'] for r in rr),potm=sum(r['potm'] for r in rr),hundreds=sum(r['runs']>=100 for r in rr),fifties=sum(50<=r['runs']<100 for r in rr),median=statistics.median(r['runs'] for r in rr),notouts=sum(r['outs']==0 for r in rr),under10=sum(r['runs']<10 for r in rr))
    return vals
seasons=[]
for y in sorted(appearances):
    rr=[r for r in rows if r['season']==y];cc=[c for c in cells if c['season']==y]
    s=innings_summary(rr);s.update(season=y,roster_matches=appearances[y],role_innings=[sum(r['role']==k for r in rr) for k in ROLES],phases=[dict(phase=p,**summarize(rr,[c for c in cc if c['phase']==p])) for p in PHASES],outcomes=[dict(result=res,**innings_summary([r for r in rr if r['result']==res])) for res in ('Win','Loss','No decision') if any(r['result']==res for r in rr)],surplus_wins={str(t):sum(r['result']=='Win' and r['surplus']>=t for r in rr) for t in (10,15,20)})
    seasons.append(s)
# Midpoint decomposition of actual 2025 to 2026 scoring change, phase rate vs mix.
a,b=seasons[-2:];decomp=[]
for p,q in zip(a['phases'],b['phases']):
    wa,wb=p['balls']/a['balls'],q['balls']/b['balls'];ra,rb=p['runs']/p['balls'],q['runs']/q['balls']
    decomp.append(dict(phase=p['phase'],rate_points=100*(wa+wb)/2*(rb-ra),mix_points=100*(ra+rb)/2*(wb-wa)))
assert abs(sum(x['rate_points']+x['mix_points'] for x in decomp)-100*(b['runs']/b['balls']-a['runs']/a['balls']))<1e-9
summary=dict(coverage=dict(files=len(dates),start=min(dates),end=max(dates),sha256=hashlib.sha256(ARCHIVE.read_bytes()).hexdigest(),roster_matches=sum(appearances.values())),career=innings_summary(rows),seasons=seasons,roles=[dict(role=role,**innings_summary([r for r in rows if r['role']==role])) for role in ROLES],opening_peers=peers,innings2026=[r for r in rows if r['season']==2026],decomposition=decomp,impact_thresholds=[dict(threshold=t,wins=sum(r['result']=='Win' and r['surplus']>=t for r in rows)) for t in (10,15,20)])
(OUT/'summary.json').write_text(json.dumps(summary,ensure_ascii=False,indent=2)+'\n')
(OUT/'INPUT-CHECKSUMS.txt').write_text(summary['coverage']['sha256']+'  ipl_json.zip\n')
print(f"Analyzed {len(dates)} matches, {len(rows)} target batting innings and {len(cells)} cells.")
