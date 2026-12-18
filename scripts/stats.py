#!/usr/bin/env python3
"""Generates pixel-valley-style GitHub stats SVGs (no third-party servers, no rate limits).
Run in GitHub Actions with GITHUB_TOKEN; `python scripts/stats.py --demo` makes sample output."""
import json, os, sys, html, urllib.request, datetime as dt

USER = os.environ.get("GH_USER", "Ritik-pixel28")
OUT = os.path.join(os.path.dirname(__file__), "..", "assets", "generated")
Q = """query($login:String!){user(login:$login){name followers{totalCount} createdAt
 repositories(first:100,ownerAffiliations:OWNER,isFork:false,orderBy:{field:UPDATED_AT,direction:DESC}){totalCount
  nodes{stargazerCount forkCount languages(first:10,orderBy:{field:SIZE,direction:DESC}){edges{size node{name color}}}}}
 contributionsCollection{totalCommitContributions totalPullRequestContributions totalIssueContributions totalRepositoryContributions restrictedContributionsCount
  contributionCalendar{totalContributions weeks{contributionDays{contributionCount date}}}}}}"""

def fetch():
    tok = os.environ["GITHUB_TOKEN"]
    req = urllib.request.Request("https://api.github.com/graphql",
        data=json.dumps({"query": Q, "variables": {"login": USER}}).encode(),
        headers={"Authorization": f"bearer {tok}", "Content-Type": "application/json"})
    d = json.load(urllib.request.urlopen(req))
    if "errors" in d: sys.exit(d["errors"])
    return d["data"]["user"]

def demo():
    import random; random.seed(3); days=[]; start=dt.date.today()-dt.timedelta(days=364)
    for i in range(365): days.append({"date":str(start+dt.timedelta(days=i)),"contributionCount":random.choice([0,0,1,2,3,5,8])})
    weeks=[{"contributionDays":days[i:i+7]} for i in range(0,365,7)]
    langs=[("Python","#3572A5",52),("JavaScript","#f1e05a",21),("TypeScript","#3178c6",12),("HTML","#e34c26",8),("CSS","#563d7c",5),("Jupyter Notebook","#DA5B0B",2)]
    return {"followers":{"totalCount":2},"repositories":{"totalCount":15,"nodes":[{"stargazerCount":1,"forkCount":0,"languages":{"edges":[{"size":s*1000,"node":{"name":n,"color":c}} for n,c,s in langs]}}]},
            "contributionsCollection":{"totalCommitContributions":412,"totalPullRequestContributions":23,"totalIssueContributions":9,"totalRepositoryContributions":15,"restrictedContributionsCount":0,
            "contributionCalendar":{"totalContributions":480,"weeks":weeks}}}

def streaks(weeks):
    days=[d for w in weeks for d in w["contributionDays"]]
    today=str(dt.date.today()); cur=lng=run=0
    for d in days:
        run = run+1 if d["contributionCount"]>0 else 0; lng=max(lng,run)
    for d in reversed(days):
        if d["contributionCount"]>0: cur+=1
        elif d["date"]==today and cur==0: continue   # today not over yet
        else: break
    return cur,lng

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from build_readme import fonts, pxbox, CREAM, PAPER, INK, SOFT, OLIVE, SKY

def card(w, h, title, body):
    return (f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {w} {h}" width="{w}" height="{h}"><style>{fonts("px7","px5","in4")}'
            '.gr{transform-box:fill-box;transform-origin:left;animation:gr .9s steps(12) both}@keyframes gr{from{transform:scaleX(0)}}</style>'
            f'<rect width="{w}" height="{h}" fill="{CREAM}"/>' + pxbox(6, 6, w-12, h-12) +
            f'<text x="30" y="56" class="px" font-weight="700" font-size="30" fill="{INK}">{title}</text>{body}</svg>')

def stats_svg(u):
    c=u["contributionsCollection"]; cal=c["contributionCalendar"]
    stars=sum(r["stargazerCount"] for r in u["repositories"]["nodes"])
    cur,lng=streaks(cal["weeks"])
    tiles=[(f'{cal["totalContributions"]:,}','contributions, 1y'),(f'{cur}','day streak'),(f'{c["totalCommitContributions"]+c["restrictedContributionsCount"]:,}','commits'),
           (f'{c["totalPullRequestContributions"]:,}','pull requests'),(f'{u["repositories"]["totalCount"]}','public repos'),(f'{lng}','best streak')]
    body=''
    for i,(v,l) in enumerate(tiles):
        x=30+(i%3)*150; y=84+(i//3)*110
        body+=pxbox(x,y,136,92,CREAM,2)+f'<text x="{x+14}" y="{y+48}" class="px" font-weight="700" font-size="34" fill="{OLIVE if i<2 else INK}">{v}</text><text x="{x+14}" y="{y+74}" class="in" font-size="14" fill="{SOFT}">{l}</text>'
    return card(500,330,"github, lately",body)

def langs_svg(u):
    tot={}
    for r in u["repositories"]["nodes"]:
        for e in r["languages"]["edges"]:
            n=e["node"]["name"]; tot[n]=tot.get(n,0)+e["size"]
    items=sorted(tot.items(),key=lambda x:-x[1])[:6]; s=sum(v for _,v in items) or 1
    cols=[OLIVE,SKY,"#d4876a","#f2c96d","#a99cc4","#8b93a1"]
    body=''
    for i,(n,sz) in enumerate(items):
        p=sz/s*100; y=92+i*36; w=max(8,round(p/100*230/8)*8)
        body+=f'<text x="30" y="{y+15}" class="px" font-weight="500" font-size="17" fill="{INK}">{html.escape(n.lower())}</text>'
        body+=f'<rect x="190" y="{y}" width="230" height="20" fill="{CREAM}"/>'
        body+=f'<rect class="gr" style="animation-delay:{.1+i*.1:.1f}s" x="190" y="{y}" width="{w}" height="20" fill="{cols[i]}"/>'
        body+=''.join(f'<rect x="{190+k}" y="{y}" width="2" height="20" fill="{CREAM}"/>' for k in range(8,w,8))
        body+=f'<text x="470" y="{y+15}" text-anchor="end" class="px" font-weight="500" font-size="15" fill="{SOFT}">{p:.0f}%</text>'
    return card(500,330,"what my repos are made of",body)

def placeholder(title):
    return card(500,330,title,f'<text x="250" y="190" text-anchor="middle" class="px" font-weight="500" font-size="20" fill="{SOFT}">loading world...</text><text x="250" y="220" text-anchor="middle" class="in" font-size="15" fill="{SOFT}">fills in after the first github action run</text>')

if __name__=="__main__":
    os.makedirs(OUT,exist_ok=True)
    if "--placeholder" in sys.argv:
        open(os.path.join(OUT,"stats.svg"),"w").write(placeholder("github, lately"))
        open(os.path.join(OUT,"languages.svg"),"w").write(placeholder("what my repos are made of")); sys.exit()
    u = demo() if "--demo" in sys.argv else fetch()
    open(os.path.join(OUT,"stats.svg"),"w").write(stats_svg(u))
    open(os.path.join(OUT,"languages.svg"),"w").write(langs_svg(u))
    print("wrote stats.svg, languages.svg")
