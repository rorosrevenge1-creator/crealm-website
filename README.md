# crealm.net website

Static site for the CRealm server: home page, features, the player guide and a page for every release.

## Layout
- `changelogs/<version>.md`: one file per release. Front matter: `version`, `title`, `date`, `tags` (major | minor | fix | withdrawn | staff), `summary`, and an optional `image` (a path under `static/img/`, shown in the release header).
- `content.py`: game facts used on the home page and guide (skills, districts, trials, factions, skins, companions, commands) plus the line icons and logo. Keep it player-facing.
- `static/`: CSS, JS, favicon and images copied as-is.
  - `img/world/`: Hub v6 and trial arena renders (from the 1.12.0 and 1.13.0 previews, sky removed).
  - `img/skins/`: animated 64x64 skin art from resource pack v12. `img/gear/`: Starforged Edge stages.
  - `assets/site.css`: the whole design system. `assets/site.js`: starfield, nav, tabs, counters, order book, filters, guide contents.
- `build.py`: builds every page (home, guide, changelog, forums, login, account, staff, 404) into `docs/`.
- `docs/`: the finished site. This is what GitHub Pages serves.

## Add a release
1. Copy any file in `changelogs/` to `changelogs/<version>.md` and edit it. Keep it player-facing: admin commands, permissions, config and install steps go in the staff notes instead.
2. `pip install markdown && python3 build.py`
3. Commit and push. GitHub Pages republishes `docs/` in a minute or two.

Server address shown on the site: `ADDRESS` at the top of build.py (currently play.crealm.net).

## Hosting (GitHub Pages) and Namecheap DNS
`docs/CNAME` already says crealm.net. In Namecheap: Domain List, Manage, Advanced DNS. Remove the parking records, then add:

| Type | Host | Value |
|---|---|---|
| A | @ | 185.199.108.153 |
| A | @ | 185.199.109.153 |
| A | @ | 185.199.110.153 |
| A | @ | 185.199.111.153 |
| CNAME | www | <github-username>.github.io. |

Then in the repo: Settings, Pages, custom domain crealm.net, and tick Enforce HTTPS once it's offered.

## Accounts, forums and staff notes (Supabase)
- `static/assets/config.js` holds the Supabase project URL and the **publishable** key (safe to be public). Never put the secret key in this repo.
- `supabase/schema.sql` creates profiles, forum categories/threads/posts, staff notes and all row-level security rules. Run it in Supabase > SQL Editor (safe to re-run).
- Roles: `player`, `staff` (sees the staff changelog and staff lounge, moderates the forums), `admin` (also changes roles on /staff/), `banned` (can't post).
- Staff-only changelog notes live in the `staff_notes` table, never in this repo (the repo is public). Add them on https://crealm.net/staff/ while logged in as staff.
- Pages: /login/, /account/, /forums/ (+ /forums/category/?c=slug, /forums/thread/?id=N, /forums/new/?c=slug), /staff/.
