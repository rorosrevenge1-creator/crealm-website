#!/usr/bin/env python3
"""Builds the crealm.net static site into ./docs (served by GitHub Pages).

Usage:  pip install markdown && python3 build.py
Add a release: drop a new file in changelogs/ (copy any existing one) and rebuild.
Game facts and artwork lists live in content.py.
"""
import html, json, re, shutil
from pathlib import Path
import markdown
from content import (ico, LOGO, SKILLS, FEATURES, DISTRICTS, HUB_PINS, TRIALS, FACTIONS, TIERS, RARITIES, ASCENSION,
                     EVOLUTION, SCORE, COLLECTIONS, SKIN_ITEMS, DAWN_ITEMS, CURRENCIES, EVENTS, PETS, RANKS, COMMANDS)

ROOT = Path(__file__).resolve().parent
OUT = ROOT / "docs"
SITE = "https://crealm.net"
ADDRESS = "play.crealm.net"          # server address players type in Minecraft
MC_VERSION = "1.21.11"
E = html.escape

def vkey(v): return tuple(int(x) for x in v.split("."))

# ---------- changelogs ----------
def load_changelogs():
    out = []
    for f in (ROOT / "changelogs").glob("*.md"):
        text = f.read_text(encoding="utf-8")
        m = re.match(r"---\n(.*?)\n---\n(.*)", text, re.S)
        meta = dict(l.split(":", 1) for l in m.group(1).splitlines() if ":" in l)
        meta = {k.strip(): v.strip() for k, v in meta.items()}
        body = markdown.markdown(m.group(2), extensions=["tables"])
        body = re.sub(r"<table>", '<div class="tablewrap"><table>', body).replace("</table>", "</table></div>")
        meta["html"] = body
        meta["slug"] = meta["version"]
        out.append(meta)
    out.sort(key=lambda c: vkey(c["version"]), reverse=True)
    return out

TAG_LABEL = {"major": "Major update", "minor": "Update", "fix": "Fix", "withdrawn": "Withdrawn", "staff": "Staff tools"}
MONTHS = "January February March April May June July August September October November December".split()
def nice_date(d):
    y, m, dd = d.split("-")
    return f"{MONTHS[int(m) - 1]} {int(dd)}, {y}"
def short_date(d):
    y, m, dd = d.split("-")
    return f"{MONTHS[int(m) - 1][:3]} {int(dd)}, {y}"

# ---------- shared chrome ----------
FONTS = ('<link rel="preconnect" href="https://fonts.googleapis.com"><link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>'
         '<link href="https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600;700&family=JetBrains+Mono:wght@400;500;600&family=Unbounded:wght@400;500;600;700&display=swap" rel="stylesheet">')

def head(title, desc, path, root, page="", noindex=False, preload=""):
    url = SITE + path
    pre = f'<link rel="preload" as="image" href="{root}{preload}" fetchpriority="high">' if preload else ""
    return f"""<!DOCTYPE html>
<html lang="en">
<head>
<script>document.documentElement.classList.add("js")</script>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1, viewport-fit=cover">
<title>{E(title)}</title>
<meta name="description" content="{E(desc)}">
<link rel="canonical" href="{url}">
<meta property="og:type" content="website"><meta property="og:site_name" content="CRealm">
<meta property="og:title" content="{E(title)}"><meta property="og:description" content="{E(desc)}">
<meta property="og:url" content="{url}"><meta property="og:image" content="{SITE}/img/og.jpg">
<meta name="twitter:card" content="summary_large_image">
<meta name="theme-color" content="#04060d">{'<meta name="robots" content="noindex">' if noindex else ""}
<link rel="icon" href="{root}favicon.svg" type="image/svg+xml">
{FONTS}{pre}
<link rel="stylesheet" href="{root}assets/site.css">
</head>
<body data-root="{root}" data-page="{page}">
<a class="skip" href="#main">Skip to content</a>
<div class="aurora" aria-hidden="true"></div><canvas id="sky" aria-hidden="true"></canvas><div class="noise" aria-hidden="true"></div>
"""

def brand(root, n):
    return f'<a class="brand" href="{root}" aria-label="CRealm home">{LOGO.format(n=n)}<span>CREALM</span></a>'

def nav(root, current):
    home = root == ""
    def a(href, label, key):
        cur = ' aria-current="page"' if key == current else ""
        return f'<a href="{href}"{cur}>{label}</a>'
    h = "" if home else root
    return f"""<header class="nav"><div class="wrap bar">
 {brand(root, "n")}
 <button class="menu-toggle" aria-label="Menu" aria-expanded="false">{ico("menu")}</button>
 <nav class="links" aria-label="Site">{a(h + '#features', 'Features', 'features')}{a(h + '#world', 'The Hub', 'hub')}{a(root + 'guide/', 'Guide', 'guide')}{a(root + 'changelog/', 'Changelog', 'changelog')}{a(root + 'forums/', 'Forums', 'forums')}<a class="staff-link" href="{root}staff/" hidden{' aria-current="page"' if current == 'staff' else ''}>Staff</a><span class="sep" aria-hidden="true"></span><a class="acct" href="{root}login/">Log in</a><a class="btn" href="{h}#join">Play now</a></nav>
</div></header>
"""

def scripts(root, extra=()):
    files = ["vendor/supabase-2.119.2.js", "config.js", "app.js", "site.js", *extra]
    return "".join(f'<script src="{root}assets/{f}" defer></script>' for f in files)

def ipbox(cls=""):
    return (f'<div class="ipbox {cls}"><span class="dot" aria-hidden="true"></span><span class="lbl">Java</span><span class="addr">{ADDRESS}</span>'
            f'<button type="button" data-copy="{ADDRESS}" aria-label="Copy server address">{ico("copy")}Copy</button></div>')

def footer(root, latest, extra=()):
    h = "" if root == "" else root
    return f"""<footer class="foot"><div class="wrap">
 <div class="cols">
  <div class="about">{brand(root, "f")}<p>An original Skyblock RPG for Minecraft Java {MC_VERSION}. Build an island, forge a legend, and defend it with your crew.</p>{ipbox()}</div>
  <div><h4>Play</h4><nav aria-label="Play"><a href="{h}#join">How to join</a><a href="{root}guide/">Player guide</a><a href="{root}changelog/">Changelog</a><a href="{root}changelog/{latest}/">What's new in {latest}</a></nav></div>
  <div><h4>Explore</h4><nav aria-label="Explore"><a href="{h}#features">Features</a><a href="{h}#world">The Realm Hub</a><a href="{h}#trials">The Hollow Circuit</a><a href="{h}#skins">Skin collections</a></nav></div>
  <div><h4>Community</h4><nav aria-label="Community"><a href="{root}forums/">Forums</a><a href="{root}login/">Log in</a><a href="{root}login/?mode=signup">Create an account</a></nav></div>
 </div>
 <div class="legal"><span>© 2026 CRealm · crealm.net</span><span>Not an official Minecraft product. Not approved by or associated with Mojang or Microsoft.</span></div>
 <div class="huge" aria-hidden="true">CREALM</div>
</div></footer>
{scripts(root, extra)}
</body>
</html>"""

def sh(num, eyebrow, title, lead, color="", center=False):
    c = f' style="--c:{color}"' if color else ""
    return (f'<div class="sh{" center" if center else ""} reveal"><p class="eyebrow"{c}><span>{num}</span>{eyebrow}</p>'
            f'<h2>{title}</h2>{f"<p class=lead>{lead}</p>" if lead else ""}</div>')

# ---------- home ----------
def page_home(cls):
    root = ""
    latest = cls[0]
    rel_count = len(cls)

    pins = "".join(f'<span class="hpin" style="--x:{x}%;--y:{y}%;--c:{c};--dl:{d}"><i></i><b>{E(n)}<small>{E(s)}</small></b></span>' for n, s, x, y, c, d in HUB_PINS)
    rings = ('<svg viewBox="0 0 400 400" fill="none" aria-hidden="true"><circle cx="200" cy="200" r="197" stroke="rgba(85,230,255,.38)"/>'
             '<g class="spin"><circle cx="200" cy="200" r="180" stroke="rgba(143,123,255,.6)" stroke-width="1.4" stroke-dasharray="2 9"/></g>'
             '<g class="spin r"><circle cx="200" cy="200" r="154" stroke="rgba(85,230,255,.45)" stroke-dasharray="70 16 8 16"/></g>'
             '<circle cx="200" cy="200" r="124" stroke="rgba(255,111,196,.28)"/><circle cx="200" cy="200" r="90" stroke="rgba(85,230,255,.2)" stroke-dasharray="1 5"/></svg>')

    stats = [("6,076", "6076", "", "Resource nodes", "var(--cyan)"), ("8", "8", "", "Skills to master", "var(--gold)"),
             ("5", "5", "", "Trials and bosses", "var(--rose)"), ("59", "59", "", "Animated skins", "var(--pink)"),
             (str(rel_count), str(rel_count), "", "Releases so far", "var(--violet)")]
    tele = "".join(f'<div class="stat" style="--c:{c}"><b data-count="{n}">{v}</b><span>{l}</span></div>' for v, n, _, l, c in stats)
    tick_items = ["Floating islands", "Nexus Reactor", "Eight skills", "Gear Forge", "Relics and augments", "Item Mastery", "Research trees",
                  "Ascension", "Island Invasions", "The Hollow Circuit", "Celestial Events", "Weekly Championships", "The Bazaar",
                  "Auction House", "Companions", "Transmog", "Island Power Score", "Personal resource nodes"]
    ticker = "".join(f"<span>{t}</span>" for t in tick_items) * 2

    # feature cards
    def vis(kind):
        if kind == "skills":
            return '<div class="skillgrid vis">' + "".join(f'<span style="--c:{c}"><i></i>{n}</span>' for n, c, _ in SKILLS) + "</div>"
        if kind == "gear":
            return ('<div class="evo-mini vis"><img src="img/gear/starforged_s1.webp" alt="Starforged Edge at relic level 1" loading="lazy"><span class="ar"></span>'
                    '<img src="img/gear/starforged_s3.webp" alt="Starforged Edge at relic level 10" loading="lazy"><span class="ar"></span>'
                    '<img src="img/gear/starforged_perfected.webp" alt="Perfected Starforged Edge" loading="lazy"></div>')
        if kind == "inv":
            return '<div class="tierbar vis">' + "".join(f'<span style="--c:{c}">{n}</span>' for n, c, _ in TIERS) + "</div>"
        if kind == "events":
            return '<div class="eventlist vis">' + "".join(f'<div style="--c:{c}">{n}<small>{d}</small></div>' for n, d, c in EVENTS) + "</div>"
        if kind == "bazaar":
            pts = [42, 46, 44, 52, 49, 55, 53, 61, 58, 57, 64, 62, 70, 67, 72, 69, 76, 74, 79]
            w = 400 / (len(pts) - 1)
            line = " ".join(f"{i * w:.1f},{90 - p:.1f}" for i, p in enumerate(pts))
            return (f'<svg class="spark vis" viewBox="0 0 400 90" preserveAspectRatio="none" aria-hidden="true"><defs><linearGradient id="sg" x1="0" y1="0" x2="0" y2="1">'
                    f'<stop offset="0" stop-color="rgba(255,170,0,.35)"/><stop offset="1" stop-color="rgba(255,170,0,0)"/></linearGradient></defs>'
                    f'<polygon points="0,90 {line} 400,90" fill="url(#sg)"/><polyline points="{line}" fill="none" stroke="#ffd478" stroke-width="2" vector-effect="non-scaling-stroke"/></svg>')
        if kind == "pets":
            return '<div class="petrow vis">' + "".join(p[3] for p in PETS[:4]) + "</div>"
        if kind == "skins":
            return ('<div class="skin-trio vis"><img src="img/skins/solar_sword.webp" alt="Solar Ascendant sword" loading="lazy">'
                    '<img src="img/skins/voidbound_helmet.webp" alt="Void Sovereign helmet" loading="lazy"><img src="img/skins/glacial_pickaxe.webp" alt="Cryogenic Warden pickaxe" loading="lazy"></div>')
        return ""
    feats = []
    for i, (k, w, ic, c, t, d, cmds) in enumerate(FEATURES):
        cm = '<div class="cmds">' + "".join(f"<code>{E(x)}</code>" for x in cmds) + "</div>"
        top = f'<div class="top"><span class="ico">{ico(ic)}</span><span class="idx">{i + 1:02d}</span></div>'
        if k == "island":
            feats.append(f'<article class="feat island glass glow reveal {w}" style="--c:{c}"><div class="txt">{top}<h3>{t}</h3><p>{d}</p>{cm}</div>'
                         f'<img class="art" src="img/world/starter.webp" alt="Render of a new starter island with a pond, garden and dock" loading="lazy" width="211" height="182"></article>')
        else:
            feats.append(f'<article class="feat glass glow reveal {w} {k}" style="--c:{c};--d:{(i % 3) * .08:.2f}s">{top}<h3>{t}</h3><p>{d}</p>{vis(k)}{cm}</article>')

    # hub explorer
    tabs, panels = [], []
    for i, (k, img, c, name, kick, text, specs, hl) in enumerate(DISTRICTS):
        sel = i == 0
        tabs.append(f'<button role="tab" id="t-{k}" aria-controls="ex-{k}" aria-selected="{str(sel).lower()}" tabindex="{0 if sel else -1}" style="--c:{c}">'
                    f'<span class="n">{i:02d}</span><span class="t">{name}</span><span class="k">{kick}</span></button>')
        sp = "".join(f"<div><dt>{a}</dt><dd>{b}</dd></div>" for a, b in specs)
        hls = "".join(f"<li>{x}</li>" for x in hl)
        panels.append(f'<div class="ex-panel" role="tabpanel" id="ex-{k}" aria-labelledby="t-{k}" style="--c:{c}"{"" if sel else " hidden"}>'
                      f'<div class="ex-view"><span class="corners" aria-hidden="true"></span><span class="tagline">Sector {i:02d} · <b>{kick}</b></span>'
                      f'<img src="img/world/{img}.webp" alt="Isometric render of {E(name)}" loading="{"eager" if sel else "lazy"}"></div>'
                      f'<div class="ex-info"><div><h3>{name}</h3><p>{text}</p><ul class="hl">{hls}</ul></div><dl class="specs">{sp}</dl></div></div>')

    # trials
    trials = []
    for i, (num, c, arena, boss, size, waves, tm, unlock, hp, coins, flux, xp, first) in enumerate(TRIALS):
        trials.append(f'''<article class="trial glass reveal" style="--c:{c};--lift:{i * 26}px;--d:{i * .08:.2f}s">
 <div class="num"><b>{i + 1:02d}</b><span>Trial {num}</span></div>
 <div class="art"><img src="img/world/trial{i + 1}.webp" alt="Render of {arena}" loading="lazy"></div>
 <h3>{arena}</h3><p class="boss">Boss · {boss}</p>
 <dl><div><dt>Arena</dt><dd>{size} across</dd></div><div><dt>Waves</dt><dd>{waves}</dd></div><div><dt>Time</dt><dd>{tm}</dd></div><div><dt>Unlock</dt><dd>{unlock}</dd></div></dl>
 <div class="threat"><div class="lbl"><span>Mob health</span><b>×{hp:g}</b></div><div class="meter"><i style="--v:{hp / 6:.3f}"></i></div></div>
 <p class="loot"><b>{coins}</b> coins · <b>{flux}</b> Flux · <b>{xp}</b> XP<br>First clear {first}</p>
</article>''')

    factions = "".join(f'<div class="faction" style="--c:{c}"><i></i><div><b>{n}</b><small>{d}</small></div></div>' for n, c, d in FACTIONS)
    tiers = "".join(f'<div style="--c:{c}">{n}<small>{s}</small></div>' for n, c, s in TIERS)
    blips = "".join(f'<span class="blip" style="--x:{x}%;--y:{y}%;--c:{c};--dl:{d}s"></span>' for x, y, c, d in
                    [(26, 30, "#bea1ff", 0), (72, 22, "#ff788d", .6), (82, 62, "#ffd478", 1.4), (34, 80, "#55e6ff", 2.2), (16, 56, "#ff788d", 3), (64, 82, "#bea1ff", 3.8), (58, 30, "#ffd478", 4.4)])
    bots = "".join(f'<span class="bot" style="--x:{x}%;--y:{y}%"></span>' for x, y in [(42, 44), (59, 56), (45, 60)])

    evo = "".join(f'<figure><div class="plate"><img src="img/gear/starforged_{k}.webp" alt="Starforged Edge, {a}" width="128" height="128" loading="lazy"></div><figcaption><b>{a}</b>{b}</figcaption></figure>' for k, a, b in EVOLUTION)
    rar = "".join(f'<span style="--c:{c}">{n}</span>' for n, c in RARITIES)
    asc = "".join(f'<div class="reveal" style="--c:{c};--d:{i * .07:.2f}s"><small>Realm Level {lv}</small><b>{n}</b><span>Ascension {i + 1}</span></div>' for i, (n, lv, c) in enumerate(ASCENSION))

    score_rows = "".join(f'<div class="row"><span>{n}</span><em>{p:,}</em><div class="bar"><i style="--v:{p / 20000:.3f};--d:{i * .07:.2f}s"></i></div></div>' for i, (n, p) in enumerate(SCORE))

    # armory
    atabs, apanels = [], []
    for i, (k, name, c, theme, helm, fx) in enumerate(COLLECTIONS):
        sel = i == 0
        items = DAWN_ITEMS if k == "dawnseraph" else SKIN_ITEMS
        atabs.append(f'<button role="tab" id="at-{k}" aria-controls="arm-{k}" aria-selected="{str(sel).lower()}" tabindex="{0 if sel else -1}" style="--c:{c}"><i></i>{name}</button>')
        figs = "".join(f'<figure><img src="img/skins/{k}_{it}.webp" alt="{name} {it}" width="56" height="56" loading="lazy"><figcaption>{it}</figcaption></figure>' for it in items)
        show = (f'<img class="wide" src="img/dawnseraph.webp" alt="The Dawnseraph armor set with its wings spread" loading="lazy">' if k == "dawnseraph"
                else f'<img src="img/skins/{k}_sword.webp" alt="{name} sword" loading="lazy">')
        apanels.append(f'''<div class="armory glass edge" role="tabpanel" id="arm-{k}" aria-labelledby="at-{k}" style="--c:{c}"{"" if sel else " hidden"}>
 <div class="show"><span class="corners" aria-hidden="true"></span>{show}</div>
 <div class="info"><p class="eyebrow" style="--c:{c};margin:0"><span>{i + 1:02d}/07</span>Collection</p><h3>{name}</h3><p>{theme} Helmet: {helm}</p>
  <div class="items">{figs}</div>
  <div class="meta"><span class="hud">Effect <b>{fx}</b></span><span class="hud">Pieces <b>{len(items)}</b></span><span class="hud">Look <b>3D, animated</b></span></div></div>
</div>''')

    curr = "".join(f'<div class="cur" style="--c:{c}"><b><i></i>{n}</b><p>{d}</p></div>' for n, c, d in CURRENCIES)
    latest_cards = "".join(update_card(c, root) for c in [c for c in cls if c["tags"] not in ("withdrawn", "staff")][:3])

    return head("CRealm · A Skyblock RPG for Minecraft Java", f"CRealm is an original Skyblock RPG server for Minecraft Java {MC_VERSION}: floating islands, eight skills, evolving gear, five boss trials, island invasions and a player-run Bazaar.", "/", root, "home", preload="img/world/hub.webp") + nav(root, "home") + f"""
<main id="main">
<section class="hero"><div class="wrap hero-grid">
 <div class="hero-copy">
  <p class="kicker reveal"><span class="tag">New · {latest["version"]}</span><a href="changelog/{latest["version"]}/">{E(latest["title"])}</a></p>
  <h1 class="reveal" style="--d:.06s">Build an island.<br><em>Forge a legend.</em></h1>
  <p class="lead reveal" style="--d:.12s">CRealm is a Skyblock RPG built from scratch. Grow a floating island with your crew, train eight skills, forge gear that evolves as you use it, and take on five boss trials and the invasions that come for your home.</p>
  <div class="cta reveal" style="--d:.18s">{ipbox("lg")}<a class="btn ghost" href="guide/">Player guide <span class="arr">{ico("arrow")}</span></a></div>
  <dl class="hero-meta reveal" style="--d:.24s"><div><dt>Version</dt><dd>{latest["version"]}</dd></div><div><dt>Edition</dt><dd>Java {MC_VERSION}</dd></div><div><dt>Genre</dt><dd>Skyblock RPG</dd></div></dl>
 </div>
 <figure class="holo" aria-label="Render of the Realm Hub">
  <div class="base">{rings}</div>
  <img class="isle" src="img/world/hub.webp" alt="Isometric render of Realm Hub v6: a round floating island city ringed by sea, with a fountain plaza, towers, a funfair, a stadium, farms, a forest, a lagoon and a quarry" width="806" height="457" fetchpriority="high">
  <div class="pins" aria-hidden="true">{pins}</div>
  <div class="readout a" aria-hidden="true"><div class="row"><span>Map</span><b>Realm Hub v6</b></div><div class="row"><span>Diameter</span><b>~560</b></div><div class="row"><span>Nodes</span><b>6,076</b></div></div>
  <div class="readout b" aria-hidden="true"><div class="row"><span>Spawn</span><b>Atrium</b></div><div class="row"><span>Travel</span><b>/travel</b></div></div>
 </figure>
</div><div class="scroll-cue" aria-hidden="true">Scroll</div></section>

<section class="telemetry" aria-label="CRealm in numbers"><div class="wrap">{tele}</div></section>
<div class="ticker" aria-hidden="true"><div class="track">{ticker}</div></div>

<section id="features" class="sec"><div class="wrap">
 {sh("01", "Systems", "Everything a Skyblock RPG <em>should be</em>", "Every system is original, and they all feed each other: what you gather fuels your gear, your gear defends your island, and your island powers your progress.")}
 <div class="bento">{"".join(feats)}</div>
</div></section>

<section id="world" class="sec line"><div class="wrap">
 {sh("02", "Realm Hub v6", "A whole city <em>in the sky</em>", "Every build in the hub was redone with far more detail in 1.13.0. Pick a district to look around.", "var(--cyan)")}
 <div class="explorer reveal">
  <div class="ex-tabs glass" role="tablist" aria-label="Hub districts" data-tabs data-scroll>{"".join(tabs)}</div>
  <div class="ex-stage glass edge">{"".join(panels)}</div>
 </div>
 <div class="nodes-note glass reveal"><span class="ico" style="--c:var(--mint)">{ico("bolt")}</span><p><b style="color:var(--ink)">Personal resource nodes.</b> When you harvest a node it empties only for you and regrows in seconds, while everyone else still sees it full. A thousand players can gather in the same field.</p></div>
</div></section>

<section id="trials" class="sec line"><div class="wrap">
 {sh("03", "The Hollow Circuit", "Five trials. <em>Five bosses.</em>", "A ladder of solo arenas, each bigger than the last, with more waves, tougher mobs and a boss that telegraphs every move. Clear one to unlock the next.", "var(--rose)")}
 <div class="trials">{"".join(trials)}</div>
</div></section>

<section id="invasions" class="sec line"><div class="wrap split">
 <div>
  {sh("04", "Island Invasions", "When they come, <em>hold the line</em>", "Enemy factions land on your island and march on your Nexus Reactor. Choose a tier, call your crew and defend it wave after wave.", "var(--rose)")}
  <div class="factions reveal">{factions}</div>
  <div class="tiers reveal">{tiers}</div>
  <ul class="checks reveal" style="--c:var(--rose)"><li>Guard Bots (8 Flux) and Arc Bots (12 Flux, guardian lasers) fight beside you. Lose one and it's gone for good.</li><li>Earn Invasion Shards for the Armory, and Defense XP that makes every robot stronger.</li><li>An Overlord closes out Cataclysm and Extinction.</li></ul>
 </div>
 <div class="reveal"><div class="radar" role="img" aria-label="Radar showing invaders closing in on the Nexus Reactor"><div class="sweep"></div>{blips}{bots}<div class="core"></div></div></div>
</div></section>

<section id="progression" class="sec line"><div class="wrap">
 <div class="split rev">
  <div>
   {sh("05", "Progression", "Gear with <em>a story</em>", "Forged gear is unbreakable. It levels into a relic, unlocks a permanent path, takes augment cores and earns its own mastery, and its look changes as it grows.", "var(--gold)")}
   <div class="rarity reveal" aria-label="Rarities">{rar}</div>
   <ul class="checks reveal" style="--c:var(--gold)"><li>Seven artifacts to dig up, from the Weathered Cog to the Celestial Fragment.</li><li>Five research trees: Mining, Cultivation, Combat, Automation and Defense.</li><li>Mastery and skins stay with the item when you trade it.</li></ul>
  </div>
  <div class="glass edge evo reveal" aria-label="The Starforged Edge at each stage">{evo}</div>
 </div>
 <div class="ascend" aria-label="Ascension ranks">{asc}</div>
</div></section>

<section id="score" class="sec line"><div class="wrap split">
 <div>
  {sh("06", "Island Power Score", "Ranked by <em>real progress</em>", "<code>/is top</code> ranks every island by what its crew has actually achieved across ten categories, not just block value.", "var(--violet)")}
  <ul class="checks reveal" style="--c:var(--violet)"><li>Click any island to see each category, what's counting, what's missing and what to do next.</li><li>New members count after 7 days in the crew, and only while they're active.</li><li>Your own island always shows with its rank, even outside the top 10.</li></ul>
  <div class="formula reveal"><b>75% + 25%</b><span>A crew's score uses 75% of its best member plus 25% of its top members' average, so solo islands can compete with big crews.</span></div>
 </div>
 <div class="glass edge score reveal"><div class="head"><div><span class="hud">Max score</span><b class="big grad">100,000</b></div><span class="hud">Island Level <b>= score ÷ 1,000</b></span></div><div class="rows">{score_rows}</div></div>
</div></section>

<section id="skins" class="sec line"><div class="wrap">
 {sh("07", "Transmog", "Seven collections. <em>59 skins.</em>", "Original 64x64 art, animated, with 3D swords, pickaxes, axes and hoes, 3D helmets on your head and Dawnseraph wings on your back. Skins are cosmetic and stay on your account.", "var(--pink)")}
 <div class="armory-tabs reveal" role="tablist" aria-label="Skin collections" data-tabs>{"".join(atabs)}</div>
 <div class="reveal">{"".join(apanels)}</div>
 <p class="muted small reveal" style="margin-top:16px">Buy skins with Aether Shards in <code>/transmog</code>: 60 per tool or weapon and 120 per armor set. Complete a collection to unlock its particle trail.</p>
</div></section>

<section id="economy" class="sec line"><div class="wrap split">
 <div>
  {sh("08", "Economy", "A market <em>run by players</em>", "The Bazaar matches buy orders and sell offers for every gatherable resource. Prices move with supply and demand, so the spread is yours to trade.", "var(--amber)")}
  <div class="currencies reveal">{curr}</div>
 </div>
 <div class="reveal">
  <div class="glass edge book" data-orderbook><div class="bh"><h3>Diamond · order book</h3><span class="hud">Example</span></div>
   <div class="cols"><div><h4 class="buy">Buy orders</h4><div class="bo"></div></div><div><h4 class="sell">Sell offers</h4><div class="so"></div></div></div>
   <p class="tick" aria-live="off"></p></div>
  <div class="markets"><div><b>Supply Exchange</b>The NPC shop, always open. <code>/shop</code></div><div><b>Auction House</b>Sell any item for 24 hours. <code>/auction</code></div><div><b>Vault Bank</b>Savings apart from your wallet. <code>/bank</code></div></div>
 </div>
</div></section>

<section class="sec line"><div class="wrap">
 {sh("09", "Changelog", "What's <em>new</em>", f"CRealm has had {rel_count} releases so far. Here are the latest.")}
 <div class="updates">{latest_cards}</div>
 <p style="margin-top:26px" class="reveal"><a class="btn ghost" href="changelog/">All {rel_count} releases <span class="arr">{ico("arrow")}</span></a></p>
</div></section>

<section class="sec line"><div class="wrap split">
 <div>
  {sh("10", "Community", "Talk with <em>other islanders</em>", "The forums are where players get help, trade tips, show off their islands, suggest features and report bugs. Make a free account and say hi.", "var(--mint)")}
  <div class="cta reveal"><a class="btn" href="forums/">Visit the forums</a><a class="btn ghost" href="login/?mode=signup">Create an account</a></div>
 </div>
 <div class="glass edge feed reveal"><div class="fh"><span>Forum feed</span><b>Live</b></div>
  <div class="tlist" id="home-threads">
   <a class="cat" href="forums/"><div><h3>Announcements</h3><p>News and updates from the CRealm team.</p></div></a>
   <a class="cat" href="forums/"><div><h3>Help and questions</h3><p>Stuck on something? Ask here.</p></div></a>
   <a class="cat" href="forums/"><div><h3>Island showcase</h3><p>Show off your island builds.</p></div></a>
   <a class="cat" href="forums/"><div><h3>Suggestions</h3><p>Ideas for new features and changes.</p></div></a>
  </div></div>
</div></section>

<section id="join" class="sec"><div class="wrap">
 <div class="join-panel glass edge reveal">
  <img class="bgart" src="img/world/hub.webp" alt="" loading="lazy" aria-hidden="true">
  <p class="eyebrow" style="justify-content:center"><span>11</span>Join</p>
  <h2>Enter <em>the Realm</em></h2>
  <p class="lead">Free to play on Minecraft Java Edition {MC_VERSION}. You'll be on your own island in under a minute.</p>
  <div class="steps">
   <div class="step"><span class="n">1</span><h3>Open Minecraft</h3><p>Launch Java Edition {MC_VERSION} and go to Multiplayer.</p></div>
   <div class="step"><span class="n">2</span><h3>Add the server</h3><p>Click Add Server and paste <code>{ADDRESS}</code>.</p></div>
   <div class="step"><span class="n">3</span><h3>Accept the pack</h3><p>Say yes to the resource pack. It adds all the custom art and icons.</p></div>
   <div class="step"><span class="n">4</span><h3>Make your island</h3><p>Type <code>/is create</code>, then <code>/tutorial</code> for a guided tour.</p></div>
  </div>
  <div class="cta" style="justify-content:center">{ipbox("lg")}<a class="btn ghost" href="guide/">New player guide <span class="arr">{ico("arrow")}</span></a></div>
 </div>
</div></section>
</main>
""" + footer(root, latest["version"], ["forums.js"])

def update_card(c, root):
    return (f'<a class="upd glass glow reveal" href="{root}changelog/{c["slug"]}/"><div class="vrow"><span class="vnum">v{c["version"]}</span>'
            f'<span class="pill {c["tags"]}">{TAG_LABEL[c["tags"]]}</span></div><h3>{E(c["title"])}</h3>'
            f'<p>{E(c["summary"])}</p><span class="more"><span>{short_date(c["date"])}</span><span>Read the notes →</span></span></a>')

# ---------- guide ----------
def page_guide(cls):
    root = "../"
    toc = [("start", "Your first hour"), ("hub", "The Realm Hub"), ("money", "Currencies"), ("skills", "Skills and gear"), ("island", "Your island"),
           ("play", "Things to do"), ("trials", "Trials"), ("score", "Island Power Score"), ("trade", "Trading"), ("pets", "Companions"),
           ("skins", "Skins"), ("ranks", "Ranks"), ("commands", "Commands")]
    tocl = "".join(f'<a href="#{k}"><span>{i + 1:02d}</span>{n}</a>' for i, (k, n) in enumerate(toc))
    card = lambda t, body, icon=None, c="": (f'<div class="card"{f" style=--c:{c}" if c else ""}>' + (f'<span class="ico">{ico(icon)}</span>' if icon else "") + f"<h3>{t}</h3>{body}</div>")
    steps = [
        ("Get an island", "Type <code>/is create</code>. You get your own protected starter island, and <code>/is</code> takes you home any time."),
        ("Travel to a district", "Type <code>/travel</code> and pick the Crystal Quarry, Lumen Grove, Verdant Field, Tidal Basin or Dig Site."),
        ("Level your skills", "Every block, crop, fish and kill gives XP in one of eight skills. Check them with <code>/skills</code>."),
        ("Claim collections", "Gathered resources fill <code>/collections</code>. Each one has six milestones that pay out Flux."),
        ("Forge your gear", "Spend materials and Flux at <code>/forge</code> on unbreakable tools, weapons and armor."),
        ("Do your contracts", "<code>/contracts</code> gives you three daily tasks for coins and Flux. They reset at midnight UTC."),
    ]
    qs = "".join(f'<div class="card"><h3>{t}</h3><p>{d}</p></div>' for t, d in steps)
    dist = "".join(f'<div class="card district" style="--c:{c}"><div class="img"><img src="../img/world/{img}.webp" alt="Render of {E(name)}" loading="lazy"></div>'
                   f'<div class="body"><small>{kick}</small><h3>{name}</h3><p>{text}</p></div></div>'
                   for k, img, c, name, kick, text, specs, hl in DISTRICTS[1:])
    curr = "".join(card(n, f"<p>{d}</p>", "coin", c) for n, c, d in CURRENCIES)
    skills = "".join(f'<div style="--c:{c}"><i></i><div><b>{n}</b><span>{d}</span></div></div>' for n, c, d in SKILLS)
    trows = "".join(f"<tr><td>{num}</td><td>{arena}</td><td>{boss}</td><td>{waves}</td><td>{tm}</td><td>{unlock}</td><td>{coins} · {flux} Flux</td></tr>"
                    for num, c, arena, boss, size, waves, tm, unlock, hp, coins, flux, xp, first in TRIALS)
    score_rows = "".join(f"<tr><td>{n}</td><td>{p:,}</td></tr>" for n, p in SCORE)
    pets = "".join(f'<div class="pet{" prem" if i > 3 else ""}">{svg}<b>{n}</b><small>{b}</small><span class="cost">{c}</span></div>' for i, (n, b, c, svg) in enumerate(PETS))
    ranks = "".join(f'<span style="color:{c}">{n}</span>' for n, c in RANKS) + '<span class="anim">CREALM</span>'
    cols = "".join(f'<div class="card" style="--c:{c}"><h3><span style="width:9px;height:9px;border-radius:50%;background:{c};box-shadow:0 0 10px {c}"></span>{n}</h3><p>{t} {h}</p></div>' for k, n, c, t, h, fx in COLLECTIONS)
    cmds = "".join(f"<div><code>{E(c)}</code><span>{E(d)}</span></div>" for c, d in COMMANDS)
    tiers = "".join(f'<div style="--c:{c}">{n}<small>{s}</small></div>' for n, c, s in TIERS)

    body = f"""
<section class="pagehead"><div class="wrap">
 <img class="glowbg" src="../img/world/hub.webp" alt="" aria-hidden="true">
 <p class="crumbs"><a href="../">Home</a><span aria-hidden="true">/</span><span>Player guide</span></p>
 <p class="eyebrow"><span>CRealm {cls[0]["version"]}</span>Player guide</p>
 <h1>Everything for <em>your first day</em></h1>
 <p class="lead">Islands, the hub, currencies, skills, gear, trials, invasions, events and the Bazaar. Lost in game? Type <code>/menu</code> to open the Command Center: every feature on this page is one click away from there.</p>
 <div class="cta" style="margin-top:30px">{ipbox()}</div>
</div></section>

<div class="wrap guide">
 <nav class="toc glass" aria-label="Guide sections"><h4>On this page</h4>{tocl}<div class="progress"><i></i></div></nav>
 <div>
 <section id="start" class="gsec"><p class="eyebrow"><span>01</span>Quick start</p><h2>Your first hour</h2><p class="lead">Follow these six steps and you'll have an island, your first gear and a steady income.</p><div class="qsteps">{qs}</div></section>

 <section id="hub" class="gsec"><p class="eyebrow"><span>02</span>The hub</p><h2>The Realm Hub</h2>
  <p class="lead">Everyone spawns in the Atrium, in front of the tiered fountain. Ring roads and avenues lead to every district. Use <code>/hub</code> to come back from anywhere and <code>/travel</code> to jump to a district.</p>
  <div class="cards" style="margin-bottom:14px">{card("Personal resource nodes", "<p>When you harvest a node, it empties only for you and regrows a few seconds later. Everyone else still sees it full, so nobody fights over the same tree.</p>", "bolt", "var(--mint)")}{card("Resource mutations", "<p>Some nodes glow. <b>Charged</b> nodes give double XP, <b>Prismatic</b> give +2 resources, <b>Resonant</b> give +1 Flux and <b>Celestial</b> give a guaranteed artifact. The first player to harvest one gets it. <code>/mutations</code></p>", "spark", "var(--violet)")}</div>
  <div class="districts">{dist}</div></section>

 <section id="money" class="gsec"><p class="eyebrow"><span>03</span>Money</p><h2>Four currencies</h2><p class="lead">Coins buy things, Flux buys progress, and the two kinds of shards are for special rewards.</p><div class="cards c4">{curr}</div></section>

 <section id="skills" class="gsec"><p class="eyebrow"><span>04</span>Progression</p><h2>Skills and gear</h2>
  <p class="lead">Your eight skill levels add up to your Realm Level, which unlocks gear, research and Ascension.</p>
  <div class="skilltable" style="margin-bottom:14px">{skills}</div>
  <div class="cards">
   {card("Gear Forge and relics", "<p>Forged gear is unbreakable and gains relic XP as you use it. At relic level 3 you choose a permanent evolution path, and at levels 1, 5 and 10 it changes how it looks.</p><div class=cmds><code>/forge</code><code>/relics</code></div>", "sword", "var(--cyan)")}
   {card("Item Mastery", "<p>Use a forged item to raise its mastery from Initiated to Perfected. Each tier has goals and rewards, and the top tiers give the item a new look.</p><div class=cmds><code>/mastery</code></div>", "trophy", "var(--gold)")}
   {card("Augments and artifacts", "<p>Hidden artifacts turn up while you gather. Appraise them for fragments, then socket augment cores into your relics.</p><div class=cmds><code>/artifacts</code><code>/augments</code></div>", "gem", "var(--pink)")}
   {card("Research trees", "<p>Five branches: Mining, Cultivation, Combat, Automation and Defense. Each node has ranks you buy with resources and Flux.</p><div class=cmds><code>/research</code></div>", "flask", "var(--mint)")}
   {card("Ascension", "<p>Ascend at Realm Level 30, 60, 90, 120 and 150 to become Initiate, Vanguard, Paragon, Transcendent and then Celestial. You keep everything and gain permanent bonuses.</p><div class=cmds><code>/ascension</code></div>", "crown", "var(--violet)")}
  </div></section>

 <section id="island" class="gsec"><p class="eyebrow"><span>05</span>Home</p><h2>Your island</h2>
  <p class="lead">Your island is protected: only your crew can build on it. Invite friends with <code>/is invite &lt;name&gt;</code> (4 members by default) and open it to visitors with <code>/is public</code>.</p>
  <div class="cards">
   <div class="card district" style="--c:var(--mint)"><div class="img"><img src="../img/world/starter.webp" alt="Render of a new starter island" loading="lazy"></div><div class="body"><small>New islands</small><h3>The starter island</h3><p>A round island with a lily pond, a flower garden, lantern posts and a small dock, plus a chest, a tree and ores to get you going.</p></div></div>
   {card("Generators", "<p>Machines that keep making resources, even while you're away. Upgrade their tiers and storage.</p><div class=cmds><code>/generators</code></div>", "reactor", "var(--amber)")}
   {card("Nexus Reactor", "<p>A shared island core with 5 tiers. Fuel it for faster generators, more skill XP and extra defense robot slots.</p><div class=cmds><code>/reactor</code></div>", "bolt", "var(--cyan)")}
  </div></section>

 <section id="play" class="gsec"><p class="eyebrow"><span>06</span>Activities</p><h2>Things to do</h2>
  <div class="cards c2">
   {card("Celestial Events", "<p>Server-wide events rotate on a timer. <b>Meteorfall</b> has you mine meteor cores, <b>Verdant Nova</b> has you gather crops and logs, and the <b>Void Incursion</b> has you fight at the Celestial Landing. The top 3 earn Aether Shards.</p><div class=cmds><code>/event</code></div>", "spark", "var(--violet)")}
   {card("Island Invasions", f"<p>Enemy factions land on your island and march on your Nexus Reactor. Fight them off with your crew and your defense robots: the Guard Bot (8 Flux) and the Arc Bot (12 Flux, fires guardian lasers). A destroyed robot is gone for good.</p><div class=tiers style='margin:4px 0 14px'>{tiers}</div><div class=cmds><code>/invasion</code><code>/armory</code></div>", "shield", "var(--rose)")}
   {card("Weekly Championships", "<p>Five leaderboards that reset weekly: Resource Rush, Circuit Master, Flux Hunter, Industrial Leader and Circuit Champion. The top 3 in each win coins, Flux and Aether Shards.</p><div class=cmds><code>/weekly</code></div>", "trophy", "var(--gold)")}
   {card("Daily contracts", "<p>Three gathering and combat tasks a day. It's the easiest steady source of Flux for new players.</p><div class=cmds><code>/contracts</code></div>", "clock", "var(--mint)")}
  </div></section>

 <section id="trials" class="gsec"><p class="eyebrow"><span>07</span>The Hollow Circuit</p><h2>Five trials</h2>
  <p class="lead">Solo arenas with waves of mobs and a boss at the end. Each one unlocks after you clear the one before it and reach the Combat level shown. Bosses telegraph every ability about 1.5 seconds ahead, so watch for the warning. Use <code>/trial</code> or <code>/trial &lt;1-5&gt;</code>.</p>
  <div class="prose glass" style="padding:8px 8px 0"><div class="tablewrap" style="margin:0;border:0"><table><thead><tr><th>Trial</th><th>Arena</th><th>Boss</th><th>Waves</th><th>Time</th><th>Unlock</th><th>Reward</th></tr></thead><tbody>{trows}</tbody></table></div></div></section>

 <section id="score" class="gsec"><p class="eyebrow"><span>08</span>Leaderboard</p><h2>Island Power Score</h2>
  <p class="lead"><code>/is top</code> ranks islands by real progress, up to 100,000 points. Your Island Level is your score divided by 1,000. A crew's score uses 75% of its best member plus 25% of its top members' average, so weaker members never lower it.</p>
  <div class="prose glass" style="padding:8px 8px 0"><div class="tablewrap" style="margin:0;border:0"><table><thead><tr><th>Category</th><th>Max points</th></tr></thead><tbody>{score_rows}</tbody></table></div></div></section>

 <section id="trade" class="gsec"><p class="eyebrow"><span>09</span>Economy</p><h2>Trading and the Bazaar</h2>
  <p class="lead">The Bazaar is a player-run market for every gatherable resource. Prices move with supply and demand, so you can flip items for profit. Open it with <code>/bazaar</code> or at the Bazaar NPC in the Atrium.</p>
  <div class="split" style="align-items:start;gap:14px">
   <div class="cards" style="grid-template-columns:1fr">
    {card("Buy orders", "<p>Choose how many and the most you'll pay per item. Your coins are held, and the order fills as sellers meet your price. A higher price fills faster.</p>", c="var(--mint)")}
    {card("Sell offers", "<p>Choose how many and the least you'll accept. Your items are held, and the offer fills as buyers arrive. A lower price fills faster.</p>", c="var(--rose)")}
    {card("Instant buy and sell", "<p>Fill right away at the best available price. Filled orders wait in My Orders, so you can collect after logging off. Sellers pay a small tax.</p>")}
   </div>
   <div class="glass edge book" data-orderbook><div class="bh"><h3>Diamond · order book</h3><span class="hud">Example</span></div><div class="cols"><div><h4 class="buy">Buy orders</h4><div class="bo"></div></div><div><h4 class="sell">Sell offers</h4><div class="so"></div></div></div><p class="tick" aria-live="off"></p></div>
  </div>
  <div class="cards" style="margin-top:14px">{card("Supply Exchange", "<p>The NPC shop. It buys and sells fixed lots at set prices, so it's always available. <code>/shop</code></p>")}{card("Auction House", "<p>Sell forged gear or any item for 24 hours. Hold the item and type <code>/auction sell &lt;price&gt;</code>.</p>")}{card("Vault Bank", "<p>Keep your savings apart from your spending wallet. <code>/bank deposit &lt;amount&gt;</code></p>")}</div></section>

 <section id="pets" class="gsec"><p class="eyebrow"><span>10</span>Companions</p><h2>Companions</h2><p class="lead">Your companion floats beside you as a mini mob and gives a passive bonus. Equip one at a time with <code>/companions</code>.</p><div class="pets">{pets}</div></section>

 <section id="skins" class="gsec"><p class="eyebrow"><span>11</span>Transmog</p><h2>Skins</h2><p class="lead">Change how your gear looks without changing its stats. Skins cost 60 Aether Shards per tool or weapon and 120 per armor set, stay on your account forever, and a full collection unlocks its particle trail. Open <code>/transmog</code>.</p><div class="cards">{cols}</div></section>

 <section id="ranks" class="gsec"><p class="eyebrow"><span>12</span>Ranks</p><h2>Ranks</h2><p class="lead">Ranks show before your name in chat, in tab and on your nametag. CREALM, creator and staff prefixes animate. Use <code>/rank</code> to preview them all.</p><div class="ranks">{ranks}</div><p class="muted">Creators: <b>MEDIA</b> and <b>STREAMER</b>, with the same perks as CREALM. Staff: <b>HELPER</b>, <b>MOD</b>, <b>ADMIN</b> and <b>OWNER</b>.</p></section>

 <section id="commands" class="gsec"><p class="eyebrow"><span>13</span>Reference</p><h2>Command list</h2>
  <label class="cmdsearch">{ico("search")}<span class="sr">Search commands</span><input id="cmdq" type="search" placeholder="Search commands, like bazaar or island" autocomplete="off"></label>
  <div class="cmdtable">{cmds}</div></section>
 </div>
</div>
"""
    return head("Player guide · CRealm", "Everything a new CRealm player needs: islands, the Realm Hub, currencies, skills, gear, trials, invasions, events, the Bazaar and every command.",
                "/guide/", root, "guide") + nav(root, "guide") + f'<main id="main">{body}</main>' + footer(root, cls[0]["version"])

# ---------- changelog ----------
def page_changelog_index(cls):
    root = "../"
    rows, series = [], None
    for c in cls:
        s = ".".join(c["version"].split(".")[:2])
        if s != series:
            series = s; rows.append(f'<h2 class="series">{s}.x</h2>')
        rows.append(f'<a class="entry {c["tags"]}" data-tag="{c["tags"]}" href="{c["slug"]}/"><span class="vnum">{c["version"]}</span>'
                    f'<h3>{E(c["title"])}</h3><span class="pill {c["tags"]}">{TAG_LABEL[c["tags"]]}</span><time datetime="{c["date"]}">{short_date(c["date"])}</time><p>{E(c["summary"])}</p></a>')
    majors = sum(1 for c in cls if c["tags"] == "major")
    return head("Changelog · CRealm", f"Release notes for every CRealm version, from {cls[-1]['version']} to {cls[0]['version']}.", "/changelog/", root, "changelog") + nav(root, "changelog") + f"""
<main id="main">
<section class="pagehead"><div class="wrap">
 <p class="crumbs"><a href="../">Home</a><span aria-hidden="true">/</span><span>Changelog</span></p>
 <p class="eyebrow"><span>{len(cls)} releases</span>Changelog</p>
 <h1>Every update, <em>{cls[-1]['version']} to {cls[0]['version']}</em></h1>
 <p class="lead">What changed in each release of CRealm, newest first. Major updates bring new systems, updates add features, and fixes squash bugs.</p>
 <div class="relmeta"><span class="hud">Releases <b>{len(cls)}</b></span><span class="hud">Major updates <b>{majors}</b></span><span class="hud">Latest <b>{cls[0]['version']} · {short_date(cls[0]['date'])}</b></span></div>
</div></section>
<section class="wrap" style="padding-bottom:60px">
 <div class="clbar">
  <div class="filters" role="group" aria-label="Filter releases"><button data-f="all" aria-pressed="true">All</button><button data-f="major" aria-pressed="false">Major updates</button><button data-f="minor" aria-pressed="false">Updates</button><button data-f="fix" aria-pressed="false">Fixes</button><button data-f="staff" aria-pressed="false">Staff tools</button></div>
  <label class="search">{ico("search")}<span class="sr">Search releases</span><input id="clsearch" type="search" placeholder="Search releases" autocomplete="off"></label>
 </div>
 <div class="timeline">{''.join(rows)}</div>
 <p class="empty" id="clempty" hidden>No releases match that search.</p>
</section>
</main>
""" + footer(root, cls[0]["version"])

def page_changelog(cls, i):
    c = cls[i]; root = "../../"
    newer = cls[i - 1] if i > 0 else None
    older = cls[i + 1] if i + 1 < len(cls) else None
    side = "".join(f'<a href="../{x["slug"]}/"{" aria-current=page" if x is c else ""}><span>{E(x["title"])}</span><small>{x["version"]}</small></a>' for x in cls)
    pager = ""
    if older: pager += f'<a class="prev" href="../{older["slug"]}/"><small>← Older · {older["version"]}</small>{E(older["title"])}</a>'
    if newer: pager += f'<a class="next" href="../{newer["slug"]}/"><small>Newer · {newer["version"]} →</small>{E(newer["title"])}</a>'
    series = ".".join(c["version"].split(".")[:2]) + ".x"
    hero_img = ""
    if c.get("image"):
        pix = " pix" if c["image"].startswith(("skins/", "gear/", "dawnseraph")) else ""
        hero_img = f'<img class="glowbg{pix}" src="{root}img/{c["image"]}" alt="" aria-hidden="true">'
    return head(f'{c["version"]}: {c["title"]} · CRealm changelog', c["summary"], f'/changelog/{c["slug"]}/', root, "release") + nav(root, "changelog") + f"""
<main id="main">
<section class="pagehead relhead"><div class="wrap">
 <p class="crumbs"><a href="../../">Home</a><span aria-hidden="true">/</span><a href="../">Changelog</a><span aria-hidden="true">/</span><span>{c["version"]}</span></p>
 <div class="vbig"><b>v{c["version"]}</b><span class="pill {c["tags"]}">{TAG_LABEL[c["tags"]]}</span></div>
 <h1>{E(c["title"])}</h1>
 <p class="lead">{E(c["summary"])}</p>
 {hero_img}
 <div class="relmeta"><span class="hud">Released <b>{nice_date(c["date"])}</b></span><span class="hud">Series <b>{series}</b></span><span class="hud">Type <b>{TAG_LABEL[c["tags"]]}</b></span></div>
</div></section>
<div class="wrap layout">
 <article class="prose glass edge">{c["html"]}<section id="staff-notes" class="staffbox" data-version="{c["version"]}" hidden></section><nav class="pager" aria-label="Other releases">{pager}</nav></article>
 <aside class="side glass" aria-label="All releases"><h4>All releases</h4>{side}</aside>
</div>
</main>
""" + footer(root, cls[0]["version"], ["staff.js"])

# ---------- app pages ----------
LOADING = '<div id="app" class="app" aria-live="polite"><div class="loading">Loading</div></div>'
LOGIN_BODY = """<div class="authwrap"><div class="authside">
 <p class="eyebrow"><span>01</span>Account</p>
 <h1>Join the <em>community</em></h1><p class="lead">One account for the CRealm forums. Talk with other players, get help, share your island and suggest new features.</p>
 <ul class="checks"><li>Post and reply on the forums</li><li>Show your Minecraft skin as your avatar</li><li>Report bugs straight to the team</li></ul>
 <img class="art" src="{root}img/world/plaza.webp" alt="" aria-hidden="true"></div>
<div id="app" class="authcard glass edge">
 <div class="tabs" role="tablist"><button data-tab="login" role="tab" aria-selected="true">Log in</button><button data-tab="signup" role="tab" aria-selected="false">Create account</button></div>
 <form id="login" class="form"><label>Email<input name="email" type="email" autocomplete="email" required></label>
  <label>Password<input name="password" type="password" autocomplete="current-password" required></label>
  <p class="formerr" role="alert"></p><button class="btn">Log in</button><p class="muted small"><a href="#" id="forgot-link">Forgot your password?</a></p></form>
 <form id="signup" class="form" hidden><label>Username<input name="username" maxlength="16" autocomplete="username" required placeholder="Your forum name, like your Minecraft name"></label>
  <label>Email<input name="email" type="email" autocomplete="email" required></label>
  <label>Password<input name="password" type="password" minlength="8" autocomplete="new-password" required></label>
  <label>Repeat password<input name="password2" type="password" minlength="8" autocomplete="new-password" required></label>
  <p class="formerr" role="alert"></p><button class="btn">Create account</button>
  <p class="muted small">Be kind, follow the server rules, and never share your password with anyone, staff included.</p></form>
 <form id="forgot" class="form" hidden><p>Type your email and we'll send you a link to choose a new password.</p><label>Email<input name="email" type="email" autocomplete="email" required></label>
  <p class="formerr" role="alert"></p><button class="btn">Send reset link</button></form>
</div></div>"""

def app_page(path, title, desc, page, current, script, body, latest, crumb=None):
    depth = path.strip("/").count("/") + 1
    root = "../" * depth
    crumbs = ""
    if crumb:
        crumbs = f'<p class="crumbs"><a href="{root}">Home</a><span aria-hidden="true">/</span><a href="{root}forums/">Forums</a><span aria-hidden="true">/</span><span id="crumb">{crumb}</span></p>'
    return head(title, desc, path, root, page, noindex=page not in ("forums",)) + nav(root, current) + f"""
<main id="main" class="appmain"><div class="wrap">{crumbs}{body.replace("{root}", root)}</div></main>
""" + footer(root, latest, [script])

def build_app_pages(cls):
    latest = cls[0]["version"]
    pages = [
        ("/login/", "Log in · CRealm", "Log in to your CRealm account.", "login", "login", "login.js", LOGIN_BODY, None),
        ("/account/", "Your account · CRealm", "Your CRealm account.", "account", "login", "account.js", LOADING, None),
        ("/forums/", "Forums · CRealm", "The CRealm community forums: announcements, help, suggestions, bug reports and island showcases.", "forums", "forums", "forums.js",
         '<div class="apphead"><div><p class="eyebrow" style="--c:var(--mint)"><span>Community</span>Forums</p><h1>The CRealm <em>forums</em></h1><p class="lead">Ask questions, share your island, suggest features and report bugs.</p></div></div>' + LOADING, None),
        ("/forums/category/", "Forums · CRealm", "CRealm forums.", "category", "forums", "forums.js", LOADING, "…"),
        ("/forums/thread/", "Forums · CRealm", "CRealm forums.", "thread", "forums", "forums.js", LOADING, "…"),
        ("/forums/new/", "New thread · CRealm", "Start a thread.", "new", "forums", "forums.js", LOADING, "…"),
        ("/staff/", "Staff changelog · CRealm", "Staff only.", "staff", "staff", "staff.js",
         '<div class="apphead"><div><p class="eyebrow" style="--c:var(--rose)"><span>Restricted</span>Staff only</p><h1>Staff <em>changelog</em></h1><p class="lead">Commands, permissions, config and install notes for each release. Only staff accounts can load these notes.</p></div></div>'
         + f'<script type="application/json" id="versions">{json.dumps([c["version"] for c in cls])}</script>' + LOADING, None),
    ]
    for path, title, desc, page, cur, script, body, crumb in pages:
        d = OUT / path.strip("/"); d.mkdir(parents=True, exist_ok=True)
        (d / "index.html").write_text(app_page(path, title, desc, page, cur, script, body, latest, crumb), encoding="utf-8")

def page_404(cls):
    return head("Page not found · CRealm", "This page doesn't exist.", "/404.html", "/") + nav("/", "") + \
        f'<main id="main" class="notfound"><div class="wrap"><div class="code">404</div><h1 style="font-size:clamp(28px,3.4vw,44px);margin:10px 0 16px">Lost in the void</h1><p class="lead">This page fell off the island. Head back to solid ground.</p><div class="cta" style="justify-content:center"><a class="btn" href="/">Back home</a><a class="btn ghost" href="/guide/">Player guide</a></div></div></main>' + footer("/", cls[0]["version"])

def main():
    cls = load_changelogs()
    if OUT.exists(): shutil.rmtree(OUT)
    shutil.copytree(ROOT / "static", OUT)
    (OUT / "index.html").write_text(page_home(cls), encoding="utf-8")
    (OUT / "guide").mkdir()
    (OUT / "guide" / "index.html").write_text(page_guide(cls), encoding="utf-8")
    (OUT / "changelog").mkdir()
    (OUT / "changelog" / "index.html").write_text(page_changelog_index(cls), encoding="utf-8")
    for i, c in enumerate(cls):
        d = OUT / "changelog" / c["slug"]; d.mkdir()
        (d / "index.html").write_text(page_changelog(cls, i), encoding="utf-8")
    build_app_pages(cls)
    (OUT / "404.html").write_text(page_404(cls), encoding="utf-8")
    urls = ["/", "/guide/", "/changelog/", "/forums/"] + [f"/changelog/{c['slug']}/" for c in cls]
    (OUT / "sitemap.xml").write_text('<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n' + "".join(f"<url><loc>{SITE}{u}</loc></url>\n" for u in urls) + "</urlset>\n")
    (OUT / "robots.txt").write_text(f"User-agent: *\nDisallow: /staff/\nDisallow: /account/\nAllow: /\nSitemap: {SITE}/sitemap.xml\n")
    (OUT / "CNAME").write_text("crealm.net\n")
    (OUT / ".nojekyll").write_text("")
    print(f"built {len(cls)} changelogs into {OUT}")

if __name__ == "__main__":
    main()
