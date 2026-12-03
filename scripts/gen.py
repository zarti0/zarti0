"""Generate the self-contained SVG panels for the zarti0 GitHub profile README."""
import base64
import io
import os
import textwrap
from html import escape

from fontTools import subset
from fontTools.ttLib import TTFont
from PIL import Image

HERE = os.path.dirname(os.path.abspath(__file__))
SRC = os.path.join(HERE, "src")  # images from saighi.com
OUT = os.path.join(HERE, "..", "assets")  # regenerate: put JetBrains Mono TTFs here, then python gen.py
os.makedirs(os.path.join(OUT, "links"), exist_ok=True)

W = 880
BG = "#0A0E16"
PANEL = "#0F1522"
LINE = "#1F2A3C"
DIM = "#64748B"
TEXT = "#CBD5E1"
WHITE = "#F8FAFC"
VIOLET = "#A78BFA"
CYAN = "#22D3EE"
GREEN = "#4ADE80"
PINK = "#F472B6"
AMBER = "#FBBF24"

ALL_TEXT = []  # every string we draw, for font subsetting


def t(s):
    ALL_TEXT.append(s)
    return escape(s)


def font_face_css():
    chars = "".join(set("".join(ALL_TEXT) + " ─│▸▌·•→✓★[]#$~:/._-@&()"))
    css = ""
    for name, weight, path in (("JBM", 400, "JBM-Regular.ttf"), ("JBM", 800, "JBM-Bold.ttf")):
        f = TTFont(os.path.join(HERE, path))
        opts = subset.Options()
        opts.flavor = "woff2"
        opts.layout_features = []
        opts.name_IDs = []
        opts.hinting = False
        sub = subset.Subsetter(opts)
        sub.populate(text=chars)
        sub.subset(f)
        buf = io.BytesIO()
        f.flavor = "woff2"
        f.save(buf)
        b64 = base64.b64encode(buf.getvalue()).decode()
        css += f"@font-face{{font-family:'{name}';font-weight:{weight};src:url(data:font/woff2;base64,{b64}) format('woff2');}}"
    return css


STYLE_BASE = (
    "text{font-family:'JBM',ui-monospace,SFMono-Regular,Menlo,Consolas,monospace;}"
    ".b{font-weight:800}"
    "@keyframes blink{0%,49%{opacity:1}50%,100%{opacity:0}}"
    ".cur{animation:blink 1.1s steps(1) infinite}"
    "@keyframes sweep{from{transform:rotate(0deg)}to{transform:rotate(360deg)}}"
    "@keyframes ping{0%{r:3;opacity:1}100%{r:14;opacity:0}}"
    "@keyframes fadein{from{opacity:0}to{opacity:1}}"
    ".fade{animation:fadein .8s ease-out both}"
    "@media (prefers-reduced-motion:reduce){*{animation:none!important}}"
)

PENDING = []


def svg(name, h, body, title, extra_style=""):
    PENDING.append((name, h, body, title, extra_style))


def write_all():
    css = font_face_css()
    for name, h, body, title, extra in PENDING:
        w = W // 2 if name.startswith(("links/", "card-")) else W
        doc = (
            f'<svg xmlns="http://www.w3.org/2000/svg" width="{w}" '
            f'height="{h}" viewBox="0 0 {w} {h}" role="img" aria-label="{escape(title)}">'
            f"<title>{escape(title)}</title><style>{css}{STYLE_BASE}{extra}</style>{body}</svg>"
        )
        with open(os.path.join(OUT, name), "w", encoding="utf-8") as fh:
            fh.write(doc)


def img_data(name, size, crop=None, quality=72):
    im = Image.open(os.path.join(SRC, name)).convert("RGB")
    if crop:
        w, h = im.size
        tw, th = crop
        ratio = tw / th
        ch = int(w / ratio)
        top = (h - ch) // 2
        im = im.crop((0, top, w, top + ch))
    im = im.resize(size, Image.LANCZOS)
    buf = io.BytesIO()
    im.save(buf, "JPEG", quality=quality, optimize=True, progressive=True)
    return "data:image/jpeg;base64," + base64.b64encode(buf.getvalue()).decode()


def frame(h, inner, side_lines=True):
    """Background panel with side rails so stacked SVGs look like one window."""
    rails = (
        f'<line x1="0.5" y1="0" x2="0.5" y2="{h}" stroke="{LINE}"/>'
        f'<line x1="{W - 0.5}" y1="0" x2="{W - 0.5}" y2="{h}" stroke="{LINE}"/>'
        if side_lines
        else ""
    )
    return f'<rect width="{W}" height="{h}" fill="{BG}"/>{rails}{inner}'


def header():
    h = 330
    nodes = [(-58, -30), (40, -62), (66, 22), (-20, 60), (12, -8), (-70, 34)]
    blips = "".join(
        f'<circle cx="{x}" cy="{y}" r="3" fill="{CYAN}"/>'
        f'<circle cx="{x}" cy="{y}" r="3" fill="none" stroke="{CYAN}" style="animation:ping 2.4s {i * 0.4:.1f}s ease-out infinite"/>'
        for i, (x, y) in enumerate(nodes)
    )
    links = "".join(
        f'<line x1="{a[0]}" y1="{a[1]}" x2="{b[0]}" y2="{b[1]}" stroke="{VIOLET}" stroke-opacity=".35"/>'
        for a, b in [(nodes[0], nodes[4]), (nodes[4], nodes[1]), (nodes[4], nodes[2]), (nodes[2], nodes[3]), (nodes[3], nodes[5]), (nodes[5], nodes[0])]
    )
    radar = (
        f'<g transform="translate(730 178)">'
        + "".join(f'<circle r="{r}" fill="none" stroke="{LINE}"/>' for r in (30, 60, 90))
        + f'<line x1="-95" y1="0" x2="95" y2="0" stroke="{LINE}"/><line x1="0" y1="-95" x2="0" y2="95" stroke="{LINE}"/>'
        + '<defs><linearGradient id="sw" x1="0" y1="0" x2="1" y2="0">'
        f'<stop offset="0" stop-color="{GREEN}" stop-opacity="0"/><stop offset="1" stop-color="{GREEN}" stop-opacity=".45"/></linearGradient></defs>'
        f'<g style="animation:sweep 4s linear infinite;transform-origin:0 0"><path d="M0 0 L90 0 A90 90 0 0 0 63.6 -63.6 Z" fill="url(#sw)"/></g>'
        + links
        + blips
        + f'<text x="0" y="118" text-anchor="middle" font-size="11" fill="{DIM}">{t("scanning 10.0.0.0/24 …")}</text>'
        + "</g>"
    )
    bar = (
        f'<path d="M0.5 {h + 1} V12.5 a12 12 0 0 1 12 -12 H{W - 12.5} a12 12 0 0 1 12 12 V{h + 1}" fill="{BG}" stroke="{LINE}"/>'
        f'<path d="M0.5 40 H{W - 0.5}" stroke="{LINE}"/>'
        f'<rect x="1" y="1" width="{W - 2}" height="39" rx="11" fill="{PANEL}"/>'
        f'<rect x="1" y="28" width="{W - 2}" height="12" fill="{PANEL}"/>'
        f'<circle cx="24" cy="20" r="6" fill="#FF5F57"/><circle cx="44" cy="20" r="6" fill="#FEBC2E"/><circle cx="64" cy="20" r="6" fill="#28C840"/>'
        f'<text x="{W / 2}" y="25" text-anchor="middle" font-size="13" fill="{DIM}">{t("sam@saighi: ~ — zsh — 88×24")}</text>'
    )

    def p(y, cmd):
        return (
            f'<text x="36" y="{y}" font-size="15"><tspan fill="{GREEN}">{t("sam@saighi")}</tspan>'
            f'<tspan fill="{DIM}">{t(":")}</tspan><tspan fill="{CYAN}">{t("~")}</tspan>'
            f'<tspan fill="{DIM}">{t("$ ")}</tspan><tspan fill="{TEXT}">{t(cmd)}</tspan></text>'
        )

    body = (
        bar
        + p(82, "whoami")
        + f'<text x="34" y="138" font-size="54" class="b" fill="{WHITE}">{t("SAM SAIGHI")}</text>'
        + f'<text x="36" y="170" font-size="17" fill="{VIOLET}">{t("Full-Stack Developer & Security Researcher")}</text>'
        + p(210, "cat about.txt")
        + f'<text x="36" y="238" font-size="14" fill="{TEXT}">{t("I build robust systems across the stack: backend, mobile,")}</text>'
        + f'<text x="36" y="258" font-size="14" fill="{TEXT}">{t("IoT and private networks. I also hunt botnet C2 servers")}</text>'
        + f'<text x="36" y="278" font-size="14" fill="{TEXT}">{t("and report them for takedown.")}</text>'
        + p(312, "")
        + f'<rect class="cur" x="196" y="299" width="9" height="17" fill="{GREEN}"/>'
        + radar
    )
    svg("header.svg", h + 1, body, "Sam Saighi — Full-Stack Developer & Security Researcher. I build robust systems across the stack and hunt botnet C2 servers.")


def section(name, num, label, hint):
    h = 64
    lw = 36 + len(f"[{num}] {label}") * 10.2
    inner = (
        f'<text x="36" y="42" font-size="17" class="b"><tspan fill="{VIOLET}">{t("[" + num + "]")}</tspan>'
        f'<tspan fill="{WHITE}">{t(" " + label)}</tspan></text>'
        f'<line x1="{lw + 18:.0f}" y1="36" x2="{W - 36 - len(hint) * 7.8 - 14:.0f}" y2="36" stroke="{LINE}" stroke-dasharray="2 6"/>'
        f'<text x="{W - 36}" y="40" text-anchor="end" font-size="13" fill="{DIM}">{t(hint)}</text>'
    )
    svg(name, h, frame(h, inner), label)


def link_button(name, label, value, color, icon_path):
    w, h = W // 2, 78
    left = name.endswith("site.svg")
    side = f'<line x1="0.5" y1="0" x2="0.5" y2="{h}" stroke="{LINE}"/>' if left else f'<line x1="{w - 0.5}" y1="0" x2="{w - 0.5}" y2="{h}" stroke="{LINE}"/>'
    x0 = 36 if left else 10
    bw = w - 46
    body = (
        f'<rect width="{w}" height="{h}" fill="{BG}"/>{side}'
        f'<rect x="{x0}" y="10" width="{bw}" height="58" rx="10" fill="{PANEL}" stroke="{LINE}"/>'
        f'<rect x="{x0}" y="10" width="4" height="58" rx="2" fill="{color}"/>'
        f'<g transform="translate({x0 + 22} 27)" fill="none" stroke="{color}" stroke-width="2" stroke-linecap="round" stroke-linejoin="round">{icon_path}</g>'
        f'<text x="{x0 + 62}" y="34" font-size="12" fill="{DIM}">{t(label)}</text>'
        f'<text x="{x0 + 62}" y="54" font-size="16" class="b" fill="{WHITE}">{t(value)}</text>'
        f'<text x="{x0 + bw - 18}" y="46" text-anchor="end" font-size="18" fill="{color}">{t("→")}</text>'
    )
    svg(name, h, body, f"{label}: {value}")


def focus():
    h = 250
    items = [
        ("backend.jpg", "Full-Stack", "Node · Python · React", VIOLET),
        ("mobile.jpg", "Mobile & Desktop", "Android · iOS · Win/Linux", CYAN),
        ("iot.jpg", "IoT & Embedded", "MQTT · Embedded C", GREEN),
        ("security.jpg", "Security Research", "Packets · C2 · Intel", PINK),
    ]
    cw = (W - 72 - 3 * 16) / 4
    inner = ""
    for i, (img, title, sub, col) in enumerate(items):
        x = 36 + i * (cw + 16)
        data = img_data(img, (240, 240))
        inner += (
            f'<g class="fade" style="animation-delay:{i * 0.15:.2f}s">'
            f'<rect x="{x}" y="6" width="{cw}" height="228" rx="10" fill="{PANEL}" stroke="{LINE}"/>'
            f'<clipPath id="c{i}"><rect x="{x + 12}" y="18" width="{cw - 24}" height="130" rx="8"/></clipPath>'
            f'<image href="{data}" x="{x + 12}" y="{18 - (cw - 24 - 130) / 2}" width="{cw - 24}" height="{cw - 24}" clip-path="url(#c{i})" preserveAspectRatio="xMidYMid slice"/>'
            f'<rect x="{x + 12}" y="162" width="22" height="3" rx="1.5" fill="{col}"/>'
            f'<text x="{x + 12}" y="188" font-size="15" class="b" fill="{WHITE}">{t(title)}</text>'
            f'<text x="{x + 12}" y="212" font-size="11.5" fill="{DIM}">{t(sub)}</text>'
            "</g>"
        )
    svg("focus.svg", h, frame(h, inner), "What I do: Full-Stack, Mobile & Desktop, IoT & Embedded, Security Research")


def card(name, img, tag, title, desc, tech, col, left):
    w, h = W // 2, 372
    x0 = 36 if left else 8
    cw = w - 44
    side = f'<line x1="0.5" y1="0" x2="0.5" y2="{h}" stroke="{LINE}"/>' if left else f'<line x1="{w - 0.5}" y1="0" x2="{w - 0.5}" y2="{h}" stroke="{LINE}"/>'
    data = img_data(img, (cw * 2, 300), crop=(cw * 2, 300))
    lines = textwrap.wrap(desc, 44)
    desc_svg = "".join(
        f'<text x="{x0 + 18}" y="{252 + j * 20}" font-size="13" fill="{TEXT}">{t(ln)}</text>' for j, ln in enumerate(lines[:4])
    )
    chips, cx = "", x0 + 18
    for tch in tech:
        cwid = len(tch) * 7.2 + 18
        chips += (
            f'<rect x="{cx}" y="330" width="{cwid:.0f}" height="22" rx="11" fill="none" stroke="{col}" stroke-opacity=".6"/>'
            f'<text x="{cx + cwid / 2:.0f}" y="345" text-anchor="middle" font-size="11.5" fill="{col}">{t(tch)}</text>'
        )
        cx += cwid + 8
    body = (
        f'<rect width="{w}" height="{h}" fill="{BG}"/>{side}'
        f'<rect x="{x0}" y="8" width="{cw}" height="{h - 16}" rx="12" fill="{PANEL}" stroke="{LINE}"/>'
        f'<clipPath id="ci"><rect x="{x0 + 1}" y="9" width="{cw - 2}" height="150" rx="11"/><rect x="{x0 + 1}" y="40" width="{cw - 2}" height="119"/></clipPath>'
        f'<image href="{data}" x="{x0 + 1}" y="9" width="{cw - 2}" height="150" clip-path="url(#ci)" preserveAspectRatio="xMidYMid slice"/>'
        f'<rect x="{x0 + 14}" y="22" width="{len(tag) * 7 + 20:.0f}" height="22" rx="11" fill="{BG}" fill-opacity=".85" stroke="{col}"/>'
        f'<text x="{x0 + 24}" y="37" font-size="11" fill="{col}">{t(tag)}</text>'
        f'<text x="{x0 + 18}" y="196" font-size="18" class="b" fill="{WHITE}">{t(title)}</text>'
        f'<rect x="{x0 + 18}" y="210" width="28" height="3" rx="1.5" fill="{col}"/>'
        + desc_svg
        + chips
    )
    svg(name, h, body, f"{title}: {desc} Built with {', '.join(tech)}.")


def stack():
    rows = [
        ("languages", ["Python", "TypeScript", "C/C++", "C#", "Rust", "PHP", "Embedded C"], VIOLET),
        ("frontend", ["React", "Vue.js", "React Native", "Tailwind CSS", "Inertia"], CYAN),
        ("backend", ["Node.js", "Laravel", "REST", "WebSocket", "WebRTC", "MQTT"], GREEN),
        ("data", ["PostgreSQL", "MongoDB", "Redis"], AMBER),
        ("ops & sec", ["Docker", "Linux", "Cloudflare", "Wireshark", "Kubernetes"], PINK),
    ]
    h = 30 + len(rows) * 46
    inner = ""
    for i, (label, items, col) in enumerate(rows):
        y = 20 + i * 46
        inner += f'<text x="36" y="{y + 21}" font-size="13" fill="{DIM}">{t(label)}</text>'
        x = 160
        for it in items:
            wdt = len(it) * 7.8 + 26
            inner += (
                f'<rect x="{x}" y="{y + 4}" width="{wdt:.0f}" height="26" rx="6" fill="{PANEL}" stroke="{LINE}"/>'
                f'<circle cx="{x + 11}" cy="{y + 17}" r="3" fill="{col}"/>'
                f'<text x="{x + 20}" y="{y + 21}" font-size="12.5" fill="{TEXT}">{t(it)}</text>'
            )
            x += wdt + 8
    svg("stack.svg", h, frame(h, inner), "Tech stack: " + "; ".join(f"{lb}: {', '.join(i)}" for lb, i, _ in rows))


def now():
    h = 150
    inner = (
        f'<rect x="36" y="6" width="{W - 72}" height="130" rx="12" fill="{PANEL}" stroke="{LINE}"/>'
        f'<circle cx="62" cy="38" r="5" fill="{GREEN}"/><circle cx="62" cy="38" r="5" fill="none" stroke="{GREEN}" style="animation:ping 2s ease-out infinite"/>'
        f'<text x="78" y="43" font-size="14" class="b" fill="{GREEN}">{t("ONLINE · open to freelance, consulting & research")}</text>'
        f'<text x="56" y="76" font-size="14" fill="{TEXT}"><tspan fill="{VIOLET}">{t("▸ ")}</tspan>{t("Building a platform for vibe coders and AI-for-good projects")}</text>'
        f'<text x="56" y="100" font-size="14" fill="{TEXT}"><tspan fill="{VIOLET}">{t("▸ ")}</tspan>{t("Researching botnet infrastructure and C2 traffic patterns")}</text>'
        f'<text x="56" y="124" font-size="14" fill="{TEXT}"><tspan fill="{VIOLET}">{t("▸ ")}</tspan>{t("Shipping secure P2P and IoT tooling for private networks")}</text>'
    )
    svg("now.svg", h, frame(h, inner), "Now: building a platform for vibe coders and AI-for-good projects; researching botnet C2 traffic; shipping secure P2P and IoT tooling. Open to freelance, consulting and research.")


def repo_row(name, repo, desc, lang, col):
    h = 62
    inner = (
        f'<rect x="36" y="6" width="{W - 72}" height="50" rx="10" fill="{PANEL}" stroke="{LINE}"/>'
        f'<text x="56" y="36" font-size="14" class="b" fill="{WHITE}"><tspan fill="{DIM}">{t("zarti0/")}</tspan>{t(repo)}</text>'
        f'<text x="{56 + (len(repo) + 7) * 8.6 + 16:.0f}" y="36" font-size="12.5" fill="{DIM}">{t(desc)}</text>'
        f'<circle cx="{W - 140}" cy="31" r="5" fill="{col}"/>'
        f'<text x="{W - 128}" y="36" font-size="12.5" fill="{TEXT}">{t(lang)}</text>'
        f'<text x="{W - 56}" y="37" text-anchor="end" font-size="16" fill="{VIOLET}">{t("→")}</text>'
    )
    svg(name, h, frame(h, inner), f"zarti0/{repo}: {desc}")


def footer():
    h = 120
    inner = (
        f'<path d="M0.5 0 V{h - 12.5} a12 12 0 0 0 12 12 H{W - 12.5} a12 12 0 0 0 12 -12 V0" fill="{BG}" stroke="{LINE}"/>'
        f'<text x="36" y="40" font-size="15"><tspan fill="{GREEN}">{t("sam@saighi")}</tspan><tspan fill="{DIM}">{t(":")}</tspan>'
        f'<tspan fill="{CYAN}">{t("~")}</tspan><tspan fill="{DIM}">{t("$ ")}</tspan><tspan fill="{TEXT}">{t("./contact --now")}</tspan></text>'
        f'<text x="36" y="70" font-size="14" fill="{TEXT}"><tspan fill="{GREEN}">{t("[✓] ")}</tspan>{t("Let’s discuss your next project → sam@saighi.com")}</text>'
        f'<text x="36" y="96" font-size="14" fill="{DIM}">{t("[*] scan complete. 0 threats, 1 new connection.")}</text>'
        f'<rect class="cur" x="{36 + 47 * 8.4:.0f}" y="83" width="9" height="17" fill="{GREEN}"/>'
    )
    svg("footer.svg", h + 1, inner, "Let's discuss your next project: sam@saighi.com")


ICON_GLOBE = '<circle cx="10" cy="12" r="10"/><path d="M0 12h20M10 2c3 3 4 6.5 4 10s-1 7-4 10M10 2c-3 3-4 6.5-4 10s1 7 4 10"/>'
ICON_MAIL = '<rect x="0" y="3" width="22" height="17" rx="3"/><path d="M1 5l10 8 10-8"/>'

header()
section("sec-links.svg", "01", "CONNECT", "ping me")
link_button("links/site.svg", "website", "saighi.com", VIOLET, ICON_GLOBE)
link_button("links/mail.svg", "email", "sam@saighi.com", CYAN, ICON_MAIL)
section("sec-focus.svg", "02", "WHAT I DO", "full stack, end to end")
focus()
section("sec-now.svg", "03", "RIGHT NOW", "status: active")
now()
section("sec-projects.svg", "04", "FEATURED PROJECTS", "selected work")
card("card-botnet.svg", "network-analysis.jpg", "security research", "Botnet Traffic Analysis",
     "Deep packet inspection and protocol analysis that detect botnet C2 servers and generate automated threat-intel reports.",
     ["Python", "C++", "Wireshark", "Redis"], PINK, True)
card("card-iot.svg", "network-bg.jpg", "iot · security", "IoT Scanner & Manager",
     "Finds IoT devices on a network, identifies firmware, scans for vulnerabilities and manages them centrally.",
     ["Python", "C", "MQTT", "Kubernetes"], GREEN, False)
card("card-p2p.svg", "p2p.jpg", "networking", "P2P Network Manager",
     "Secure peer-to-peer links across NAT and firewalls, with encrypted tunnels, auto-configuration and topology mapping.",
     ["Node.js", "WebRTC", "Docker", "MongoDB"], CYAN, True)
card("card-dashboard.svg", "dashboard.jpg", "monitoring", "Network Monitoring Dashboard",
     "Real-time metrics, traffic analysis, automated alerts and historical reports for distributed networks.",
     ["React", "WebSocket", "Python", "PostgreSQL"], VIOLET, False)
section("sec-stack.svg", "05", "TECH STACK", "tools of the trade")
stack()
section("sec-oss.svg", "06", "OPEN SOURCE", "pterodactyl eggs")
repo_row("repo-python.svg", "python-pterodactyl-tunnel", "Python egg + Cloudflare Tunnel", "HTML", "#E34C26")
repo_row("repo-apache.svg", "apache-pterodactyl-tunnel", "Apache2 egg + Cloudflare Tunnel", "PHP", "#777BB4")
repo_row("repo-egg.svg", "egg-cloud", "A collection of Pterodactyl eggs", "Shell", "#89E051")
footer()
write_all()
print("ok", sum(os.path.getsize(os.path.join(r, f)) for r, _, fs in os.walk(OUT) for f in fs) // 1024, "KB")
