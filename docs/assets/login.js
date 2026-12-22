// Log in, sign up and forgotten password.
(async () => {
  const { sb, root, q } = CR;
  const box = document.getElementById("app");
  if (!CR.ready) { box.innerHTML = '<div class="note"><h3>Accounts open soon</h3><p>Logging in will work as soon as the account system is switched on.</p></div>'; return }
  const next = (q("next") || "").startsWith("/") && !(q("next") || "").startsWith("//") ? q("next") : root + "forums/";
  if (await CR.session) { location.replace(next); return }
  const tabs = box.querySelectorAll("[data-tab]"), forms = box.querySelectorAll("form");
  const show = n => { tabs.forEach(t => t.setAttribute("aria-selected", t.dataset.tab === n)); forms.forEach(f => f.hidden = f.id !== n) };
  tabs.forEach(t => t.addEventListener("click", () => show(t.dataset.tab)));
  box.querySelector("#forgot-link").addEventListener("click", e => { e.preventDefault(); show("forgot") });
  if (q("mode") === "signup") show("signup");
  const msg = (f, t, ok) => { const m = f.querySelector(".formerr"); m.textContent = t; m.classList.toggle("ok", !!ok) };
  const val = (f, n) => f.querySelector(`[name=${n}]`).value.trim();
  const busy = (f, on) => f.querySelector("button").disabled = on;

  box.querySelector("#login").addEventListener("submit", async e => {
    e.preventDefault(); const f = e.target; busy(f, true); msg(f, "");
    const { error } = await sb.auth.signInWithPassword({ email: val(f, "email"), password: f.querySelector("[name=password]").value });
    busy(f, false);
    if (error) return msg(f, error.message.includes("confirm") ? "Please confirm your email first. Check your inbox for the link." : "That email and password don't match.");
    location.href = next;
  });

  box.querySelector("#signup").addEventListener("submit", async e => {
    e.preventDefault(); const f = e.target; msg(f, "");
    const username = val(f, "username"), pw = f.querySelector("[name=password]").value;
    if (!/^[A-Za-z0-9_]{3,16}$/.test(username)) return msg(f, "Usernames are 3 to 16 letters, numbers or underscores.");
    if (pw.length < 8) return msg(f, "Use a password with at least 8 characters.");
    if (pw !== f.querySelector("[name=password2]").value) return msg(f, "The passwords don't match.");
    busy(f, true);
    const { data: taken } = await sb.from("profiles").select("id").ilike("username", username.replace(/_/g, "\\_")).limit(1);
    if (taken?.length) { busy(f, false); return msg(f, "That username is taken. Try another one.") }
    const { data, error } = await sb.auth.signUp({ email: val(f, "email"), password: pw, options: { data: { username }, emailRedirectTo: location.origin + root + "login/" } });
    busy(f, false);
    if (error) return msg(f, /database|saving/i.test(error.message) ? "That username is taken. Try another one." : error.message);
    if (data.session) { location.href = next; return }
    f.innerHTML = `<div class="note ok"><h3>Check your email</h3><p>We sent a link to <b>${CR.esc(val(f, "email") || "your inbox")}</b>. Click it to confirm your account, then log in.</p></div>`;
  });

  box.querySelector("#forgot").addEventListener("submit", async e => {
    e.preventDefault(); const f = e.target; busy(f, true);
    await sb.auth.resetPasswordForEmail(val(f, "email"), { redirectTo: location.origin + root + "account/?reset=1" });
    busy(f, false); msg(f, "If that email has an account, a reset link is on its way.", true);
  });
})();
