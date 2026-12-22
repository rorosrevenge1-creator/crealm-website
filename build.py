#!/usr/bin/env python3
"""Builds the crealm.net static site into ./dist.

Usage:  pip install markdown && python3 build.py
Add a release: drop a new file in changelogs/ (copy any existing one) and rebuild.
"""
import html, json, re, shutil, sys
from pathlib import Path
import markdown

ROOT = Path(__file__).resolve().parent
OUT = ROOT / "docs"
SITE = "https://crealm.net"
ADDRESS = "play.crealm.net"          # server address players type in Minecraft
MC_VERSION = "1.21.11"
GUIDE_SRC = Path(sys.argv[1]) if len(sys.argv) > 1 else ROOT / "guide"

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

# ---------- shared chrome ----------
FONTS = ('<link rel="preconnect" href="https://fonts.googleapis.com"><link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>'
         '<link href="https://fonts.googleapis.com/css2?family=Pixelify+Sans:wght@500;700&family=Nunito:wght@400;600;700;800&display=swap" rel="stylesheet">')

def head(title, desc, path, root, page="", noindex=False):
    url = SITE + path
    return f"""<!DOCTYPE html>
<html lang="en">
<head>
<script>document.documentElement.classList.add("js")</script>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{html.escape(title)}</title>
<meta name="description" content="{html.escape(desc)}">
<link rel="canonical" href="{url}">
<meta property="og:type" content="website"><meta property="og:site_name" content="CRealm">
<meta property="og:title" content="{html.escape(title)}"><meta property="og:description" content="{html.escape(desc)}">
<meta property="og:url" content="{url}"><meta property="og:image" content="{SITE}/img/og.jpg">
<meta name="twitter:card" content="summary_large_image">
<meta name="theme-color" content="#0b1020">{'<meta name="robots" content="noindex">' if noindex else ""}
<link rel="icon" href="{root}favicon.svg" type="image/svg+xml">
{FONTS}
<link rel="stylesheet" href="{root}assets/site.css">
</head>
<body data-root="{root}" data-page="{page}">"""

def topbar(root, current):
    def a(href, label, key):
        cur = ' aria-current="page"' if key == current else ""
        return f'<a href="{root}{href}"{cur}>{label}</a>'
    return f"""<div class="sitebar" role="navigation" aria-label="Site"><div class="wrap">
 <a class="logo" href="{root}">CREALM</a>
 <button class="menu-toggle" aria-label="Menu" aria-expanded="false"><svg width="26" height="26" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.4" stroke-linecap="round"><path d="M4 7h16M4 12h16M4 17h16"/></svg></button>
 <div class="links">{a('#features','Features','features')}{a('guide/','Guide','guide')}{a('changelog/','Changelog','changelog')}{a('forums/','Forums','forums')}<a class="staff-link" href="{root}staff/" hidden{' aria-current="page"' if current=='staff' else ''}>Staff</a><a class="acct" href="{root}login/">Log in</a><a class="btn" href="{root}#join">Play now</a></div>
</div></div>"""

def scripts(root, extra=()):
    files = ["vendor/supabase-2.119.2.js", "config.js", "app.js", "site.js", *extra]
    return "".join(f'<script src="{root}assets/{f}" defer></script>' for f in files)

def footer(root, extra=()):
    return f"""<footer class="foot"><div class="wrap">
 <div><a class="logo" href="{root}">CREALM</a><p style="margin:8px 0 0">A Skyblock RPG for Minecraft Java {MC_VERSION}.</p></div>
 <nav aria-label="Footer"><a href="{root}">Home</a><a href="{root}guide/">Player guide</a><a href="{root}changelog/">Changelog</a><a href="{root}forums/">Forums</a><a href="{root}#join">How to join</a></nav>
 <p style="margin:0;font-size:13.5px">Not an official Minecraft product. Not approved by or associated with Mojang or Microsoft.</p>
</div></footer>
{scripts(root, extra)}
</body>
</html>"""

def ipbox():
    return f'<div class="ipbox"><span class="dot" aria-hidden="true"></span><span>{ADDRESS}</span><button type="button" data-copy="{ADDRESS}">Copy</button></div>'

# ---------- pixel icons ----------
PAL = {"c": "#55e6ff", "v": "#8f7bff", "p": "#ff6fc4", "g": "#ffd478", "m": "#65e6ad", "b": "#55b8ff", "w": "#eef3fb", "d": "#2b3760", "o": "#ffaa00", "r": "#ff788d", "s": "#7b88a3", "n": "#8a5a2b", "l": "#3e8f3e"}
ICONS = {
 "island": ["....mm....", "..mmllmm..", ".mllmmllm.", "mmmmmmmmmm", "nnnnnnnnnn", ".nnsnnsnn.", "..nnsnnn..", "...nnnn...", "....nn....", "....s....."],
 "skills": ["..........", "........g.", ".......gg.", "......g...", "..c..g....", "..cc......", ".cccc.....", ".cvvc..m..", "cvvvvc.mm.", "cccccc.mmm"],
 "forge":  ["........cc", ".......cwc", "......cwc.", ".....cwc..", "....cwc...", "..ncwc....", "...nc.....", "..nvn.....", ".nv..n....", "vv........"],
 "invasion": ["....rr....", "...rppr...", "..rpwwpr..", "..rpwwpr..", "...rppr...", "....rr....", ".s..ss..s.", "ss.ssss.ss", "..ss..ss..", ".ss....ss."],
 "events": ["g.......g.", "..g...g...", "....gg....", "...gwwg...", "..gwwwwg..", "..gwwwwg..", "...gwwg...", ".v..gg..v.", "vv......vv", "v........v"],
 "bazaar": ["...gggg...", "..g....g..", "..g....g..", ".oooooooo.", ".oggoogg.o", ".oooooooo.", ".o.g..g.o.", ".oooooooo.", ".o......o.", ".oooooooo."],
 "pets":   ["..........", "..w....w..", ".wcw..wcw.", ".wwwwwwww.", ".wvwwwwvw.", ".wwwppwww.", "..wwwwww..", "...c..c...", "..c....c..", ".........."],
 "skins":  ["..pp..vv..", ".pppvvvvv.", ".ppppvvvv.", "..pppvvv..", "...ppvv...", "...ccbb...", "...ccbb...", "...ccbb...", "...ccbb...", "...cc.bb.."],
}
def icon(name):
    rows = ICONS[name]; rects = []
    for y, row in enumerate(rows):
        for x, ch in enumerate(row):
            if ch != ".": rects.append(f'<rect x="{x}" y="{y}" width="1" height="1" fill="{PAL[ch]}"/>')
    return f'<svg viewBox="0 0 10 10" aria-hidden="true">{"".join(rects)}</svg>'

FEATURES = [
 ("island", "--mint", "Your own floating island", "Build on a protected island with your crew. Fuel the Nexus Reactor for faster generators and more XP, and research upgrades across five trees.", ["/is create", "/reactor", "/research"]),
 ("skills", "--gold", "Eight skills", "Mining, Foraging, Farming, Combat, Fishing, Crafting, Defense and Excavation. They add up to your Realm Level, and Ascension takes you all the way to Celestial.", ["/skills", "/ascension"]),
 ("forge", "--cyan", "Gear that evolves", "Forge unbreakable gear, level it into relics, socket augment cores, and master each piece from Initiated to Perfected.", ["/forge", "/relics", "/mastery"]),
 ("invasion", "--rose", "Island Invasions", "Four factions land on your island and march on your reactor. Hold the line with your crew, Guard Bots and laser-firing Arc Bots.", ["/invasion", "/armory"]),
 ("events", "--violet", "Celestial Events", "Meteorfall, Verdant Nova and the Void Incursion rotate through the hub. Top players earn Aether Shards.", ["/event", "/weekly"]),
 ("bazaar", "--amber", "A real economy", "The Bazaar runs on player buy orders and sell offers for every resource. Flip the spread, or sell on the Auction House.", ["/bazaar", "/auction"]),
 ("pets", "--sky", "Floating companions", "Companions follow you as mini mobs and give passive bonuses. Premium ones include the Mini Wither, Panda and Bee.", ["/companions"]),
 ("skins", "--pink", "54 gear skins", "Six skin collections with original pixel art, 3D swords and full armor sets. Collect a whole set to unlock its particle trail.", ["/transmog"]),
]

def page_home(cls):
    root = ""
    feats = "".join(
        f'<article class="feat reveal" style="--c:var({c})">{icon(i)}<h3>{t}</h3><p>{d}</p><div class="cmd">{"".join(f"<code>{x}</code>" for x in cmds)}</div></article>'
        for i, c, t, d, cmds in FEATURES)
    latest = "".join(update_card(c, root) for c in [c for c in cls if c["tags"] != "withdrawn"][:3])
    gallery = [
        ("city", "wide", "The Atrium", "A bright island city with ring roads and eight avenues"),
        ("plaza", "wide", "Spawn plaza", "Every main NPC in one place"),
        ("quarry", "", "Crystal Quarry", "Ores, gems and amethyst"),
        ("tidal", "", "Tidal Basin", "Cod, salmon and rare catches"),
        ("dig", "", "Dig Site", "Excavation and buried artifacts"),
    ]
    gal = "".join(f'<figure class="{w} reveal"><img src="img/{f}.webp" alt="Isometric render of {t}" loading="lazy"><figcaption>{t}<small>{s}</small></figcaption></figure>' for f, w, t, s in gallery)
    tiers = "".join(f'<div style="background:{c}">{n}</div>' for n, c in [("Breach", "#65e6ad"), ("Incursion", "#55b8ff"), ("Assault", "#be78ff"), ("Cataclysm", "#ffaa00"), ("Extinction", "#ff55cc")])
    rar = "".join(f'<span class="r-{r.lower()}">{r}</span>' for r in ["Common", "Uncommon", "Rare", "Epic", "Legendary", "Mythic", "Celestial"])
    latest_v = cls[0]["version"]
    hero_gear = "".join(f'<img class="hero-gear" src="img/gear/{n}.png" alt="" style="{pos};animation-delay:{d}s" aria-hidden="true">' for n, pos, d in [
        ("skin_astral_sword", "left:2%;top:4%", 0), ("skin_solar_pickaxe", "right:4%;top:0", -2), ("starforged_perfected", "right:0;bottom:14%", -4), ("skin_glacial_helmet", "left:6%;bottom:6%", -1)])
    evo = "".join(f'<figure><img src="img/gear/starforged_{k}.png" alt="Starforged Edge, {l}" width="32" height="32"><figcaption>{l}</figcaption></figure>' for k, l in [("s1", "Relic 1"), ("s2", "Relic 5"), ("s3", "Relic 10"), ("master", "Master"), ("perfected", "Perfected")])
    cols = [("astral", "Astral", "#55e6ff"), ("cybernetic", "Cybernetic", "#65e6ad"), ("solar", "Solar", "#ffd478"), ("voidbound", "Voidbound", "#bea1ff"), ("glacial", "Glacial", "#9fd8ff"), ("emberforged", "Emberforged", "#ff788d")]
    skins = "".join(f'<div class="col reveal" style="--c:{c}"><h3>{n}</h3><div class="items">' + "".join(f'<img src="img/gear/skin_{k}_{i}.png" alt="{n} {i}" width="32" height="32" loading="lazy" title="{n} {i}">' for i in ["sword", "pickaxe", "axe", "hoe", "rod", "helmet", "chestplate"]) + '</div></div>' for k, n, c in cols)
    return head("CRealm: a Skyblock RPG Minecraft server", "CRealm is an original Skyblock RPG server for Minecraft Java: floating islands, eight skills, evolving gear, island invasions, celestial events and a player-run Bazaar.", "/", root, "home") + topbar(root, "home") + f"""
<header class="hero stars"><div class="wrap">
 <div>
  <p class="eyebrow">Minecraft Java {MC_VERSION} · Skyblock RPG</p>
  <span class="logo big" role="img" aria-label="CRealm">CREALM</span>
  <h1>Build an island. Forge a legend.</h1>
  <p class="lead">Grow a floating island with your crew, train eight skills, forge gear that evolves as you use it, and defend your home when the invasions come.</p>
  <div class="join" id="ip">{ipbox()}<a class="btn ghost" href="guide/">Read the guide</a></div>
  <p class="ver">Running CRealm <a href="changelog/{latest_v}/">{latest_v}</a>. Join with Minecraft Java Edition {MC_VERSION}.</p>
 </div>
 <figure style="margin:0">{hero_gear}<img class="isle" src="img/all-iso.webp" alt="Isometric render of the CRealm hub: a round floating island city with towers, cranes, balloons, a beach and a ring of sea" width="608" height="348" fetchpriority="high"></figure>
</div></header>

<section class="strip" aria-label="CRealm at a glance"><div class="wrap">
 <div><b style="color:var(--gold)">8</b><span>skills to master</span></div>
 <div><b style="color:var(--cyan)">26</b><span>tradeable resources</span></div>
 <div><b style="color:var(--pink)">54</b><span>gear skins</span></div>
 <div><b style="color:var(--violet)">{len(cls)}</b><span>releases and counting</span></div>
</div></section>

<main>
<section id="features" class="band"><div class="wrap">
 <p class="eyebrow">What you'll do</p>
 <h2>Everything a Skyblock RPG should be</h2>
 <p class="lead">CRealm is built from scratch. Every system is original, and they all feed each other: what you gather fuels your gear, your gear defends your island, and your island powers your progress.</p>
 <div class="features">{feats}</div>
</div></section>

<section class="band" style="background:var(--bg2);border-block:1px solid var(--line)"><div class="wrap split">
 <div class="reveal">
  <p class="eyebrow" style="color:var(--rose)">Island Invasions</p>
  <h2>When they come, be ready</h2>
  <p class="lead">The Void Legion, the Infernal Order, the Mechanical Swarm and the Crystal Corruption each fight differently. Pick a tier, call your crew, and protect your Nexus Reactor wave after wave.</p>
  <div class="tiers">{tiers}</div>
  <ul class="checks" style="--c:var(--rose)">
   <li>Guard Bots and Arc Bots fight beside you. Lose one and it's gone for good.</li>
   <li>Earn Invasion Shards for the Armory, plus Defense XP that makes every robot stronger.</li>
   <li>Overlords close out the hardest tiers with boss phases.</li>
  </ul>
 </div>
 <figure class="reveal" style="margin:0"><img src="img/west.webp" alt="Isometric render of an island district" loading="lazy" style="margin:auto"></figure>
</div></section>

<section class="band"><div class="wrap split rev">
 <div class="reveal">
  <p class="eyebrow" style="color:var(--gold)">Progression</p>
  <h2>Gear with a story</h2>
  <p class="lead">Every forged item levels up as a relic, unlocks a permanent path, takes augment cores and earns its own mastery. At Relic Level 1, 5 and 10 it changes how it looks, and Master and Perfected items get their own forms.</p>
  <div class="rarities">{rar}</div>
  <ul class="checks" style="--c:var(--gold)">
   <li>Ascend five times, from Initiate to Celestial, without ever resetting.</li>
   <li>Dig up seven artifacts, from the Weathered Cog to the Celestial Fragment.</li>
   <li>Mastery and skins stay with the item when you trade it.</li>
  </ul>
 </div>
 <div class="evo reveal" aria-label="The Starforged Edge at each stage">{evo}<p class="muted" style="grid-column:1/-1;margin:6px 0 0;font-size:14.5px;text-align:center">The Starforged Edge at each stage, straight from the server's resource pack.</p></div>
</div></section>

<section class="band" style="background:var(--bg2);border-block:1px solid var(--line)"><div class="wrap">
 <p class="eyebrow">The hub</p>
 <h2>Welcome to the Atrium</h2>
 <p class="lead">One colorful island city with every district a short walk away. No long bridges, no getting lost: <code>/hub</code> brings you back and <code>/travel</code> takes you anywhere.</p>
 <div class="gallery">{gal}</div>
</div></section>

<section class="band"><div class="wrap">
 <p class="eyebrow" style="color:var(--pink)">Transmog</p>
 <h2>Six collections. 54 skins.</h2>
 <p class="lead">Every skin is original pixel art. Buy them with Aether Shards in <code>/transmog</code>, keep them on your account forever, and complete a collection to unlock its particle trail.</p>
 <div class="skins">{skins}</div>
</div></section>

<section class="band" style="background:var(--bg2);border-block:1px solid var(--line)"><div class="wrap">
 <p class="eyebrow">What's new</p>
 <h2>Latest updates</h2>
 <div class="updates">{latest}</div>
 <p style="margin-top:22px"><a class="btn ghost" href="changelog/">See all {len(cls)} releases</a></p>
</div></section>

<section class="band" style="background:var(--bg2);border-block:1px solid var(--line)"><div class="wrap community">
 <div class="reveal">
  <p class="eyebrow" style="color:var(--mint)">Community</p>
  <h2>Talk with other islanders</h2>
  <p class="lead">The CRealm forums are the place to get help, trade tips, show off your island, suggest features and report bugs. Make a free account and say hi.</p>
  <div class="join"><a class="btn" href="forums/">Visit the forums</a><a class="btn ghost" href="login/?mode=signup">Create an account</a></div>
 </div>
 <div class="tlist reveal" id="home-threads">
  <a class="cat" href="forums/"><div><h3>Announcements</h3><p>News and updates from the CRealm team.</p></div></a>
  <a class="cat" href="forums/"><div><h3>Help and questions</h3><p>Stuck on something? Ask here.</p></div></a>
  <a class="cat" href="forums/"><div><h3>Island showcase</h3><p>Show off your island builds.</p></div></a>
  <a class="cat" href="forums/"><div><h3>Suggestions</h3><p>Ideas for new features and changes.</p></div></a>
 </div>
</div></section>

<section id="join" class="band cta stars"><div class="wrap">
 <p class="eyebrow">Join the realm</p>
 <h2>Play in under a minute</h2>
 <div class="steps" style="text-align:left">
  <div class="step"><h3>Open Minecraft</h3><p>Launch Minecraft Java Edition {MC_VERSION}.</p></div>
  <div class="step"><h3>Add the server</h3><p>Go to Multiplayer, then Add Server, and paste <code>{ADDRESS}</code>.</p></div>
  <div class="step"><h3>Accept the pack</h3><p>Say yes to the resource pack. It adds the animated logo and all the custom gear art.</p></div>
  <div class="step"><h3>Make your island</h3><p>Type <code>/is create</code>, then <code>/tutorial</code> for a guided tour.</p></div>
 </div>
 <div class="join" style="justify-content:center;margin-top:34px">{ipbox()}<a class="btn ghost" href="guide/">New player guide</a></div>
</div></section>
</main>
""" + footer(root, ["forums.js"])

def update_card(c, root):
    return (f'<a class="upd reveal" href="{root}changelog/{c["slug"]}/"><span class="vtag"><span class="vnum">{c["version"]}</span>'
            f'<span class="pill {c["tags"]}">{TAG_LABEL[c["tags"]]}</span></span><h3>{html.escape(c["title"])}</h3>'
            f'<p>{html.escape(c["summary"])}</p><span class="more">Read the notes →</span></a>')

def page_changelog_index(cls):
    root = "../"
    rows, series = [], None
    for c in cls:
        s = ".".join(c["version"].split(".")[:2])
        if s != series:
            series = s; rows.append(f'<h2 class="series">{s}.x</h2>')
        rows.append(f'<a class="entry {c["tags"]}" data-tag="{c["tags"]}" href="{c["slug"]}/"><span class="vnum">{c["version"]}</span>'
                    f'<h3>{html.escape(c["title"])}</h3><span class="pill {c["tags"]}">{TAG_LABEL[c["tags"]]}</span><p>{html.escape(c["summary"])}</p></a>')
    return head("Changelog · CRealm", f"Release notes for every CRealm version, from 1.2.0 to {cls[0]['version']}.", "/changelog/", root) + topbar(root, "changelog") + f"""
<header class="pagehead stars"><div class="wrap">
 <p class="eyebrow">Changelog</p>
 <h1>Every update, from {cls[-1]['version']} to {cls[0]['version']}</h1>
 <p class="lead">What changed in each release of CRealm, newest first. Major updates bring new systems, updates add features, and fixes squash bugs.</p>
 <div class="filters" role="group" aria-label="Filter releases">
  <button data-f="all" aria-pressed="true">All</button><button data-f="major" aria-pressed="false">Major updates</button><button data-f="minor" aria-pressed="false">Updates</button><button data-f="fix" aria-pressed="false">Fixes</button><button data-f="staff" aria-pressed="false">Staff tools</button>
 </div>
</div></header>
<main class="band" style="padding-top:10px"><div class="wrap"><div class="timeline">{''.join(rows)}</div></div></main>
""" + footer(root)

def page_changelog(cls, i):
    c = cls[i]; root = "../../"
    newer = cls[i - 1] if i > 0 else None
    older = cls[i + 1] if i + 1 < len(cls) else None
    side = "".join(f'<a href="../{x["slug"]}/"{" aria-current=page" if x is c else ""}><span>{html.escape(x["title"])}</span><small>{x["version"]}</small></a>' for x in cls)
    pager = ""
    if older: pager += f'<a class="prev" href="../{older["slug"]}/"><small>← Older · {older["version"]}</small>{html.escape(older["title"])}</a>'
    if newer: pager += f'<a class="next" href="../{newer["slug"]}/"><small>Newer · {newer["version"]} →</small>{html.escape(newer["title"])}</a>'
    return head(f'{c["version"]}: {c["title"]} · CRealm changelog', c["summary"], f'/changelog/{c["slug"]}/', root, "release") + topbar(root, "changelog") + f"""
<header class="pagehead stars"><div class="wrap">
 <p class="crumbs"><a href="../">← All releases</a></p>
 <span class="vtag"><span class="vnum">{c["version"]}</span><span class="pill {c["tags"]}">{TAG_LABEL[c["tags"]]}</span></span>
 <h1 style="margin-top:14px">{html.escape(c["title"])}</h1>
 <p class="lead">{html.escape(c["summary"])}</p>
</div></header>
<main class="band" style="padding-top:20px"><div class="wrap layout">
 <article class="prose">{c["html"]}<section id="staff-notes" class="staffbox" data-version="{c["version"]}" hidden></section><nav class="pager" aria-label="Other releases">{pager}</nav></article>
 <aside class="side" aria-label="All releases"><h4>All releases</h4>{side}</aside>
</div></main>
""" + footer(root, ["staff.js"])

def app_page(path, title, desc, page, current, script, body, crumb=None):
    depth = path.strip("/").count("/") + 1
    root = "../" * depth
    crumbs = ""
    if crumb:
        crumbs = '<p class="crumbs"><a href="' + root + 'forums/">Forums</a> <span aria-hidden="true">›</span> <span id="crumb">' + crumb + '</span></p>'
    return head(title, desc, path, root, page, noindex=page not in ("forums",)) + topbar(root, current) + f"""
<main class="band appband stars"><div class="wrap">{crumbs}{body}</div></main>
""" + footer(root, [script])

LOADING = '<div id="app" class="app" aria-live="polite"><div class="note">Loading…</div></div>'
LOGIN_BODY = """<div class="authwrap"><div class="authside"><span class="logo big" style="font-size:clamp(48px,7vw,80px)">CREALM</span>
<h1>Join the community</h1><p class="lead">One account for the CRealm forums. Talk with other players, get help, share your island and suggest new features.</p>
<ul class="checks"><li>Post and reply on the forums</li><li>Show your Minecraft skin as your avatar</li><li>Report bugs straight to the team</li></ul></div>
<div id="app" class="authcard card">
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

def build_app_pages(cls):
    pages = [
        ("/login/", "Log in · CRealm", "Log in to your CRealm account.", "login", "login", "login.js", LOGIN_BODY, None),
        ("/account/", "Your account · CRealm", "Your CRealm account.", "account", "login", "account.js", LOADING, None),
        ("/forums/", "Forums · CRealm", "The CRealm community forums: announcements, help, suggestions, bug reports and island showcases.", "forums", "forums",
         "forums.js", '<p class="eyebrow">Community</p><h1>Forums</h1><p class="lead">Ask questions, share your island, suggest features and report bugs.</p>' + LOADING, None),
        ("/forums/category/", "Forums · CRealm", "CRealm forums.", "category", "forums", "forums.js", LOADING, "…"),
        ("/forums/thread/", "Forums · CRealm", "CRealm forums.", "thread", "forums", "forums.js", LOADING, "…"),
        ("/forums/new/", "New thread · CRealm", "Start a thread.", "new", "forums", "forums.js", LOADING, "…"),
        ("/staff/", "Staff changelog · CRealm", "Staff only.", "staff", "staff", "staff.js",
         '<p class="eyebrow" style="color:var(--rose)">Staff only</p><h1>Staff changelog</h1><p class="lead">Commands, permissions, config and install notes for each release. Only staff accounts can load these notes.</p>'
         + f'<script type="application/json" id="versions">{json.dumps([c["version"] for c in cls])}</script>' + LOADING, None),
    ]
    for path, title, desc, page, cur, script, body, crumb in pages:
        d = OUT / path.strip("/"); d.mkdir(parents=True, exist_ok=True)
        (d / "index.html").write_text(app_page(path, title, desc, page, cur, script, body, crumb), encoding="utf-8")

def build_guide():
    src = GUIDE_SRC / "index.html"
    if not src.exists():
        print("guide source not found, skipping:", src); return
    g = src.read_text(encoding="utf-8")
    g = g.replace('<html lang="en">', '<html lang="en" data-theme="dark">', 1)
    g = g.replace("<title>CRealm player guide</title>", f'<title>Player guide · CRealm</title>\n<meta name="description" content="Everything a new CRealm player needs for their first day: islands, the Atrium, currencies, skills, gear, invasions, events and the Bazaar.">\n<link rel="canonical" href="{SITE}/guide/">\n<link rel="icon" href="../favicon.svg" type="image/svg+xml">\n<link rel="stylesheet" href="../assets/bar.css">', 1)
    g = re.sub(r'<meta name="claude:search"[^>]*>\n?', "", g)
    g = g.replace('src="img/', 'src="../img/')  # use the transparent renders
    g = g.replace("<body>", '<body data-root="../" data-page="guide">\n' + topbar("../", "guide"), 1)
    g = g.replace("</body>", scripts("../") + "\n</body>", 1)
    # content updates since the guide was written
    g = g.replace("train six skills", "train eight skills").replace("in one of six skills", "in one of eight skills").replace(">Six skills<", ">Eight skills<")
    (OUT / "guide").mkdir(parents=True, exist_ok=True)
    (OUT / "guide" / "index.html").write_text(g, encoding="utf-8")

def main():
    cls = load_changelogs()
    if OUT.exists(): shutil.rmtree(OUT)
    shutil.copytree(ROOT / "static", OUT)
    (OUT / "index.html").write_text(page_home(cls), encoding="utf-8")
    (OUT / "changelog").mkdir()
    (OUT / "changelog" / "index.html").write_text(page_changelog_index(cls), encoding="utf-8")
    for i, c in enumerate(cls):
        d = OUT / "changelog" / c["slug"]; d.mkdir()
        (d / "index.html").write_text(page_changelog(cls, i), encoding="utf-8")
    build_guide()
    build_app_pages(cls)
    nf = head("Page not found · CRealm", "This page doesn't exist.", "/404.html", "/") + topbar("/", "") + \
        '<main class="band stars" style="text-align:center;min-height:60vh"><div class="wrap"><span class="logo big">404</span><h1>Lost in the void</h1><p class="lead" style="margin-inline:auto">This page fell off the island. Head back to solid ground.</p><a class="btn" href="/">Back home</a></div></main>' + footer("/")
    (OUT / "404.html").write_text(nf, encoding="utf-8")
    urls = ["/", "/guide/", "/changelog/", "/forums/"] + [f"/changelog/{c['slug']}/" for c in cls]
    (OUT / "sitemap.xml").write_text('<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n' + "".join(f"<url><loc>{SITE}{u}</loc></url>\n" for u in urls) + "</urlset>\n")
    (OUT / "robots.txt").write_text(f"User-agent: *\nDisallow: /staff/\nDisallow: /account/\nAllow: /\nSitemap: {SITE}/sitemap.xml\n")
    (OUT / "CNAME").write_text("crealm.net\n")
    (OUT / ".nojekyll").write_text("")
    print(f"built {len(cls)} changelogs into {OUT}")

if __name__ == "__main__":
    main()
