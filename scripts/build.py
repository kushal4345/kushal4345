"""Builds high-craft dark-telemetry SVGs in assets/. Live cards update when GITHUB_TOKEN / LEETCODE_USERNAME exist."""
import json
import os
import pathlib
import re
import urllib.request
from html import escape

A = pathlib.Path("assets")
A.mkdir(exist_ok=True)

# Palette
BG0, BG1, CARD, CARD2 = "#030712", "#071226", "#0a162b", "#0d1d38"
LINE, LINE_HI = "#162b4d", "#24477a"
TXT, DIM, MUTED = "#f1f5f9", "#94a3b8", "#64748b"
CY, BL, EM, VI, GD, RD = "#38bdf8", "#3b82f6", "#34d399", "#a78bfa", "#fbbf24", "#f87171"

SANS = "'Segoe UI',Ubuntu,-apple-system,BlinkMacSystemFont,Arial,sans-serif"
MONO = "'JetBrains Mono','Fira Code',Consolas,monospace"


def t(x, y, s, size=14, fill=TXT, weight=400, font=SANS, extra=""):
    return (
        f'<text x="{x}" y="{y}" font-size="{size}" fill="{fill}" '
        f'font-weight="{weight}" font-family="{font}" {extra}>{escape(str(s))}</text>'
    )


def box(x, y, w, h, rx=14, stroke=LINE, fill=CARD, extra=""):
    return f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="{rx}" fill="{fill}" stroke="{stroke}" {extra}/>'


def pill(x, y, label, color=CY, bg=CARD2, h=24, size=11, font=MONO):
    w = max(44, len(label) * (size * 0.62) + 20)
    b = (
        f'<rect x="{x}" y="{y}" width="{w:.0f}" height="{h}" rx="{h/2:.0f}" '
        f'fill="{bg}" stroke="{color}" stroke-opacity="0.45" stroke-width="1"/>'
    )
    b += t(x + w / 2, y + h / 2 + size * 0.35, label, size, color, 600, font, 'text-anchor="middle"')
    return b, w


def pill_row(x, y, items, color=CY, gap=8):
    out = ""
    cx = x
    for item in items:
        p, w = pill(cx, y, item, color=color)
        out += p
        cx += w + gap
    return out


def save(name, w, h, body, accent=CY, grid=True):
    defs = f"""<defs>
  <linearGradient id="bgGrad" x1="0%" y1="0%" x2="100%" y2="100%">
    <stop offset="0%" stop-color="{BG0}"/>
    <stop offset="100%" stop-color="{BG1}"/>
  </linearGradient>
  <radialGradient id="orbA" cx="85%" cy="15%" r="55%">
    <stop offset="0%" stop-color="{accent}" stop-opacity="0.16"/>
    <stop offset="100%" stop-color="{accent}" stop-opacity="0"/>
  </radialGradient>
  <radialGradient id="orbB" cx="12%" cy="88%" r="48%">
    <stop offset="0%" stop-color="{BL}" stop-opacity="0.12"/>
    <stop offset="100%" stop-color="{BL}" stop-opacity="0"/>
  </radialGradient>
  <linearGradient id="topBeam" x1="0%" y1="0%" x2="100%" y2="0%">
    <stop offset="0%" stop-color="{accent}" stop-opacity="0"/>
    <stop offset="50%" stop-color="{accent}" stop-opacity="0.9"/>
    <stop offset="100%" stop-color="{accent}" stop-opacity="0"/>
  </linearGradient>
  <linearGradient id="areaGrad" x1="0%" y1="0%" x2="0%" y2="100%">
    <stop offset="0%" stop-color="{accent}" stop-opacity="0.42"/>
    <stop offset="100%" stop-color="{accent}" stop-opacity="0.02"/>
  </linearGradient>
  <pattern id="dotGrid" width="22" height="22" patternUnits="userSpaceOnUse">
    <circle cx="1.5" cy="1.5" r="1" fill="#1e3a5f" fill-opacity="0.45"/>
  </pattern>
  <filter id="glow" x="-30%" y="-30%" width="160%" height="160%">
    <feGaussianBlur stdDeviation="3.5" result="blur"/>
    <feMerge><feMergeNode in="blur"/><feMergeNode in="SourceGraphic"/></feMerge>
  </filter>
  <clipPath id="cardClip"><rect x="0.5" y="0.5" width="{w-1}" height="{h-1}" rx="16"/></clipPath>
</defs>"""
    css = (
        "<style>"
        ".flow{stroke-dasharray:7 9;animation:flow 1.2s linear infinite}"
        "@keyframes flow{to{stroke-dashoffset:-16}}"
        ".pulse{animation:pulse 2.6s ease-in-out infinite}"
        "@keyframes pulse{0%,100%{opacity:1}50%{opacity:.4}}"
        ".beam{stroke-dasharray:120 500;animation:beam 4.5s ease-in-out infinite}"
        "@keyframes beam{0%{stroke-dashoffset:200}100%{stroke-dashoffset:-420}}"
        "@media(prefers-reduced-motion:reduce){*{animation:none!important}}"
        "</style>"
    )
    bg_layers = (
        f'<g clip-path="url(#cardClip)">'
        f'<rect width="{w}" height="{h}" fill="url(#bgGrad)"/>'
        + (f'<rect width="{w}" height="{h}" fill="url(#dotGrid)"/>' if grid else "")
        + f'<rect width="{w}" height="{h}" fill="url(#orbA)"/>'
        + f'<rect width="{w}" height="{h}" fill="url(#orbB)"/>'
        + f'<rect x="0" y="0" width="{w}" height="2" fill="url(#topBeam)"/>'
        + "</g>"
    )
    frame = f'<rect x="0.5" y="0.5" width="{w-1}" height="{h-1}" rx="16" fill="none" stroke="{LINE_HI}" stroke-width="1"/>'
    svg = (
        f'<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}" viewBox="0 0 {w} {h}">'
        f"{defs}{css}{bg_layers}{frame}{body}</svg>"
    )
    (A / f"{name}.svg").write_text(svg, encoding="utf-8")


def hero():
    b = ""
    # Top telemetry / terminal bar
    b += box(24, 18, 952, 34, rx=10, stroke=LINE, fill="#060f20", extra='fill-opacity="0.88"')
    for idx, col in enumerate((RD, GD, EM)):
        b += f'<circle cx="{44 + idx*16}" cy="35" r="4.5" fill="{col}" fill-opacity="0.85"/>'
    b += t(104, 39, "kushal4345@prod:~/systems  ·  architecture-telemetry", 12, DIM, 500, MONO)
    # Live status pill
    b += box(774, 23, 190, 24, rx=12, stroke=EM, fill="#06281e", extra='stroke-opacity="0.55"')
    b += f'<circle cx="790" cy="35" r="4" fill="{EM}" filter="url(#glow)" class="pulse"/>'
    b += t(802, 39, "OPEN TO SWE / AI ROLES", 10.5, EM, 700, MONO)

    # Main identity
    b += t(32, 114, "Kushal Sharma", 50, TXT, 800)
    b += t(34, 146, "Software Engineer   ·   Backend Developer   ·   AI Engineer", 17.5, CY, 600)
    b += t(34, 174, "// Understand the system. Build it right. Make it better.", 13.5, DIM, 400, MONO)

    # Right-side credential card
    b += box(652, 74, 324, 108, rx=12, stroke=LINE_HI, fill="#08142a", extra='fill-opacity="0.85"')
    b += t(672, 99, "CREDENTIALS", 10.5, CY, 700, MONO, 'letter-spacing="1.2"')
    b += t(672, 125, "B.Tech CSE · GL Bajaj (2027)", 13.5, TXT, 600)
    b += t(672, 149, "Microsoft Learn Student Ambassador", 13, VI, 600)
    b += t(672, 170, "System Design · Distributed Backends · Agents", 11.5, MUTED, 400, MONO)

    # Architecture flow panel
    b += box(24, 200, 952, 126, rx=14, stroke=LINE, fill="#050d1d", extra='fill-opacity="0.82"')
    b += t(42, 222, "RUNTIME REQUEST PIPELINE", 10.5, MUTED, 700, MONO, 'letter-spacing="1.4"')
    b += t(958, 222, "LATENCY-AWARE · RATE-LIMITED · STATEFUL", 10.5, MUTED, 500, MONO, 'text-anchor="end"')

    nodes = [
        ("Client", "HTTPS / Edge", 42, LINE_HI, DIM),
        ("REST API", "Express / FastAPI", 228, LINE_HI, CY),
        ("Auth / JWT", "Rate Limiter", 414, LINE_HI, GD),
        ("LangGraph", "AI Agent Core", 600, CY, CY),
        ("Postgres + Redis", "State & Cache", 786, EM, EM),
    ]
    path = "M120 272 H876"
    b += f'<path d="{path}" stroke="{LINE_HI}" stroke-width="4" fill="none" stroke-linecap="round"/>'
    b += f'<path d="{path}" class="flow" stroke="{CY}" stroke-width="2" fill="none"/>'
    for i in range(5):
        b += (
            f'<circle r="4.5" fill="{CY}" filter="url(#glow)">'
            f'<animateMotion dur="3.6s" begin="{i*0.72:.2f}s" repeatCount="indefinite" path="{path}"/>'
            f"</circle>"
        )

    for idx, (label, sub, x, border, accent_col) in enumerate(nodes):
        is_agent = idx == 3
        fill_c = "#0c2240" if is_agent else "#0a1730"
        extra_box = 'filter="url(#glow)"' if is_agent else ""
        b += box(x, 240, 172, 64, rx=11, stroke=border, fill=fill_c, extra=extra_box)
        b += f'<circle cx="{x+16}" cy="259" r="3.5" fill="{accent_col}"' + (' class="pulse"' if is_agent else "") + "/>"
        b += t(x + 28, 263, label, 13.5, TXT, 700, MONO)
        b += t(x + 16, 286, sub, 11, DIM, 400, SANS)

    b += t(500, 346, "SYSTEMS  ·  APIs  ·  CONCURRENCY  ·  AGENTIC AI", 11.5, DIM, 600, MONO, 'text-anchor="middle" letter-spacing="1.5" class="pulse"')
    save("hero", 1000, 362, b, accent=CY)


def achievements():
    items = [
        ("2×", "Hackathon Winner", "First-place product & engineering builds", GD),
        ("1×", "Hackathon Runner-Up", "Rapid prototyping under pressure", "#e2e8f0"),
        ("1800+", "LeetCode Rating", "Algorithms, graphs & DP", CY),
        ("MLSA", "Student Ambassador", "Microsoft Learn community builder", VI),
    ]
    b = ""
    for i, (num, title, sub, col) in enumerate(items):
        x = 18 + i * 244
        b += box(x, 16, 232, 108, rx=14, stroke=LINE_HI, fill="#09152b")
        b += f'<rect x="{x+16}" y="16" width="200" height="3" rx="1.5" fill="{col}"/>'
        b += f'<circle cx="{x+28}" cy="44" r="5" fill="{col}" fill-opacity="0.25" stroke="{col}" stroke-width="1.5"/>'
        b += t(x + 42, 48, title.upper(), 10.5, col, 700, MONO, 'letter-spacing="0.8"')
        b += t(x + 22, 92, num, 34, TXT, 800, SANS, 'class="pulse"')
        b += t(x + 22, 112, sub, 11, DIM, 400)
    save("achievements", 1000, 140, b, accent=GD)


def projects():
    P = [
        (
            "autoops",
            "AutoOps AI",
            "Autonomous DevOps agent",
            "AGENT",
            CY,
            [
                "GitHub auth & repository listing",
                "Access and refresh token rotation",
                "PostgreSQL-backed rate limiting",
                "Automated welcome email pipeline",
            ],
            ["Node.js", "Express", "Postgres", "Redis", "LangGraph"],
        ),
        (
            "nerv",
            "NERV AI",
            "AI mock interview platform",
            "LIVE",
            EM,
            [
                "Dynamic interview question generation",
                "Adaptive multi-turn workflows",
                "Structured answer evaluation",
                "Actionable skill-gap analysis",
            ],
            ["Next.js", "FastAPI", "Postgres", "Redis", "LangGraph"],
        ),
        (
            "tutor",
            "Hybrid AI Tutor",
            "Personalized learning assistant",
            "RAG / LLM",
            VI,
            [
                "Adaptive personalized study paths",
                "Context-aware study assistance",
                "Multi-model LLM orchestration",
                "Retrieval-augmented generation",
            ],
            ["Python", "LLMs", "RAG", "Vector Search"],
        ),
        (
            "tickets",
            "Event Ticket Booking",
            "Full-stack, backend-focused",
            "CONCURRENCY",
            GD,
            [
                "Booking & cancellation workflows",
                "Seat locking & race-safe concurrency",
                "Role-based auth & authorization",
                "Test-driven backend architecture",
            ],
            ["TypeScript", "Express", "Postgres", "Prisma", "React"],
        ),
    ]
    for key, name, sub, badge, col, pts, stack in P:
        b = f'<path d="M28 1 H462" class="flow" stroke="{col}" stroke-width="2.5" fill="none"/>'
        b += t(24, 44, name, 23, TXT, 800)
        b += t(24, 67, sub, 13.5, col, 600)

        # Top-right status badge
        bw = len(badge) * 7.2 + 26
        bx = 466 - bw
        b += box(bx, 24, bw, 24, rx=12, stroke=col, fill="#08162c", extra='stroke-opacity="0.6"')
        if badge == "LIVE":
            b += f'<circle cx="{bx+12}" cy="36" r="3.5" fill="{col}" filter="url(#glow)" class="pulse"/>'
            b += t(bx + 21, 40, badge, 10.5, col, 700, MONO)
        else:
            b += t(bx + bw / 2, 40, badge, 10.5, col, 700, MONO, 'text-anchor="middle"')

        b += f'<line x1="24" y1="82" x2="466" y2="82" stroke="{LINE}" stroke-width="1"/>'
        for i, pt in enumerate(pts):
            py = 106 + i * 25
            b += f'<path d="M25 {py-4} l4 4 l-4 4" fill="none" stroke="{col}" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round"/>'
            b += t(38, py, pt, 13.5, DIM, 400)

        b += pill_row(24, 206, stack, color=col, gap=7)
        save(key, 490, 248, b, accent=col)


def techstack():
    groups = [
        ("LANGUAGES", CY, ["Java", "Python", "TypeScript", "JavaScript", "SQL", "Go (learning)"]),
        ("BACKEND & DATA", EM, ["Node.js", "Express", "FastAPI", "Prisma", "PostgreSQL", "MongoDB", "Redis"]),
        ("AI & AGENTS", VI, ["LangChain", "LangGraph", "RAG", "AI Agents", "FAISS", "Pinecone", "LLMs"]),
        ("CLOUD & FRONTEND", GD, ["Docker", "Kubernetes", "AWS", "Azure", "Linux", "Next.js", "React", "Tailwind"]),
    ]
    b = t(26, 36, "ENGINEERING STACK", 13, CY, 700, MONO, 'letter-spacing="1.4"')
    b += t(974, 36, "SYSTEMS · BACKEND · AI · INFRASTRUCTURE", 11, MUTED, 500, MONO, 'text-anchor="end"')
    for idx, (label, col, items) in enumerate(groups):
        gx = 24 + (idx % 2) * 484
        gy = 54 + (idx // 2) * 90
        b += box(gx, gy, 468, 78, rx=12, stroke=LINE_HI, fill="#08142a")
        b += f'<rect x="{gx}" y="{gy+14}" width="3" height="50" rx="1.5" fill="{col}"/>'
        b += t(gx + 16, gy + 24, label, 11, col, 700, MONO, 'letter-spacing="1"')
        # Wrap items cleanly into 1 row if fits, else 2 compact rows
        cx = gx + 16
        cy = gy + 37
        for item in items:
            pw = max(42, len(item) * 6.5 + 18)
            if cx + pw > gx + 456:
                cx = gx + 16
                cy += 24
            p_svg, w = pill(cx, cy, item, color=col, bg="#0d1e3a", h=20, size=10.5)
            b += p_svg
            cx += w + 6
    save("techstack", 1000, 244, b, accent=CY)


def focus_card():
    items = [
        ("SYSTEMS STUDY", "System design, DB internals & distributed systems", CY),
        ("OPEN SOURCE", "Documentation PRs merged to AsyncAPI & Express", EM),
        ("COMMUNITY IMPACT", "Built 3 websites for educational organizations", VI),
        ("AGENTIC AI", "Stateful multi-step tool workflows & RAG pipelines", GD),
    ]
    b = t(24, 36, "BEYOND PROJECTS", 14, VI, 700, MONO, 'letter-spacing="1.2"')
    b += t(466, 36, "ACTIVE FOCUS", 10.5, MUTED, 600, MONO, 'text-anchor="end"')
    for i, (tag, desc, col) in enumerate(items):
        y = 54 + i * 39
        b += box(24, y, 442, 32, rx=8, stroke=LINE, fill="#08142a")
        b += f'<circle cx="38" cy="{y+16}" r="3.5" fill="{col}"/>'
        b += t(50, y + 20, tag, 10, col, 700, MONO)
        b += t(164, y + 20, desc, 12, TXT, 400)
    save("focus", 490, 220, b, accent=VI)


def is_placeholder(path):
    if not path.exists():
        return True
    txt = path.read_text(encoding="utf-8", errors="ignore")
    return "Run the profile workflow" in txt or "Appears after the first workflow run" in txt


def pending(name, title, msg, w=490, h=220, accent=CY):
    p = A / f"{name}.svg"
    if is_placeholder(p):
        b = t(24, 40, title, 16, accent, 700, MONO)
        b += box(24, 62, w - 48, h - 86, rx=12, stroke=LINE, fill="#071225")
        b += f'<circle cx="44" cy="96" r="4.5" fill="{accent}" class="pulse"/>'
        b += t(58, 100, msg, 13, DIM)
        b += t(44, 132, "Workflow: .github/workflows/profile.yml (runs every 12h)", 11.5, MUTED, 400, MONO)
        save(name, w, h, b, accent=accent)


def post(url, payload, headers):
    req = urllib.request.Request(
        url,
        json.dumps(payload).encode(),
        {"Content-Type": "application/json", "User-Agent": "Mozilla/5.0", **headers},
    )
    return json.load(urllib.request.urlopen(req, timeout=30))["data"]


def rows(name, title, data, accent=CY, badge="LIVE · 12M"):
    b = t(24, 36, title.upper(), 14, accent, 700, MONO, 'letter-spacing="1.2"')
    p_svg, _ = pill(374, 18, badge, color=accent, h=22, size=10)
    b += p_svg
    for i, (k, v) in enumerate(data):
        y = 54 + i * 31
        b += box(24, y, 442, 26, rx=7, stroke=LINE, fill="#08142a")
        b += t(36, y + 17, k, 12.5, DIM)
        b += t(454, y + 17, v, 13.5, TXT, 700, MONO, 'text-anchor="end"')
    save(name, 490, 220, b, accent=accent)


def streak_card(cur, best, active_days, best_day):
    b = t(24, 36, "CONTRIBUTION STREAK", 14, EM, 700, MONO, 'letter-spacing="1.2"')
    p_svg, _ = pill(374, 18, "GITHUB", color=EM, h=22, size=10)
    b += p_svg
    # Left circular gauge for current streak
    cx, cy, r = 104, 130, 52
    circ = 2 * 3.14159 * r
    pct = min(1.0, max(0.08, cur / max(best, 30, 1)))
    dash = circ * pct
    b += f'<circle cx="{cx}" cy="{cy}" r="{r}" fill="none" stroke="{LINE_HI}" stroke-width="8"/>'
    b += (
        f'<circle cx="{cx}" cy="{cy}" r="{r}" fill="none" stroke="{EM}" stroke-width="8" '
        f'stroke-linecap="round" stroke-dasharray="{dash:.1f} {circ:.1f}" '
        f'transform="rotate(-90 {cx} {cy})" filter="url(#glow)"/>'
    )
    b += t(cx, cy + 4, f"{cur}d", 26, TXT, 800, MONO, 'text-anchor="middle"')
    b += t(cx, cy + 22, "CURRENT", 9.5, EM, 700, MONO, 'text-anchor="middle" letter-spacing="1"')

    # Right metric tiles
    tiles = [
        ("LONGEST STREAK", f"{best} days", GD),
        ("ACTIVE DAYS (1Y)", f"{active_days} days", CY),
        ("BEST SINGLE DAY", f"{best_day} contribs", VI),
    ]
    for i, (lbl, val, col) in enumerate(tiles):
        y = 58 + i * 48
        b += box(192, y, 274, 40, rx=9, stroke=LINE, fill="#08142a")
        b += f'<rect x="192" y="{y+8}" width="3" height="24" rx="1.5" fill="{col}"/>'
        b += t(206, y + 17, lbl, 9.5, MUTED, 700, MONO, 'letter-spacing="0.8"')
        b += t(206, y + 33, val, 14, TXT, 700, MONO)
    save("streak", 490, 220, b, accent=EM)


def chart(name, title, vals, floor=0, accent=CY):
    b = t(24, 34, title.upper(), 14, accent, 700, MONO, 'letter-spacing="1.2"')
    if len(vals) > 1:
        lo = floor if floor else min(vals)
        hi = max(max(vals), 1)
        coords = [
            (36 + i * 928 / (len(vals) - 1), 196 - (v - lo) * 130 / ((hi - lo) or 1))
            for i, v in enumerate(vals)
        ]
        pts = " ".join(f"{x:.1f},{y:.1f}" for x, y in coords)
        # Gridlines
        for frac in (0.0, 0.5, 1.0):
            gy = 196 - frac * 130
            b += f'<line x1="36" y1="{gy:.1f}" x2="964" y2="{gy:.1f}" stroke="{LINE}" stroke-dasharray="4 6" stroke-width="1"/>'
        if floor == 0:
            b += f'<polygon points="36,196 {pts} 964,196" fill="url(#areaGrad)"/>'
        b += f'<polyline points="{pts}" fill="none" stroke="{accent}" stroke-width="2.5" stroke-linejoin="round" stroke-linecap="round"/>'
        peak_idx = max(range(len(vals)), key=lambda idx: vals[idx])
        px, py = coords[peak_idx]
        b += f'<circle cx="{px:.1f}" cy="{py:.1f}" r="5" fill="{accent}" filter="url(#glow)" class="pulse"/>'
        b += t(964, 34, f"PEAK {round(max(vals))}  ·  TOTAL {round(sum(vals))}", 11.5, DIM, 600, MONO, 'text-anchor="end"')
    save(name, 1000, 230, b, accent=accent)


def github(user, token):
    q = """query($u:String!){user(login:$u){
      repositories(first:100,ownerAffiliations:OWNER,isFork:false,privacy:PUBLIC){totalCount nodes{stargazerCount languages(first:10){edges{size node{name color}}}}}
      contributionsCollection{totalCommitContributions totalPullRequestContributions
        contributionCalendar{totalContributions weeks{contributionDays{contributionCount}}}}}}"""
    u = post("https://api.github.com/graphql", {"query": q, "variables": {"u": user}}, {"Authorization": f"bearer {token}"})["user"]
    c, r = u["contributionsCollection"], u["repositories"]
    cal = c["contributionCalendar"]
    days = [d["contributionCount"] for w in cal["weeks"] for d in w["contributionDays"]]
    best = run = 0
    for d in days:
        run = run + 1 if d else 0
        best = max(best, run)
    cur = 0
    for d in reversed(days if days[-1] else days[:-1]):
        if not d:
            break
        cur += 1
    rows(
        "stats",
        "GitHub Telemetry",
        [
            ("Contributions (12m)", cal["totalContributions"]),
            ("Commits", c["totalCommitContributions"]),
            ("Pull Requests", c["totalPullRequestContributions"]),
            ("Public Repositories", r["totalCount"]),
            ("Stars Earned", sum(n["stargazerCount"] for n in r["nodes"])),
        ],
        accent=CY,
    )
    streak_card(cur, best, sum(1 for d in days if d), max(days) if days else 0)

    L = {}
    for n in r["nodes"]:
        for e in n["languages"]["edges"]:
            k = (e["node"]["name"], e["node"]["color"] or CY)
            L[k] = L.get(k, 0) + e["size"]
    top = sorted(L.items(), key=lambda x: -x[1])[:6]
    total = sum(L.values()) or 1
    b = t(24, 36, "MOST USED LANGUAGES", 14, GD, 700, MONO, 'letter-spacing="1.2"')
    # Stacked summary bar
    sx = 24
    bar_w = 442
    for (n, col), s in top:
        seg = max(4, s / total * bar_w)
        b += f'<rect x="{sx:.1f}" y="50" width="{seg:.1f}" height="10" rx="3" fill="{col}"/>'
        sx += seg + 2
    for i, ((n, col), s) in enumerate(top):
        y = 78 + i * 22
        b += f'<circle cx="30" cy="{y+5}" r="4" fill="{col}"/>'
        b += t(42, y + 9, n, 12.5, TXT, 600)
        b += f'<rect x="164" y="{y}" width="{max(s/total*236,4):.0f}" height="9" rx="4.5" fill="{col}" fill-opacity="0.88"/>'
        b += t(466, y + 9, f"{s/total:.1%}", 11.5, DIM, 600, MONO, 'text-anchor="end"')
    save("languages", 490, 220, b, accent=GD)
    chart("activity", "Contribution Activity · Weekly", [sum(d["contributionCount"] for d in w["contributionDays"]) for w in cal["weeks"]], accent=CY)


def leetcode(user):
    q = """query($u:String!){matchedUser(username:$u){submitStatsGlobal{acSubmissionNum{difficulty count}}}
      userContestRanking(username:$u){rating topPercentage attendedContestsCount}
      userContestRankingHistory(username:$u){attended rating}}"""
    d = post("https://leetcode.com/graphql", {"query": q, "variables": {"u": user}}, {"Referer": "https://leetcode.com"})
    data = [(f"{x['difficulty']} solved".replace("All solved", "Total solved"), x["count"]) for x in d["matchedUser"]["submitStatsGlobal"]["acSubmissionNum"]]
    cr = d["userContestRanking"]
    if cr:
        data.append(("Rating / top %", f"{round(cr['rating'])} / {cr['topPercentage']}%"))
    rows("leetcode", "LeetCode", data, accent=GD, badge="LIVE")
    chart("rating", "LeetCode Contest Rating", [h["rating"] for h in d["userContestRankingHistory"] or [] if h["attended"]], floor=1300, accent=GD)
    p = pathlib.Path("README.md")
    p.write_text(
        re.sub(r"<!--lc-->.*?<!--/lc-->", lambda m: f'<!--lc--><a href="https://leetcode.com/u/{user}/">LeetCode</a> · <!--/lc-->', p.read_text(encoding="utf-8")),
        encoding="utf-8",
    )


hero()
achievements()
projects()
techstack()
focus_card()
pending("stats", "GitHub Telemetry", "Awaiting first GitHub Actions sync.", 490, 220, CY)
pending("streak", "Contribution Streak", "Awaiting first GitHub Actions sync.", 490, 220, EM)
pending("languages", "Most Used Languages", "Awaiting first GitHub Actions sync.", 490, 220, GD)
pending("activity", "Contribution Activity · Weekly", "Awaiting first GitHub Actions sync.", 1000, 230, CY)
pending("snake", "Contribution Snake", "Appears after the first workflow run.", 1000, 160, EM)

for job, args in ((github, ("kushal4345", os.getenv("GITHUB_TOKEN"))), (leetcode, (os.getenv("LEETCODE_USERNAME"),))):
    if all(args):
        try:
            job(*args)
        except Exception as e:
            print(f"::warning::{job.__name__} failed, keeping old cards: {e!r}")
