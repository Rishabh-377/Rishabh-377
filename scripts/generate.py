#!/usr/bin/env python3
"""PHANTOM / generate GitHub-compatible graphics. No data leaves GitHub except public metrics."""
import argparse, datetime as dt, hashlib, html, io, json, math, os, random, tempfile, time, urllib.request, urllib.error
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont
ROOT=Path(__file__).resolve().parents[1]; USER='Rishabh-377'; W=1000
RED='#ff4653'; MUT='#a8afbd'; FG='#f3f4f6'; DARK='#080a0e'
PROJECTS=[('DSA-FORGE','Structured algorithm practice, revision and interview preparation.','React / Express / PostgreSQL','DSA-FORGE'),('RevPilot','AI-assisted payment recovery with deterministic financial guardrails.','Python / FastAPI / Applied AI','RevPilot'),('Shopping Ledger','Local-only Chrome extension for verified Flipkart expenditure.','JavaScript / Browser APIs','shopping-ledger'),('LAST SET','Vintage bodybuilding music and workout dashboard.','HTML / CSS / JavaScript','LAST-SET')]
def esc(v):return html.escape(str(v),quote=True)
def txt(x,y,v,s=18,c=FG,w=500,ls=0,a='start'):
 return f'<text x="{x}" y="{y}" fill="{c}" font-family="Arial,Helvetica,sans-serif" font-size="{s}" font-weight="{w}" letter-spacing="{ls}" text-anchor="{a}">{esc(v)}</text>'
def rect(x,y,w,h,c,st='none',r=0,extra=''):return f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="{r}" fill="{c}" stroke="{st}" {extra}/>'
def p(d,c='none',st='none',extra=''):return f'<path d="{d}" fill="{c}" stroke="{st}" {extra}/>'
def poly(pts,c,st='none',extra=''):return f'<polygon points="{" ".join(f"{x:.2f},{y:.2f}" for x,y in pts)}" fill="{c}" stroke="{st}" {extra}/>'
def circ(x,y,r,c,st='none',extra=''):return f'<circle cx="{x}" cy="{y}" r="{r}" fill="{c}" stroke="{st}" {extra}/>'
def line(x,y,x2,y2,c='#47505d',extra=''):return p(f'M{x} {y}L{x2} {y2}','none',c,extra)
def lab(x,y,v):return txt(x,y,v,12,RED,700,3)
def fmt(v):return '—' if v is None else f'{v:,}'
def frame(h,b,title):
 return f'''<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 1000 {h}" width="1000" height="{h}" role="img" aria-label="{esc(title)}"><title>{esc(title)}</title><defs>
 <linearGradient id="bg" x2="85%" y2="100%"><stop stop-color="#151923"/><stop offset=".5" stop-color="#080a0e"/><stop offset="1" stop-color="#181015"/></linearGradient>
 <linearGradient id="panel" x2="65%" y2="100%"><stop stop-color="#292e3a"/><stop offset=".18" stop-color="#171c25"/><stop offset="1" stop-color="#0c0f16"/></linearGradient>
 <linearGradient id="steel" x2="85%" y2="100%"><stop stop-color="#ffffff"/><stop offset=".5" stop-color="#a9b0bb"/><stop offset="1" stop-color="#535c69"/></linearGradient>
 <linearGradient id="coat" x2="100%" y2="70%"><stop stop-color="#434b58"/><stop offset=".35" stop-color="#171b23"/><stop offset=".78" stop-color="#080a0d"/><stop offset="1" stop-color="#303742"/></linearGradient>
 <linearGradient id="skin" x2="100%" y2="75%"><stop stop-color="#c7a395"/><stop offset=".5" stop-color="#8c6c63"/><stop offset="1" stop-color="#3c2e31"/></linearGradient>
 <radialGradient id="glow"><stop stop-color="#a9162b" stop-opacity=".66"/><stop offset="1" stop-color="#12090e" stop-opacity="0"/></radialGradient>
 <pattern id="grid" width="30" height="30" patternUnits="userSpaceOnUse"><path d="M30 0H0V30" fill="none" stroke="#526078" stroke-opacity=".12"/></pattern>
 <clipPath id="clip"><rect x="1" y="1" width="998" height="{h-2}" rx="16"/></clipPath></defs>
 <rect x="1" y="1" width="998" height="{h-2}" rx="16" fill="url(#bg)" stroke="#525965" stroke-width="2"/><g clip-path="url(#clip)"><rect width="1000" height="{h}" fill="url(#grid)"/><ellipse cx="815" cy="{h*.46}" rx="340" ry="{h*.9}" fill="url(#glow)"/>{b}</g><path d="M16 53V16H54 M946 {h-16}H984V{h-53}" fill="none" stroke="#ff4653" stroke-width="2"/><path d="M65 9H300 M700 {h-9}H935" stroke="#727b89" opacity=".45"/></svg>'''
def skull(x,y,s=1,c='url(#steel)'):
 return f'<g transform="translate({x} {y}) scale({s})">'+p('M-48 -67 Q0 -91 48 -67 Q77 -48 70 -4 L56 20 41 25 36 75 23 75 20 33 10 35 9 86 -3 86 -7 35 -16 33 -21 75 -34 75 -39 25 -55 20 -70 -4 Q-77 -48 -48 -67Z',c)+p('M-57 -26 -8 -10 -18 10 -46 4Z M57 -26 8 -10 18 10 46 4Z M0 9 -10 31 10 31Z','#080a0e')+'</g>'
def panel(x,y,w,h):
 return rect(x+5,y+7,w,h,'#030406','none',8)+rect(x,y,w,h,'url(#panel)','#424957',8)+line(x+10,y+1,x+w-10,y+1,'#87919e','opacity=".55"')+line(x+1,y+12,x+1,y+h-12,'#68717f','opacity=".45"')
def metric(x,y,w,v,name):return panel(x,y,w,76)+txt(x+14,y+34,fmt(v),30,FG,800)+txt(x+14,y+58,name,12,MUT,600)+rect(x+w-11,y+13,3,17,RED,'none',1)
def character(x,y,s=1):
 # Original comic-inspired faceted figure: no borrowed panels or image hotlinks.
 b=p('M-140 233 -127 43 -88 -8 -61 -20 61 -20 88 -8 127 43 140 233 81 266 -77 266Z','#06080b','#4b5361','stroke-width="2"')
 b+=p('M-140 233 -121 49 -77 -4 -42 13 -54 74 -72 201 -77 266Z','url(#coat)','#414956')+p('M140 233 121 49 77 -4 42 13 54 74 72 201 77 266Z','url(#coat)','#414956')
 b+=p('M-77 -5 -53 14 -65 88 -41 65 -47 143 -84 250 -108 229 -86 79Z','#242b36','#525c6a')+p('M77 -5 53 14 65 88 41 65 47 143 84 250 108 229 86 79Z','#10141c','#49505d')
 b+=p('M-49 23 -28 11 28 11 49 23 58 172 39 230 -39 230 -58 172Z','url(#panel)','#535b67')+skull(0,115,.62)+p('M-47 193H47L53 217H-53Z','#171b24','#59616d')+rect(-19,198,38,15,'#677280','#b0b6bd',2)
 b+=p('M-34 -36 -33 14 0 38 33 14 34 -36Z','url(#skin)','#2c252a')+p('M-51 -111 -43 -148 -21 -166 23 -166 51 -141 57 -104 45 -54 28 -31 0 -20 -28 -31 -45 -54Z','url(#skin)','#272b32','stroke-width="2"')
 b+=p('M-54 -110 -60 -145 -40 -171 -13 -180 20 -175 42 -180 60 -148 56 -106 40 -127 34 -149 -16 -143 -40 -127Z','#14171e','#474e5a')+p('M-48 -108 -16 -102 -8 -90 -40 -94Z M48 -108 16 -102 8 -90 40 -94Z','#241d22')+p('M-38 -100 -17 -96 -24 -92Z M38 -100 17 -96 24 -92Z','#d9dde4')+p('M0 -102 -9 -70 7 -68 14 -76Z','#5d4544')+p('M-20 -50 -2 -54 20 -50 12 -43 -13 -43Z','#382a2d')+p('M-43 -79 -29 -62 -26 -37 -45 -54Z M43 -79 29 -62 26 -37 45 -54Z','#574244')+p('M-31 -150 -16 -166 11 -169 M-118 65 -130 208 M115 64 128 208','none','#a3aebc','stroke-width="2" opacity=".5"')
 return f'<g transform="translate({x} {y}) scale({s})">{b}</g>'
def mark(data):return 'DEMO / SYNTHETIC DATA' if data.get('demo') else ('GITHUB / '+data['updated'] if data.get('updated') else 'AWAITING FIRST SUCCESSFUL SYNC')
def fetch(url,token,payload=None):
 headers={'Accept':'application/vnd.github+json','User-Agent':'phantom-profile'}
 if token:headers['Authorization']='Bearer '+token
 if payload is not None:headers['Content-Type']='application/json'
 req=urllib.request.Request(url,headers=headers,data=json.dumps(payload).encode() if payload is not None else None)
 for attempt in range(3):
  try:
   with urllib.request.urlopen(req,timeout=25) as r:return json.load(r)
  except (urllib.error.URLError,TimeoutError) as e:
   if isinstance(e,urllib.error.HTTPError) and e.code not in (429,500,502,503,504):raise
   if attempt==2:raise
   time.sleep(2**attempt)
def live_data():
 token=os.environ.get('GITHUB_TOKEN');
 if not token:raise RuntimeError('GITHUB_TOKEN required')
 repos=[]
 for page in range(1,101):
  batch=fetch(f'https://api.github.com/users/{USER}/repos?type=owner&per_page=100&page={page}',token)
  if not isinstance(batch,list):raise ValueError('Unexpected repository response')
  repos.extend(r for r in batch if not r['private'] and not r['fork'])
  if len(batch)<100:break
 else:raise RuntimeError('Pagination limit reached')
 profile=fetch(f'https://api.github.com/users/{USER}',token)
 end=dt.datetime.now(dt.timezone.utc);start=end-dt.timedelta(days=364)
 q='query($login:String!,$from:DateTime!,$to:DateTime!){user(login:$login){contributionsCollection(from:$from,to:$to){contributionCalendar{totalContributions weeks{contributionDays{date contributionCount weekday}}}}}}'
 result=fetch('https://api.github.com/graphql',token,{'query':q,'variables':{'login':USER,'from':start.replace(hour=0,minute=0,second=0,microsecond=0).isoformat(),'to':end.isoformat()}})
 if result.get('errors'):raise RuntimeError('GitHub contribution query failed: '+str(result['errors']))
 cal=result['data']['user']['contributionsCollection']['contributionCalendar']; days=[d for w in cal['weeks'] for d in w['contributionDays']]
 if not days or sum(d['contributionCount'] for d in days)!=cal['totalContributions']:raise ValueError('Invalid contribution calendar')
 return {'repos':len(repos),'stars':sum(r['stargazers_count'] for r in repos),'forks':sum(r['forks_count'] for r in repos),'followers':profile['followers'],'following':profile['following'],'top':sorted([(r['name'],r['stargazers_count']) for r in repos],key=lambda v:(-v[1],v[0]))[:4],'project_stars':{r['name']:r['stargazers_count'] for r in repos},'weeks':cal['weeks'],'total':cal['totalContributions'],'updated':end.strftime('%Y-%m-%d %H:%M UTC')}
def demo_data():
 rng=random.Random(377); end=dt.date(2026,12,10);start=end-dt.timedelta(days=364);weeks=[]
 for i in range(365):
  d=start+dt.timedelta(days=i);wd=(d.weekday()+1)%7
  if i==0 or wd==0:weeks.append({'contributionDays':[]})
  n=0 if rng.random()<.53 else rng.randint(1,12)+(rng.randint(10,28) if rng.random()<.08 else 0)
  weeks[-1]['contributionDays'].append({'date':str(d),'weekday':wd,'contributionCount':n})
 return {'demo':True,'repos':12,'stars':28,'forks':4,'followers':16,'following':9,'top':[('DSA-FORGE',15),('RevPilot',8),('LAST-SET',3),('shopping-ledger',2)],'project_stars':{'DSA-FORGE':15,'RevPilot':8,'LAST-SET':3,'shopping-ledger':2},'weeks':weeks,'total':sum(d['contributionCount'] for w in weeks for d in w['contributionDays']),'updated':'DEMO'}
def cells(data):return [(i,d['weekday'],d['contributionCount'],d['date']) for i,w in enumerate(data.get('weeks',[])) for d in w['contributionDays']]
def streaks(data):
 days=sorted(cells(data),key=lambda x:x[3]); best=run=active=0
 for _,_,n,_ in days:
  active+=int(n>0);run=run+1 if n else 0;best=max(best,run)
 if days and days[-1][2]==0:
  run=0
  for _,_,n,_ in reversed(days[:-1]):
   if not n:break
   run+=1
 return active,run,best

def rain(h,phase=0):
 rng=random.Random(72);b=''
 for i in range(70):
  x=rng.randint(590,990);y=rng.randint(-40,h);length=rng.randint(9,32);opacity=rng.uniform(.05,.21)
  b+=p(f'M{x} {y}l-9 {length}','none','#b4bdcd',f'stroke-width="1" opacity="{opacity:.2f}"')
 return b

def hero(data,anim=False):
 b=''
 # Backlit concentric rings and skyline silhouettes.
 for i in range(18):
  x=570+i*24;h=32+(i*73)%140;b+=rect(x,380-h,20,h,'#111722','#32323c')
 for r in (102,151,194):b+=circ(780,210,r,'none','#47434d','stroke-dasharray="4 10" opacity=".72"')
 b+=p('M590 210H967 M780 16V409','none','#626975','stroke-dasharray="4 8" opacity=".3"')
 b+=character(785,221,.95)+rain(470)+lab(44,58,'PHANTOM PROTOCOL  /  PERSONNEL 0377')+txt(42,139,'RISHABH',76,FG,900,-2)+txt(42,218,'KUMAR',76,FG,900,-2)+txt(46,252,'Software engineering / Full-stack / Applied AI',19,MUT,600)+line(46,278,557,278,'#46505c')+lab(46,310,'BUILD. BREAK. REBUILD.')+txt(46,341,'@RISHABH-377',14,MUT,700,3)
 for i,(k,n) in enumerate([('repos','Public repos'),('stars','Stars earned'),('followers','Followers')]):b+=metric(46+i*172,359,160,data.get(k),n)
 b+=txt(955,447,'PHANTOM / '+('DEMO' if data.get('demo') else 'ONLINE' if data else 'SYNC PENDING'),11,MUT,700,2,'end')
 return frame(470,b,'Rishabh Kumar | The Phantom Protocol')

def city(data):
 cs=cells(data);maximum=max([n for _,_,n,_ in cs]+[1]);b=lab(42,46,'05 / HELL’S KITCHEN')+txt(42,82,'The contribution city',32,FG,800)+txt(42,108,'One plot per calendar day. Height follows log(1 + contributions), capped for readability.',14,MUT)
 # Two-axis isometric projection, front-facing side faces, roofs and lit window rows.
 def xy(i,j):return (116+i*15.45-j*10.6,225+i*2.5+j*7.0)
 def prism(i,j,n,date):
  x,y=xy(i,j);a=(x,y);bb=(x+14.1,y+2.28);cc=(x+4.4,y+8.72);dd=(x-9.7,y+6.44);h=0 if n==0 else min(130,9+30*math.log1p(n));top=[(u,v-h) for u,v in [a,bb,cc,dd]]
  out=poly([a,bb,cc,dd],'#171d28','#394353','stroke-width=".7"')
  if not n:return f'<g><title>{esc(date)}: 0 contributions</title>{out}</g>'
  out+=poly([top[1],top[2],cc,bb],'#59232e','#23202c','stroke-width=".6"')+poly([top[2],top[3],dd,cc],'#26303f','#131822','stroke-width=".6"')+poly(top,'#b34c56' if n<maximum*.65 else '#f2e4e5','#d57c82','stroke-width=".7"')
  for off in range(6,int(h)-2,9):
   yy=top[2][1]+off;out+=line(top[2][0]-2,yy-.33,top[2][0]-10,yy-1.63,'#f24e59','stroke-width="1.4" opacity=".85"')
  if n>=maximum*.75:out+=circ(top[0][0]+2,top[0][1]+2,1.6,'#fff')
  return f'<g><title>{esc(date)}: {n} contributions</title>{out}</g>'
 # Calendar absent: no simulated buildings on deploy.
 if cs:
  base=[xy(-.7,-.5),xy(len(data['weeks'])+.2,-.5),xy(len(data['weeks'])+.2,7.5),xy(-.7,7.5)];b+=poly([(x,y+13) for x,y in base],'#05070b','#2b303c')+poly(base,'#101520','#586172')
  for i,j,n,date in sorted(cs,key=lambda z:xy(z[0],z[1])[1]):b+=prism(i,j,n,date)
  seen=set()
  for i,j,n,date in cs:
   month=date[:7]
   if month not in seen:
    seen.add(month);x,y=xy(i,0);b+=txt(x-2,y+65,dt.date.fromisoformat(date).strftime('%b'),10,MUT,600,0,'middle')
 else:b+=txt(500,278,'Awaiting real GitHub calendar',26,MUT,600,0,'middle')+txt(500,308,'The skyline will appear after the first successful refresh.',15,MUT,500,0,'middle')
 b+=line(42,480,958,480,'#414a58')+rect(43,500,12,12,'#171d28','#394353',2)+txt(64,511,'No activity',12,MUT)+rect(175,500,12,12,'#b34c56','none',2)+txt(196,511,'Active day',12,MUT)+rect(307,500,12,12,'#f2e4e5','none',2)+txt(328,511,'High activity',12,MUT)+txt(958,511,mark(data),11,MUT,600,0,'end')
 return frame(535,b,'Hell’s Kitchen contribution city')

def color(n,m):return '#232a36' if not n else ['#672b37','#a63946','#e04c58','#ffd1d4'][min(3,int(3*math.log1p(n)/math.log1p(max(1,m))))]
def calendar(data):
 cs=cells(data);m=max([n for _,_,n,_ in cs]+[1]);b=lab(42,40,'06 / THE PHANTOM HUNT')+txt(42,73,'Contribution calendar',27,FG,800)
 for i,j,n,date in cs:b+=rect(45+i*17.1,91+j*17,14,14,color(n,m),'none',2)
 if not cs:b+=txt(500,145,'Awaiting real GitHub calendar',20,MUT,600,0,'middle')
 b+=txt(42,237,'Darker to brighter = more activity. Each square is one day.',13,MUT)+txt(958,237,mark(data),11,MUT,500,0,'end')
 return frame(258,b,'Static contribution calendar')

def other_svgs(data):
 b=lab(42,45,'01 / CLASSIFIED PERSONNEL')+panel(42,69,264,250)+character(175,190,.47)+txt(174,300,'PERSONNEL / 0377',12,MUT,700,2,'middle')+txt(338,104,'The developer behind the code.',31,FG,800)+txt(338,149,'B.Tech Computer Science  /  2025–2029',22,FG,700)+txt(338,181,'PW Institute of Innovation',18,MUT)+txt(338,219,'Building full-stack software, practicing algorithms',18,MUT)+txt(338,245,'and exploring applied AI and open-source systems.',18,MUT)+lab(338,294,'ENGINEERING / ALGORITHMS / AI');yield 'about',frame(345,b,'Personnel dossier')
 b=lab(42,45,'02 / ENGINEERING ARSENAL')+txt(42,81,'Tools of the trade',30,FG,800)+skull(144,213,.94)
 tech=['C / C++','Java','Python','JavaScript','TypeScript','React','Node.js / Express','Spring Boot','PostgreSQL','MySQL / SQLite','Git / GitHub','HTML / CSS']
 for i,name in enumerate(tech):
  x=260+i%3*230;y=103+i//3*59;b+=panel(x,y,214,47)+rect(x+10,y+11,3,25,RED,'none',1)+txt(x+23,y+30,name,15,FG,700)
 yield 'arsenal',frame(365,b,'Engineering arsenal')
 b=lab(42,44,'03 / INTELLIGENCE DASHBOARD')+txt(42,79,'Field intelligence',30,FG,800)+panel(42,103,246,286)+line(165,103,165,132,'#9ca5b3')+skull(165,218,.69)+txt(165,310,'RISHABH KUMAR',15,FG,800,1,'middle')+txt(165,337,'@Rishabh-377',14,MUT,500,0,'middle')+txt(165,366,'ID / 0377',11,RED,700,2,'middle')
 for i,(k,name) in enumerate([('repos','Owned public repos'),('stars','Stars earned'),('forks','Forks received'),('followers','Followers')]):b+=metric(311+i%2*328,103+i//2*88,310,data.get(k),name)
 b+=lab(312,301,'TOP REPOSITORIES BY STARS')
 for i,(name,n) in enumerate(data.get('top',[])):
  y=327+i*24;b+=txt(312,y,name[:27],13,MUT,600)+rect(552,y-11,340,9,'#252d39','none',3)+rect(552,y-11,340*n/max([v for _,v in data['top']]+[1]),9,RED,'none',3)+txt(946,y,n,12,FG,700,0,'end')
 if not data:b+=txt(312,332,'Waiting for GitHub refresh',15,MUT)
 b+=txt(42,439,mark(data)+'  /  Repository totals exclude forks.',12,MUT);yield 'dashboard',frame(462,b,'GitHub intelligence dashboard')
 for i,(name,desc,stack,repo) in enumerate(PROJECTS,1):
  b=panel(32,20,936,124)+lab(53,49,f'MISSION FILE / 0{i}')+txt(53,84,name,30,FG,800)+txt(54,108,desc,15,MUT)+txt(54,131,stack,12,'#f19aa1',600)+skull(879,82,.45)+txt(948,49,'★ '+fmt(data.get('project_stars',{}).get(repo)),12,MUT,700,0,'end')+p('M937 88h20m-9 -9 9 9 -9 9','none',RED,'stroke-width="2"');yield f'project-{i}',frame(164,b,name)
 a,s,l=streaks(data);b=lab(42,45,'04 / ACTIVITY TELEMETRY')+txt(42,82,'Rolling-year activity',30,FG,800)
 for i,(v,n) in enumerate([(data.get('total'),'Contributions'),(a if data else None,'Active days'),(s if data else None,'Current streak'),(l if data else None,'Longest streak')]):b+=metric(42+i*231,104,218,v,n)
 b+=txt(42,210,mark(data)+' / GitHub-visible activity',12,MUT);yield 'activity',frame(235,b,'Contribution activity metrics')
 # Seven-day chronological groups, radar spokes proportional to weekly totals.
 b=lab(42,44,'07 / ACTIVITY RADAR')+txt(42,80,'Signal intelligence',29,FG,800)+txt(42,109,'Last 12 calendar weeks',15,MUT);weeks=data.get('weeks',[])[-12:];counts=[sum(d['contributionCount'] for d in w['contributionDays']) for w in weeks];mx=max(counts+[1]);cx,cy=748,155
 for r in (31,62,93,124):b+=circ(cx,cy,r,'none','#414b5b','stroke-width="1"')
 for i,n in enumerate(counts):
  ang=2*math.pi*i/12-math.pi/2;xx=cx+124*math.cos(ang);yy=cy+124*math.sin(ang);b+=line(cx,cy,xx,yy,'#37404d');r=124*n/mx;b+=line(cx,cy,cx+r*math.cos(ang),cy+r*math.sin(ang),RED,'stroke-width="4" stroke-linecap="round"');b+=circ(cx+r*math.cos(ang),cy+r*math.sin(ang),3,FG)
 b+=txt(42,163,'Weekly totals determine signal length.',16,MUT)+txt(42,195,'Scale: 0 to '+(str(mx) if counts else '—')+' contributions per week.',16,MUT)+txt(42,245,mark(data),12,MUT);yield 'radar',frame(310,b,'Weekly contribution radar')
 b=lab(42,45,'08 / OPEN CHANNEL')+txt(42,104,'Let’s build something.',42,FG,900)+txt(44,145,'Open to internships, collaborations and engineering conversations.',18,MUT)+lab(44,195,'GITHUB / @RISHABH-377')+skull(851,121,.77);yield 'connect',frame(242,b,'Connect on GitHub')

def font(size):
 try:return ImageFont.truetype('DejaVuSans-Bold.ttf',size)
 except OSError:return ImageFont.load_default(size=size)
def rgba_svg(s):
 import cairosvg
 return Image.open(io.BytesIO(cairosvg.svg2png(bytestring=s.encode()))).convert('RGBA')
def save_gif(frames,dest,duration):
 # Fixed palette per frame optimized by Pillow; no external services.
 # A shared palette enables GIF delta compression; lower the palette size, not resolution.
 palette=frames[0].convert('RGB').quantize(colors=112,method=Image.Quantize.MEDIANCUT)
 frames=[im.convert('RGB').quantize(palette=palette,dither=Image.Dither.NONE) for im in frames]
 frames[0].save(dest,save_all=True,append_images=frames[1:],duration=duration,loop=0,optimize=True,disposal=1)
def atmosphere(base,dest,kind):
 w,h=base.size;frames=[];rng=random.Random(125);drops=[(rng.randrange(w),rng.randrange(h),rng.randrange(10,27)) for _ in range(68)]
 for k in range(24):
  im=base.copy();layer=Image.new('RGBA',im.size);d=ImageDraw.Draw(layer)
  for x,y,l in drops:
   yy=(y+k*11)%h;d.line((x,yy,x-8,yy+l),fill=(192,203,219,32 if kind=='hero' else 22),width=1)
  if kind=='radar':
   a=k*15;d.pieslice((624,31,872,279),start=a,end=a+34,fill=(255,65,76,28));d.line((748,155,748+124*math.cos(math.radians(a+34)),155+124*math.sin(math.radians(a+34))),fill=(255,65,76,165),width=2)
  elif kind=='hero':
   # Pulsing ring and moving scanner behind/far from the main text.
   alpha=int(45+35*(1+math.sin(k*math.tau/24)));d.arc((593,18,974,399),start=k*15,end=k*15+65,fill=(255,65,76,alpha),width=3)
  else:
   xx=40+int((w-80)*k/23);d.line((xx,145,xx,468),fill=(255,63,76,60),width=2)
   for j in range(5):d.line((xx-j*3,145,xx-j*3,468),fill=(255,63,76,16),width=3)
  im.alpha_composite(layer);frames.append(im)
 save_gif(frames,dest,100)
def hunt(data,dest):
 cs=cells(data);base=rgba_svg(calendar(data));w,h=base.size
 if not cs:save_gif([base],dest,100);return
 m=max(n for _,_,n,_ in cs) or 1;by={(i,j):(n,date) for i,j,n,date in cs};route=[]
 # Serpentine contiguous traversal; animate activating real cells, not merely scanning.
 for i in range(len(data['weeks'])):
  for j in (range(7) if i%2==0 else range(6,-1,-1)):
   if (i,j) in by:route.append((i,j))
 def center(c):return (52+c[0]*17.1,98+c[1]*17)
 frames=[];visited=set();step=3
 for stop in range(step,len(route)+step,step):
  visited.update(route[max(0,stop-step):stop]);im=base.copy();d=ImageDraw.Draw(im)
  for i,j in visited:
   n,_=by[i,j];x,y=center((i,j));d.rounded_rectangle((x-7,y-7,x+7,y+7),radius=2,fill=(22,25,32) if not n else (min(255,100+int(155*math.log1p(n)/math.log1p(m))),48,61));
   if n:d.point((int(x),int(y)),fill=(255,224,225))
  tail=[center(c) for c in route[max(0,stop-10):stop]]
  if len(tail)>1:d.line(tail,fill=(255,66,80),width=3,joint='curve')
  x,y=tail[-1];d.ellipse((x-8,y-8,x+8,y+8),fill=(255,81,92));d.rounded_rectangle((x-5,y-6,x+5,y+3),radius=3,fill=(245,245,245));d.rectangle((x-3,y+2,x+3,y+6),fill=(245,245,245));d.rectangle((x-4,y-2,x-1,y),fill=(13,15,20));d.rectangle((x+1,y-2,x+4,y),fill=(13,15,20));frames.append(im)
 frames.extend([frames[-1]]*7);save_gif(frames,dest,85)
def insignia(dest,still):
 # Orthographic 3D-style rotating extrusion: front and back skull faces with stacked depth slices.
 w,h=340,124;frames=[]
 for k in range(32):
  theta=math.tau*k/32;face=math.cos(theta);depth=math.sin(theta);scale=max(.05,abs(face));cx,cy=170,57
  body=''
  for i in range(9):
   offset=(i-4)*depth*1.5
   body+=f'<g transform="translate({cx+offset} {cy}) scale({scale*.48} .48)">'+skull(0,0,1,'#343944' if i<8 else '#c7ccd6')+'</g>'
  body+=p('M45 57H118 M222 57H295','none','#4b525d','stroke-width="1"')+circ(43,57,2,RED)+circ(297,57,2,RED)
  body+=txt(170,114,'PHANTOM  /  0377',10,MUT,700,3,'middle')
  xml=f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {w} {h}" width="{w}" height="{h}"><rect width="{w}" height="{h}" rx="10" fill="#080a0e"/>{body}</svg>'
  if k==0:still.write_text(xml,encoding='utf8')
  frames.append(rgba_svg(xml))
 save_gif(frames,dest,70)
def generate(data,out):
 out.mkdir(parents=True,exist_ok=True)
 # Skip expensive image commits when neither visible data nor generator code changed.
 stable={k:v for k,v in data.items() if k!='updated'}
 fingerprint=hashlib.sha256(json.dumps(stable,sort_keys=True).encode()+Path(__file__).read_bytes()).hexdigest()
 state=out/'data.sha256'
 expected=['hero.svg','hero.gif','about.svg','arsenal.svg','dashboard.svg','activity.svg','city.svg','city.gif','calendar.svg','hunt.gif','radar.svg','radar.gif','connect.svg','insignia.svg','insignia.gif']+[f'project-{i}.svg' for i in range(1,5)]
 if data.get('updated') and not data.get('demo') and state.exists() and state.read_text().strip()==fingerprint and all((out/f).is_file() for f in expected):
  print('GitHub-visible data unchanged; keeping current graphics.');return
 # Generate into staging first; failed API/render cannot overwrite last known good assets.
 with tempfile.TemporaryDirectory(dir=out.parent) as tmp:
  stage=Path(tmp);svgs={'hero':hero(data),'city':city(data),'calendar':calendar(data),**dict(other_svgs(data))}
  for name,s in svgs.items():(stage/f'{name}.svg').write_text(s,encoding='utf8')
  atmosphere(rgba_svg(svgs['hero']),stage/'hero.gif','hero');atmosphere(rgba_svg(svgs['city']),stage/'city.gif','city');atmosphere(rgba_svg(svgs['radar']),stage/'radar.gif','radar');hunt(data,stage/'hunt.gif');insignia(stage/'insignia.gif',stage/'insignia.svg')
  if data.get('updated') and not data.get('demo'):(stage/'data.sha256').write_text(fingerprint+'\n')
  for f in stage.iterdir():os.replace(f,out/f.name)
if __name__=='__main__':
 parser=argparse.ArgumentParser();g=parser.add_mutually_exclusive_group();g.add_argument('--live',action='store_true');g.add_argument('--demo',action='store_true');parser.add_argument('--out',type=Path,default=ROOT/'profile-assets');a=parser.parse_args();
 if a.demo and a.out.resolve()==(ROOT/'profile-assets').resolve():parser.error('Demo must use a separate --out directory')
 generate(live_data() if a.live else demo_data() if a.demo else {},a.out)
