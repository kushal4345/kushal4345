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
  <linearGradient id="titleGrad" x1="0%" y1="0%" x2="100%" y2="0%">
    <stop offset="0%" stop-color="#ffffff"/>
    <stop offset="65%" stop-color="#e0f2fe"/>
    <stop offset="100%" stop-color="{CY}"/>
  </linearGradient>
  <radialGradient id="orbA" cx="85%" cy="15%" r="55%">
    <stop offset="0%" stop-color="{accent}" stop-opacity="0.18"/>
    <stop offset="100%" stop-color="{accent}" stop-opacity="0"/>
  </radialGradient>
  <radialGradient id="orbB" cx="12%" cy="88%" r="48%">
    <stop offset="0%" stop-color="{BL}" stop-opacity="0.13"/>
    <stop offset="100%" stop-color="{BL}" stop-opacity="0"/>
  </radialGradient>
  <linearGradient id="topBeam" x1="0%" y1="0%" x2="100%" y2="0%">
    <stop offset="0%" stop-color="{accent}" stop-opacity="0"/>
    <stop offset="50%" stop-color="{accent}" stop-opacity="0.95"/>
    <stop offset="100%" stop-color="{accent}" stop-opacity="0"/>
  </linearGradient>
  <linearGradient id="areaGrad" x1="0%" y1="0%" x2="0%" y2="100%">
    <stop offset="0%" stop-color="{accent}" stop-opacity="0.45"/>
    <stop offset="100%" stop-color="{accent}" stop-opacity="0.02"/>
  </linearGradient>
  <pattern id="dotGrid" width="22" height="22" patternUnits="userSpaceOnUse">
    <circle cx="1.5" cy="1.5" r="1" fill="#1e3a5f" fill-opacity="0.48"/>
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
    # Decorative concentric radar rings on top-right
    b += f'<circle cx="940" cy="70" r="110" fill="none" stroke="{CY}" stroke-opacity="0.06" stroke-width="1"/>'
    b += f'<circle cx="940" cy="70" r="72" fill="none" stroke="{CY}" stroke-opacity="0.08" stroke-width="1" stroke-dasharray="4 6"/>'

    # Top telemetry / terminal bar
    b += box(24, 18, 952, 34, rx=10, stroke=LINE, fill="#060f20", extra='fill-opacity="0.9"')
    for idx, col in enumerate((RD, GD, EM)):
        b += f'<circle cx="{44 + idx*16}" cy="35" r="4.5" fill="{col}" fill-opacity="0.88"/>'
    b += t(104, 39, "kushal4345@prod:~/systems  ·  architecture-telemetry", 12, DIM, 500, MONO)
    b += box(774, 23, 190, 24, rx=12, stroke=EM, fill="#06281e", extra='stroke-opacity="0.6"')
    b += f'<circle cx="790" cy="35" r="4" fill="{EM}" filter="url(#glow)" class="pulse"/>'
    b += t(802, 39, "OPEN TO SWE / AI ROLES", 10.5, EM, 700, MONO)

    # Main identity
    b += t(32, 114, "Kushal Sharma", 52, "url(#titleGrad)", 800)
    b += t(34, 147, "Software Engineer   ·   Backend Developer   ·   AI Engineer", 17.5, CY, 600)
    b += t(34, 175, "// Understand the system. Build it right. Make it better.", 13.5, DIM, 400, MONO)

    # Right-side credential card
    b += box(646, 72, 330, 112, rx=12, stroke=LINE_HI, fill="#08142a", extra='fill-opacity="0.88"')
    b += f'<rect x="646" y="88" width="3" height="80" rx="1.5" fill="{VI}"/>'
    b += t(666, 97, "SYSTEM PROFILE", 10.5, CY, 700, MONO, 'letter-spacing="1.2"')
    b += t(666, 123, "B.Tech CSE · GL Bajaj (Class of 2027)", 13.5, TXT, 600)
    b += t(666, 146, "Microsoft Learn Student Ambassador", 13, VI, 600)
    b += t(666, 168, "APIs · Databases · Concurrency · Agents", 11.5, MUTED, 400, MONO)

    # Architecture flow panel
    b += box(24, 200, 952, 132, rx=14, stroke=LINE, fill="#050d1d", extra='fill-opacity="0.85"')
    b += t(42, 222, "RUNTIME REQUEST PIPELINE", 10.5, MUTED, 700, MONO, 'letter-spacing="1.4"')
    b += t(958, 222, "LATENCY-AWARE · RATE-LIMITED · STATEFUL", 10.5, MUTED, 500, MONO, 'text-anchor="end"')

    nodes = [
        ("Client", "HTTPS / Edge", "TLS 1.3", 42, LINE_HI, DIM),
        ("REST API", "Express / FastAPI", "p95 <25ms", 228, LINE_HI, CY),
        ("Auth / JWT", "Rate Limiter", "HS256", 414, LINE_HI, GD),
        ("LangGraph", "AI Agent Core", "STATEFUL", 600, CY, CY),
        ("Postgres + Redis", "State & Cache", "ACID + KV", 786, EM, EM),
    ]
    path = "M120 274 H876"
    b += f'<path d="{path}" stroke="{LINE_HI}" stroke-width="4" fill="none" stroke-linecap="round"/>'
    b += f'<path d="{path}" class="flow" stroke="{CY}" stroke-width="2" fill="none"/>'
    for i in range(5):
        b += (
            f'<circle r="4.5" fill="{CY}" filter="url(#glow)">'
            f'<animateMotion dur="3.6s" begin="{i*0.72:.2f}s" repeatCount="indefinite" path="{path}"/>'
            f"</circle>"
        )

    for idx, (label, sub, meta, x, border, accent_col) in enumerate(nodes):
        is_agent = idx == 3
        fill_c = "#0c2240" if is_agent else "#0a1730"
        extra_box = 'filter="url(#glow)"' if is_agent else ""
        b += box(x, 238, 172, 74, rx=11, stroke=border, fill=fill_c, extra=extra_box)
        b += f'<circle cx="{x+16}" cy="256" r="3.5" fill="{accent_col}"' + (' class="pulse"' if is_agent else "") + "/>"
        b += t(x + 28, 260, label, 13.5, TXT, 700, MONO)
        b += t(x + 16, 281, sub, 11, DIM, 400, SANS)
        b += t(x + 16, 300, meta, 9.5, accent_col, 700, MONO, 'letter-spacing="0.6"')

    b += t(500, 352, "SYSTEMS  ·  APIs  ·  CONCURRENCY  ·  AGENTIC AI", 11.5, DIM, 600, MONO, 'text-anchor="middle" letter-spacing="1.5" class="pulse"')
    save("hero", 1000, 368, b, accent=CY)


def social_cards():
    # 1. Portfolio card with custom glowing globe/window vector logo
    p_icon = f"""<g transform="translate(22, 20)">
      <rect x="0" y="0" width="44" height="44" rx="12" fill="#07223d" stroke="{CY}" stroke-opacity="0.6"/>
      <circle cx="22" cy="22" r="11" fill="none" stroke="{CY}" stroke-width="1.8"/>
      <ellipse cx="22" cy="22" rx="5" ry="11" fill="none" stroke="{CY}" stroke-width="1.4"/>
      <line x1="11" y1="22" x2="33" y2="22" stroke="{CY}" stroke-width="1.4"/>
    </g>"""
    b = p_icon + t(80, 38, "Portfolio", 17, TXT, 800) + t(80, 57, "kushal-sharma-portfolio.vercel.app", 11, CY, 500, MONO)
    b += t(304, 48, "↗", 18, CY, 700, SANS, 'class="pulse"')
    save("link_portfolio", 326, 84, b, accent=CY)

    # 2. LinkedIn card with authentic LinkedIn 'in' vector logo
    li_col = "#38bdf8"
    li_icon = f"""<g transform="translate(22, 20)">
      <rect x="0" y="0" width="44" height="44" rx="12" fill="#0a66c2"/>
      <circle cx="14.5" cy="14.5" r="2.6" fill="#ffffff"/>
      <rect x="12.2" y="19.5" width="4.6" height="13.5" rx="1" fill="#ffffff"/>
      <path d="M20.5 19.5 h4.4 v2.0 c0.8-1.3 2.3-2.3 4.4-2.3 c3.4 0 5.2 2.1 5.2 5.9 v7.9 h-4.6 v-7.1 c0-1.9-0.8-3.0-2.4-3.0 c-1.5 0-2.4 1.0-2.4 3.0 v7.1 h-4.6 z" fill="#ffffff"/>
    </g>"""
    b = li_icon + t(80, 38, "LinkedIn", 17, TXT, 800) + t(80, 57, "in/kushal-sharma-67378a279", 11, "#60a5fa", 500, MONO)
    b += t(304, 48, "↗", 18, "#60a5fa", 700, SANS, 'class="pulse"')
    save("link_linkedin", 326, 84, b, accent=BL)

    # 3. X card with authentic X vector logo
    x_icon = f"""<g transform="translate(22, 20)">
      <rect x="0" y="0" width="44" height="44" rx="12" fill="#0f172a" stroke="#475569" stroke-opacity="0.8"/>
      <path d="M13 12 h4.2 l5.2 7.4 l6.2-7.4 h2.6 l-7.6 9.1 l8.1 11.4 h-4.2 l-5.6-7.9 l-6.6 7.9 h-2.6 l8.0-9.6 z" fill="#f8fafc"/>
    </g>"""
    b = x_icon + t(80, 38, "X / Twitter", 17, TXT, 800) + t(80, 57, "@byte_beat4345", 11, DIM, 500, MONO)
    b += t(304, 48, "↗", 18, TXT, 700, SANS, 'class="pulse"')
    save("link_x", 326, 84, b, accent=VI)


def achievements():
    # Custom crisp 16x16 vector icons for each achievement
    icons = [
        # Trophy
        lambda x, y, c: f'<path d="M{x} {y+2} h10 v4 a5 5 0 0 1 -10 0 z M{x+5} {y+11} v4 M{x+2} {y+15} h6" fill="none" stroke="{c}" stroke-width="1.6" stroke-linecap="round"/>',
        # Medal
        lambda x, y, c: f'<circle cx="{x+5}" cy="{y+9}" r="5" fill="none" stroke="{c}" stroke-width="1.6"/><path d="M{x+2} {y+1} l3 4 l3-4" fill="none" stroke="{c}" stroke-width="1.6" stroke-linecap="round"/>',
        # Code brackets
        lambda x, y, c: f'<path d="M{x+3} {y+4} l-4 4 l4 4 M{x+8} {y+4} l4 4 l-4 4" fill="none" stroke="{c}" stroke-width="1.6" stroke-linecap="round" stroke-linejoin="round"/>',
        # Diamond / Star
        lambda x, y, c: f'<polygon points="{x+5},{y+1} {x+10},{y+8} {x+5},{y+15} {x},{y+8}" fill="none" stroke="{c}" stroke-width="1.6" stroke-linejoin="round"/>',
    ]
    items = [
        ("2×", "Hackathon Winner", "First-place product & engineering builds", GD),
        ("1×", "Hackathon Runner-Up", "Rapid prototyping under pressure", "#e2e8f0"),
        ("1800+", "LeetCode Rating", "Algorithms, graphs & DP", CY),
        ("MLSA", "Student Ambassador", "Microsoft Learn community builder", VI),
    ]
    b = ""
    for i, (num, title, sub, col) in enumerate(items):
        x = 18 + i * 244
        b += box(x, 16, 232, 112, rx=14, stroke=LINE_HI, fill="#09152b")
        b += f'<rect x="{x+16}" y="16" width="200" height="3" rx="1.5" fill="{col}"/>'
        b += icons[i](x + 22, 34, col)
        b += t(x + 42, 46, title.upper(), 10.5, col, 700, MONO, 'letter-spacing="0.8"')
        b += t(x + 22, 92, num, 34, TXT, 800, SANS, 'class="pulse"')
        b += t(x + 22, 114, sub, 11, DIM, 400)
    save("achievements", 1000, 144, b, accent=GD)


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
            "VIEW REPO ↗",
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
            "OPEN LIVE APP ↗",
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
            "VIEW REPO ↗",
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
            "EXPLORE CODE ↗",
        ),
    ]
    proj_icons = {
        "autoops": lambda c: f'<rect x="24" y="25" width="22" height="22" rx="6" fill="#07223d" stroke="{c}" stroke-opacity="0.6"/><path d="M30 33 l3 3 l-3 3 M36 39 h5" fill="none" stroke="{c}" stroke-width="1.6" stroke-linecap="round" stroke-linejoin="round"/>',
        "nerv": lambda c: f'<rect x="24" y="25" width="22" height="22" rx="6" fill="#06281e" stroke="{c}" stroke-opacity="0.6"/><path d="M29 36 h2 l2-4 l3 8 l2-4 h3" fill="none" stroke="{c}" stroke-width="1.6" stroke-linecap="round" stroke-linejoin="round"/>',
        "tutor": lambda c: f'<rect x="24" y="25" width="22" height="22" rx="6" fill="#1b1438" stroke="{c}" stroke-opacity="0.6"/><path d="M35 29 v14 M29 32 h12 M30 39 h10" fill="none" stroke="{c}" stroke-width="1.5" stroke-linecap="round"/>',
        "tickets": lambda c: f'<rect x="24" y="25" width="22" height="22" rx="6" fill="#2a1f07" stroke="{c}" stroke-opacity="0.6"/><rect x="30" y="34" width="10" height="8" rx="1.5" fill="none" stroke="{c}" stroke-width="1.5"/><path d="M32 34 v-2.5 a3 3 0 0 1 6 0 v2.5" fill="none" stroke="{c}" stroke-width="1.5"/>',
    }
    for key, name, sub, badge, col, pts, stack, cta in P:
        b = f'<path d="M28 1 H462" class="flow" stroke="{col}" stroke-width="2.5" fill="none"/>'
        b += f'<circle cx="466" cy="24" r="64" fill="none" stroke="{col}" stroke-opacity="0.06" stroke-width="1"/>'
        b += proj_icons[key](col)
        b += t(56, 43, name, 22, TXT, 800)
        b += t(24, 67, sub, 13.5, col, 600)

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
            py = 105 + i * 24
            b += f'<path d="M25 {py-4} l4 4 l-4 4" fill="none" stroke="{col}" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round"/>'
            b += t(38, py, pt, 13.5, DIM, 400)

        b += pill_row(24, 200, stack, color=col, gap=7)
        b += t(466, 244, cta, 10, col, 700, MONO, 'text-anchor="end" letter-spacing="0.8"')
        save(key, 490, 260, b, accent=col)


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
        b += f'<circle cx="{gx+22}" cy="{gy+20}" r="3.5" fill="{col}"/>'
        b += t(gx + 34, gy + 24, label, 11, col, 700, MONO, 'letter-spacing="1"')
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
    return "Run the profile workflow" in txt or "Appears after the first workflow run" in txt or "Awaiting first GitHub Actions sync" in txt


def pending(name, title, msg, w=490, h=220, accent=CY):
    p = A / f"{name}.svg"
    if is_placeholder(p):
        b = t(24, 40, title, 16, accent, 700, MONO)
        b += box(24, 62, w - 48, h - 86, rx=12, stroke=LINE, fill="#071225")
        b += f'<circle cx="44" cy="96" r="4.5" fill="{accent}" class="pulse"/>'
        b += t(58, 100, msg, 13, DIM)
        b += t(44, 132, "Workflow: .github/workflows/profile.yml (auto-syncs every 12h)", 11.5, MUTED, 400, MONO)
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


def action_buttons():
    # GitHub Octocat path (16x16 viewbox scaled)
    gh_path = "M8 0C3.58 0 0 3.58 0 8c0 3.54 2.29 6.53 5.47 7.59.4.07.55-.17.55-.38 0-.19-.01-.82-.01-1.49-2.01.37-2.53-.49-2.69-.94-.09-.23-.48-.94-.82-1.13-.28-.15-.68-.52-.01-.53.63-.01 1.08.58 1.23.82.72 1.21 1.87.87 2.33.66.07-.52.28-.87.51-1.07-1.78-.2-3.64-.89-3.64-3.95 0-.87.31-1.59.82-2.15-.08-.2-.36-1.02.08-2.12 0 0 .67-.21 2.2.82.64-.18 1.32-.27 2-.27.68 0 1.36.09 2 .27 1.53-1.04 2.2-.82 2.2-.82.44 1.1.16 1.92.08 2.12.51.56.82 1.27.82 2.15 0 3.07-1.87 3.75-3.65 3.95.29.25.54.73.54 1.48 0 1.07-.01 1.93-.01 2.2 0 .21.15.46.55.38A8.013 8.013 0 0016 8c0-4.42-3.58-8-8-8z"

    def make_btn(name, label, col, icon_svg, w=196, h=38):
        b = icon_svg
        b += t(44, 23.5, label, 12.5, TXT, 700, MONO)
        b += t(w - 18, 23.5, "↗", 13, col, 700, SANS, 'text-anchor="end"')
        save(name, w, h, b, accent=col, grid=False)

    # Project action buttons
    live_icon = f'<circle cx="22" cy="19" r="5" fill="{EM}" filter="url(#glow)" class="pulse"/>'
    make_btn("btn_nerv_live", "Try NERV AI Live", EM, live_icon, w=206)

    gh_cy = f'<g transform="translate(14, 11)"><path d="{gh_path}" fill="{CY}"/></g>'
    make_btn("btn_nerv_src", "NERV AI Source", CY, gh_cy, w=190)
    make_btn("btn_autoops_src", "AutoOps Source", CY, gh_cy, w=190)

    # Compact footer logo badges
    port_icon = f'<g transform="translate(14, 10)"><circle cx="9" cy="9" r="7.5" fill="none" stroke="{CY}" stroke-width="1.5"/><ellipse cx="9" cy="9" rx="3.5" ry="7.5" fill="none" stroke="{CY}" stroke-width="1.2"/><line x1="1.5" y1="9" x2="16.5" y2="9" stroke="{CY}" stroke-width="1.2"/></g>'
    make_btn("badge_portfolio", "Portfolio", CY, port_icon, w=152)

    li_icon = '<g transform="translate(13, 9)"><rect width="20" height="20" rx="4.5" fill="#0a66c2"/><circle cx="6" cy="6" r="1.3" fill="#fff"/><rect x="4.8" y="8.5" width="2.4" height="7" rx="0.5" fill="#fff"/><path d="M9 8.5 h2.2 v1 c0.4-0.7 1.2-1.2 2.2-1.2 c1.8 0 2.7 1.1 2.7 3.1 v4.1 h-2.3 v-3.7 c0-1-0.4-1.5-1.2-1.5 c-0.8 0-1.3 0.5-1.3 1.5 v3.7 h-2.3 z" fill="#fff"/></g>'
    make_btn("badge_linkedin", "LinkedIn", BL, li_icon, w=148)

    x_icon = '<g transform="translate(13, 9)"><rect width="20" height="20" rx="4.5" fill="#0f172a" stroke="#475569"/><path d="M5.5 5 h2 l2.5 3.6 l3-3.6 h1.3 l-3.7 4.4 l4 5.6 h-2 l-2.7-3.9 l-3.2 3.9 h-1.3 l3.9-4.7 z" fill="#f8fafc"/></g>'
    make_btn("badge_x", "X / Twitter", VI, x_icon, w=162)


def about_card():
    b = f'<rect x="24" y="20" width="4" height="84" rx="2" fill="{CY}" filter="url(#glow)"/>'
    b += t(44, 34, "// 00 · ENGINEERING PHILOSOPHY", 11, CY, 700, MONO, 'letter-spacing="1.4"')
    b += t(974, 34, "LEARN BY BUILDING  ·  SYSTEMS FIRST", 10.5, MUTED, 600, MONO, 'text-anchor="end" letter-spacing="1"')
    # Highlighted rich summary using tspan
    b += (
        f'<text x="44" y="64" font-size="16" fill="{TXT}" font-weight="500" font-family="{SANS}">'
        f'CS undergraduate obsessed with how systems work underneath: '
        f'<tspan fill="{CY}" font-weight="700">APIs</tspan>, '
        f'<tspan fill="{EM}" font-weight="700">databases</tspan>, '
        f'<tspan fill="{GD}" font-weight="700">concurrency</tspan>, and where '
        f'<tspan fill="{VI}" font-weight="700">AI</tspan> genuinely'
        f'</text>'
    )
    b += (
        f'<text x="44" y="92" font-size="16" fill="{DIM}" font-weight="400" font-family="{SANS}">'
        f'makes an application smarter. I learn by building — currently open to '
        f'<tspan fill="{TXT}" font-weight="700">software engineering opportunities</tspan>.'
        f'<tspan fill="{CY}" font-family="{MONO}" font-weight="700" class="pulse"> _</tspan>'
        f'</text>'
    )
    save("about", 1000, 124, b, accent=CY)


def section_headers():
    headers = [
        ("hdr_projects", "01", "FEATURED PROJECTS", "PRODUCTION SYSTEMS & AI AGENTS", CY),
        ("hdr_stack", "02", "ENGINEERING STACK", "LANGUAGES · DATA · AI · CLOUD", VI),
        ("hdr_telemetry", "03", "CODING TELEMETRY & FOCUS", "LIVE GITHUB ACTIVITY & STREAKS", EM),
    ]
    for name, num, title, sub, col in headers:
        b = box(14, 12, 40, 28, rx=8, stroke=col, fill="#08162c", extra='stroke-opacity="0.7"')
        b += t(34, 31, num, 13, col, 800, MONO, 'text-anchor="middle"')
        b += t(68, 32, title, 19, TXT, 800, SANS, 'letter-spacing="1.6"')
        b += f'<line x1="420" y1="26" x2="730" y2="26" stroke="{col}" stroke-opacity="0.35" stroke-width="1.5" stroke-dasharray="5 6"/>'
        b += f'<circle cx="734" cy="26" r="3" fill="{col}" class="pulse"/>'
        b += t(984, 30, sub, 10.5, col, 700, MONO, 'text-anchor="end" letter-spacing="1.1"')
        save(name, 1000, 52, b, accent=col, grid=False)


hero()
social_cards()
about_card()
section_headers()
achievements()
projects()
action_buttons()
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
