"""Generates all dark + light SVG assets for the Nanda070 profile README.

Self-contained SVGs (system fonts + CSS/SMIL animations, no scripts) rendered
by GitHub via <picture> for automatic dark/light theme switching.

Run from the repository root:  python tools/generate_cards.py
"""
from __future__ import annotations

import html
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "assets"
OUT.mkdir(parents=True, exist_ok=True)

SANS = "'Inter','Segoe UI',Helvetica,Arial,sans-serif"
MONO = "'JetBrains Mono','SF Mono','Cascadia Code',ui-monospace,SFMono-Regular,Menlo,Consolas,monospace"

THEMES = {
    "dark": dict(
        bg="#060913", panel="#0C1222", panel2="#111A30", border="#1F2A47",
        text="#E9EEFC", muted="#8793B3", dim="#435073",
        signal="#7C9BFF", mint="#5BF5B0", flare="#FF6B9A", amber="#FFB454",
        glow=0.26,
    ),
    "light": dict(
        bg="#F5F7FF", panel="#FFFFFF", panel2="#EEF1FB", border="#CDD5EE",
        text="#0C1222", muted="#4D5B85", dim="#9CA8CA",
        signal="#3D5BD9", mint="#0E9F6E", flare="#E0396F", amber="#D97706",
        glow=0.14,
    ),
}

CSS = f"""
.s{{font-family:{SANS}}}.m{{font-family:{MONO}}}
@keyframes flow{{to{{stroke-dashoffset:-20}}}}
.flow{{stroke-dasharray:4 6;animation:flow 1.1s linear infinite}}
@keyframes rise{{from{{opacity:0}}to{{opacity:1}}}}
.ln{{opacity:0;animation:rise .45s ease-out forwards}}
@keyframes blink{{50%{{opacity:0}}}}.cur{{animation:blink 1s step-end infinite}}
@keyframes pulse{{0%,100%{{opacity:.35}}50%{{opacity:1}}}}.pulse{{animation:pulse 2.4s ease-in-out infinite}}
@keyframes draw{{from{{stroke-dashoffset:420}}to{{stroke-dashoffset:0}}}}
.draw{{stroke-dasharray:420;animation:draw 3.5s ease-out infinite alternate}}
@media (prefers-reduced-motion:reduce){{*{{animation:none!important}}.ln{{opacity:1}}}}
"""


def esc(s: str) -> str:
    return html.escape(s, quote=True)


def mono_w(s: str, size: float) -> float:
    return len(s) * size * 0.6


def sans_w(s: str, size: float) -> float:
    return len(s) * size * 0.54


def svg(w: int, h: int, body: str, defs: str = "") -> str:
    return (
        f'<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}" '
        f'viewBox="0 0 {w} {h}" role="img">'
        f'<defs><style>{CSS}</style>{defs}</defs>{body}</svg>\n'
    )


def txt(x: float, y: float, s: str, size: float = 14, fill: str = "#000",
        cls: str = "s", weight: int = 400, anchor: str = "start", extra: str = "") -> str:
    return (
        f'<text x="{x}" y="{y}" class="{cls}" font-size="{size}" font-weight="{weight}" '
        f'fill="{fill}" text-anchor="{anchor}" {extra}>{esc(s)}</text>'
    )


def dots(pid: str, t: dict, gap: int = 22) -> str:
    return (
        f'<pattern id="{pid}" width="{gap}" height="{gap}" patternUnits="userSpaceOnUse">'
        f'<circle cx="2" cy="2" r="1" fill="{t["dim"]}" opacity=".5"/></pattern>'
    )


def glow(gid: str, color: str, cx: str, cy: str, op: float) -> str:
    return (
        f'<radialGradient id="{gid}" cx="{cx}" cy="{cy}" r="65%">'
        f'<stop offset="0" stop-color="{color}" stop-opacity="{op}"/>'
        f'<stop offset="1" stop-color="{color}" stop-opacity="0"/></radialGradient>'
    )


def panel(w: int, h: int, t: dict, pid: str, gid: str, rx: int = 20) -> tuple[str, str]:
    clip = f'<clipPath id="c{pid}"><rect x="1" y="1" width="{w - 2}" height="{h - 2}" rx="{rx}"/></clipPath>'
    body = (
        f'<g clip-path="url(#c{pid})">'
        f'<rect width="{w}" height="{h}" fill="{t["panel"]}"/>'
        f'<rect width="{w}" height="{h}" fill="url(#{pid})"/>'
        f'<rect width="{w}" height="{h}" fill="url(#{gid})"/>'
        f'</g>'
        f'<rect x="1" y="1" width="{w - 2}" height="{h - 2}" rx="{rx}" fill="none" stroke="{t["border"]}"/>'
    )
    return clip, body


def pill(x: float, y: float, label: str, color: str, size: float = 11) -> tuple[str, float]:
    w = mono_w(label, size) + 22
    el = (
        f'<rect x="{x}" y="{y}" width="{w:.0f}" height="22" rx="11" '
        f'fill="{color}" fill-opacity=".12" stroke="{color}" stroke-opacity=".45"/>'
        + txt(x + w / 2, y + 14.8, label, size, color, "m", 600, "middle", 'letter-spacing="1"')
    )
    return el, w


def chips(x0: float, y0: float, items: list[str], t: dict, max_x: float,
          size: float = 12, pad: int = 22) -> str:
    out, x, y = [], x0, y0
    for it in items:
        w = mono_w(it, size) + pad
        if x + w > max_x:
            x, y = x0, y + 32
        out.append(
            f'<rect x="{x:.0f}" y="{y}" width="{w:.0f}" height="26" rx="13" '
            f'fill="{t["panel2"]}" stroke="{t["border"]}"/>'
        )
        out.append(txt(x + w / 2, y + 17, it, size, t["text"], "m", 500, "middle"))
        x += w + 8
    return "".join(out)


def box(x: float, y: float, w: float, h: float, label: str, t: dict,
        color: str, sub: str | None = None, hot: bool = False) -> str:
    stroke = color if hot else t["border"]
    fill = f'fill="{color}" fill-opacity=".12"' if hot else f'fill="{t["bg"]}"'
    ty = y + (h / 2 - 2 if sub else h / 2 + 4.5)
    out = [
        f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="10" {fill} stroke="{stroke}"/>',
        txt(x + w / 2, ty, label, 12.5, t["text"], "m", 600, "middle"),
    ]
    if sub:
        out.append(txt(x + w / 2, y + h / 2 + 13, sub, 10.5, color if hot else t["muted"], "m", 500, "middle"))
    return "".join(out)


# ---------------------------------------------------------------- Hero
def render_hero(t: dict) -> str:
    W, H = 1000, 440
    defs = (
        dots("hd", t)
        + glow("hg1", t["signal"], "88%", "0%", t["glow"])
        + glow("hg2", t["mint"], "0%", "100%", t["glow"] * 0.55)
    )
    clip, base = panel(W, H, t, "hd", "hg1")
    b = [
        base,
        f'<rect x="1" y="1" width="{W - 2}" height="{H - 2}" rx="20" fill="url(#hg2)"/>',
        f'<circle cx="52" cy="56" r="4" fill="{t["mint"]}" class="pulse"/>',
        txt(66, 61, "ADNAN  /  NANDA070  /  BUDAPEST", 12, t["muted"], "m", 500, extra='letter-spacing="2.2"'),
        f'<text x="44" y="192" class="s" font-size="118" font-weight="800" fill="{t["text"]}" letter-spacing="-4.5">nanda<tspan fill="{t["signal"]}">.</tspan></text>',
        txt(48, 242, "Backend & platform developer", 25, t["text"], weight=650),
        txt(48, 276, "Database performance, bot architecture and native", 16.5, t["muted"]),
        txt(48, 300, "tooling built for real communities at scale.", 16.5, t["muted"]),
    ]

    # Terminal window
    tx, ty, tw, th = 548, 48, 412, 260
    b.append(f'<rect x="{tx}" y="{ty}" width="{tw}" height="{th}" rx="12" fill="{t["bg"]}" stroke="{t["border"]}"/>')
    b.append(f'<line x1="{tx}" y1="{ty + 34}" x2="{tx + tw}" y2="{ty + 34}" stroke="{t["border"]}"/>')
    for i, c in enumerate(["#FF5F57", "#FEBC2E", "#28C840"]):
        b.append(f'<circle cx="{tx + 20 + i * 18}" cy="{ty + 17}" r="5" fill="{c}"/>')
    b.append(txt(tx + tw / 2, ty + 21, "~/adnan — zsh", 11.5, t["muted"], "m", anchor="middle"))

    lines = [
        ("$", "whoami"),
        ("", "adnan · ELTE CS (2026–2029)"),
        ("", "open to part-time backend / EU remote"),
        ("$", "cat focus.txt"),
        ("", "phoecord   Rust + WASM mod loader"),
        ("", "juniper    PostgreSQL · 1.29M servers"),
        ("", "valqauym   945+ members · 700+ customs"),
    ]
    y = ty + 62
    for i, (prompt, content) in enumerate(lines):
        delay = f'style="animation-delay:{0.25 + i * 0.32:.2f}s"'
        if prompt:
            b.append(
                f'<text x="{tx + 18}" y="{y}" class="m ln" font-size="13" xml:space="preserve" {delay}>'
                f'<tspan fill="{t["mint"]}" font-weight="700">$ </tspan>'
                f'<tspan fill="{t["text"]}">{esc(content)}</tspan></text>'
            )
        else:
            b.append(
                f'<text x="{tx + 18}" y="{y}" class="m ln" font-size="13" xml:space="preserve" '
                f'fill="{t["muted"]}" {delay}>  {esc(content)}</text>'
            )
        y += 23
    b.append(
        f'<g class="ln" style="animation-delay:{0.25 + len(lines) * 0.32:.2f}s">'
        f'<text x="{tx + 18}" y="{y}" class="m" font-size="13" fill="{t["mint"]}" font-weight="700">$</text>'
        f'<rect x="{tx + 34}" y="{y - 12}" width="8" height="15" fill="{t["mint"]}" class="cur"/></g>'
    )

    # Bottom stats strip
    b.append(f'<line x1="48" y1="340" x2="952" y2="340" stroke="{t["border"]}"/>')
    stats = [
        ("1.29M", "servers served (Juniper)"),
        ("18 ms", "p95 query time from 1.4 s"),
        ("700+", "auto customs (Val Qauym)"),
        ("60+", "plugins in PhoeCord"),
    ]
    for i, (val, label) in enumerate(stats):
        x = 48 + i * 232
        b.append(txt(x, 388, val, 34, t["text"], weight=800, extra='letter-spacing="-1"'))
        b.append(txt(x, 410, label, 12, t["muted"], "m"))

    return svg(W, H, "".join(b), defs + clip)


# ---------------------------------------------------------------- Section Header
def render_section(num: str, title: str, right: str, t: dict) -> str:
    W, H = 1000, 62
    tw = sans_w(title, 24)
    rx = 996 - mono_w(right, 12.5) - 18
    b = [
        txt(4, 40, num, 13.5, t["signal"], "m", 700),
        txt(40, 40, title, 23, t["text"], weight=750, extra='letter-spacing="-.5"'),
        f'<line x1="{40 + tw + 22:.0f}" y1="34" x2="{rx:.0f}" y2="34" stroke="{t["border"]}"/>',
        txt(996, 39, right, 12.5, t["muted"], "m", anchor="end"),
    ]
    return svg(W, H, "".join(b))


# ---------------------------------------------------------------- Flagship Cards (1000x260)
def render_flagship_phoecord(t: dict) -> str:
    W, H = 1000, 260
    acc = t["flare"]
    defs = dots("dp", t) + glow("gp", acc, "92%", "12%", t["glow"])
    clip, base = panel(W, H, t, "dp", "gp")
    p_el, pw = pill(40, 34, "AUTHOR · OPEN SOURCE", acc)
    b = [
        base, p_el,
        txt(40 + pw + 12, 49, "v0.9.1 · Rust + GPUI", 12, t["muted"], "m"),
        txt(40, 102, "PhoeCord", 34, t["text"], weight=800, extra='letter-spacing="-1"'),
        txt(40, 136, "Next-gen native Discord mod loader built for Project Phoenix", 16, t["muted"]),
        txt(40, 159, "with a local REST/Gateway proxy and sandboxed WASM plugins.", 16, t["muted"]),
        chips(40, 198, ["Rust", "WASM", "GPUI", "rustls", "MITM Proxy"], t, 530),
    ]
    # Architecture pipeline diagram on the right
    dx, dy = 560, 44
    b.append(f'<rect x="{dx}" y="{dy}" width="404" height="172" rx="14" fill="{t["panel2"]}" stroke="{t["border"]}" stroke-opacity=".7"/>')
    b.append(txt(dx + 18, dy + 24, "TWO-LAYER ARCHITECTURE", 10.5, t["muted"], "m", 600, extra='letter-spacing="1.4"'))
    b.append(box(dx + 18, dy + 42, 112, 50, "Discord", t, acc, "REST / WS"))
    b.append(box(dx + 150, dy + 42, 116, 50, "Proxy", t, acc, "local TLS", hot=True))
    b.append(box(dx + 286, dy + 42, 100, 50, "WASM", t, t["mint"], "60+ plugins"))
    b.append(f'<line x1="{dx + 130}" y1="{dy + 67}" x2="{dx + 150}" y2="{dy + 67}" stroke="{acc}" stroke-width="2" class="flow"/>')
    b.append(f'<line x1="{dx + 266}" y1="{dy + 67}" x2="{dx + 286}" y2="{dy + 67}" stroke="{t["mint"]}" stroke-width="2" class="flow"/>')
    b.append(box(dx + 18, dy + 108, 368, 46, "GPUI In-Process Loader", t, t["signal"], "themes · settings tab · hot-reload"))
    return svg(W, H, "".join(b), defs + clip)


def render_flagship_juniper(t: dict) -> str:
    W, H = 1000, 260
    acc = t["signal"]
    defs = dots("dj", t) + glow("gj", acc, "92%", "12%", t["glow"])
    clip, base = panel(W, H, t, "dj", "gj")
    p_el, pw = pill(40, 34, "CORE DEV · 2019–2025", acc)
    b = [
        base, p_el,
        txt(40 + pw + 12, 49, "1.29M servers served", 12, t["muted"], "m"),
        txt(40, 102, "Juniper", 34, t["text"], weight=800, extra='letter-spacing="-1"'),
        txt(40, 136, "Multipurpose Discord bot engineered for high-concurrency guilds.", 16, t["muted"]),
        txt(40, 159, "Cut PostgreSQL p95 query latency from 1.4 s down to 18 ms.", 16, t["muted"]),
        chips(40, 198, ["Python", "PostgreSQL", "asyncio", "Query Tuning"], t, 530),
    ]
    # Latency drop visualization on the right
    dx, dy = 560, 44
    b.append(f'<rect x="{dx}" y="{dy}" width="404" height="172" rx="14" fill="{t["panel2"]}" stroke="{t["border"]}" stroke-opacity=".7"/>')
    b.append(txt(dx + 18, dy + 24, "P95 QUERY LATENCY", 10.5, t["muted"], "m", 600, extra='letter-spacing="1.4"'))
    b.append(txt(dx + 386, dy + 24, "-98.7%", 11.5, t["mint"], "m", 700, "end"))
    # Sparkline path dropping from top-left to flat bottom-right
    px, py = dx + 22, dy + 46
    b.append(f'<line x1="{px}" y1="{py + 82}" x2="{px + 360}" y2="{py + 82}" stroke="{t["border"]}" stroke-dasharray="3 4"/>')
    b.append(
        f'<path d="M {px} {py + 12} C {px + 85} {py + 14}, {px + 120} {py + 76}, '
        f'{px + 195} {py + 78} L {px + 360} {py + 78}" fill="none" stroke="{t["mint"]}" '
        f'stroke-width="3" stroke-linecap="round" class="draw"/>'
    )
    b.append(f'<circle cx="{px}" cy="{py + 12}" r="4.5" fill="{t["flare"]}"/>')
    b.append(f'<circle cx="{px + 360}" cy="{py + 78}" r="4.5" fill="{t["mint"]}" class="pulse"/>')
    b.append(txt(px + 10, py + 16, "1.4 s", 12, t["flare"], "m", 700))
    b.append(txt(px + 350, py + 68, "18 ms", 12, t["mint"], "m", 700, "end"))
    b.append(txt(dx + 18, dy + 154, "78x speedup across hot guild-config lookups", 11.5, t["muted"], "m"))
    return svg(W, H, "".join(b), defs + clip)


def render_flagship_valqauym(t: dict) -> str:
    W, H = 1000, 260
    acc = t["mint"]
    defs = dots("dv", t) + glow("gv", acc, "92%", "12%", t["glow"])
    clip, base = panel(W, H, t, "dv", "gv")
    p_el, pw = pill(40, 34, "CREATOR · DEV TEAM LEAD", acc)
    b = [
        base, p_el,
        txt(40 + pw + 12, 49, "~945 members · KZ", 12, t["muted"], "m"),
        txt(40, 102, "Val Qauym", 34, t["text"], weight=800, extra='letter-spacing="-1"'),
        txt(40, 136, "Platform & bot powering Kazakhstan's largest VALORANT community:", 16, t["muted"]),
        txt(40, 159, "automated customs, economy, roles, moderation and web cabinet.", 16, t["muted"]),
        chips(40, 198, ["Python", "aiohttp", "React", "TypeScript"], t, 530),
    ]
    # Live customs flow on the right
    dx, dy = 560, 44
    b.append(f'<rect x="{dx}" y="{dy}" width="404" height="172" rx="14" fill="{t["panel2"]}" stroke="{t["border"]}" stroke-opacity=".7"/>')
    b.append(txt(dx + 18, dy + 24, "AUTOMATED CUSTOMS ENGINE", 10.5, t["muted"], "m", 600, extra='letter-spacing="1.4"'))
    b.append(box(dx + 18, dy + 44, 112, 52, "Queue", t, acc, "10-man lobby"))
    b.append(box(dx + 150, dy + 44, 112, 52, "Balance", t, acc, "MMR split", hot=True))
    b.append(box(dx + 282, dy + 44, 104, 52, "Match", t, t["signal"], "700+ played"))
    b.append(f'<line x1="{dx + 130}" y1="{dy + 70}" x2="{dx + 150}" y2="{dy + 70}" stroke="{acc}" stroke-width="2" class="flow"/>')
    b.append(f'<line x1="{dx + 262}" y1="{dy + 70}" x2="{dx + 282}" y2="{dy + 70}" stroke="{t["signal"]}" stroke-width="2" class="flow"/>')
    b.append(txt(dx + 18, dy + 128, "700+", 26, t["text"], weight=800))
    b.append(txt(dx + 92, dy + 127, "auto custom matches", 12.5, t["muted"], "m"))
    b.append(txt(dx + 18, dy + 152, "discord.gg/valqauym · valqauym.kz", 11.5, acc, "m"))
    return svg(W, H, "".join(b), defs + clip)


# ---------------------------------------------------------------- Compact Tiles (490x142)
TILES = [
    ("tile-1", "CHETERIN", "518 servers", "Multi-server bot with a browser dashboard for per-guild modules.", "Python · aiohttp · React", "mint"),
    ("tile-2", "CHETERIN MEDIA", "Repository", "Media module and tooling in the Cheterin ecosystem.", "Cheterin · GitHub", "signal"),
    ("tile-3", "DISCORD QUESTS × VAL", "Partner dev", "Partnership work on Discord Quests for VALORANT (Orbs connection).", "Partnership · Architecture", "flare"),
    ("tile-4", "RP-STATE-MIRROR", "GTA5RP Gov", "Faction bot and web dashboard for documents, fines and registrations.", "TypeScript · discord.js · Next.js", "signal"),
    ("tile-5", "ASTRA PLUGINS", "4 plugins", "Production Minecraft plugins: AstraSMP, AstraBuild, AstraOP, AstraIP.", "Java · Paper", "mint"),
    ("tile-6", "MORE IN 3D LAB", "adnan070.me", "Discord Lookup, Neptun ELTE, Lumen and interactive 3D project pillars.", "explore all →", "signal"),
]


def render_tile(tid: str, title: str, badge: str, desc: str, stack: str,
                acc_key: str, t: dict) -> str:
    W, H = 490, 142
    acc = t[acc_key]
    defs = glow(f"g{tid}", acc, "100%", "0%", t["glow"] * 0.7)
    clip = f'<clipPath id="c{tid}"><rect x="1" y="1" width="{W - 2}" height="{H - 2}" rx="16"/></clipPath>'
    # Word wrap description into at most 2 lines
    words, l1, l2 = desc.split(), "", ""
    for w in words:
        if not l2 and len(l1) + len(w) + 1 <= 56:
            l1 = f"{l1} {w}".strip()
        else:
            l2 = f"{l2} {w}".strip()

    b = [
        f'<g clip-path="url(#c{tid})">'
        f'<rect width="{W}" height="{H}" fill="{t["panel"]}"/>'
        f'<rect width="{W}" height="{H}" fill="url(#g{tid})"/>'
        f'<rect x="1" y="20" width="3.5" height="{H - 40}" rx="2" fill="{acc}"/>'
        f'</g>'
        f'<rect x="1" y="1" width="{W - 2}" height="{H - 2}" rx="16" fill="none" stroke="{t["border"]}"/>',
        txt(24, 38, title, 16.5, t["text"], weight=750, extra='letter-spacing="-.2"'),
        txt(W - 22, 37, badge, 11.5, acc, "m", 600, "end"),
        txt(24, 68, l1, 13.5, t["muted"]),
    ]
    if l2:
        b.append(txt(24, 88, l2, 13.5, t["muted"]))
    b.append(txt(24, 120, stack, 11.5, t["dim"], "m", 500))
    return svg(W, H, "".join(b), defs + clip)


# ---------------------------------------------------------------- Toolbox (1000x186)
TOOLBOX = [
    ("PRIMARY", ["Python", "TypeScript", "Rust", "Node.js", "Go", "Java", "PostgreSQL"], "signal"),
    ("FAMILIAR", ["Dart / Flutter", "C#", "C++", "WASM"], "mint"),
    ("PLATFORMS", ["Linux", "nginx", "systemd", "Docker", "GitHub Actions", "React", "Next.js"], "flare"),
]


def render_toolbox(t: dict) -> str:
    W, H = 1000, 186
    defs = dots("dt", t) + glow("gt", t["signal"], "50%", "0%", t["glow"] * 0.7)
    clip, base = panel(W, H, t, "dt", "gt")
    b = [base]
    for i, (label, items, acc_key) in enumerate(TOOLBOX):
        y = 32 + i * 48
        b.append(txt(32, y + 18, label, 11.5, t[acc_key], "m", 700, extra='letter-spacing="1.6"'))
        b.append(chips(152, y, items, t, W - 30))
    return svg(W, H, "".join(b), defs + clip)


# ---------------------------------------------------------------- Footer (1000x112)
def render_footer(t: dict) -> str:
    W, H = 1000, 112
    defs = dots("df", t) + glow("gf", t["mint"], "10%", "50%", t["glow"] * 0.75)
    clip, base = panel(W, H, t, "df", "gf", rx=18)
    btn_w = 158
    bx, by = W - 32 - btn_w, 34
    b = [
        base,
        f'<circle cx="40" cy="40" r="4" fill="{t["mint"]}" class="pulse"/>',
        txt(54, 44, "OPEN TO PART-TIME BACKEND / EU REMOTE · UP TO 30 H/WEEK", 11, t["mint"], "m", 600, extra='letter-spacing="1.4"'),
        txt(36, 76, "Need solid backend, database, or native tooling work?", 20, t["text"], weight=750, extra='letter-spacing="-.3"'),
        f'<rect x="{bx}" y="{by}" width="{btn_w}" height="44" rx="12" fill="{t["mint"]}" fill-opacity=".12" stroke="{t["mint"]}" stroke-opacity=".5"/>',
        txt(bx + btn_w / 2, by + 27, "adnan070.me →", 13.5, t["mint"], "m", 700, "middle"),
    ]
    return svg(W, H, "".join(b), defs + clip)


def main() -> None:
    for mode, t in THEMES.items():
        (OUT / f"hero-{mode}.svg").write_text(render_hero(t), encoding="utf-8")
        (OUT / f"sec-work-{mode}.svg").write_text(
            render_section("01", "Selected work", "flagship systems", t), encoding="utf-8"
        )
        (OUT / f"sec-more-{mode}.svg").write_text(
            render_section("02", "Also built", "ecosystem & tools", t), encoding="utf-8"
        )
        (OUT / f"sec-stack-{mode}.svg").write_text(
            render_section("03", "Toolbox", "daily drivers", t), encoding="utf-8"
        )
        (OUT / f"sec-activity-{mode}.svg").write_text(
            render_section("04", "Activity", "github contributions", t), encoding="utf-8"
        )
        (OUT / f"flagship-phoecord-{mode}.svg").write_text(render_flagship_phoecord(t), encoding="utf-8")
        (OUT / f"flagship-juniper-{mode}.svg").write_text(render_flagship_juniper(t), encoding="utf-8")
        (OUT / f"flagship-valqauym-{mode}.svg").write_text(render_flagship_valqauym(t), encoding="utf-8")
        for tid, title, badge, desc, stack, acc_key in TILES:
            (OUT / f"{tid}-{mode}.svg").write_text(
                render_tile(tid, title, badge, desc, stack, acc_key, t), encoding="utf-8"
            )
        (OUT / f"toolbox-{mode}.svg").write_text(render_toolbox(t), encoding="utf-8")
        (OUT / f"footer-{mode}.svg").write_text(render_footer(t), encoding="utf-8")
    print("Generated all dark/light profile SVGs in", OUT)


if __name__ == "__main__":
    main()
