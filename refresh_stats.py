"""Fetch actual public GitHub statistics and regenerate the profile."""
from pathlib import Path
from datetime import datetime,timezone
from collections import Counter
import urllib.request,urllib.parse,json,os
from build_profile import main
USER='Rahul-kannan-05'
DATA=Path(__file__).resolve().parent/'assets'/'data.json'
def fetch(url,query=None):
    headers={'Accept':'application/vnd.github+json','User-Agent':'rahul-profile-refresh','X-GitHub-Api-Version':'2022-11-28'}
    token=os.getenv('GITHUB_TOKEN')
    if token:headers['Authorization']='Bearer '+token
    if query:headers['Content-Type']='application/json'
    req=urllib.request.Request(url,json.dumps(query).encode() if query else None,headers)
    with urllib.request.urlopen(req,timeout=40) as response:return json.load(response)
def api(path):return fetch('https://api.github.com'+path)
def run():
    u=api('/users/'+USER);repos=[];page=1
    while True:
        rows=api(f'/users/{USER}/repos?type=owner&per_page=100&page={page}')
        repos.extend(r for r in rows if not r['fork'] and not r['private'])
        if len(rows)<100:break
        page+=1
    langs=Counter()
    for r in repos:langs.update(api('/repos/'+USER+'/'+urllib.parse.quote(r['name'])+'/languages'))
    cal=None
    if os.getenv('GITHUB_TOKEN'):
        q='query($login:String!){user(login:$login){contributionsCollection{contributionCalendar{totalContributions weeks{contributionDays{date contributionCount}}}}}}'
        try:cal=fetch('https://api.github.com/graphql',{'query':q,'variables':{'login':USER}})['data']['user']['contributionsCollection']['contributionCalendar']
        except (OSError,KeyError,TypeError,ValueError):pass
    now=datetime.now(timezone.utc).date().isoformat()
    prev=json.loads(DATA.read_text()) if DATA.exists() else {}
    forks=sum(r['forks_count'] for r in repos)
    hist=[h for h in prev.get('history',[]) if h['date']!=now]+[{'date':now,'forks':forks}]
    data={'updated':now,'stars':sum(r['stargazers_count'] for r in repos),'forks':forks,'followers':u['followers'],'repos':len(repos),'contributions':cal['totalContributions'] if cal else 'N/A','weeks':cal['weeks'] if cal else [],'days':[d for w in cal['weeks'] for d in w['contributionDays']] if cal else [],'languages':list(langs.items()),'stars_by_repo':[(r['name'],r['stargazers_count']) for r in repos],'history':hist[-365:]}
    DATA.write_text(json.dumps(data,indent=2));main()
if __name__=='__main__':run()
