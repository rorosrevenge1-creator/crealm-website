// Staff changelog (notes stored in Supabase, readable by staff only) and admin role management.
(async () => {
  const { sb, root, esc, md, date, badge } = CR;
  const page = document.body.dataset.page;

  // Small "staff notes" panel on public changelog pages
  if (page === "release") {
    const slot = document.getElementById("staff-notes");
    if (!CR.ready || !slot || !(await CR.session) || !CR.isStaff()) return;
    const { data } = await sb.from("staff_notes").select("title,body").eq("version", slot.dataset.version).order("created_at");
    if (!data?.length) return;
    slot.innerHTML = `<h2>Staff notes <span class="role staff">Staff only</span></h2>` + data.map(n => `<h3>${esc(n.title)}</h3>${md(n.body)}`).join("");
    slot.hidden = false;
    return;
  }

  const box = document.getElementById("app");
  if (!CR.ready) { box.innerHTML = '<div class="note">The staff area opens once accounts are switched on.</div>'; return }
  const me = await CR.session;
  if (!me) { location.replace(root + "login/?next=" + encodeURIComponent(location.pathname)); return }
  if (!CR.isStaff()) { box.innerHTML = '<div class="note"><h3>Staff only</h3><p>This page is only for the CRealm staff team.</p></div>'; return }
  const versions = JSON.parse(document.getElementById("versions").textContent);

  const load = async () => {
    const { data: notes, error } = await sb.from("staff_notes").select("id,version,title,body,updated_at,author:profiles(username)");
    if (error) { box.innerHTML = `<div class="note err">${esc(error.message)}</div>`; return }
    const key = v => v.split(".").map(n => n.padStart(4, "0")).join(".");
    notes.sort((a, b) => key(b.version).localeCompare(key(a.version)) || a.id - b.id);
    let html = `<form id="add" class="form card"><h3>Add a staff note</h3>
      <div class="row2"><label>Version<select name="version">${versions.map(v => `<option>${esc(v)}</option>`).join("")}</select></label>
      <label>Title<input name="title" required maxlength="120"></label></div>
      <label>Notes<textarea name="body" rows="6" required placeholder="Commands, permissions, config keys, install steps. **bold**, \`code\` and - lists work."></textarea></label>
      <p class="formerr" role="status"></p><button class="btn">Add note</button></form>`;
    let last = null;
    for (const n of notes) {
      if (n.version !== last) { html += `<h2 class="series">${esc(n.version)} <a class="vlink" href="${root}changelog/${esc(n.version)}/">public notes</a></h2>`; last = n.version }
      html += `<article class="snote card" data-id="${n.id}"><h3>${esc(n.title)}</h3><div class="ptext" data-raw="${esc(n.body)}">${md(n.body)}</div>
        <div class="tools small"><span class="muted">${n.author ? "by " + esc(n.author.username) + " · " : ""}${date(n.updated_at)}</span><button data-a="edit">Edit</button><button data-a="del" class="danger">Delete</button></div></article>`;
    }
    if (!notes.length) html += '<div class="note">No staff notes yet.</div>';
    if (me.role === "admin") html += `<form id="roles" class="form card" style="margin-top:40px"><h3>Manage roles <span class="role admin">Admin</span></h3>
      <p class="muted">Staff can read this page and moderate the forums. Admins can also change roles. Banned accounts can't post.</p>
      <div class="row2"><label>Username<input name="u" required maxlength="16"></label><label>Role<select name="r"><option>player</option><option>staff</option><option>admin</option><option>banned</option></select></label></div>
      <p class="formerr" role="status"></p><button class="btn">Set role</button><div id="team"></div></form>`;
    box.innerHTML = html;
    if (me.role === "admin") {
      const { data: team } = await sb.from("profiles").select("username,role").in("role", ["staff", "admin", "banned"]).order("role");
      box.querySelector("#team").innerHTML = (team || []).map(t => `<span class="chip">${esc(t.username)} ${badge(t.role)}</span>`).join("");
    }
  };
  const msg = (f, t, ok) => { const m = f.querySelector(".formerr"); m.textContent = t; m.classList.toggle("ok", !!ok) };
  box.addEventListener("submit", async e => {
    e.preventDefault(); const f = e.target;
    if (f.id === "add") {
      const { error } = await sb.from("staff_notes").insert({ version: f.elements.version.value, title: f.elements.title.value.trim(), body: f.elements.body.value.trim() });
      error ? msg(f, error.message) : load();
    }
    if (f.id === "roles") {
      const { error } = await sb.rpc("set_role", { target_username: f.elements.u.value.trim(), new_role: f.elements.r.value });
      error ? msg(f, error.message) : load();
    }
  });
  box.addEventListener("click", async e => {
    const b = e.target.closest("button[data-a]"); if (!b) return;
    const card = b.closest(".snote"), id = card.dataset.id;
    if (b.dataset.a === "del") {
      if (!b.dataset.sure) { b.dataset.sure = 1; b.textContent = "Click again to delete"; return }
      await sb.from("staff_notes").delete().eq("id", id); load();
    }
    if (b.dataset.a === "edit") {
      const t = card.querySelector(".ptext");
      t.innerHTML = `<textarea rows="8">${esc(t.dataset.raw)}</textarea>`; b.dataset.a = "save"; b.textContent = "Save";
    } else if (b.dataset.a === "save") {
      await sb.from("staff_notes").update({ body: card.querySelector("textarea").value.trim(), updated_at: new Date().toISOString() }).eq("id", id); load();
    }
  });
  load();
})();
