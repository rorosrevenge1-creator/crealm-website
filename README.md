# crealm.net website

Static site for the CRealm server: home page, features, the player guide and a page for every release.

## Layout
- `changelogs/<version>.md`: one file per release (front matter: version, title, date, tags = major | minor | fix | withdrawn, summary).
- `static/`: CSS, JS, favicon and images copied as-is (`img/gear/` comes from resource pack v8, the renders are the hub previews with the sky removed).
- `build.py`: builds everything into `docs/`. `guide/index.html` is the player guide source; the build adds the site bar and swaps in the transparent renders.
- `docs/`: the finished site. This is what gets hosted.

## Add a release
1. Copy any file in `changelogs/` to `changelogs/1.8.2.md` and edit it.
2. `pip install markdown && python3 build.py`
3. Upload `docs/` again.

Server address shown on the site: `ADDRESS` at the top of build.py (currently play.crealm.net).

## Hosting (GitHub Pages) and Namecheap DNS
`dist/CNAME` already says crealm.net. In Namecheap: Domain List, Manage, Advanced DNS. Remove the parking records, then add:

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
