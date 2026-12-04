// MTF Socials: de dagelijkse post en de video-aanvragen voor Instagram en Facebook van Mom's Thai Food.
//
// Aanroepen (altijd POST met JSON, veld "actie"):
//  1. Medewerker (eigen login van het beheer): lijst, status, actie, video_nieuw, video_verstuur, video_annuleer, video_status
//  2. Server (servicesleutel): importeer        -> haalt het artwork van een klaargezette post op en zet de melding in de wachtrij
//                              importeer_video  -> hetzelfde voor een gemaakte video
//                              video_bronnen    -> zet tijdelijke downloadadressen van de opnames bij een aanvraag klaar
//
// De tabellen mtf_social_posts en mtf_social_videos zijn alleen via deze functie bereikbaar. Artwork en video's staan in de
// openbare bucket mtf-socials (reclamemateriaal dat toch geplaatst wordt); opnames die een medewerker uploadt staan in de
// besloten bucket mtf-socials-aanvragen onder <aanvraag-id>/.
// verify_jwt staat uit; deze functie controleert zelf wie er aanklopt.
// De broncode staat ook in de repository flowsmid-media, branch mtf-socials, map functies/mtf-socials.
import "jsr:@supabase/functions-js/edge-runtime.d.ts";
import { createClient } from "jsr:@supabase/supabase-js@2";

const SCHEMAS: Record<string, string> = { "spijkenisse": "public", "oud-beijerland": "mtf_ob" };
const BUCKET = "mtf-socials";
const UPLOADS = "mtf-socials-aanvragen";
/* Artwork komt alleen uit de eigen mediarepository. */
const BRONNEN = [
  /^https:\/\/raw\.githubusercontent\.com\/vanassendelfta-hub\/flowsmid-media\/[A-Za-z0-9._\/%-]+$/,
  /^https:\/\/cdn\.jsdelivr\.net\/gh\/vanassendelfta-hub\/flowsmid-media@[A-Za-z0-9._\/%-]+$/,
];
const MIME: Record<string, string> = { jpg: "image/jpeg", jpeg: "image/jpeg", png: "image/png", webp: "image/webp", mp4: "video/mp4" };
const UPLOAD_MIME: Record<string, string> = { "image/jpeg": "jpg", "image/png": "png", "image/webp": "webp", "image/heic": "heic", "image/heif": "heif", "video/mp4": "mp4", "video/quicktime": "mov" };
const MAX_UPLOADS = 6, MAX_GROOTTE = 50 * 1024 * 1024, MAX_OPEN = 3, MAX_PER_DAG = 6;
const VELDEN = "id,datum,soort,onderwerp,titel,uitleg,caption_instagram,caption_facebook,hashtags,story_tekst,beste_tijd,acties,bestanden,status,geplaatst_op,geplaatst_door,aangemaakt_op";
const VIDEO_VELDEN = "id,soort,onderwerp,wens,uploads,status,titel,uitleg,caption_instagram,caption_facebook,hashtags,bestanden,fout,aangevraagd_door,aangemaakt_op,klaar_op,geplaatst_op,geplaatst_door";
const VIDEO_ZICHTBAAR = ["aangevraagd", "bezig", "concept", "fout", "klaar", "geplaatst", "mislukt"];

const cors = {
  "Access-Control-Allow-Origin": "*",
  "Access-Control-Allow-Headers": "authorization, x-client-info, apikey, content-type",
  "Access-Control-Allow-Methods": "POST, OPTIONS",
};
class Fout extends Error { status: number; constructor(m: string, status = 400) { super(m); this.status = status; } }
const antwoord = (status: number, data: unknown) =>
  new Response(JSON.stringify(data), { status, headers: { ...cors, "Content-Type": "application/json", "Cache-Control": "no-store" } });
// deno-lint-ignore no-explicit-any
type Elk = any;
async function ok(q: Elk) { const r = await q; if (r.error) throw r.error; return r.data; }
const scoped = (root: Elk, schema: string) => schema === "public" ? root : root.schema(schema);
const nu = () => new Date().toISOString();

/* Zelfde controle als mtf-push: de servicesleutel uit de omgeving, of een oudere geldige servicesleutel. */
async function isServer(token: string) {
  if (!token || token.length > 5000) return false;
  if (token === Deno.env.get("SUPABASE_SERVICE_ROLE_KEY")) return true;
  try {
    const r = await fetch(Deno.env.get("SUPABASE_URL") + "/rest/v1/mtf_social_posts?select=id&limit=1", { headers: { apikey: token, Authorization: "Bearer " + token }, signal: AbortSignal.timeout(5000) });
    return r.ok;   // de tabel is alleen met een servicesleutel leesbaar
  } catch { return false; }
}

/* Wie is dit en mag hij de socials zien? Eigenaren altijd, anderen met het recht "socials". */
async function medewerker(root: Elk, uid: string) {
  let naam = "", mag = false;
  for (const schema of Object.values(SCHEMAS)) {
    const r = await scoped(root, schema).from("mtf_staff").select("name,owner,active,permissions").eq("user_id", uid).maybeSingle();
    const s = r.data;
    if (!s?.active) continue;
    naam ||= s.name || "";
    if (s.owner || s.permissions?.socials) mag = true;
  }
  return { naam, mag };
}

function metAdressen(post: Elk) {
  const basis = Deno.env.get("SUPABASE_URL") + "/storage/v1/object/public/" + BUCKET + "/";
  return { ...post, bestanden: (post.bestanden ?? []).filter((b: Elk) => b.pad).map((b: Elk) => ({ naam: b.naam, soort: b.soort, mime: b.mime, grootte: b.grootte, adres: basis + b.pad.split("/").map(encodeURIComponent).join("/") })) };
}
/* Een video-aanvraag zoals de app hem krijgt: zonder de opslagpaden van de opnames. */
const videoUit = (v: Elk) => ({ ...metAdressen(v), uploads: (v.uploads ?? []).map((u: Elk) => ({ naam: u.naam, mime: u.mime })) });

/* Haalt bestanden uit de mediarepository op en zet ze in de openbare bucket onder <map>/<bestandsnaam>. */
async function haalOp(root: Elk, bestanden: Elk[], map: string) {
  const opslag = root.storage.from(BUCKET);
  const klaar: Elk[] = [];
  for (const b of bestanden ?? []) {
    const url = String(b.url ?? "");
    if (!BRONNEN.some((r) => r.test(url))) throw new Error("Adres niet toegestaan: " + url.slice(0, 120));
    const naam = String(b.naam ?? url.split("/").pop() ?? "bestand").replace(/[^A-Za-z0-9 ._()-]/g, "").slice(0, 120) || "bestand";
    const ext = (naam.split(".").pop() || "").toLowerCase();
    if (!MIME[ext]) throw new Error("Bestandssoort niet toegestaan: " + naam);
    const r = await fetch(url, { signal: AbortSignal.timeout(60000) });
    if (!r.ok) throw new Error("Ophalen mislukt (" + r.status + "): " + naam);
    const data = new Uint8Array(await r.arrayBuffer());
    if (data.length < 1000 || data.length > MAX_GROOTTE) throw new Error("Onverwachte grootte: " + naam);
    const pad = map + "/" + naam;
    const up = await opslag.upload(pad, data, { contentType: MIME[ext], upsert: true, cacheControl: "31536000" });
    if (up.error) throw new Error(up.error.message);
    klaar.push({ naam, soort: String(b.soort ?? "feed").slice(0, 20), url, pad, mime: MIME[ext], grootte: data.length });
  }
  if (!klaar.length) throw new Error("Geen bestanden");
  return klaar;
}

/* Haalt het artwork van één klaargezette post op, zet de post op 'nieuw' en zet de melding in de wachtrij. */
async function importeer(root: Elk, id: string) {
  const post = await ok(root.from("mtf_social_posts").select("*").eq("id", id).maybeSingle());
  if (!post) throw new Fout("Post niet gevonden", 404);
  if (post.status !== "concept" && post.status !== "fout") return { ok: true, status: post.status };
  try {
    const klaar = await haalOp(root, post.bestanden, id);
    await ok(root.from("mtf_social_posts").update({ bestanden: klaar, status: "nieuw", fout: null, bijgewerkt_op: nu() }).eq("id", id));
  } catch (e) {
    await root.from("mtf_social_posts").update({ status: "fout", fout: String((e as Error).message ?? e).slice(0, 400), bijgewerkt_op: nu() }).eq("id", id);
    throw new Fout(String((e as Error).message ?? e), 502);
  }
  // Melding naar iedereen die de soort 'social' aan heeft staan (mtf-push bepaalt wie het mag krijgen).
  const r = await root.rpc("mtf_push_queue", { p_location: "spijkenisse", p_category: "social", p_user: null, p_title: "Je post voor vandaag staat klaar", p_body: post.titel, p_tag: "social-" + post.datum });
  if (r.error) console.warn("melding", r.error.message);
  return { ok: true, status: "nieuw" };
}

/* Haalt een gemaakte video (en het stilstaande beeld) op, zet de aanvraag op 'klaar' en stuurt de melding. */
async function importeerVideo(root: Elk, id: string) {
  const v = await ok(root.from("mtf_social_videos").select("*").eq("id", id).maybeSingle());
  if (!v) throw new Fout("Aanvraag niet gevonden", 404);
  if (v.status !== "concept" && v.status !== "fout") return { ok: true, status: v.status };
  try {
    const klaar = await haalOp(root, v.bestanden, "video/" + id);
    if (!klaar.some((b) => b.mime === "video/mp4")) throw new Error("Er zit geen video (mp4) bij de bestanden");
    await ok(root.from("mtf_social_videos").update({ bestanden: klaar, status: "klaar", fout: null, klaar_op: nu(), bijgewerkt_op: nu(), bron_adressen: null }).eq("id", id));
  } catch (e) {
    await root.from("mtf_social_videos").update({ status: "fout", fout: String((e as Error).message ?? e).slice(0, 400), bijgewerkt_op: nu() }).eq("id", id);
    throw new Fout(String((e as Error).message ?? e), 502);
  }
  if (v.melding) {
    const r = await root.rpc("mtf_push_queue", { p_location: "spijkenisse", p_category: "social", p_user: null, p_title: "Je video staat klaar", p_body: v.titel, p_tag: "video-" + id });
    if (r.error) console.warn("melding", r.error.message);
  }
  // Opruimen: opnames van aanvragen die al meer dan 14 dagen afgerond of gestopt zijn.
  try {
    const oud: Elk[] = await ok(root.from("mtf_social_videos").select("id,uploads").in("status", ["klaar", "geplaatst", "mislukt", "geannuleerd", "uploaden"]).lt("bijgewerkt_op", new Date(Date.now() - 14 * 864e5).toISOString()).neq("uploads", "[]").limit(20));
    for (const o of oud) {
      const paden = (o.uploads ?? []).map((u: Elk) => u.pad).filter(Boolean);
      if (paden.length) await root.storage.from(UPLOADS).remove(paden);
      await root.from("mtf_social_videos").update({ uploads: [] }).eq("id", o.id);
    }
  } catch (e) { console.warn("opruimen", (e as Error).message); }
  return { ok: true, status: "klaar" };
}

/* Tijdelijke downloadadressen (3 uur) voor de opnames bij een aanvraag, voor de taak die de video maakt. */
async function videoBronnen(root: Elk, id: string) {
  const v = await ok(root.from("mtf_social_videos").select("uploads").eq("id", id).maybeSingle());
  if (!v) throw new Fout("Aanvraag niet gevonden", 404);
  const uploads: Elk[] = v.uploads ?? [];
  let adressen: Elk[] = [];
  if (uploads.length) {
    const r = await root.storage.from(UPLOADS).createSignedUrls(uploads.map((u) => u.pad), 3 * 3600);
    if (r.error) throw new Fout(r.error.message, 502);
    adressen = uploads.map((u, i) => ({ naam: u.naam, bestand: u.pad.split("/").pop(), mime: u.mime, grootte: u.grootte, url: r.data[i]?.signedUrl ?? null }));
  }
  await ok(root.from("mtf_social_videos").update({ bron_adressen: adressen }).eq("id", id));
  return { ok: true, aantal: adressen.length };
}

Deno.serve(async (req) => {
  if (req.method === "OPTIONS") return new Response(null, { status: 204, headers: cors });
  if (req.method !== "POST") return antwoord(405, { fout: "Niet toegestaan" });
  const root = createClient(Deno.env.get("SUPABASE_URL")!, Deno.env.get("SUPABASE_SERVICE_ROLE_KEY")!, { auth: { persistSession: false } });
  try {
    let body: Elk;
    try { body = await req.json(); } catch { throw new Fout("Ongeldig verzoek"); }
    const actie = String(body?.actie ?? "");
    const token = (req.headers.get("authorization") || "").replace(/^Bearer\s+/i, "");
    const isId = (x: unknown) => typeof x === "string" && /^[0-9a-f-]{36}$/.test(x);

    /* ---------- Server ---------- */
    if (actie === "importeer" || actie === "importeer_video" || actie === "video_bronnen") {
      if (!await isServer(token)) throw new Fout("Niet toegestaan", 401);
      if (!isId(body.id)) throw new Fout("id ontbreekt");
      if (actie === "importeer") return antwoord(200, await importeer(root, body.id));
      if (actie === "importeer_video") return antwoord(200, await importeerVideo(root, body.id));
      return antwoord(200, await videoBronnen(root, body.id));
    }

    /* ---------- Ingelogde medewerkers ---------- */
    if (!token) throw new Fout("Log in om verder te gaan.", 401);
    const { data: u, error: ue } = await root.auth.getUser(token);
    if (ue || !u?.user) throw new Fout("Sessie verlopen. Log opnieuw in.", 401);
    const wie = await medewerker(root, u.user.id);
    if (!wie.mag) throw new Fout("Dit account heeft geen toegang tot de socials.", 403);

    if (actie === "lijst") {
      const posts: Elk[] = await ok(root.from("mtf_social_posts").select(VELDEN).in("status", ["nieuw", "geplaatst", "overgeslagen"]).order("datum", { ascending: false }).order("aangemaakt_op", { ascending: false }).limit(90));
      const videos: Elk[] = await ok(root.from("mtf_social_videos").select(VIDEO_VELDEN).in("status", VIDEO_ZICHTBAAR).order("aangemaakt_op", { ascending: false }).limit(30));
      const menu = await root.from("menu_items").select("name,category").eq("active", true).order("category").order("name");
      return antwoord(200, {
        ok: true, naam: wie.naam, vandaag: new Intl.DateTimeFormat("sv-SE", { timeZone: "Europe/Amsterdam" }).format(new Date()),
        posts: posts.map(metAdressen), videos: videos.map(videoUit),
        gerechten: (menu.data ?? []).map((m: Elk) => ({ naam: m.name, groep: m.category })),
        video: { maxBestanden: MAX_UPLOADS, maxGrootte: MAX_GROOTTE, soorten: Object.keys(UPLOAD_MIME) },
      });
    }
    if (actie === "status") {
      if (!isId(body.id)) throw new Fout("id ontbreekt");
      const status = String(body.status ?? "");
      if (!["nieuw", "geplaatst", "overgeslagen"].includes(status)) throw new Fout("Onbekende status");
      const rij = await ok(root.from("mtf_social_posts").update({ status, geplaatst_op: status === "geplaatst" ? nu() : null, geplaatst_door: status === "geplaatst" ? wie.naam : null, bijgewerkt_op: nu() }).eq("id", body.id).in("status", ["nieuw", "geplaatst", "overgeslagen"]).select(VELDEN).maybeSingle());
      if (!rij) throw new Fout("Post niet gevonden", 404);
      return antwoord(200, { ok: true, post: metAdressen(rij) });
    }
    if (actie === "actie") {
      if (!isId(body.id)) throw new Fout("id ontbreekt");
      const i = Number(body.index);
      const rij = await ok(root.from("mtf_social_posts").select("acties").eq("id", body.id).in("status", ["nieuw", "geplaatst", "overgeslagen"]).maybeSingle());
      if (!rij || !Number.isInteger(i) || !rij.acties?.[i]) throw new Fout("Actie niet gevonden", 404);
      rij.acties[i].gedaan = body.gedaan === true;
      await ok(root.from("mtf_social_posts").update({ acties: rij.acties, bijgewerkt_op: nu() }).eq("id", body.id));
      return antwoord(200, { ok: true, acties: rij.acties });
    }

    /* ---------- Video aanvragen ---------- */
    if (actie === "video_nieuw") {
      const soort = String(body.soort ?? "");
      if (soort !== "reel" && soort !== "montage") throw new Fout("Kies wat voor video je wilt.");
      const onderwerp = String(body.onderwerp ?? "").trim().slice(0, 120) || null;
      const wens = String(body.wens ?? "").trim().slice(0, 600) || null;
      const lijst: Elk[] = Array.isArray(body.bestanden) ? body.bestanden : [];
      if (soort === "reel" && !onderwerp && !wens) throw new Fout("Kies een gerecht of schrijf op waar de video over moet gaan.");
      if (soort === "montage") {
        if (!lijst.length) throw new Fout("Voeg minstens één foto of filmpje toe.");
        if (lijst.length > MAX_UPLOADS) throw new Fout("Voeg hooguit " + MAX_UPLOADS + " foto's of filmpjes toe.");
        for (const b of lijst) {
          if (!UPLOAD_MIME[String(b?.mime ?? "")]) throw new Fout("Dit soort bestand kan niet: " + String(b?.naam ?? "").slice(0, 60) + ". Gebruik foto's (jpg, png, heic) of filmpjes (mp4, mov).");
          if (!(Number(b?.grootte) > 0) || Number(b.grootte) > MAX_GROOTTE) throw new Fout("Te groot: " + String(b?.naam ?? "").slice(0, 60) + ". Een bestand mag hooguit 50 MB zijn; kies een korter filmpje.");
        }
      }
      const open = await ok(root.from("mtf_social_videos").select("id", { count: "exact", head: false }).in("status", ["aangevraagd", "bezig", "concept", "fout"]));
      if ((open ?? []).length >= MAX_OPEN) throw new Fout("Er staan al " + MAX_OPEN + " aanvragen open. Wacht tot er één klaar is.");
      const dag = await ok(root.from("mtf_social_videos").select("id").neq("status", "geannuleerd").gt("aangemaakt_op", new Date(Date.now() - 864e5).toISOString()));
      if ((dag ?? []).length >= MAX_PER_DAG) throw new Fout("Er zijn vandaag al " + MAX_PER_DAG + " video's aangevraagd. Probeer het morgen weer.");
      const rij = await ok(root.from("mtf_social_videos").insert({ soort, onderwerp, wens, status: soort === "montage" ? "uploaden" : "aangevraagd", aangevraagd_door: wie.naam || null, aangevraagd_door_id: u.user.id }).select(VIDEO_VELDEN).single());
      const uploads: Elk[] = [];
      if (soort === "montage") {
        const opslag = root.storage.from(UPLOADS);
        for (let i = 0; i < lijst.length; i++) {
          const b = lijst[i], pad = rij.id + "/" + (i + 1) + "-" + crypto.randomUUID().slice(0, 8) + "." + UPLOAD_MIME[b.mime];
          const s = await opslag.createSignedUploadUrl(pad);
          if (s.error) throw new Error(s.error.message);
          uploads.push({ pad, naam: String(b.naam ?? "").replace(/[^\p{L}\p{N} ._()-]/gu, "").slice(0, 80) || "bestand", mime: b.mime, grootte: Number(b.grootte), adres: s.data.signedUrl });
        }
        await ok(root.from("mtf_social_videos").update({ uploads: uploads.map(({ adres: _a, ...rest }) => rest) }).eq("id", rij.id));
      }
      return antwoord(200, { ok: true, video: videoUit(rij), uploads: uploads.map((x) => ({ adres: x.adres, mime: x.mime })) });
    }
    if (actie === "video_verstuur") {
      if (!isId(body.id)) throw new Fout("id ontbreekt");
      const v = await ok(root.from("mtf_social_videos").select("id,status,uploads").eq("id", body.id).maybeSingle());
      if (!v || v.status !== "uploaden") throw new Fout("Aanvraag niet gevonden", 404);
      const r = await root.storage.from(UPLOADS).list(v.id, { limit: 50 });
      if (r.error) throw new Error(r.error.message);
      const aanwezig = new Map((r.data ?? []).map((o: Elk) => [v.id + "/" + o.name, o]));
      const uploads = (v.uploads ?? []).filter((x: Elk) => aanwezig.has(x.pad)).map((x: Elk) => ({ ...x, grootte: Number((aanwezig.get(x.pad) as Elk)?.metadata?.size ?? x.grootte) }));
      if (!uploads.length) throw new Fout("Het uploaden is niet gelukt. Probeer het opnieuw.");
      const rij = await ok(root.from("mtf_social_videos").update({ uploads, status: "aangevraagd", bijgewerkt_op: nu() }).eq("id", v.id).select(VIDEO_VELDEN).single());
      return antwoord(200, { ok: true, video: videoUit(rij), gemist: (v.uploads ?? []).length - uploads.length });
    }
    if (actie === "video_annuleer") {
      if (!isId(body.id)) throw new Fout("id ontbreekt");
      const rij = await ok(root.from("mtf_social_videos").update({ status: "geannuleerd", bijgewerkt_op: nu() }).eq("id", body.id).in("status", ["uploaden", "aangevraagd", "mislukt"]).select("id,uploads").maybeSingle());
      if (!rij) throw new Fout("Deze aanvraag is al in de maak en kan niet meer worden ingetrokken.", 409);
      const paden = (rij.uploads ?? []).map((x: Elk) => x.pad).filter(Boolean);
      if (paden.length) { await root.storage.from(UPLOADS).remove(paden); await root.from("mtf_social_videos").update({ uploads: [] }).eq("id", rij.id); }
      return antwoord(200, { ok: true });
    }
    if (actie === "video_status") {
      if (!isId(body.id)) throw new Fout("id ontbreekt");
      const status = String(body.status ?? "");
      if (!["klaar", "geplaatst"].includes(status)) throw new Fout("Onbekende status");
      const rij = await ok(root.from("mtf_social_videos").update({ status, geplaatst_op: status === "geplaatst" ? nu() : null, geplaatst_door: status === "geplaatst" ? wie.naam : null, bijgewerkt_op: nu() }).eq("id", body.id).in("status", ["klaar", "geplaatst"]).select(VIDEO_VELDEN).maybeSingle());
      if (!rij) throw new Fout("Video niet gevonden", 404);
      return antwoord(200, { ok: true, video: videoUit(rij) });
    }
    throw new Fout("Onbekende actie");
  } catch (e) {
    if (e instanceof Fout) return antwoord(e.status, { fout: e.message });
    console.error("mtf-socials", e);
    return antwoord(500, { fout: "Er ging iets mis. Probeer het opnieuw." });
  }
});
