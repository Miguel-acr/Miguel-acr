#!/usr/bin/env python3
"""Refresh public GitHub analytics. Preserve the committed snapshot on fetch failure."""
from collections import Counter
from datetime import date
from html.parser import HTMLParser
from pathlib import Path
from urllib.request import Request, urlopen
import importlib.util
import json
import os
import re

spec = importlib.util.spec_from_file_location("design", Path(__file__).with_name("generate-assets.py"))
design = importlib.util.module_from_spec(spec)
spec.loader.exec_module(design)
save, panel, text = design.save, design.panel, design.text
CYAN, PURPLE, LIME, ORANGE, WHITE, MUTED, BG = (getattr(design, k) for k in ("CYAN","PURPLE","LIME","ORANGE","WHITE","MUTED","BG"))
USER = "Miguel-acr"

def fetch(url, api=False):
    headers = {"User-Agent": "Miguel-acr-profile-generator"}
    if api:
        headers["Accept"] = "application/vnd.github+json"
        if os.getenv("GITHUB_TOKEN"):
            headers["Authorization"] = "Bearer " + os.environ["GITHUB_TOKEN"]
    with urlopen(Request(url, headers=headers), timeout=30) as response:
        return json.load(response) if api else response.read().decode()

class Calendar(HTMLParser):
    def __init__(self):
        super().__init__()
        self.days = {}
        self.counts = {}
        self.tip = None
        self.content = ""
    def handle_starttag(self, tag, attrs):
        a = dict(attrs)
        if tag == "td" and "data-date" in a and "data-level" in a:
            self.days[a["id"]] = (a["data-date"], int(a["data-level"]))
        if tag == "tool-tip" and a.get("for","").startswith("contribution-day-component-"):
            self.tip, self.content = a["for"], ""
    def handle_data(self, data):
        if self.tip: self.content += data
    def handle_endtag(self, tag):
        if tag == "tool-tip" and self.tip:
            m = re.search(r"(No|[\d,]+) contributions? on", self.content)
            if m:
                self.counts[self.tip] = 0 if m[1] == "No" else int(m[1].replace(",",""))
            self.tip = None

def refresh():
    repos = []
    page = 1
    while True:
        batch = fetch(f"https://api.github.com/users/{USER}/repos?per_page=100&page={page}", True)
        repos.extend(r for r in batch if not r["fork"] and r["name"].lower() != USER.lower())
        if len(batch) < 100: break
        page += 1
    language = Counter()
    for repo in repos:
        language.update(fetch(repo["languages_url"], True))
    calendar = Calendar()
    calendar.feed(fetch(f"https://github.com/users/{USER}/contributions"))
    if len(calendar.days) < 350 or any(key not in calendar.counts for key in calendar.days):
        raise ValueError("GitHub contribution calendar changed or is incomplete.")
    days = sorted((d, level, calendar.counts[key]) for key,(d,level) in calendar.days.items())
    if not repos or not language: raise ValueError("Incomplete repository statistics.")
    # Fetch all data before replacing any snapshot.
    snapshot = {"updated": date.today().isoformat(), "repos": len(repos), "stars": sum(r["stargazers_count"] for r in repos),
                "forks":sum(r["forks_count"] for r in repos), "languages":dict(language), "days":days}
    (design.ASSETS / "stats" / "snapshot.json").write_text(json.dumps(snapshot, separators=(",",":"))+"\n")
    return snapshot

def render(s):
    updated = s["updated"]
    total = sum(n for _,_,n in s["days"])
    active = sum(n>0 for _,_,n in s["days"])
    b=panel(540,238)+text(24,42,"Public GitHub stats",30,WHITE,"title")
    for i,(label,value) in enumerate([("PROJECT REPOS",s["repos"]),("STARS",s["stars"]),("FORKS",s["forks"])]):
        x=24+i*172
        b+=text(x,109,value,48,CYAN,"title")+text(x,138,label,16,MUTED,"mono")
    b+=text(24,181,f"{total:,} contributions  ·  {active} active days",22,WHITE,"mono")+text(24,215,f"Updated {updated} · public activity",17,MUTED,"mono")
    save("stats/overview.svg",540,238,"Public GitHub stats",b,("title","mono"))
    counts=Counter(s["languages"])
    denom=sum(counts.values())
    colors=[CYAN,PURPLE,LIME,ORANGE,"#60A5FA","#FB7185"]
    top=counts.most_common(5)
    rest=denom-sum(n for _,n in top)
    if rest: top.append(("Other",rest))
    b=panel(540,238,PURPLE)+text(24,42,"Top languages",30,WHITE,"title")
    x=24
    for i,(lang,n) in enumerate(top):
        w=492*n/denom
        b+=f'<rect x="{x:.2f}" y="61" width="{w:.2f}" height="14" fill="{colors[i]}"/>'
        x+=w
    for i,(lang,n) in enumerate(top):
        x=24+(i//3)*248;y=110+(i%3)*38
        b+=f'<circle cx="{x+6}" cy="{y-6}" r="5" fill="{colors[i]}"/>'+text(x+20,y,lang,19,WHITE,"mono")+text(x+220,y,f"{n/denom:.1%}",17,MUTED,"mono",'text-anchor="end"')
    b+=text(24,223,"Project repository bytes · GitHub API",15,MUTED,"mono")
    save("stats/languages.svg",540,238,"Top languages by public repository bytes",b,("title","mono"))
    base=panel(1120,250)+text(30,45,"Contribution activity",32,WHITE,"title")+text(1090,44,f"{total:,} contributions",24,CYAN,"mono",'text-anchor="end"')
    start=date.fromisoformat(s["days"][0][0])
    colors=["#1E293B","#164E63","#0E7490","#38BDF8","#7DD3FC"]
    points=[]
    last_month=None
    for day,level,count in s["days"]:
        dt=date.fromisoformat(day)
        idx=(dt-start).days+(start.weekday()+1)%7
        col,row=divmod(idx,7)
        x,y=43+col*19,87+row*19
        if row==0 and dt.month!=last_month:
            base+=text(x,75,dt.strftime("%b"),14,MUTED,"mono")
            last_month=dt.month
        base+=f'<rect x="{x}" y="{y}" width="15" height="15" rx="3" fill="{colors[level]}"><title>{day}: {count} contributions</title></rect>'
        if count: points.append((x+7.5,y+7.5))
    base+=text(43,237,"Less",15,MUTED,"mono")
    for i,c in enumerate(colors):
        base+=f'<rect x="{95+i*19}" y="224" width="15" height="15" rx="3" fill="{c}"/>'
    base+=text(200,237,"More",15,MUTED,"mono")+text(1090,237,f"{s['days'][0][0]} — {s['days'][-1][0]}",16,MUTED,"mono",'text-anchor="end"')
    save("stats/activity.svg",1120,250,"Public contribution calendar",base,("title","mono"))
    # Snake follows the actual nonzero contribution cells chronologically.
    if points:
        d="M"+" L".join(f"{x:.1f} {y:.1f}" for x,y in points)
        snake=base+f'<path class="snake" d="{d}" pathLength="1000" fill="none" stroke="{LIME}" stroke-width="8" stroke-linecap="round" stroke-linejoin="round" stroke-dasharray="23 977" filter="url(#glow)"/>'
    else: snake=base
    save("stats/snake.svg",1120,250,"Animated contribution snake on actual public contributions",snake,("title","mono"),".snake{animation:snake 22s linear infinite}@keyframes snake{from{stroke-dashoffset:23}to{stroke-dashoffset:-1000}}@media(prefers-reduced-motion:reduce){.snake{display:none}}")

if __name__=="__main__":
    import sys
    if "--offline" in sys.argv:
        data=json.loads((design.ASSETS / "stats/snapshot.json").read_text())
    else:
        data=refresh()
    render(data)
