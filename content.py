"""Game facts and artwork used by build.py. Keep this player-facing: no admin commands or config."""

# ---------- line icons (24x24, stroke) ----------
_I = {
 "island": '<path d="M3.5 11h17l-4.5 4.6-2.2.6L12 20l-1.8-3.8-2.2-.6z"/><path d="M12 11V5.5"/><path d="M8.8 7.6 12 4.5l3.2 3.1"/>',
 "skills": '<path d="M3 20.5h18"/><rect x="5" y="12" width="3" height="8.5" rx="1"/><rect x="10.5" y="8" width="3" height="12.5" rx="1"/><rect x="16" y="4" width="3" height="16.5" rx="1"/>',
 "sword": '<path d="M20.5 3.5 20 8l-8.6 8.6-4-4L16 4z"/><path d="m6 13.5 4.5 4.5M5 19l2.5-2.5M4 20l1 0"/>',
 "shield": '<path d="M12 3 5 6v5.2c0 4.4 3 8 7 9.8 4-1.8 7-5.4 7-9.8V6z"/><path d="m9 12 2 2 4-4.5"/>',
 "spark": '<path d="M12 2.5v4M12 17.5v4M2.5 12h4M17.5 12h4"/><path d="m12 7.5 1.7 2.8 2.8 1.7-2.8 1.7-1.7 2.8-1.7-2.8L7.5 12l2.8-1.7z"/>',
 "swap": '<path d="M4 8h14l-3.5-3.5M20 16H6l3.5 3.5"/>',
 "orb": '<circle cx="12" cy="10.5" r="6"/><path d="M9.6 9.5h.01M14.4 9.5h.01"/><path d="M8 20.5c1.1-1.5 2.4-2.1 4-2.1s2.9.6 4 2.1"/>',
 "gem": '<path d="M6.5 3.5h11L21 9l-9 11.5L3 9z"/><path d="M3 9h18M9.5 3.5 12 20.5l2.5-17"/>',
 "trophy": '<path d="M8 4h8v5.5a4 4 0 0 1-8 0z"/><path d="M8 6H5a3 3 0 0 0 3 4M16 6h3a3 3 0 0 1-3 4M12 13.5V17M8.5 20.5h7M10 17h4"/>',
 "target": '<circle cx="12" cy="12" r="8"/><circle cx="12" cy="12" r="3.5"/><path d="M12 2v3M12 19v3M2 12h3M19 12h3"/>',
 "coin": '<circle cx="12" cy="12" r="8.5"/><path d="M12 7.5v9M14.6 9.6c-.4-.8-1.4-1.2-2.6-1.2-1.5 0-2.6.7-2.6 1.7 0 2.4 5.4 1.2 5.4 3.8 0 1-1.1 1.8-2.8 1.8-1.3 0-2.3-.5-2.8-1.3"/>',
 "compass": '<circle cx="12" cy="12" r="9"/><path d="m15.5 8.5-2 5-5 2 2-5z"/>',
 "book": '<path d="M4 5.5A2.5 2.5 0 0 1 6.5 3H20v15H6.5A2.5 2.5 0 0 0 4 20.5z"/><path d="M4 20.5v-15M8 7.5h8"/>',
 "chat": '<path d="M4 5h16v11H9.5L4 20z"/><path d="M8 9h8M8 12.2h5"/>',
 "copy": '<rect x="8.5" y="8.5" width="11.5" height="11.5" rx="2"/><path d="M15.5 8.5V5a1 1 0 0 0-1-1H5a1 1 0 0 0-1 1v9.5a1 1 0 0 0 1 1h3.5"/>',
 "arrow": '<path d="M5 12h14M13 6l6 6-6 6"/>',
 "search": '<circle cx="11" cy="11" r="6.5"/><path d="m20 20-4.2-4.2"/>',
 "reactor": '<circle cx="12" cy="12" r="3"/><path d="M12 3v3M12 18v3M3 12h3M18 12h3M5.6 5.6l2.1 2.1M16.3 16.3l2.1 2.1M5.6 18.4l2.1-2.1M16.3 7.7l2.1-2.1"/>',
 "flask": '<path d="M9 3h6M10 3v6.2l-5.2 8.9A2 2 0 0 0 6.5 21h11a2 2 0 0 0 1.7-2.9L14 9.2V3"/><path d="M7.4 15h9.2"/>',
 "user": '<circle cx="12" cy="8" r="4"/><path d="M4 21c1.5-4 4.5-6 8-6s6.5 2 8 6"/>',
 "terminal": '<rect x="3" y="4" width="18" height="16" rx="2.5"/><path d="m7 9.5 3 2.5-3 2.5M12.5 15h4.5"/>',
 "crown": '<path d="m3 8 4.5 4L12 5l4.5 7L21 8l-2 11H5z"/>',
 "clock": '<circle cx="12" cy="12" r="9"/><path d="M12 7v5l3.5 2"/>',
 "map": '<path d="m3 6 6-2.5 6 2.5 6-2.5v14.5L15 20.5 9 18l-6 2.5z"/><path d="M9 3.5V18M15 6v14.5"/>',
 "bolt": '<path d="M13 2.5 4.5 13.5H11l-1 8 8.5-11H12z"/>',
 "menu": '<path d="M4 7h16M4 12h16M4 17h16"/>',
}
def ico(name, cls=""):
    c = f' class="{cls}"' if cls else ""
    return f'<svg{c} viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.6" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true">{_I[name]}</svg>'

LOGO = ('<svg viewBox="0 0 32 32" aria-hidden="true"><defs><linearGradient id="lg{n}" x1="0" y1="0" x2="1" y2="1">'
        '<stop offset="0" stop-color="#55e6ff"/><stop offset=".55" stop-color="#8f7bff"/><stop offset="1" stop-color="#ff6fc4"/></linearGradient></defs>'
        '<path d="M16 3.2 24.6 13.6 16 28.8 7.4 13.6Z" fill="rgba(85,230,255,.08)" stroke="url(#lg{n})" stroke-width="1.7" stroke-linejoin="round"/>'
        '<path d="M7.4 13.6h17.2M16 3.2l-3.4 10.4L16 28.8l3.4-15.2Z" fill="none" stroke="url(#lg{n})" stroke-width="1.1" stroke-linejoin="round" opacity=".75"/>'
        '<ellipse cx="16" cy="16.4" rx="14.2" ry="4.1" fill="none" stroke="url(#lg{n})" stroke-width="1.2" transform="rotate(-16 16 16.4)"/>'
        '<circle cx="28.4" cy="12.4" r="1.5" fill="#ffd478"/></svg>')

# ---------- core facts ----------
SKILLS = [
 ("Mining", "var(--sky)", "Ores and gems in the Crystal Quarry and the Deep Mine."),
 ("Foraging", "var(--mint)", "Logs in Lumen Grove."),
 ("Farming", "var(--gold)", "Wheat, carrots, potatoes and beetroot in Verdant Field."),
 ("Combat", "var(--rose)", "Trials, invasions and event fights."),
 ("Fishing", "var(--cyan)", "Cod, salmon and rare catches in the Tidal Basin."),
 ("Crafting", "var(--violet)", "Forging gear at the Gear Forge."),
 ("Defense", "var(--pink)", "Holding off Island Invasions."),
 ("Excavation", "var(--amber)", "Digging for buried artifacts at the Dig Site."),
]

FEATURES = [
 # (class, width, icon, color, title, text, commands)
 ("island", "w7", "island", "var(--mint)", "Your own floating island",
  "Start on a protected island and grow it with your crew. Fuel the Nexus Reactor for faster generators and more XP, and research upgrades across five trees.",
  ["/is create", "/reactor", "/research"]),
 ("skills", "w5", "skills", "var(--gold)", "Eight skills, one Realm Level",
  "Every block, crop, catch and kill trains a skill. Together they make your Realm Level, which unlocks gear, research and Ascension.",
  ["/skills", "/ascension"]),
 ("gear", "", "sword", "var(--cyan)", "Gear that evolves",
  "Forge unbreakable gear, level it into relics, socket augment cores and master each piece from Initiated to Perfected.",
  ["/forge", "/relics", "/mastery"]),
 ("inv", "", "shield", "var(--rose)", "Island Invasions",
  "Four factions land on your island and march on your reactor. Hold the line with your crew, Guard Bots and laser-firing Arc Bots.",
  ["/invasion", "/armory"]),
 ("events", "", "spark", "var(--violet)", "Celestial Events",
  "Server-wide events rotate through the hub. The top three players earn Aether Shards.",
  ["/event", "/weekly"]),
 ("bazaar", "w5", "swap", "var(--amber)", "A real, player-run economy",
  "The Bazaar runs on buy orders and sell offers for every gatherable resource. Flip the spread, or list gear on the Auction House.",
  ["/bazaar", "/auction"]),
 ("pets", "w3", "orb", "var(--sky)", "Companions",
  "Mini mobs float beside you and give passive bonuses.",
  ["/companions"]),
 ("skins", "", "gem", "var(--pink)", "59 animated skins",
  "Seven collections of original 64x64 art, with 3D tools, 3D helmets and wings.",
  ["/transmog"]),
]

DISTRICTS = [
 # key, image, color, name, kicker, text, specs[(label, value)], highlights
 ("hub", "hub", "var(--cyan)", "Realm Hub v6", "Overview",
  "One round island city, about 560 blocks across, with every district a short walk from spawn. Use /hub to come back and /travel to go anywhere.",
  [("Diameter", "~560<small> blocks</small>"), ("Resource nodes", "6,076"), ("Gathering zones", "5"), ("Spawn", "Atrium")],
  ["Personal resource nodes", "Beach, palms and boats", "Hot-air balloons and airships", "Ring roads and avenues"]),
 ("atrium", "plaza", "var(--pink)", "The Atrium", "Spawn plaza",
  "Everyone spawns in front of the tiered fountain. The NPCs here open the Realm Guide, Supply Exchange, Gear Forge, Trial Gate and Bazaar.",
  [("Role", "Spawn"), ("NPCs", "5"), ("Gardens", "4 cherry"), ("Centrepiece", "Realm Crown")],
  ["Tiered fountain with jets", "Underwater lights", "Mosaic floor", "Grand arches"]),
 ("city", "city", "var(--violet)", "Realm City", "The city ring",
  "Eight landmark halls with interiors and rooftop features, plus office towers, apartments, a hotel with a rooftop pool, shop rows, townhouses and parks.",
  [("Landmark halls", "8"), ("Streets", "Ring + avenues"), ("Hotel", "Rooftop pool"), ("Countryside", "Cottages")],
  ["Forge, Shop, Trials, Cafe", "Bank, Toys, Guide, Pets", "Bus stops and traffic lights", "Construction site with a crane"]),
 ("quarry", "quarry", "var(--sky)", "Crystal Quarry", "Mining district",
  "Four terraces of ore around a deep pit with a lift tower and crystal spires. Under it all, the Deep Mine runs tunnels with ore veins in the walls.",
  [("Skill", "Mining"), ("Ore nodes", "1,049"), ("Deep Mine ores", "336"), ("Terraces", "4")],
  ["Lift tower and headframes", "Crystal spires", "Workshop", "Deep Mine tunnels"]),
 ("grove", "grove", "var(--mint)", "Lumen Grove", "Foraging district",
  "A dense mixed forest around a giant tree with two treehouse decks and a spiral stair. Every log node is a three-log trunk.",
  [("Skill", "Foraging"), ("Log nodes", "642"), ("Giant tree", "2 decks"), ("Pond", "With jetty")],
  ["Treehouses", "Mushroom houses", "Lodge", "Campfire circle"]),
 ("field", "field", "var(--gold)", "Verdant Field", "Farming district",
  "Eight fenced plots of wheat, carrots, potatoes and beetroot around a market square with a well.",
  [("Skill", "Farming"), ("Crop nodes", "4,108"), ("Plots", "8"), ("Windmills", "Yes")],
  ["Barn and farmhouse", "Silos and greenhouse", "Water tower", "Scarecrows"]),
 ("tidal", "tidal", "var(--cyan)", "Tidal Basin", "Fishing district",
  "A lagoon 80 blocks across with eight fishing piers, a lighthouse and a fish market on the shore.",
  [("Skill", "Fishing"), ("Lagoon", "80<small> across</small>"), ("Piers", "8"), ("Lighthouse", "Yes")],
  ["Sailboat and rowboats", "Boathouse", "Fish market", "Beach huts"]),
 ("dig", "dig", "var(--amber)", "Dig Site", "Excavation",
  "Four levels deep, with a fossil in the dirt. Dig for resources and buried artifacts.",
  [("Skill", "Excavation"), ("Dig nodes", "277"), ("Levels", "4"), ("Finds", "Artifacts")],
  ["Fossil", "Tents", "Scaffolding", "Crane"]),
 ("landing", "landing", "var(--purple)", "Celestial Landing", "Event arena",
  "A rune floor ringed by obsidian spires under a floating halo. Meteorfall, Verdant Nova and the Void Incursion play out here.",
  [("Use", "Events"), ("Events", "3"), ("Rewards", "Aether"), ("Top", "3 players")],
  ["Rune floor", "Obsidian spires", "Floating halo"]),
 ("peak", "peak", "var(--ice)", "Skyfall Peak", "Landmark",
  "A spiral trail climbs past a waterfall to an observatory on the summit, with the whole hub below you.",
  [("Type", "Landmark"), ("Trail", "Spiral"), ("Summit", "Observatory"), ("Water", "Waterfall")],
  ["Best view of the hub"]),
 ("funfair", "funfair", "var(--pink)", "Funfair", "Landmark",
  "A ferris wheel, a roller coaster, a carousel, a drop tower and food stalls on a checkered plaza.",
  [("Type", "Landmark"), ("Rides", "4"), ("Stalls", "Yes"), ("Wheel", "Ferris")],
  ["Roller coaster", "Carousel", "Drop tower"]),
 ("stadium", "stadium", "var(--rose)", "Realm Stadium", "Landmark",
  "Roofed stands with walk-in tunnels, floodlights and a big scoreboard.",
  [("Type", "Landmark"), ("Stands", "Roofed"), ("Lights", "Floodlit"), ("Board", "Scoreboard")],
  ["Walk-in tunnels"]),
]

HUB_PINS = [  # label, sub, x%, y%, color, delay
 ("Realm City", "Atrium spawn", 48, 45, "var(--violet)", "0s"),
 ("Lumen Grove", "Foraging", 26, 27, "var(--mint)", ".4s"),
 ("Tidal Basin", "Fishing", 72, 29, "var(--cyan)", ".8s"),
 ("Crystal Quarry", "Mining", 70, 69, "var(--sky)", "1.2s"),
 ("Verdant Field", "Farming", 27, 69, "var(--gold)", "1.6s"),
 ("Funfair", "Landmark", 50, 21, "var(--pink)", "2s"),
 ("Celestial Landing", "Events", 50, 76, "var(--purple)", "2.4s"),
]

TRIALS = [
 # numeral, color, arena, boss, size, waves, time, unlock, hp, coins, flux, xp, first
 ("I", "var(--cyan)", "The Cinder Ring", "Null Sentinel", "41", "3 + boss", "8 min", "Open", 1, "250", "3", "100", "+5 Flux"),
 ("II", "var(--mint)", "The Sunken Vault", "Tide Warden", "55", "4 + boss", "10 min", "Combat 10", 1.6, "600", "6", "200", "+10 Flux"),
 ("III", "var(--ember)", "The Ember Foundry", "Forge Tyrant", "69", "5 + boss", "12 min", "Combat 20", 2.5, "1,200", "10", "350", "+15 Flux"),
 ("IV", "var(--ice)", "The Frost Spire", "Rime Colossus", "85", "5 + boss", "14 min", "Combat 30", 4, "2,500", "16", "550", "+25 Flux, 2 Aether"),
 ("V", "var(--violet)", "The Void Crown", "The Hollow King", "101", "6 + boss", "16 min", "Combat 40", 6, "5,000", "25", "800", "+40 Flux, 5 Aether"),
]

FACTIONS = [
 ("Void Legion", "#bea1ff", "Teleporting thralls, void archers and void knights. They blink next to distant defenders."),
 ("Infernal Order", "#ff788d", "Fire-based enemies that leave burning zones under defenders."),
 ("Mechanical Swarm", "#ffd478", "Armored constructs and fast runners. Every invader has +6 armor."),
 ("Crystal Corruption", "#55e6ff", "Shielded enemies and crystal guardians that strengthen their allies."),
]
TIERS = [("Breach", "#65e6ad", "Tier 1"), ("Incursion", "#55b8ff", "Tier 2"), ("Assault", "#be78ff", "Tier 3"), ("Cataclysm", "#ffaa00", "Tier 4"), ("Extinction", "#ff55cc", "Tier 5")]

RARITIES = [("Common", "#b0b0b0"), ("Uncommon", "#65e6ad"), ("Rare", "#55b8ff"), ("Epic", "#be78ff"), ("Legendary", "#ffaa00"), ("Mythic", "#ff55cc"), ("Celestial", "#55e6ff")]
ASCENSION = [("Initiate", 30, "#65e6ad"), ("Vanguard", 60, "#55b8ff"), ("Paragon", 90, "#be78ff"), ("Transcendent", 120, "#ffaa00"), ("Celestial", 150, "#55e6ff")]
EVOLUTION = [("s1", "Relic 1", "Stage 1"), ("s2", "Relic 5", "Stage 2"), ("s3", "Relic 10", "Stage 3"), ("master", "Master", "Mastery"), ("perfected", "Perfected", "Mastery")]

SCORE = [("Skills", 20000), ("Trials and Combat", 20000), ("Research", 15000), ("Island Challenges", 10000), ("Nexus Reactor", 10000),
         ("Equipment", 10000), ("Island Value", 5000), ("Collections and Artifacts", 5000), ("Island Upgrades", 3000), ("Events", 2000)]

COLLECTIONS = [
 # key, name, color, theme, helmet line, effect
 ("astral", "Astral Monarch", "#9d8cff", "Star guards and deep-space blues.", "A star crown and a tilted halo with orbiting stars.", "Twinkling stars"),
 ("cybernetic", "Nexus Sentinel", "#55b8ff", "Hex circuitry and steel.", "A glowing scanning visor, ear modules and antenna fins.", "Traveling circuit pulses"),
 ("solar", "Solar Ascendant", "#ffd478", "Sun discs in ivory and gold.", "A sun diadem and a large sun-ray halo.", "Sparkles"),
 ("voidbound", "Void Sovereign", "#be78ff", "Void eyes and jagged edges.", "Curling horns with glowing tips, crown spikes and pulsing eye slits.", "Glowing void cracks"),
 ("glacial", "Cryogenic Warden", "#9fd8ff", "Ice shards and frost.", "A crown of ice crystals with traveling glints.", "Frost glints"),
 ("emberforged", "Emberforged", "#ff8a4c", "A reaper scythe and lava-cracked iron.", "Bull horns and an animated flame crest.", "Flowing lava seams"),
 ("dawnseraph", "Dawnseraph", "#ffc04a", "Sun-gold, ivory and crimson, inspired by the rising sun.", "A radiant sun-crest helmet, plus feathered wings on your back.", "Wings that turn with you"),
]
SKIN_ITEMS = ["sword", "pickaxe", "axe", "hoe", "rod", "helmet", "chestplate", "leggings", "boots"]
DAWN_ITEMS = ["sword", "helmet", "chestplate", "leggings", "boots"]

CURRENCIES = [
 ("Coins", "var(--gold)", "Everyday money from selling, contracts, trials and events. Keep savings in /bank."),
 ("Flux", "var(--violet)", "The progression currency for forging, research and defense robots."),
 ("Aether Shards", "var(--cyan)", "Rare. From top-3 event and championship finishes, high-tier invasions, Trials IV and V, and rare node drops."),
 ("Invasion Shards", "var(--pink)", "Earned by defending your island. Spend them in the /armory."),
]

EVENTS = [("Meteorfall", "Mine meteor cores", "var(--amber)"), ("Verdant Nova", "Gather crops and logs", "var(--mint)"), ("Void Incursion", "Fight at the Landing", "var(--violet)")]

def _pet(body, eye):
    return (f'<svg viewBox="0 0 16 16" shape-rendering="crispEdges" aria-hidden="true">{body}'
            f'<rect x="5" y="6" width="2" height="2" fill="{eye}"/><rect x="9" y="6" width="2" height="2" fill="{eye}"/></svg>')
PETS = [
 ("Data Sprite", "+10% all skill XP", "250 coins", _pet('<rect x="4" y="3" width="8" height="8" fill="#55c8ff"/><rect x="1" y="5" width="3" height="4" fill="#bfe9ff"/><rect x="12" y="5" width="3" height="4" fill="#bfe9ff"/>', "#14213a")),
 ("Prism Golem", "15% chance of extra ore", "500 coins", _pet('<rect x="4" y="2" width="8" height="12" fill="#c9cfd6"/><rect x="2" y="7" width="2" height="6" fill="#a9b0b8"/><rect x="12" y="7" width="2" height="6" fill="#a9b0b8"/><rect x="7" y="9" width="2" height="2" fill="#b07de0"/>', "#d0306a")),
 ("Ember Wisp", "+10% trial damage", "750 coins", _pet('<rect x="4" y="3" width="8" height="7" fill="#ffc23a"/><rect x="3" y="11" width="2" height="3" fill="#ff8a1c"/><rect x="7" y="11" width="2" height="4" fill="#ff8a1c"/><rect x="11" y="11" width="2" height="3" fill="#ff8a1c"/>', "#3a1d00")),
 ("Aegis Drone", "+10% trial resistance", "1,000 coins", _pet('<rect x="4" y="4" width="8" height="8" fill="#9fd8ff"/><rect x="2" y="2" width="12" height="2" fill="#e8f6ff"/><rect x="6" y="12" width="4" height="2" fill="#7ab6e0"/>', "#14213a")),
 ("Mini Wither", "+12% damage, +5% XP", "150 Aether Shards", _pet('<rect x="4" y="3" width="8" height="7" fill="#2a2a2e"/><rect x="0" y="4" width="4" height="4" fill="#3a3a40"/><rect x="12" y="4" width="4" height="4" fill="#3a3a40"/><rect x="6" y="10" width="4" height="5" fill="#2a2a2e"/>', "#7ff0ff")),
 ("Mini Bee", "+8% skill XP", "100 Aether Shards", _pet('<rect x="3" y="5" width="10" height="7" fill="#ffd24a"/><rect x="6" y="5" width="2" height="7" fill="#3a2a10"/><rect x="10" y="5" width="2" height="7" fill="#3a2a10"/><rect x="5" y="2" width="6" height="3" fill="#e6f6ff"/>', "#14213a")),
 ("Mini Panda", "+10% XP, +10% damage, +5% resistance", "250 Aether Shards", _pet('<rect x="3" y="3" width="10" height="10" fill="#f4f4f4"/><rect x="2" y="2" width="3" height="3" fill="#222"/><rect x="11" y="2" width="3" height="3" fill="#222"/><rect x="4" y="5" width="4" height="4" fill="#222"/><rect x="8" y="5" width="4" height="4" fill="#222"/><rect x="7" y="10" width="2" height="1" fill="#222"/>', "#fff")),
]

RANKS = [("STARDUST", "#8e9bb5"), ("METEOR", "#ff9a3c"), ("COMET", "#2bb8d6"), ("NOVA", "#d9a400"), ("SUPERNOVA", "#e0459f")]

COMMANDS = [
 ("/menu", "Command Center with every feature"), ("/guide", "In-game field guide"), ("/is create · /is", "Create your island or go home"),
 ("/is invite · accept · kick · leave", "Manage your crew"), ("/is public · visit <name>", "Open your island or visit others"),
 ("/is top", "Island Power Score leaderboard"), ("/hub", "Return to the Atrium"), ("/travel", "Teleport to a district"),
 ("/skills", "Skill levels and training tips"), ("/collections", "Claim collection milestones"), ("/forge · /relics", "Craft gear and evolve relics"),
 ("/mastery", "Item Mastery progress and rewards"), ("/augments · /artifacts", "Socket cores and appraise finds"), ("/generators", "Manage resource generators"),
 ("/reactor · /research", "Island reactor and research trees"), ("/companions", "Equip a companion"), ("/transmog", "Gear skins and your wardrobe"),
 ("/contracts", "Daily tasks"), ("/trial · /trial <1-5>", "The Hollow Circuit trials"), ("/event", "Celestial Events"),
 ("/invasion · /armory", "Island defense and invasion gear"), ("/weekly · /leaderboard", "Championships and rankings"),
 ("/stats · /ascension", "Your stats and permanent progression"), ("/bazaar", "Buy orders and sell offers"),
 ("/shop · /auction · /bank", "NPC shop, auction house, bank"), ("/rank", "Preview every rank"),
]
