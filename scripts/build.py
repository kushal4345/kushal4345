"""Builds every SVG in assets/. Static art always; live cards when GITHUB_TOKEN / LEETCODE_USERNAME exist."""
import os, json, re, pathlib, urllib.request
from html import escape
A = pathlib.Path("assets"); A.mkdir(exist_ok=True)
BG, LINE, TXT, DIM, CY, BL, GD = "#050b18", "#17304f", "#e6f1ff", "#8aa4c4", "#38bdf8", "#2563eb", "#fbbf24"
SANS, MONO = "'Segoe UI',Ubuntu,Arial,sans-serif", "'JetBrains Mono',Consolas,monospace"

def t(x, y, s, size=14, fill=TXT, weight=400, font=SANS, extra=""):
    return f'<text x="{x}" y="{y}" font-size="{size}" fill="{fill}" font-weight="{weight}" font-family="{font}" {extra}>{escape(str(s))}</text>'

def box(x, y, w, h, stroke=LINE, fill=BG, extra=""):
    return f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="12" fill="{fill}" stroke="{stroke}" {extra}/>'

def save(name, w, h, body):
    css = ("<style>.f{stroke-dasharray:6 8;animation:f 1s linear infinite}@keyframes f{to{stroke-dashoffset:-14}}"
           ".p{animation:p 2.4s ease-in-out infinite}@keyframes p{50%{opacity:.35}}"
           "@media(prefers-reduced-motion:reduce){*{animation:none!important}}</style>")
    (A / f"{name}.svg").write_text(f'<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}" viewBox="0 0 {w} {h}">{css}{box(.5,.5,w-1,h-1)}{body}</svg>')

def hero():
    b = t(40,78,"Kushal Sharma",52,TXT,800) + t(42,112,"Software Engineer | Backend Developer | AI Engineer",18,CY,600)
    b += t(42,142,"Understand the system. Build it right. Make it better.",15,DIM)
    b += t(960,48,"B.Tech CSE, GL Bajaj, Class of 2027",13,DIM,extra='text-anchor="end"')
    b += t(960,70,"Microsoft Learn Student Ambassador",13,TXT,600,extra='text-anchor="end"')
    nodes = [("Client",40),("REST API",232),("Auth / JWT",424),("LangGraph agent",616),("Postgres + Redis",808)]
    path = "M115 225 H885"
    b += f'<path d="{path}" class="f" stroke="{BL}" stroke-width="2" fill="none"/>'
    for i in range(4):
        b += f'<circle r="5" fill="{CY}"><animateMotion dur="4s" begin="{i}s" repeatCount="indefinite" path="{path}"/></circle>'
    for i,(n,x) in enumerate(nodes):
        b += box(x,200,152,50,CY if i==3 else LINE,"#0a1730") + t(x+76,230,n,14,TXT,600,MONO,'text-anchor="middle"')
    b += t(500,288,"I build backend systems and AI-powered products",14,DIM,extra='text-anchor="middle" class="p"')
    save("hero",1000,310,b)

def achievements():
    items = [("2×","Hackathon winner",GD),("1×","Hackathon runner-up","#cbd5e1"),("1800","LeetCode rating",CY),("MLSA","Microsoft Learn Student Ambassador","#a78bfa")]
    b = ""
    for i,(n,l,c) in enumerate(items):
        x = 14+i*246
        b += box(x,14,234,102,c,"#0a1730") + t(x+117,70,n,40,c,800,extra='text-anchor="middle" class="p"')
        b += t(x+117,99,l,12,TXT,600,extra='text-anchor="middle"')
    save("achievements",1000,130,b)

def projects():
    P = [("autoops","AutoOps AI","Autonomous DevOps agent",["GitHub auth and repository listing","Access and refresh token flow","PostgreSQL-backed rate limiting","Welcome emails"],"Node.js  Express  Postgres  Redis  LangGraph"),
         ("nerv","NERV AI","AI mock interview platform (live)",["Generates interview questions","Adaptive interview workflows","Evaluates answers, structured feedback","Skill-gap analysis"],"Next.js  FastAPI  Postgres  Redis  LangGraph"),
         ("tutor","Hybrid AI Tutor","Personalized learning assistant",["Explores personalized learning","Intelligent study assistance","Built around LLMs","Retrieval-augmented generation"],"Python  LLMs  RAG"),
         ("tickets","Event Ticket Booking","Full-stack, backend-focused",["Booking and cancellation workflows","Seat availability and concurrency","Authentication and authorization","Test-driven development"],"TypeScript  Express  Postgres  Prisma  React")]
    for key,name,sub,pts,stack in P:
        b = f'<path d="M24 1 H466" class="f" stroke="{CY}" stroke-width="3"/>' + t(24,44,name,24,TXT,800) + t(24,68,sub,14,CY,600)
        for i,p in enumerate(pts):
            b += f'<circle cx="29" cy="{95+i*26}" r="3" fill="{CY}"/>' + t(42,100+i*26,p,14,DIM)
        save(key,490,230,b + t(24,212,stack,12,TXT,400,MONO))

def pending(name, title, msg, w=490, h=200):
    if not (A/f"{name}.svg").exists():
        save(name,w,h,t(24,40,title,18,CY,700)+t(24,80,msg,13,DIM))

def post(url, payload, headers):
    req = urllib.request.Request(url, json.dumps(payload).encode(), {"Content-Type":"application/json","User-Agent":"Mozilla/5.0",**headers})
    return json.load(urllib.request.urlopen(req, timeout=30))["data"]

def rows(name, title, data):
    b = t(24,38,title,18,CY,700)
    for i,(k,v) in enumerate(data):
        b += t(24,72+i*26,k,14,DIM) + t(466,72+i*26,v,15,TXT,700,MONO,'text-anchor="end"')
    save(name,490,200,b)

def chart(name, title, vals, floor=0):
    b = t(24,36,title,18,CY,700)
    if len(vals) > 1:
        lo, hi = floor or min(vals), max(max(vals), 1)
        pts = " ".join(f"{30+i*940/(len(vals)-1):.1f},{200-(v-lo)*140/((hi-lo) or 1):.1f}" for i,v in enumerate(vals))
        if floor == 0: lo = 0
        b += f'<polygon points="30,200 {pts} 970,200" fill="{BL}" opacity=".25"/>' if floor == 0 else ""
        b += f'<polyline points="{pts}" fill="none" stroke="{CY}" stroke-width="2"/>' + t(970,36,f"peak {round(max(vals))}",13,DIM,extra='text-anchor="end"')
    save(name,1000,220,b)

def github(user, token):
    q = """query($u:String!){user(login:$u){
      repositories(first:100,ownerAffiliations:OWNER,isFork:false,privacy:PUBLIC){totalCount nodes{stargazerCount languages(first:10){edges{size node{name color}}}}}
      contributionsCollection{totalCommitContributions totalPullRequestContributions
        contributionCalendar{totalContributions weeks{contributionDays{contributionCount}}}}}}"""
    u = post("https://api.github.com/graphql",{"query":q,"variables":{"u":user}},{"Authorization":f"bearer {token}"})["user"]
    c, r = u["contributionsCollection"], u["repositories"]
    cal = c["contributionCalendar"]
    days = [d["contributionCount"] for w in cal["weeks"] for d in w["contributionDays"]]
    best = run = 0
    for d in days:
        run = run+1 if d else 0; best = max(best,run)
    cur = 0
    for d in reversed(days if days[-1] else days[:-1]):
        if not d: break
        cur += 1
    rows("stats","GitHub, last 12 months",[("Contributions",cal["totalContributions"]),("Commits",c["totalCommitContributions"]),("Pull requests",c["totalPullRequestContributions"]),("Public repositories",r["totalCount"]),("Stars earned",sum(n["stargazerCount"] for n in r["nodes"]))])
    rows("streak","Contribution streak",[("Current streak",f"{cur} days"),("Longest (12 months)",f"{best} days"),("Active days",sum(1 for d in days if d)),("Best single day",max(days))])
    L = {}
    for n in r["nodes"]:
        for e in n["languages"]["edges"]:
            k = (e["node"]["name"], e["node"]["color"] or CY); L[k] = L.get(k,0)+e["size"]
    total = sum(L.values()) or 1
    b = t(24,36,"Most used languages",18,CY,700)
    for i,((n,col),s) in enumerate(sorted(L.items(),key=lambda x:-x[1])[:6]):
        y = 62+i*23
        b += t(24,y+9,n,13,TXT) + f'<rect x="150" y="{y}" width="{max(s/total*250,3):.0f}" height="10" rx="5" fill="{col}"/>' + t(466,y+9,f"{s/total:.0%}",12,DIM,extra='text-anchor="end"')
    save("languages",490,200,b)
    chart("activity","Contribution activity, weekly",[sum(d["contributionCount"] for d in w["contributionDays"]) for w in cal["weeks"]])

def leetcode(user):
    q = """query($u:String!){matchedUser(username:$u){submitStatsGlobal{acSubmissionNum{difficulty count}}}
      userContestRanking(username:$u){rating topPercentage attendedContestsCount}
      userContestRankingHistory(username:$u){attended rating}}"""
    d = post("https://leetcode.com/graphql",{"query":q,"variables":{"u":user}},{"Referer":"https://leetcode.com"})
    data = [(f"{x['difficulty']} solved".replace("All solved","Total solved"),x["count"]) for x in d["matchedUser"]["submitStatsGlobal"]["acSubmissionNum"]]
    cr = d["userContestRanking"]
    if cr: data.append(("Rating / top %", f"{round(cr['rating'])} / {cr['topPercentage']}%"))
    rows("leetcode","LeetCode",data)
    chart("rating","LeetCode contest rating",[h["rating"] for h in d["userContestRankingHistory"] or [] if h["attended"]],floor=1300)
    p = pathlib.Path("README.md")
    p.write_text(re.sub(r"<!--lc-->.*?<!--/lc-->", lambda m: f'<!--lc--><a href="https://leetcode.com/u/{user}/">LeetCode</a> · <!--/lc-->', p.read_text()))

hero(); achievements(); projects()
pending("stats","GitHub stats","Run the profile workflow to load live data.")
pending("streak","Contribution streak","Run the profile workflow to load live data.")
pending("languages","Most used languages","Run the profile workflow to load live data.")
pending("activity","Contribution activity","Run the profile workflow to load live data.",1000,220)
pending("snake","Contribution snake","Appears after the first workflow run.",1000,160)
for job, args in ((github,("kushal4345",os.getenv("GITHUB_TOKEN"))),(leetcode,(os.getenv("LEETCODE_USERNAME"),))):
    if all(args):
        try: job(*args)
        except Exception as e: print(f"::warning::{job.__name__} failed, keeping old cards: {e!r}")
