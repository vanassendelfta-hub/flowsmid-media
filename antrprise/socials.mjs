// Socials-tabblad voor Antrprise. build.mjs past dit toe op src/index.html.
// Laat src/index.html zelf ongemoeid; staat het tabblad er al in, dan gebeurt er niets.
const CSS = `
/* socials */
nav.tabs button{min-width:0}
.sp-sub{color:var(--mut);font-size:13px;margin:-2px 0 16px}
.sp-art{display:block;width:100%;border-radius:20px;border:1px solid var(--line);background:var(--card);aspect-ratio:4/5;object-fit:cover}
.sp-card{background:var(--card);border:1px solid var(--line);border-radius:20px;padding:14px;margin-top:10px}
.sp-card .lb{font-size:12px;color:var(--mut);font-weight:600;letter-spacing:.04em;text-transform:uppercase;margin-bottom:8px;display:flex;justify-content:space-between;align-items:center;gap:10px}
.sp-txt{white-space:pre-wrap;font-size:15px;line-height:1.5;user-select:text;-webkit-user-select:text}
.sp-tags{color:var(--blue);font-size:14px;word-break:break-word;user-select:text;-webkit-user-select:text}
.sp-mini{flex:none;padding:8px 12px;border-radius:11px;background:var(--card2);border:1px solid var(--line);font-size:13px;font-weight:600;color:var(--tx);text-transform:none;letter-spacing:0}
.sp-mini:active{transform:scale(.97)}
.sp-btns{display:flex;flex-direction:column;gap:9px;margin-top:12px}
.sp-act{display:flex;gap:12px;align-items:flex-start;padding:11px 0;border-top:1px solid var(--line);width:100%;text-align:left;font-size:15px}
.sp-act:first-child{border-top:0;padding-top:2px}.sp-act:last-child{padding-bottom:2px}
.sp-act i{flex:none;width:24px;height:24px;border-radius:8px;border:2px solid var(--dim);display:grid;place-items:center;margin-top:-1px}
.sp-act i svg{width:14px;height:14px;stroke:var(--bg);stroke-width:3;fill:none;opacity:0}
.sp-act.on i{background:var(--lime);border-color:var(--lime)}.sp-act.on i svg{opacity:1}
.sp-act.on span{color:var(--mut);text-decoration:line-through}
.sp-stats{display:flex;gap:22px;font-size:13px;color:var(--mut)}.sp-stats b{display:block;color:var(--tx);font-family:"Space Grotesk";font-size:20px}
.sp-note{font-size:13px;color:var(--mut);margin-top:10px}
.sp-old{display:flex;gap:12px;align-items:center;width:100%;text-align:left;background:var(--card);border:1px solid var(--line);border-radius:16px;padding:10px}
.sp-old img{flex:none;width:44px;height:55px;border-radius:8px;object-fit:cover;background:var(--card2)}
.sp-old .d{font-size:12px;color:var(--mut)}.sp-old .k{font-weight:600;font-size:14px}
`;

const TAB = `  <button data-v="socials"><svg viewBox="0 0 24 24"><rect x="4" y="4" width="16" height="16" rx="5"/><circle cx="12" cy="12" r="3.6"/><circle cx="16.6" cy="7.4" r=".6"/></svg>Socials</button>\n`;

const JS = `
/* ---------- socials ---------- */
const spBlobs = new Map();
function spCur() { return S.posts.find((p) => p.id === S.post) || S.posts[0] || null; }
function spPrefetch() { const p = spCur(); if (!p) return; for (const b of p.bestanden || []) if (!spBlobs.has(b.url)) spBlobs.set(b.url, fetch(b.url).then((r) => (r.ok ? r.blob() : null)).catch(() => null)); }
function viewSocials() {
  const p = spCur();
  if (!p) return \`<section class="view"><h1 style="font-size:28px">Socials</h1><div class="sp-sub">@flowsmid · Instagram</div><div class="empty">Hier komt elke ochtend rond 09:00 je post van de dag te staan, met het artwork, de tekst en een paar acties.</div></section>\`;
  const today = ymd(), files = p.bestanden || [], acts = p.acties || [], sc = p.scan || {};
  const stat = (k, l) => (sc[k] || sc[k] === 0 ? \`<div><b>\${esc(sc[k])}</b>\${l}</div>\` : "");
  const older = S.posts.filter((x) => x.id !== p.id);
  return \`<section class="view">
    <h1 style="font-size:28px">Socials</h1>
    <div class="sp-sub">@\${esc(p.account)} · \${p.datum === today ? "vandaag" : dayName(p.datum)}\${p.geplaatst_op ? \` · <span style="color:var(--lime)">geplaatst ✓</span>\` : ""}</div>
    \${files[0] ? \`<img class="sp-art" src="\${esc(files[0].url)}" alt="Artwork: \${esc(p.kop)}">\` : ""}
    \${files.length ? \`<div class="sp-btns">\${files.map((b, i) => \`<button class="btn\${i ? " ghost" : ""}" data-sp-save="\${i}">\${i ? "Opslaan: " + esc(b.naam) : "Afbeelding opslaan"}</button>\`).join("")}</div>\` : ""}
    <div class="sp-card"><div class="lb"><span>Tekst bij de post</span><button class="sp-mini" data-sp-copy="caption">Kopieer</button></div><div class="sp-txt">\${esc(p.caption)}</div></div>
    \${p.hashtags ? \`<div class="sp-card"><div class="lb"><span>Hashtags</span><button class="sp-mini" data-sp-copy="hashtags">Kopieer</button></div><div class="sp-tags">\${esc(p.hashtags)}</div></div>
    <div class="sp-btns"><button class="btn ghost" data-sp-copy="alles">Kopieer tekst en hashtags</button></div>\` : ""}
    \${acts.length ? \`<div class="sec"><h2>Acties</h2><span>\${acts.filter((a) => a.done).length}/\${acts.length}</span></div><div class="sp-card" style="margin-top:0">\${acts.map((a, i) => \`<button class="sp-act \${a.done ? "on" : ""}" data-sp-act="\${i}"><i>\${ico.check}</i><span>\${esc(a.t)}</span></button>\`).join("")}</div>\` : ""}
    \${p.scan ? \`<div class="sec"><h2>Je account</h2><span>bij de scan</span></div><div class="sp-card" style="margin-top:0"><div class="sp-stats">\${stat("volgers", "volgers")}\${stat("volgend", "volgend")}\${stat("posts", "posts")}</div>\${sc.opmerking ? \`<div class="sp-note">\${esc(sc.opmerking)}</div>\` : ""}</div>\` : ""}
    <div class="sp-btns" style="margin-top:22px"><button class="btn\${p.geplaatst_op ? " ghost" : ""}" data-sp-posted="1">\${p.geplaatst_op ? "Toch nog niet geplaatst" : "Ik heb hem geplaatst"}</button></div>
    \${older.length ? \`<div class="sec"><h2>Eerdere posts</h2><span>\${older.length}</span></div><div class="list">\${older.map((x) => \`<button class="sp-old" data-sp-open="\${x.id}">\${(x.bestanden || [])[0] ? \`<img src="\${esc(x.bestanden[0].url)}" alt="" loading="lazy">\` : ""}<div><div class="d">\${dayName(x.datum, { weekday: "short", day: "numeric", month: "short" })}\${x.geplaatst_op ? " · geplaatst ✓" : ""}</div><div class="k">\${esc(x.kop)}</div></div></button>\`).join("")}</div>\` : ""}
  </section>\`;
}
async function spCopy(txt) {
  try { await navigator.clipboard.writeText(txt); }
  catch { const ta = document.createElement("textarea"); ta.value = txt; ta.style.cssText = "position:fixed;opacity:0"; document.body.appendChild(ta); ta.select(); try { document.execCommand("copy"); } catch {} ta.remove(); }
  toast("Gekopieerd ✓");
}
async function spSave(b) {
  let blob = null;
  try { blob = await (spBlobs.get(b.url) || fetch(b.url).then((r) => (r.ok ? r.blob() : null))); } catch {}
  if (!blob) { window.open(b.url, "_blank"); return; }
  const file = new File([blob], b.naam || "post.png", { type: blob.type || "image/png" });
  try { if (navigator.canShare && navigator.canShare({ files: [file] })) { await navigator.share({ files: [file] }); return; } }
  catch (e) { if (e && e.name === "AbortError") return; }
  const a = document.createElement("a"); a.href = URL.createObjectURL(blob); a.download = file.name; document.body.appendChild(a); a.click(); a.remove(); toast("Opgeslagen ✓");
}
document.addEventListener("click", async (e) => {
  const el = e.target.closest("[data-sp-save],[data-sp-copy],[data-sp-act],[data-sp-posted],[data-sp-open]");
  if (!el) return;
  if (el.dataset.spOpen) { S.post = el.dataset.spOpen; render(); scrollTo({ top: 0 }); return; }
  const p = spCur(); if (!p) return;
  if (el.dataset.spSave) return spSave(p.bestanden[+el.dataset.spSave]);
  if (el.dataset.spCopy) { const k = el.dataset.spCopy; return spCopy(k === "caption" ? p.caption : k === "hashtags" ? p.hashtags : p.caption + (p.hashtags ? "\\n\\n" + p.hashtags : "")); }
  if (el.dataset.spAct) {
    const i = +el.dataset.spAct; p.acties = (p.acties || []).map((a, j) => (j === i ? { ...a, done: !a.done } : a)); render();
    if (navigator.vibrate) navigator.vibrate(10);
    const { error } = await sb.from("social_posts").update({ acties: p.acties }).eq("id", p.id); if (error) toast("Opslaan mislukt");
    return;
  }
  if (el.dataset.spPosted) {
    const on = !p.geplaatst_op; p.geplaatst_op = on ? new Date().toISOString() : null;
    const t = S.tasks.find((x) => x.social_post_id === p.id); if (t) Object.assign(t, { done: on, done_at: on ? p.geplaatst_op : null });
    render(); toast(on ? "Geplaatst ✓" : "Teruggezet");
    const { error } = await sb.from("social_posts").update({ geplaatst_op: p.geplaatst_op }).eq("id", p.id); if (error) toast("Opslaan mislukt");
    if (t) await sb.from("tasks").update({ done: on, done_at: on ? p.geplaatst_op : null }).eq("id", t.id);
  }
});

`;

const STAPPEN = [
  ["</style>", CSS + "</style>"],
  ["grid-template-columns:repeat(4,1fr)", "grid-template-columns:repeat(5,1fr)"],
  ["Logboek</button>\n</div></nav>", "Logboek</button>\n" + TAB + "</div></nav>"],
  ['settings: null, view: "today", user: null };', 'settings: null, view: "today", user: null, posts: [], post: null };'],
  ["const [t, h, l, r, s] = await Promise.all([", "const [t, h, l, r, s, sp] = await Promise.all(["],
  ['sb.from("settings").select("*").maybeSingle(),\n  ]);', 'sb.from("settings").select("*").maybeSingle(),\n    sb.from("social_posts").select("*").order("datum", { ascending: false }).limit(30),\n  ]);'],
  ["S.settings = s.data;", "S.settings = s.data; S.posts = (sp && sp.data) || [];"],
  [': v === "log" ? viewLog() : await viewSettings());', ': v === "log" ? viewLog() : v === "socials" ? viewSocials() : await viewSettings());\n  if (v === "socials") spPrefetch();'],
  ['v === "settings" || v === "log"', 'v === "settings" || v === "log" || v === "socials"'],
  ["if (!t) return; return t.done ? doneSheet(t) : taskSheet(t); }", 'if (!t) return; if (t.social_post_id) { S.post = t.social_post_id; return go("socials"); } return t.done ? doneSheet(t) : taskSheet(t); }'],
  ["if (t) taskSheet(t);", 'if (t && t.social_post_id) { S.post = t.social_post_id; go("socials"); } else if (t) taskSheet(t);'],
  ['history.replaceState(null, "", "/"); }\n  syncSub();', 'history.replaceState(null, "", "/"); }\n  if (p.get("v") === "socials") { go("socials"); history.replaceState(null, "", "/"); }\n  syncSub();'],
  ["sb.auth.onAuthStateChange((_e, session)", JS + "sb.auth.onAuthStateChange((_e, session)"],
];

export function patch(html) {
  if (html.includes("/* ---------- socials ---------- */")) return html;
  for (const [oud, nieuw] of STAPPEN) {
    if (html.split(oud).length !== 2) throw new Error("Socials-patch past niet meer op index.html bij: " + oud.slice(0, 60));
    html = html.replace(oud, () => nieuw);
  }
  return html;
}
