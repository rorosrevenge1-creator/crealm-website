// Account page: profile, Minecraft name, password, sign out.
(async () => {
  const { sb, root, esc, badge, head, date, q } = CR;
  const box = document.getElementById("app");
  if (!CR.ready) { box.innerHTML = '<div class="note">Accounts open soon.</div>'; return }
  let recovering = q("reset") === "1";
  sb.auth.onAuthStateChange(ev => { if (ev === "PASSWORD_RECOVERY") recovering = true });
  const me = await CR.session;
  if (!me) { location.replace(root + "login/?next=" + encodeURIComponent(location.pathname)); return }
  box.innerHTML = `<div class="profile">${head(me.mc_name || me.username)}<div><h1>${esc(me.username)} ${badge(me.role)}</h1><p class="muted">Joined ${date(me.created_at || Date.now())} · ${esc(me.email || "")}</p></div></div>
    ${recovering ? '<div class="note ok">Choose a new password below.</div>' : ""}
    <div class="grid2">
    <form id="prof" class="form card"><h3>Profile</h3>
      <label>Minecraft name<input name="mc" maxlength="16" value="${esc(me.mc_name || "")}" placeholder="Shown as your forum avatar"></label>
      <label>About you<textarea name="bio" maxlength="300" rows="4">${esc(me.bio || "")}</textarea></label>
      <p class="formerr" role="status"></p><button class="btn">Save profile</button></form>
    <form id="pw" class="form card"><h3>Password</h3>
      <label>New password<input name="p1" type="password" minlength="8" autocomplete="new-password" required></label>
      <label>Repeat it<input name="p2" type="password" minlength="8" autocomplete="new-password" required></label>
      <p class="formerr" role="status"></p><button class="btn">Change password</button></form>
    </div>
    <p style="margin-top:28px"><a class="btn ghost staff-link" href="${root}staff/" hidden>Staff changelog</a> <button class="btn ghost" id="out">Log out</button></p>`;
  if (CR.isStaff()) box.querySelector(".staff-link").hidden = false;
  const msg = (f, t, ok) => { const m = f.querySelector(".formerr"); m.textContent = t; m.classList.toggle("ok", !!ok) };
  box.querySelector("#prof").addEventListener("submit", async e => {
    e.preventDefault(); const f = e.target, mc = f.elements.mc.value.trim();
    if (mc && !/^[A-Za-z0-9_]{3,16}$/.test(mc)) return msg(f, "That isn't a valid Minecraft name.");
    const { error } = await sb.from("profiles").update({ mc_name: mc || null, bio: f.elements.bio.value.trim() || null }).eq("id", me.id);
    error ? msg(f, error.message) : msg(f, "Saved.", true);
  });
  box.querySelector("#pw").addEventListener("submit", async e => {
    e.preventDefault(); const f = e.target;
    if (f.elements.p1.value !== f.elements.p2.value) return msg(f, "The passwords don't match.");
    const { error } = await sb.auth.updateUser({ password: f.elements.p1.value });
    error ? msg(f, error.message) : (msg(f, "Password changed.", true), f.reset());
  });
  box.querySelector("#out").addEventListener("click", async () => { await sb.auth.signOut(); location.href = root });
})();
