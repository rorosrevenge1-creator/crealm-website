// Shared login state, nav account link and helpers for crealm.net.
(() => {
  const cfg = window.CREALM_CONFIG || {};
  const root = document.body.dataset.root || "/";
  const ready = !!(cfg.supabaseUrl && cfg.supabaseKey && window.supabase);
  const sb = ready ? window.supabase.createClient(cfg.supabaseUrl, cfg.supabaseKey) : null;

  const esc = s => String(s ?? "").replace(/[&<>"']/g, c => ({ "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;", "'": "&#39;" }[c]));
  // Safe mini markdown: text is escaped first, then **bold**, `code`, links and "- " lists.
  const inline = s => esc(s)
    .replace(/`([^`]+)`/g, "<code>$1</code>")
    .replace(/\*\*([^*]+)\*\*/g, "<strong>$1</strong>")
    .replace(/(https?:\/\/[^\s<]+[^\s<.,)])/g, '<a href="$1" rel="nofollow noopener" target="_blank">$1</a>');
  const md = text => {
    let html = "", depth = 0, para = [];
    const setDepth = d => { while (depth < d) { html += "<ul>"; depth++ } while (depth > d) { html += "</ul>"; depth-- } };
    const flush = () => { if (para.length) { html += "<p>" + para.map(inline).join("<br>") + "</p>"; para = [] } };
    for (const line of String(text ?? "").replace(/\r/g, "").split("\n")) {
      const m = line.match(/^(\s*)[-*] (.*)$/);
      if (m) { flush(); setDepth(m[1].length >= 2 ? 2 : 1); html += "<li>" + inline(m[2]) + "</li>" }
      else if (!line.trim()) { flush(); setDepth(0) }
      else { setDepth(0); para.push(line) }
    }
    flush(); setDepth(0); return html;
  };
  const ago = iso => {
    const s = (Date.now() - new Date(iso)) / 1000;
    if (s < 60) return "just now";
    for (const [n, u] of [[86400 * 365, "year"], [86400 * 30, "month"], [86400 * 7, "week"], [86400, "day"], [3600, "hour"], [60, "minute"]])
      if (s >= n) { const k = Math.floor(s / n); return `${k} ${u}${k > 1 ? "s" : ""} ago` }
  };
  const date = iso => new Date(iso).toLocaleDateString(undefined, { year: "numeric", month: "short", day: "numeric" });
  const badge = role => role === "admin" ? '<span class="role admin">Admin</span>' : role === "staff" ? '<span class="role staff">Staff</span>' : role === "banned" ? '<span class="role banned">Banned</span>' : "";
  const head = name => `<img class="mchead" src="https://mc-heads.net/avatar/${encodeURIComponent(name || "MHF_Steve")}/40" alt="" width="40" height="40" loading="lazy" onerror="this.style.visibility='hidden'">`;
  const q = k => new URLSearchParams(location.search).get(k);

  let me = null;
  const session = (async () => {
    if (!sb) return null;
    const { data } = await sb.auth.getSession();
    const user = data.session?.user;
    if (!user) return null;
    const { data: p } = await sb.from("profiles").select("id,username,role,mc_name,bio,created_at").eq("id", user.id).maybeSingle();
    me = p ? { ...p, email: user.email } : { id: user.id, email: user.email, username: user.user_metadata?.username || "player", role: "player" };
    return me;
  })();

  session.then(m => {
    const a = document.querySelector(".acct");
    if (!a) return;
    if (m) { a.textContent = m.username; a.href = root + "account/"; a.classList.add("in") }
    if (m && (m.role === "staff" || m.role === "admin")) document.querySelectorAll(".staff-link").forEach(l => l.hidden = false);
  });

  window.CR = { sb, ready, root, esc, md, ago, date, badge, head, q, session, get me() { return me }, isStaff: () => !!me && (me.role === "staff" || me.role === "admin") };
})();
