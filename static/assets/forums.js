// Forum pages: index, category, thread and new thread. All user text is escaped (CR.esc / CR.md).
(async () => {
  const { sb, esc, md, ago, badge, head, q, root } = CR;
  const page = document.body.dataset.page;
  if (page === "home") {
    const el = document.getElementById("home-threads");
    if (!el || !CR.ready) return;
    const { data } = await sb.from("threads").select("id,title,created_at,last_post_at,reply_count,pinned,locked,author:profiles(username,role),category:categories(name)").order("last_post_at", { ascending: false }).limit(5);
    if (data?.length) el.innerHTML = data.map(t => `<a class="trow" href="${root}forums/thread/?id=${t.id}">${head(t.author?.username)}<div class="tmain"><strong>${esc(t.title)}</strong><small>by ${esc(t.author?.username)} in ${esc(t.category?.name)}</small></div><div class="tstat"><b>${t.reply_count}</b><small>${t.reply_count === 1 ? "reply" : "replies"}</small></div><div class="tlast"><small>Last post</small>${ago(t.last_post_at)}</div></a>`).join("");
    return;
  }
  const box = document.getElementById("app");
  const say = (msg, cls = "note") => box.innerHTML = `<div class="${cls}">${msg}</div>`;
  const loginLink = `<a href="${root}login/?next=${encodeURIComponent(location.pathname + location.search)}">log in</a>`;
  if (!CR.ready) return say(`<h3>The forums are almost ready</h3><p>They open as soon as the server's account system is switched on. Check back soon!</p>`);
  const me = await CR.session;
  const staff = CR.isStaff();
  const fail = e => say(`Something went wrong: ${esc(e.message || e)}. Try refreshing the page.`, "note err");
  const PER = 25;

  const threadRow = t => `<a class="trow${t.pinned ? " pinned" : ""}" href="${root}forums/thread/?id=${t.id}">
    ${head(t.author?.username)}
    <div class="tmain"><strong>${t.pinned ? '<span class="pin">Pinned</span>' : ""}${t.locked ? '<span class="lock">Locked</span>' : ""}${esc(t.title)}</strong>
    <small>by ${esc(t.author?.username)} ${badge(t.author?.role)}${t.category ? ` in ${esc(t.category.name)}` : ""} · ${ago(t.created_at)}</small></div>
    <div class="tstat"><b>${t.reply_count}</b><small>${t.reply_count === 1 ? "reply" : "replies"}</small></div>
    <div class="tlast"><small>Last post</small>${ago(t.last_post_at)}</div></a>`;

  try {
    if (page === "forums") {
      const [{ data: cats, error: e1 }, { data: recent, error: e2 }] = await Promise.all([
        sb.from("categories").select("id,slug,name,description,staff_only,staff_post_only,threads(count)").order("position"),
        sb.from("threads").select("id,title,pinned,locked,created_at,last_post_at,reply_count,author:profiles(username,role),category:categories(name,slug)").order("last_post_at", { ascending: false }).limit(8)]);
      if (e1 || e2) throw e1 || e2;
      box.innerHTML = `<div class="cats">${cats.map(c => `<a class="cat${c.staff_only ? " staffcat" : ""}" href="${root}forums/category/?c=${esc(c.slug)}">
          <div><h3>${esc(c.name)}${c.staff_only ? ' <span class="role staff">Staff only</span>' : ""}</h3><p>${esc(c.description || "")}</p></div>
          <div class="tstat"><b>${c.threads?.[0]?.count ?? 0}</b><small>threads</small></div></a>`).join("")}</div>
        <h2 class="sub">Recent threads</h2>
        <div class="tlist">${recent.length ? recent.map(threadRow).join("") : '<div class="note">No threads yet. Be the first to post!</div>'}</div>`;
    }

    if (page === "category") {
      const p = Math.max(1, parseInt(q("p") || "1", 10));
      const { data: cat, error } = await sb.from("categories").select("*").eq("slug", q("c") || "").maybeSingle();
      if (error) throw error;
      if (!cat) return say("This category doesn't exist, or you need to be staff to see it.");
      document.title = `${cat.name} · CRealm forums`;
      document.getElementById("crumb").textContent = cat.name;
      const { data: threads, count, error: e2 } = await sb.from("threads")
        .select("id,title,pinned,locked,created_at,last_post_at,reply_count,author:profiles(username,role)", { count: "exact" })
        .eq("category_id", cat.id).order("pinned", { ascending: false }).order("last_post_at", { ascending: false })
        .range((p - 1) * PER, p * PER - 1);
      if (e2) throw e2;
      const canPost = me && me.role !== "banned" && (!cat.staff_post_only || staff);
      const pages = Math.max(1, Math.ceil((count || 0) / PER));
      box.innerHTML = `<div class="bar"><div><h1>${esc(cat.name)}</h1><p class="lead">${esc(cat.description || "")}</p></div>
        ${canPost ? `<a class="btn" href="${root}forums/new/?c=${esc(cat.slug)}">New thread</a>` : !me ? `<p class="muted">Please ${loginLink} to post.</p>` : cat.staff_post_only ? '<p class="muted">Only staff can start threads here.</p>' : ""}</div>
        <div class="tlist">${threads.length ? threads.map(threadRow).join("") : '<div class="note">No threads here yet.</div>'}</div>
        ${pages > 1 ? `<nav class="pages">${Array.from({ length: pages }, (_, i) => `<a href="?c=${esc(cat.slug)}&p=${i + 1}"${i + 1 === p ? ' aria-current="page"' : ""}>${i + 1}</a>`).join("")}</nav>` : ""}`;
    }

    if (page === "new") {
      const { data: cat } = await sb.from("categories").select("*").eq("slug", q("c") || "").maybeSingle();
      if (!cat) return say("This category doesn't exist.");
      if (!me) return say(`Please ${loginLink} to start a thread.`);
      if (me.role === "banned") return say("Your account can't post right now.");
      document.getElementById("crumb").innerHTML = `<a href="${root}forums/category/?c=${esc(cat.slug)}">${esc(cat.name)}</a>`;
      box.innerHTML = `<h1>New thread in ${esc(cat.name)}</h1>
        <form id="f" class="form"><label>Title<input id="title" required minlength="3" maxlength="120" autocomplete="off"></label>
        <label>Message<textarea id="body" required maxlength="10000" rows="10" placeholder="Write your post. **bold**, \`code\` and - lists work."></textarea></label>
        <p class="formerr" id="err" role="alert"></p><button class="btn" id="go">Post thread</button></form>`;
      document.getElementById("f").addEventListener("submit", async ev => {
        ev.preventDefault(); const go = document.getElementById("go"); go.disabled = true;
        const err = document.getElementById("err"); err.textContent = "";
        const { data: t, error } = await sb.from("threads").insert({ category_id: cat.id, title: document.getElementById("title").value.trim() }).select("id").single();
        if (error) { err.textContent = error.message; go.disabled = false; return }
        const { error: e2 } = await sb.from("posts").insert({ thread_id: t.id, body: document.getElementById("body").value.trim() });
        if (e2) { await sb.from("threads").delete().eq("id", t.id); err.textContent = e2.message; go.disabled = false; return }
        location.href = `${root}forums/thread/?id=${t.id}`;
      });
    }

    if (page === "thread") {
      const id = parseInt(q("id") || "0", 10);
      const { data: t, error } = await sb.from("threads").select("*,author:profiles(username,role),category:categories(name,slug)").eq("id", id).maybeSingle();
      if (error) throw error;
      if (!t) return say("This thread doesn't exist, or it was removed.");
      document.title = `${t.title} · CRealm forums`;
      document.getElementById("crumb").innerHTML = `<a href="${root}forums/category/?c=${esc(t.category.slug)}">${esc(t.category.name)}</a>`;
      const { data: posts, error: e2 } = await sb.from("posts").select("id,body,created_at,edited_at,author_id,author:profiles(username,role,mc_name)").eq("thread_id", id).order("created_at").limit(500);
      if (e2) throw e2;
      const mine = p => me && p.author_id === me.id;
      box.innerHTML = `<div class="bar"><h1>${t.pinned ? '<span class="pin">Pinned</span>' : ""}${t.locked ? '<span class="lock">Locked</span>' : ""}${esc(t.title)}</h1>
        ${staff ? `<div class="tools"><button data-a="pin">${t.pinned ? "Unpin" : "Pin"}</button><button data-a="lock">${t.locked ? "Unlock" : "Lock"}</button><button data-a="delthread" class="danger">Delete thread</button></div>` : ""}</div>
        <div class="posts">${posts.map((p, i) => `<article class="post" id="p${p.id}">
          <aside>${head(p.author?.mc_name || p.author?.username)}<strong>${esc(p.author?.username)}</strong>${badge(p.author?.role)}</aside>
          <div class="pbody"><div class="pmeta"><span>${CR.date(p.created_at)} · ${ago(p.created_at)}${p.edited_at ? " · edited" : ""}</span><span>#${i + 1}</span></div>
          <div class="ptext" data-raw="${esc(p.body)}">${md(p.body)}</div>
          ${mine(p) || staff ? `<div class="tools small">${mine(p) ? `<button data-a="edit" data-id="${p.id}">Edit</button>` : ""}${i > 0 ? `<button data-a="delpost" data-id="${p.id}" class="danger">Delete</button>` : ""}</div>` : ""}</div></article>`).join("")}</div>
        ${t.locked && !staff ? '<div class="note">This thread is locked.</div>' : me ? (me.role === "banned" ? '<div class="note">Your account can\'t post right now.</div>' : `<form id="reply" class="form"><label>Reply<textarea id="rbody" required maxlength="10000" rows="5"></textarea></label><p class="formerr" id="err" role="alert"></p><button class="btn">Post reply</button></form>`) : `<div class="note">Please ${loginLink} to reply.</div>`}`;
      box.addEventListener("click", async ev => {
        const b = ev.target.closest("button[data-a]"); if (!b) return;
        const a = b.dataset.a, pid = b.dataset.id;
        if (a === "pin" || a === "lock") { const { error } = await sb.from("threads").update(a === "pin" ? { pinned: !t.pinned } : { locked: !t.locked }).eq("id", t.id); if (error) return alert(error.message); location.reload() }
        if (a === "delthread" && b.dataset.sure) { const { error } = await sb.from("threads").delete().eq("id", t.id); if (error) return alert(error.message); location.href = `${root}forums/category/?c=${t.category.slug}` }
        if (a === "delpost" && b.dataset.sure) { const { error } = await sb.from("posts").delete().eq("id", pid); if (error) return alert(error.message); location.reload() }
        if ((a === "delthread" || a === "delpost") && !b.dataset.sure) { b.dataset.sure = 1; b.textContent = "Click again to delete"; return }
        if (a === "edit") {
          const el = document.querySelector(`#p${pid} .ptext`);
          el.innerHTML = `<textarea rows="6" maxlength="10000">${esc(el.dataset.raw)}</textarea><div class="tools small"><button data-a="save" data-id="${pid}">Save</button></div>`;
        }
        if (a === "save") {
          const v = document.querySelector(`#p${pid} textarea`).value.trim();
          const { error } = await sb.from("posts").update({ body: v }).eq("id", pid); if (error) return alert(error.message); location.reload();
        }
      });
      document.getElementById("reply")?.addEventListener("submit", async ev => {
        ev.preventDefault(); const btn = ev.target.querySelector("button"); btn.disabled = true;
        const { error } = await sb.from("posts").insert({ thread_id: t.id, body: document.getElementById("rbody").value.trim() });
        if (error) { document.getElementById("err").textContent = error.message; btn.disabled = false; return }
        location.reload();
      });
    }
  } catch (e) { fail(e) }
})();
