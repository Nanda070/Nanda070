"""Generate the profile README artwork (dark + light SVGs) into ../assets.

Run:  python tools/generate_profile.py
Every SVG is self-contained: system fonts only, CSS/SMIL animation, no scripts,
so GitHub renders it through <img>/<picture>.
"""
from __future__ import annotations

from pathlib import Path
from xml.sax.saxutils import escape as esc

OUT = Path(__file__).resolve().parent.parent / "assets"
OUT.mkdir(parents=True, exist_ok=True)

SANS = "'Inter','Segoe UI Variable Display','Segoe UI',system-ui,-apple-system,'Helvetica Neue',Arial,sans-serif"
MONO = "'JetBrains Mono','SF Mono','Cascadia Code',Consolas,ui-monospace,Menlo,monospace"

THEMES = {
    "dark": dict(
        bg="#060913",
        panel="#0C1222",
        panel2="#111A30",
        line="#1F2A47",
        text="#E9EEFC",
        muted="#8793B3",
        dim="#3A496B",
        glow=0.30,
    ),
    "light": dict(
        bg="#F5F7FF",
        panel="#FFFFFF",
        panel2="#EEF1FB",
        line="#CDD5EE",
        text="#0C1222",
        muted="#4D5B85",
        dim="#A5B2D4",
        glow=0.16,
    ),
}

BRAND = "#7C9BFF"
ACC = {
    "phoecord": "#FF7A1A",
    "valqauym": "#FF6B9A",
    "juniper": "#5BF5B0",
    "signal": "#7C9BFF",
    "mint": "#5BF5B0",
    "flare": "#FF6B9A",
}

CSS = """
.s{font-family:%(sans)s}.m{font-family:%(mono)s}
@keyframes flow{to{stroke-dashoffset:-20}}
.flow{stroke-dasharray:4 6;animation:flow 1.1s linear infinite}
@keyframes rise{from{opacity:0}to{opacity:1}}
.ln{opacity:0;animation:rise .45s ease-out forwards}
@keyframes blink{50%%{opacity:0}}.cur{animation:blink 1s step-end infinite}
@keyframes pulse{0%%,100%%{opacity:.35}50%%{opacity:1}}.pulse{animation:pulse 2.4s ease-in-out infinite}
@keyframes draw{from{stroke-dashoffset:900}to{stroke-dashoffset:0}}
.draw{stroke-dasharray:900;animation:draw 4s ease-out infinite alternate}
@media (prefers-reduced-motion:reduce){*{animation:none!important}.ln{opacity:1}}
""" % dict(sans=SANS, mono=MONO)


def svg(w: int, h: int, body: str, defs: str = "") -> str:
    return (
        f'<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}" '
        f'viewBox="0 0 {w} {h}" role="img"><defs><style>{CSS}</style>{defs}</defs>{body}</svg>\n'
    )


def text(x: float, y: float, s: str, size: float = 14, fill: str = "#000",
         cls: str = "s", weight: int = 400, anchor: str = "start", extra: str = "") -> str:
    return (
        f'<text x="{x}" y="{y}" class="{cls}" font-size="{size}" font-weight="{weight}" '
        f'fill="{fill}" text-anchor="{anchor}" {extra}>{esc(s)}</text>'
    )


def mono_w(s: str, size: float) -> float:
    return len(s) * size * 0.6


def dots(pid: str, t: dict, gap: int = 22) -> str:
    return (
        f'<pattern id="{pid}" width="{gap}" height="{gap}" patternUnits="userSpaceOnUse">'
        f'<circle cx="2" cy="2" r="1" fill="{t["dim"]}" opacity=".55"/></pattern>'
    )


def glow(gid: str, color: str, cx: str, cy: str, op: float) -> str:
    return (
        f'<radialGradient id="{gid}" cx="{cx}" cy="{cy}" r="65%">'
        f'<stop offset="0" stop-color="{color}" stop-opacity="{op}"/>'
        f'<stop offset="1" stop-color="{color}" stop-opacity="0"/></radialGradient>'
    )


def panel(w: int, h: int, t: dict, pid: str, gid: str, rx: int = 20) -> tuple[str, str]:
    clip = f'<clipPath id="c{pid}"><rect x="1" y="1" width="{w-2}" height="{h-2}" rx="{rx}"/></clipPath>'
    base = (
        f'<g clip-path="url(#c{pid})">'
        f'<rect width="{w}" height="{h}" fill="{t["panel"]}"/>'
        f'<rect width="{w}" height="{h}" fill="url(#{pid})"/>'
        f'<rect width="{w}" height="{h}" fill="url(#{gid})"/>'
        f'</g>'
        f'<rect x="1" y="1" width="{w-2}" height="{h-2}" rx="{rx}" fill="none" stroke="{t["line"]}"/>'
    )
    return clip, base


def chips(x0: float, y0: float, items: list[str], t: dict, maxx: float, size: float = 12, pad: float = 22) -> str:
    out, x, y = [], x0, y0
    for it in items:
        w = mono_w(it, size) + pad
        if x + w > maxx:
            x, y = x0, y + 34
        out.append(
            f'<rect x="{x}" y="{y}" width="{w:.0f}" height="26" rx="13" '
            f'fill="{t["panel2"]}" stroke="{t["line"]}"/>'
        )
        out.append(text(x + w / 2, y + 17.5, it, size, t["text"], "m", 500, "middle"))
        x += w + 8
    return "".join(out)


def pill(x: float, y: float, s: str, color: str, size: float = 11) -> tuple[str, float]:
    w = mono_w(s, size) + 20
    el = (
        f'<rect x="{x}" y="{y}" width="{w:.0f}" height="22" rx="11" fill="{color}" fill-opacity=".12" '
        f'stroke="{color}" stroke-opacity=".45"/>'
        + text(x + w / 2, y + 15, s, size, color, "m", 600, "middle", 'letter-spacing="1"')
    )
    return el, w


# ---------------------------------------------------------------- hero
def hero(t: dict) -> str:
    W, H = 1000, 440
    defs = dots("hd", t) + glow("hg", BRAND, "88%", "0%", t["glow"]) + glow("hg2", ACC["valqauym"], "0%", "100%", t["glow"] * 0.45)
    clip, base = panel(W, H, t, "hd", "hg")
    b = [base, f'<rect x="1" y="1" width="{W-2}" height="{H-2}" rx="20" fill="url(#hg2)"/>']
    b.append(f'<circle cx="54" cy="57" r="4" fill="{ACC["mint"]}" class="pulse"/>')
    b.append(text(68, 62, "NANDA070  /  ADNAN  /  BUDAPEST", 12, t["muted"], "m", 500, extra='letter-spacing="2.5"'))
    b.append(
        f'<text x="42" y="196" class="s" font-size="124" font-weight="800" fill="{t["text"]}" letter-spacing="-5">'
        f'nanda<tspan fill="{BRAND}">.</tspan></text>'
    )
    b.append(text(48, 246, "Backend & platform developer", 26, t["text"], weight=650))
    b.append(text(48, 282, "Database performance, bot architecture, native", 17, t["muted"]))
    b.append(text(48, 306, "modding & community infrastructure · ELTE CS.", 17, t["muted"]))

    # terminal
    tx, ty, tw, th = 540, 52, 420, 258
    b.append(f'<rect x="{tx}" y="{ty}" width="{tw}" height="{th}" rx="12" fill="{t["bg"]}" stroke="{t["line"]}"/>')
    b.append(f'<line x1="{tx}" y1="{ty+34}" x2="{tx+tw}" y2="{ty+34}" stroke="{t["line"]}"/>')
    for i, c in enumerate(["#FF5F57", "#FEBC2E", "#28C840"]):
        b.append(f'<circle cx="{tx+22+i*18}" cy="{ty+17}" r="5.5" fill="{c}"/>')
    b.append(text(tx + tw / 2, ty + 22, "~/adnan — zsh", 12, t["muted"], "m", anchor="middle"))

    lines = [
        ("$", "whoami"),
        ("", "adnan · ELTE CS (2026–2029) · hu / eu"),
        ("$", "cat now.txt"),
        ("", "open to   part-time backend (<=30h/wk)"),
        ("", "into      pg tuning · bots · rust/wasm"),
        ("", "speaking  az · ru · de (C1) · en · tr"),
        ("", "3d lab    adnan070.me"),
    ]
    y = ty + 64
    for i, (p, s) in enumerate(lines):
        d = f'style="animation-delay:{0.3 + i * 0.35:.2f}s"'
        if p:
            b.append(
                f'<text x="{tx+20}" y="{y}" class="m ln" font-size="13.5" xml:space="preserve" {d}>'
                f'<tspan fill="{BRAND}" font-weight="700">$ </tspan>'
                f'<tspan fill="{t["text"]}">{esc(s)}</tspan></text>'
            )
        else:
            b.append(
                f'<text x="{tx+20}" y="{y}" class="m ln" font-size="13.5" xml:space="preserve" '
                f'fill="{t["muted"]}" {d}>  {esc(s)}</text>'
            )
        y += 24
    d = f'style="animation-delay:{0.3 + len(lines) * 0.35:.2f}s"'
    b.append(
        f'<g class="ln" {d}><text x="{tx+20}" y="{y}" class="m" font-size="13.5" fill="{BRAND}" font-weight="700">$</text>'
        f'<rect x="{tx+36}" y="{y-12}" width="9" height="15" fill="{BRAND}" class="cur"/></g>'
    )

    # stats strip
    b.append(f'<line x1="48" y1="342" x2="952" y2="342" stroke="{t["line"]}"/>')
    stats = [
        ("1.29M", "servers on Juniper"),
        ("270k+", "daily views on ChetMedia"),
        ("60+", "PhoeCord plugins"),
        ("18 ms", "Juniper p95 (from 1.4 s)"),
    ]
    for i, (n, l) in enumerate(stats):
        x = 48 + i * 232
        b.append(text(x, 392, n, 36, t["text"], weight=800, extra='letter-spacing="-1"'))
        b.append(text(x, 414, l, 12, t["muted"], "m"))
    return svg(W, H, "".join(b), defs + clip)


# ---------------------------------------------------------------- section header
def section(num: str, title: str, right: str, t: dict) -> str:
    W, H = 1000, 64
    tw = len(title) * 12.5
    b = [
        text(0, 42, num, 14, BRAND, "m", 700),
        text(38, 42, title, 24, t["text"], weight=750, extra='letter-spacing="-.5"'),
        f'<line x1="{38+tw+24:.0f}" y1="36" x2="{1000-mono_w(right,13)-20:.0f}" y2="36" stroke="{t["line"]}"/>',
        text(1000, 41, right, 13, t["muted"], "m", anchor="end"),
    ]
    return svg(W, H, "".join(b))


# ---------------------------------------------------------------- diagram helpers
def box(x: float, y: float, w: float, h: float, label: str, t: dict, color: str,
        sub: str | None = None, hot: bool = False, dashed: bool = False) -> str:
    stroke = color if hot else t["line"]
    fill = f'fill="{color}" fill-opacity=".10"' if hot else f'fill="{t["panel"]}"'
    da = ' stroke-dasharray="4 4"' if dashed else ""
    s = [f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="8" {fill} stroke="{stroke}"{da}/>']
    ly = y + h / 2 + (-3 if sub else 4.5)
    s.append(text(x + w / 2, ly, label, 12.5, color if hot else t["text"], "m", 700, "middle"))
    if sub:
        s.append(text(x + w / 2, ly + 16, sub, 10, t["muted"], "m", 400, "middle"))
    return "".join(s)


def wire(d: str, color: str, packet: bool = True, dur: float = 2.2, rev: bool = False) -> str:
    s = f'<path d="{d}" fill="none" stroke="{color}" stroke-opacity=".75" stroke-width="1.5" class="flow"/>'
    if packet:
        kp = ' keyPoints="1;0" keyTimes="0;1" calcMode="linear"' if rev else ""
        s += f'<circle r="3.2" fill="{color}"><animateMotion dur="{dur}s" repeatCount="indefinite" path="{d}"{kp}/></circle>'
    return s


def diag_phoecord(t: dict, c: str) -> str:
    g = [
        box(24, 36, 170, 54, "Discord client", t, c, "native · Rust / GPUI"),
        box(226, 36, 162, 54, "UI loader", t, c, "themes · settings"),
        wire("M194 63 H226", c, False),
        box(24, 132, 364, 58, "phoecord-proxy", t, c, "rewrites REST + Gateway · local CA", hot=True),
        wire("M109 90 V132", c, dur=1.6),
        box(226, 232, 162, 54, "discord.com", t, c, "REST · WSS"),
        wire("M307 190 V232", c, dur=1.6),
        wire("M317 190 V232", c, dur=1.9, rev=True),
    ]
    for i in range(3):
        g.append(box(24 + i * 58, 232, 50, 54, "wasm", t, c, f"p{i+1}"))
    g.append(wire("M107 190 V232", c, dur=1.4))
    g.append(text(24, 306, "sandboxed WASM plugins · hot-reload", 10.5, t["muted"], "m"))
    return "".join(g)


def diag_valqauym(t: dict, c: str) -> str:
    g = [
        box(22, 36, 114, 48, "players", t, c, "~945 members"),
        box(156, 36, 114, 48, "queue", t, c, "rank-balanced", hot=True),
        box(290, 36, 100, 48, "lobby", t, c, "5v5 custom"),
        wire("M136 60 H156", c, False),
        wire("M270 60 H290", c, False),
        wire("M340 84 V124", c, dur=1.3),
        box(22, 124, 174, 52, "voice & roles", t, c, "auto-move · mute"),
        box(216, 124, 174, 52, "economy & mod", t, c, "points · logs", hot=True),
        wire("M196 150 H216", c, False),
        wire("M109 176 V218", c, dur=1.7),
        wire("M303 176 V218", c, dur=1.5),
        box(22, 218, 368, 56, "web dashboard", t, c, "React + TypeScript · aiohttp API"),
        text(22, 298, "700+ automated customs · largest KZ community", 10.5, t["muted"], "m"),
    ]
    return "".join(g)


def diag_juniper(t: dict, c: str) -> str:
    g = [
        box(22, 36, 110, 46, "1.29M", t, c, "guilds", hot=True),
        box(152, 36, 110, 46, "bot shard", t, c, "Python async"),
        box(282, 36, 108, 46, "PostgreSQL", t, c, "indexed pool", hot=True),
        wire("M132 59 H152", c, False),
        wire("M262 59 H282", c, False),
        text(22, 122, "p95 query latency", 11, t["muted"], "m", 600),
        text(390, 122, "1.4 s  →  18 ms", 11.5, c, "m", 700, "end"),
    ]
    pts = [
        (22, 152), (55, 155), (90, 162), (125, 190), (160, 232), (195, 256),
        (230, 266), (265, 270), (300, 273), (335, 274), (390, 275),
    ]
    d = "M" + " L".join(f"{x} {y}" for x, y in pts)
    g.append(f'<path d="{d} L390 290 L22 290 Z" fill="{c}" fill-opacity=".08"/>')
    g.append(f'<path d="{d}" fill="none" stroke="{c}" stroke-width="2.2" class="draw"/>')
    g.append(f'<circle cx="22" cy="152" r="4" fill="{t["muted"]}"/>')
    g.append(f'<circle cx="390" cy="275" r="4.5" fill="{c}" class="pulse"/>')
    g.append(text(22, 306, "core dev 2019–2025 · 77× faster p95", 10.5, t["muted"], "m"))
    return "".join(g)


PROJECTS = [
    dict(
        key="phoecord",
        idx="01",
        title="PhoeCord",
        pills=["OPEN SOURCE", "RUST + WASM"],
        tag=[
            "Next-generation native mod loader for Discord.",
            "Local REST & Gateway proxy layer paired with",
            "sandboxed WASM plugins and GPUI support.",
        ],
        metrics=[("60+", "plugins"), ("v0.9.1", "latest release"), ("3", "OS targets")],
        stack=["Rust", "WASM", "GPUI", "TLS", "MITM Proxy", "TypeScript"],
        diagram=diag_phoecord,
    ),
    dict(
        key="valqauym",
        idx="02",
        title="Val Qauym",
        pills=["CREATOR", "DEV LEAD"],
        tag=[
            "The bot and web stack behind the largest VALORANT",
            "community in Kazakhstan: automated customs,",
            "rank-balanced lobbies, economy and moderation.",
        ],
        metrics=[("~945", "members"), ("700+", "auto customs"), ("4", "core stack")],
        stack=["Python", "aiohttp", "React", "TypeScript", "PostgreSQL"],
        diagram=diag_valqauym,
    ),
    dict(
        key="juniper",
        idx="03",
        title="Juniper",
        pills=["CORE DEV", "2019–2025"],
        tag=[
            "High-scale multipurpose Discord bot serving",
            "large communities. Reworked hot query paths",
            "and indexing to cut p95 latency by 77×.",
        ],
        metrics=[("1.29M", "servers"), ("18 ms", "p95 latency"), ("1.4 s", "before tuning")],
        stack=["Python", "PostgreSQL", "AsyncIO", "Linux"],
        diagram=diag_juniper,
    ),
]


def card(p: dict, t: dict) -> str:
    W, H = 1000, 400
    c = ACC[p["key"]]
    pid, gid = f"d{p['key']}", f"g{p['key']}"
    defs = dots(pid, t) + glow(gid, c, "0%", "0%", t["glow"]) + dots(pid + "i", t, 18)
    clip, base = panel(W, H, t, pid, gid)
    b = [base, f'<rect x="40" y="0" width="120" height="3" rx="1.5" fill="{c}"/>']
    b.append(text(48, 64, f"{p['idx']} / {len(PROJECTS):02d}", 13, c, "m", 700, extra='letter-spacing="1"'))
    x = 128
    for s in p["pills"]:
        el, w = pill(x, 49, s, c)
        b.append(el)
        x += w + 8
    b.append(text(46, 130, p["title"], 50, t["text"], weight=800, extra='letter-spacing="-1.5"'))
    for i, s in enumerate(p["tag"]):
        b.append(text(48, 170 + i * 26, s, 17, t["muted"]))
    for i, (n, l) in enumerate(p["metrics"]):
        x = 48 + i * 158
        b.append(text(x, 288, n, 32, c, weight=800, extra='letter-spacing="-1"'))
        b.append(text(x, 310, l, 11.5, t["muted"], "m"))
    b.append(chips(48, 336, p["stack"], t, 530, 11, 18))
    b.append(
        f'<g transform="translate(548 40)">'
        f'<rect width="412" height="320" rx="14" fill="{t["bg"]}" stroke="{t["line"]}"/>'
        f'<rect width="412" height="320" rx="14" fill="url(#{pid}i)" opacity=".7"/>'
        + text(14, 22, "fig. " + p["idx"], 10.5, t["dim"], "m", 600)
        + p["diagram"](t, c)
        + "</g>"
    )
    return svg(W, H, "".join(b), defs + clip)


# ---------------------------------------------------------------- compact tiles
TILES = [
    ("cheterin", "Cheterin", "Python · React", "Multi-server Discord bot with a web dashboard:", "modules switched on per server in the browser.", "518 servers · open source", ACC["mint"]),
    ("chetmedia", "ChetMedia", "Web · Ecosystem", "Anime streaming in the Cheterin ecosystem:", "fast catalog and watch experience.", "270k views/day · 370k peak", ACC["flare"]),
    ("quests", "Discord Quests × VALORANT", "Partner Dev", "Partnership work on Discord Quests for VALORANT;", "designed the code structure of the Orbs link.", "Orbs connection", ACC["signal"]),
    ("astra", "ASTRA plugins", "Java · Paper", "Minecraft plugins built for live servers:", "AstraSMP, AstraBuild, AstraOP and AstraIP.", "4 production plugins", ACC["mint"]),
    ("rp-state-mirror", "RP-State-Mirror", "TypeScript · Next.js", "Bot and dashboard for GTA5RP Mirror state", "factions: documents, fines, registrations.", "active gov infrastructure", ACC["signal"]),
    ("more", "+ more in 3D lab", "adnan070.me", "Discord Lookup, Neptun ELTE, Lumen — and all", "projects as interactive pillars in the 3D lab.", "drive a robot through my work →", BRAND),
]


def tile(slug: str, name: str, lang: str, d1: str, d2: str, foot: str, c: str, t: dict) -> str:
    W, H = 480, 168
    pid, gid = f"td{slug}", f"tg{slug}"
    defs = dots(pid, t, 20) + glow(gid, c, "100%", "0%", t["glow"] * 0.8)
    clip, base = panel(W, H, t, pid, gid, 16)
    b = [
        base,
        f'<rect x="24" y="30" width="10" height="10" rx="2" fill="{c}"/>',
        text(44, 40, name, 20, t["text"], weight=750, extra='letter-spacing="-.4"'),
        text(W - 24, 39, lang, 11.5, t["muted"], "m", anchor="end"),
        text(24, 80, d1, 14.5, t["muted"]),
        text(24, 102, d2, 14.5, t["muted"]),
        f'<line x1="24" y1="124" x2="{W-24}" y2="124" stroke="{t["line"]}"/>',
        text(24, 148, foot, 12, c, "m", 600),
    ]
    return svg(W, H, "".join(b), defs + clip)


# ---------------------------------------------------------------- toolbox / stack
STACK = [
    ("Backend & Core", ["Python", "TypeScript", "Rust", "Node.js", "Go", "Java", "PostgreSQL"]),
    ("Systems & Clients", ["WASM", "GPUI", "React", "Next.js", "Dart / Flutter", "C#", "C++"]),
    ("Infra & Ops", ["Linux", "nginx", "systemd", "Docker", "GitHub Actions", "aiohttp"]),
]


def stack(t: dict) -> str:
    W, H = 1000, 200
    defs = dots("sd", t) + glow("sg", BRAND, "50%", "0%", t["glow"] * 0.6)
    clip, base = panel(W, H, t, "sd", "sg")
    b = [base]
    for i, (h, items) in enumerate(STACK):
        x = 40 + i * 314
        if i:
            b.append(f'<line x1="{x-20}" y1="30" x2="{x-20}" y2="{H-30}" stroke="{t["line"]}"/>')
        b.append(text(x, 48, h.upper(), 11.5, [BRAND, ACC["mint"], ACC["flare"]][i], "m", 700, extra='letter-spacing="1.5"'))
        b.append(chips(x, 70, items, t, x + 286, 12, 20))
    return svg(W, H, "".join(b), defs + clip)


# ---------------------------------------------------------------- footer
def footer(t: dict) -> str:
    W, H = 1000, 120
    defs = dots("fd", t) + glow("fg", BRAND, "50%", "100%", t["glow"])
    clip, base = panel(W, H, t, "fd", "fg", 18)
    b = [
        base,
        text(W / 2, 52, "Got something interesting to build?", 22, t["text"], weight=700, anchor="middle", extra='letter-spacing="-.4"'),
        text(W / 2, 82, "Open to part-time backend & platform roles (up to 30 h/wk) · Budapest / EU / Remote.", 14, t["muted"], anchor="middle"),
    ]
    return svg(W, H, "".join(b), defs + clip)


def main() -> None:
    for mode, t in THEMES.items():
        (OUT / f"hero-{mode}.svg").write_text(hero(t), encoding="utf-8")
        (OUT / f"sec-work-{mode}.svg").write_text(section("01", "Selected work", "flagship products", t), encoding="utf-8")
        (OUT / f"sec-more-{mode}.svg").write_text(section("02", "Also built", "ecosystem & tools", t), encoding="utf-8")
        (OUT / f"sec-stack-{mode}.svg").write_text(section("03", "Toolbox", "daily drivers & infra", t), encoding="utf-8")
        (OUT / f"sec-activity-{mode}.svg").write_text(section("04", "Activity", "commits & streak", t), encoding="utf-8")
        for p in PROJECTS:
            (OUT / f"card-{p['key']}-{mode}.svg").write_text(card(p, t), encoding="utf-8")
        for slug, name, lang, d1, d2, foot, c in TILES:
            (OUT / f"tile-{slug}-{mode}.svg").write_text(tile(slug, name, lang, d1, d2, foot, c, t), encoding="utf-8")
        (OUT / f"toolbox-{mode}.svg").write_text(stack(t), encoding="utf-8")
        (OUT / f"footer-{mode}.svg").write_text(footer(t), encoding="utf-8")
    print("Generated all dark + light profile SVGs in", OUT)


if __name__ == "__main__":
    main()
