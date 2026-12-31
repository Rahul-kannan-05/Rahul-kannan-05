"""Build one scalable profile SVG from original profile sections."""
from pathlib import Path
from xml.sax.saxutils import escape
import re, json
from datetime import date
ROOT=Path(__file__).resolve().parent
ASSETS=ROOT/'assets'
C='#A6E9FF'; WHITE='#E9FAFF'; MUTED='#9BBCCF'; LINE='#28536B'; BG='#07131F'; PANEL='#0B2030'
def t(x,y,s,size=18,color=WHITE,extra=''):
    return f'<text x="{x}" y="{y}" font-size="{size}" fill="{color}" {extra}>{escape(str(s))}</text>'
def r(x,y,w,h,fill=PANEL,stroke=LINE,rx=16):
    return f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="{rx}" fill="{fill}" stroke="{stroke}"/>'
def base(h,title,sub):
    return f'<svg xmlns="http://www.w3.org/2000/svg" width="1000" height="{h}" viewBox="0 0 1000 {h}"><title>{escape(title)}</title><style>text{{font-family:system-ui,sans-serif}}.scan{{animation:scan 7s linear infinite}}@keyframes scan{{from{{transform:translateX(0)}}to{{transform:translateX(850px)}}}}.spark{{animation:spark 3s ease-in-out infinite}}.trace{{stroke-dasharray:1600;animation:trace 2.7s ease-out both}}@keyframes trace{{from{{stroke-dashoffset:1600}}to{{stroke-dashoffset:0}}}}@keyframes spark{{0%,100%{{opacity:.4}}50%{{opacity:1}}}}@media(prefers-reduced-motion:reduce){{.scan,.spark,.trace{{animation:none}}}}</style>'+r(1,1,998,h-2,BG,LINE,24)+t(34,43,title,25,C,'font-weight="700"')+t(34,68,sub,15,MUTED)
def finish(s):return s+'</svg>'
def projects():
    s=base(455,'SELECTED PROJECTS','Infrastructure, reliability and delivery automation')
    cards=[('01','Cloud security & auto-remediation',['Event-driven AWS security checks and','automated removal of exposed SSH rules.'],'AWS CONFIG / SSM / EVENTBRIDGE'),('02','Wisecow deployment',['Dockerized application, Kubernetes replicas,','NGINX Ingress and automated CI/CD.'],'DOCKER / K8S / GITHUB ACTIONS'),('03','DevOps automation scripts',['System health metrics, threshold alerts','and HTTP service availability checks.'],'PYTHON / PSUTIL / LINUX'),('04','Cloud & DevOps portfolio',['Responsive theme-changing website with','project evidence and engineering profile.'],'HTML / CSS / JAVASCRIPT')]
    for i,(num,title,lines,stack) in enumerate(cards):
        x=34+(i%2)*474;y=92+(i//2)*171
        s+=r(x,y,458,153)+r(x+18,y+17,44,34,'#103147',LINE,8)+t(x+40,y+40,num,16,C,'text-anchor="middle" font-weight="700"')
        s+=t(x+76,y+40,title,21,WHITE,'font-weight="600"')
        for j,line in enumerate(lines):s+=t(x+20,y+76+j*23,line,16,MUTED)
        s+=t(x+20,y+132,stack,12,C,'letter-spacing=".5"')
    return finish(s)
def dashboard(data):
    s=base(685,'GITHUB STATS & GRAPHS','Public repository analytics · refreshed by GitHub Actions')
    metrics=[('STARS','stars'),('FORKS','forks'),('FOLLOWERS','followers'),('CONTRIBUTIONS','contributions'),('PUBLIC REPOS','repos')]
    for i,(label,key) in enumerate(metrics):
        x=34+i*188
        s+=r(x,91,180,105)+t(x+14,117,label,12,MUTED)+t(x+14,168,data.get(key,'—'),37,C,'font-weight="700"')
    s+=r(34,213,460,215)+r(508,213,458,215)+t(52,244,'Contribution activity · 30 days',19,WHITE,'font-weight="600"')+t(526,244,'Forks · daily snapshots',19,WHITE,'font-weight="600"')
    def chart(x,y,w,h,vals,dates):
        a=''
        if not vals or len(vals)<2:return t(x+15,y+75,'Awaiting live data',16,MUTED)+t(x+15,y+98,'Run the profile refresh workflow.',13,MUTED)
        lo=min(0,min(vals));hi=max(1,max(vals)); pts=[]
        for j in range(4):a+=f'<path d="M{x} {y+j*h/3:.1f} H{x+w}" stroke="#254559"/>'
        for i,v in enumerate(vals):pts.append((x+i*w/(len(vals)-1),y+h-(v-lo)/(hi-lo)*h))
        p=' '.join(f'{px:.1f},{py:.1f}' for px,py in pts)
        a+=f'<polygon points="{x},{y+h} {p} {x+w},{y+h}" fill="#64D4FF" opacity=".08"/><polyline points="{p}" fill="none" stroke="{C}" stroke-width="2.8" stroke-linejoin="round" class="trace"/>'
        a+=t(x,y+h+25,dates[0],12,MUTED)+t(x+w,y+h+25,dates[-1],12,MUTED,'text-anchor="end"')
        a+=t(x+w,y-8,f'Max {max(vals)}',12,C,'text-anchor="end"')
        return a
    days=data.get('days',[])[-30:]
    hist=data.get('history',[])[-30:]
    s+=chart(57,270,415,115,[d['contributionCount'] for d in days],[d['date'] for d in days])
    s+=chart(531,270,411,115,[d['forks'] for d in hist],[d['date'] for d in hist])
    s+=r(34,445,460,206)+r(508,445,458,206)+t(52,477,'Languages · by bytes',19,WHITE,'font-weight="600"')+t(526,477,'Stars · by repository',19,WHITE,'font-weight="600"')
    def bars(items,x):
        total=sum(v for _,v in items)
        if not items or not total:return t(x,551,'No data yet' if not data else 'No recorded values',16,MUTED)
        a=''
        for i,(name,v) in enumerate(sorted(items,key=lambda k:-k[1])[:4]):
            yy=508+i*32;pct=v/total*100
            a+=t(x,yy,name[:35],13,MUTED)+t(x+409,yy,f'{pct:.0f}%',13,C,'text-anchor="end"')+r(x,yy+6,409,5,'#173649','none',3)+r(x,yy+6,409*pct/100,5,'#79D7F4','none',3)
        return a
    s+=bars(data.get('languages',[]),53)+bars(data.get('stars_by_repo',[]),527)
    s+=t(965,674,('UPDATED '+data['updated']+' UTC') if data.get('updated') else 'First refresh pending · no fabricated counts',12,MUTED,'text-anchor="end"')
    return finish(s)
def calendar(data):
    s=base(308,'CONTRIBUTION NETWORK','A year of GitHub activity · each square represents a day')
    s+=r(34,91,932,183)
    weeks=data.get('weeks',[])
    if not weeks:
        s+=t(500,163,'Live contribution calendar will appear after refresh.',21,MUTED,'text-anchor="middle"')
        s+=t(500,193,'No sample activity is displayed.',14,C,'text-anchor="middle"')
    else:
        flat=[d['contributionCount'] for w in weeks for d in w['contributionDays']]
        m=max([1]+flat)
        cols=['#102A3A','#1C526A','#3687A5','#70C9E8','#BBF4FF']
        for i,w in enumerate(weeks[-54:]):
            for d in w['contributionDays']:
                wd=(date.fromisoformat(d['date']).weekday()+1)%7
                level=0 if d['contributionCount']==0 else min(4,1+int(3*d['contributionCount']/m))
                x=69+i*16.3;y=113+wd*17
                s+=f'<rect x="{x:.1f}" y="{y}" width="13" height="13" rx="2.5" fill="{cols[level]}"><title>{d["date"]}: {d["contributionCount"]} contributions</title></rect>'
        s+='<defs><clipPath id="activityClip"><rect x="68" y="110" width="880" height="124" rx="4"/></clipPath><linearGradient id="activityBeam"><stop stop-color="#A6E9FF" stop-opacity="0"/><stop offset=".5" stop-color="#A6E9FF" stop-opacity=".24"/><stop offset="1" stop-color="#A6E9FF" stop-opacity="0"/></linearGradient></defs><g clip-path="url(#activityClip)"><rect x="68" y="110" width="44" height="124" fill="url(#activityBeam)" class="scan"/></g>'
        s+=t(69,261,f'{sum(flat)} contributions in the returned calendar',13,MUTED)+t(942,261,'Less  →  More',13,C,'text-anchor="end"')
    return finish(s)
def skills():
    s=base(444,'ENGINEERING STACK','Cloud platform · delivery pipelines · systems engineering')
    groups=[('CLOUD & INFRASTRUCTURE',['AWS','Terraform','Azure','VPC / IAM','CloudWatch']),('CONTAINERS & DELIVERY',['Docker','Kubernetes','Jenkins','GitHub Actions','NGINX']),('SYSTEMS & AUTOMATION',['Linux','Python','Bash','Git / GitHub','SQL'])]
    for i,(group,names) in enumerate(groups):
        y=91+i*110
        s+=t(39,y+16,group,13,C,'font-weight="600" letter-spacing="1"')
        for j,name in enumerate(names):
            x=38+j*188
            s+=r(x,y+27,174,61,'#0D2737','#2C5970',12)+f'<circle cx="{x+18}" cy="{y+57}" r="4" fill="#A6E9FF" class="spark" style="animation-delay:{j*.25}s"/>'+t(x+30,y+63,name,16,WHITE,'font-weight="600"')
    s+=t(40,427,'TCP/IP  ·  DNS  ·  DHCP  ·  Subnetting  ·  Firewalls  ·  Monitoring & troubleshooting',14,MUTED)
    return finish(s)
def connect():
    s=base(176,'LET’S CONNECT','Available for entry-level Cloud, DevOps and Infrastructure opportunities')
    s+=t(36,111,'rahul-kannan-05.github.io',18,C,'font-weight="600"')+t(36,140,'Portfolio · LinkedIn · GitHub · Email (clickable links below)',15,MUTED)
    s+=t(965,140,'BUILD / AUTOMATE / REPEAT',12,C,'text-anchor="end" letter-spacing="1"')
    return finish(s)
def combine(sections):
    y=0; out=[]
    for i,s in enumerate(sections):
        # Distinct namespaces for all section-local defs/URL references.
        h=int(re.search(r'viewBox="0 0 1000 (\d+)"',s).group(1))
        ids=re.findall(r'\bid="([^"]+)"',s)
        for old in ids:
            new=f's{i}_{old}'
            s=s.replace(f'id="{old}"',f'id="{new}"').replace(f'url(#{old})',f'url(#{new})')
        s=s.replace('<svg ',f'<svg x="0" y="{y}" ',1)
        out.append(s); y+=h+14
    return f'<svg xmlns="http://www.w3.org/2000/svg" xmlns:xlink="http://www.w3.org/1999/xlink" width="1000" height="{y-14}" viewBox="0 0 1000 {y-14}" role="img" aria-label="Rahul K Cloud and DevOps Engineering profile"><title>Rahul K — Cloud and DevOps Engineering</title><rect width="1000" height="{y-14}" fill="#040A11"/>'+''.join(out)+'</svg>'
def main():
    data=json.loads((ASSETS/'data.json').read_text()) if (ASSETS/'data.json').exists() else {}
    sections=[(ASSETS/'hero.svg').read_text(),(ASSETS/'about.svg').read_text(),projects(),dashboard(data),calendar(data),skills(),connect()]
    result=combine(sections)
    (ROOT/'profile.svg').write_text(result)
if __name__=='__main__':main()
