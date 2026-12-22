// crealm.net interface: starfield, nav, reveal, copy, tabs, counters, order book, filters, guide contents.
(() => {
  const still = matchMedia("(prefers-reduced-motion: reduce)").matches;
  const $$ = (s, r = document) => [...r.querySelectorAll(s)];

  // ---- toast + copy server address ----
  const toast = document.createElement("div");
  toast.className = "toast"; toast.setAttribute("role", "status"); document.body.appendChild(toast);
  const say = t => { toast.textContent = t; toast.classList.add("show"); clearTimeout(say.t); say.t = setTimeout(() => toast.classList.remove("show"), 1900) };
  $$("[data-copy]").forEach(b => b.addEventListener("click", async () => {
    const v = b.dataset.copy;
    try { await navigator.clipboard.writeText(v); say("Copied " + v) } catch { say(v) }
  }));

  // ---- nav ----
  const nav = document.querySelector(".nav"), tog = document.querySelector(".menu-toggle");
  tog && tog.addEventListener("click", () => { const o = nav.classList.toggle("open"); tog.setAttribute("aria-expanded", o) });
  const onScroll = () => nav && nav.classList.toggle("scrolled", scrollY > 30);
  addEventListener("scroll", onScroll, { passive: true }); onScroll();

  // ---- reveal on scroll + counters ----
  const count = el => {
    const end = parseFloat(el.dataset.count), t0 = performance.now(), dur = 1600;
    const fmt = n => Math.round(n).toLocaleString("en-US");
    const step = t => { const k = Math.min(1, (t - t0) / dur), e = 1 - Math.pow(1 - k, 4); el.textContent = fmt(end * e); if (k < 1) requestAnimationFrame(step) };
    requestAnimationFrame(step);
  };
  const io = "IntersectionObserver" in window && new IntersectionObserver(es => es.forEach(e => {
    if (!e.isIntersecting) return;
    e.target.classList.add("in");
    if (e.target.dataset.count && !still) count(e.target);
    io.unobserve(e.target);
  }), { rootMargin: "0px 0px -8% 0px" });
  $$(".reveal,[data-count]").forEach(el => { if (io && el.dataset.count && !still) el.textContent = "0"; io ? io.observe(el) : el.classList.add("in") });

  // ---- cursor glow on cards ----
  document.addEventListener("pointermove", e => {
    const el = e.target.closest && e.target.closest(".glow"); if (!el) return;
    const r = el.getBoundingClientRect();
    el.style.setProperty("--mx", (e.clientX - r.left) + "px"); el.style.setProperty("--my", (e.clientY - r.top) + "px");
  }, { passive: true });

  // ---- starfield ----
  const cv = document.getElementById("sky");
  if (cv && cv.getContext) {
    const x = cv.getContext("2d"), dpr = Math.min(devicePixelRatio || 1, 2);
    let W, H, stars = [], meteor = null, last = 0;
    const init = () => {
      W = innerWidth; H = innerHeight; cv.width = W * dpr; cv.height = H * dpr; x.setTransform(dpr, 0, 0, dpr, 0, 0);
      const n = Math.min(420, Math.round(W * H / 5200));
      stars = Array.from({ length: n }, () => ({
        x: Math.random() * W, y: Math.random() * H, r: Math.pow(Math.random(), 3) * 1.5 + .25, a: Math.random() * .65 + .2,
        t: Math.random() * 6.283, s: Math.random() * .025 + .006,
        c: Math.random() < .14 ? (Math.random() < .5 ? "170,238,255" : "222,205,255") : "236,241,255"
      }));
    };
    const draw = now => {
      x.clearRect(0, 0, W, H);
      const sy = scrollY;
      for (const s of stars) {
        s.t += s.s;
        const a = still ? s.a : s.a * (.6 + .4 * Math.sin(s.t));
        const y = ((s.y - sy * s.r * .06) % H + H) % H;
        x.globalAlpha = a; x.fillStyle = `rgb(${s.c})`;
        x.beginPath(); x.arc(s.x, y, s.r, 0, 6.283); x.fill();
        if (s.r > 1.35) { x.globalAlpha = a * .18; x.beginPath(); x.arc(s.x, y, s.r * 3.2, 0, 6.283); x.fill() }
      }
      if (!still) {
        if (!meteor && Math.random() < .0025) meteor = { x: Math.random() * W * .8 + W * .2, y: Math.random() * H * .4, v: 9 + Math.random() * 6, l: 0 };
        if (meteor) {
          const m = meteor; m.l += 1; m.x -= m.v; m.y += m.v * .45;
          const g = x.createLinearGradient(m.x, m.y, m.x + 120, m.y - 54);
          g.addColorStop(0, "rgba(200,240,255,.9)"); g.addColorStop(1, "rgba(200,240,255,0)");
          x.globalAlpha = Math.max(0, 1 - m.l / 70); x.strokeStyle = g; x.lineWidth = 1.4;
          x.beginPath(); x.moveTo(m.x, m.y); x.lineTo(m.x + 120, m.y - 54); x.stroke();
          if (m.l > 70) meteor = null;
        }
      }
      x.globalAlpha = 1;
    };
    const loop = now => { if (!document.hidden && now - last > 33) { draw(now); last = now } requestAnimationFrame(loop) };
    init(); addEventListener("resize", () => { init(); draw(0) });
    if (still) { draw(0); addEventListener("scroll", () => draw(0), { passive: true }) } else requestAnimationFrame(loop);
  }

  // ---- tabs (hub explorer, armory) ----
  $$("[data-tabs]").forEach(group => {
    const tabs = $$("[role=tab]", group);
    const pick = (t, focus) => {
      tabs.forEach(o => { const on = o === t; o.setAttribute("aria-selected", on); o.tabIndex = on ? 0 : -1; const p = document.getElementById(o.getAttribute("aria-controls")); if (p) p.hidden = !on });
      if (focus) t.focus();
      if (group.dataset.scroll !== undefined && t.scrollIntoView && innerWidth < 1120) t.scrollIntoView({ block: "nearest", inline: "center", behavior: still ? "auto" : "smooth" });
    };
    tabs.forEach((t, i) => {
      t.addEventListener("click", () => pick(t));
      t.addEventListener("keydown", e => {
        const k = { ArrowRight: 1, ArrowDown: 1, ArrowLeft: -1, ArrowUp: -1 }[e.key];
        if (k) { e.preventDefault(); pick(tabs[(i + k + tabs.length) % tabs.length], true) }
      });
    });
  });

  // ---- bazaar order book (example data) ----
  $$("[data-orderbook]").forEach(box => {
    const bo = box.querySelector(".bo"), so = box.querySelector(".so"), tk = box.querySelector(".tick");
    const fresh = () => ({ b: [[14.8, 120], [14.5, 64], [14.1, 300]], s: [[15.2, 90], [15.6, 200], [16.0, 48]] });
    let { b: buys, s: sells } = fresh();
    const row = (r, cls, fl) => `<div class="row${fl ? " flash" : ""}"><span>${r[1]}x</span><span class="${cls}">${r[0].toFixed(1)}</span></div>`;
    const draw = f => { bo.innerHTML = buys.map((r, i) => row(r, "buy", f === "b" && !i)).join(""); so.innerHTML = sells.map((r, i) => row(r, "sell", f === "s" && !i)).join("") };
    draw();
    const moves = [
      () => { sells[0][1] -= 16; tk.textContent = `Instant buy: 16 Diamond filled from the best sell offer at ${sells[0][0].toFixed(1)}.`; return "s" },
      () => { buys.unshift([15.0, 40]); buys = buys.slice(0, 3); tk.textContent = "New buy order: 40 Diamond at 15.0. It's now the best bid."; return "b" },
      () => { buys[0][1] = Math.max(8, buys[0][1] - 32); tk.textContent = `Instant sell: 32 Diamond sold to the highest buy order at ${buys[0][0].toFixed(1)}.`; return "b" },
      () => { sells.unshift([15.1, 64]); sells = sells.slice(0, 3); tk.textContent = "New sell offer: 64 Diamond at 15.1 undercuts the old best offer."; return "s" },
      () => { ({ b: buys, s: sells } = fresh()); tk.textContent = "The book refills as players place new orders."; return "" }
    ];
    let k = 0;
    if (still) tk.textContent = "Best bid 14.8, best offer 15.2: the gap between them is the spread that flippers trade on.";
    else setInterval(() => { if (!document.hidden) draw(moves[k++ % moves.length]()) }, 2600);
  });

  // ---- changelog filters + search ----
  const fb = $$(".filters button"), qs = document.getElementById("clsearch");
  if (fb.length) {
    let f = "all";
    const apply = () => {
      const q = (qs?.value || "").trim().toLowerCase(); let shown = 0;
      $$(".entry").forEach(e => { const ok = (f === "all" || e.dataset.tag === f) && (!q || e.textContent.toLowerCase().includes(q)); e.hidden = !ok; if (ok) shown++ });
      $$(".series").forEach(s => { let n = s.nextElementSibling, any = false; while (n && !n.classList.contains("series")) { if (n.classList.contains("entry") && !n.hidden) any = true; n = n.nextElementSibling } s.hidden = !any });
      const em = document.getElementById("clempty"); if (em) em.hidden = shown > 0;
    };
    fb.forEach(b => b.addEventListener("click", () => { fb.forEach(x => x.setAttribute("aria-pressed", x === b)); f = b.dataset.f; apply() }));
    qs && qs.addEventListener("input", apply);
  }

  // ---- guide: contents highlight, reading progress, command search ----
  const toc = $$(".toc a[href^='#']");
  if (toc.length && io) {
    const map = new Map(toc.map(a => [a.getAttribute("href").slice(1), a]));
    const spy = new IntersectionObserver(es => es.forEach(e => {
      if (e.isIntersecting) { toc.forEach(a => a.classList.remove("on")); map.get(e.target.id)?.classList.add("on") }
    }), { rootMargin: "-30% 0px -60% 0px" });
    map.forEach((_, id) => { const s = document.getElementById(id); s && spy.observe(s) });
    const bar = document.querySelector(".toc .progress i"), g = document.querySelector(".guide");
    if (bar && g) addEventListener("scroll", () => { const r = g.getBoundingClientRect(); bar.style.width = Math.max(0, Math.min(1, -r.top / (r.height - innerHeight))) * 100 + "%" }, { passive: true });
  }
  const cq = document.getElementById("cmdq");
  cq && cq.addEventListener("input", () => {
    const q = cq.value.trim().toLowerCase();
    $$(".cmdtable > div").forEach(r => r.hidden = !!q && !r.textContent.toLowerCase().includes(q));
  });
})();
