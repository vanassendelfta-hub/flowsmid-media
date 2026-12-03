"""Bouwt de kapperspagina uit de live Flowsmid-onderdelen (stijl, intro, menu) plus eigen inhoud."""
import re, pathlib, shutil

B = pathlib.Path(__file__).parent
bron = B / "bron"
werk = (bron / "werk.html").read_text()
home = (bron / "home.html").read_text()

# 1. Stijl: alles van /werk (basis, knoppen, nav, cta, footer, menu), zonder de carrousel-kop
w_css = werk[werk.find("<style>") + 7: werk.find("</style>")]
h_css = home[home.find("<style>") + 7: home.find("</style>")]
a = h_css.find("/* ===== Titelscherm ===== */")
intro_css = h_css[a: h_css.find("/* ===== Extra beweging ===== */")]
assert len(intro_css) > 3000
pagina_css = (B / "pagina.css").read_text()

# 2. Intro (titelscherm) van de homepage, met een eigen slogan
i = home.find('<div class="titel" id="intro"'); j = home.find("<header", i)
intro_html = home[i:j].strip()
intro_html = intro_html.replace('src="assets/flowsmid-woordmerk-kleur-donkere-achtergrond.svg"', 'src="/assets/flowsmid-woordmerk-kleur-donkere-achtergrond.svg"')
intro_html = intro_html.replace('href="/mijn/"', 'href="https://flowsmid.nl/mijn/"')
intro_html = intro_html.replace('Software op maat. <b>Eerst gratis proberen.</b>', 'Je eigen afsprakensite. <b>Eerst gratis proberen.</b>')
intro_html = intro_html.replace('aria-label="Welkom bij Flowsmid"', 'aria-label="Welkom bij Flowsmid voor kappers en barbers"')
assert "Je eigen afsprakensite" in intro_html and "/assets/flowsmid-woordmerk" in intro_html

# 3. Scripts: nav + onthullen (home), intro (home), menu (werk)
def script_vanaf(tekst, marker):
    p = tekst.find(marker); s = tekst.rfind("<script>", 0, p); e = tekst.find("</script>", p) + 9
    assert p > 0 and s >= 0
    return tekst[s:e]
js_nav = script_vanaf(home, "var nav = document.getElementById('nav');")
js_intro = script_vanaf(home, "/* Titelscherm: deeltjesstroom")
js_menu = script_vanaf(werk, "// nav.mjs: menu rechtsboven")

body = (B / "pagina.html").read_text()
for oud, nieuw in [
    ("c0 4.5-3.2 8-8 9-4.800-1-8-4.500-8-9V6z", "c0 4.5-3.2 8-8 9-4.8-1-8-4.5-8-9V6z"),
    ("Loop je vast, dan help ik je per mail of telefoon.", "Loop je vast, dan helpen we je per mail of telefoon."),
    ("<h3>Ik bouw je site</h3>", "<h3>We bouwen je site</h3>"),
    ("Ik houd de site in de lucht en help je als er iets is.", "We houden de site in de lucht en helpen je als er iets is."),
    ("dan registreer ik hem voor", "dan registreren we hem voor"),
    ("Dan pas ik het één keer kosteloos aan", "Dan passen we het één keer kosteloos aan"),
    ("dan doe ik dat voor", "dan doen we dat voor"),
    ("en ik bouw gratis een demo", "en we bouwen gratis een demo"),
]:
    assert oud in body, oud
    body = body.replace(oud, nieuw)

html = f"""<!doctype html>
<html lang="nl">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>Afsprakensite voor kappers en barbers · Flowsmid</title>
<meta name="description" content="Je eigen website met online afspraken, in jouw stijl. Voor kappers en barbers. Eerst een gratis proefperiode, daarna een vast bedrag per maand.">
<link rel="canonical" href="https://kappers.flowsmid.nl/">
<meta property="og:title" content="Afsprakensite voor kappers en barbers · Flowsmid">
<meta property="og:description" content="Je eigen website met online afspraken, in jouw stijl. Eerst een gratis proefperiode, daarna een vast bedrag per maand.">
<meta property="og:type" content="website">
<meta property="og:url" content="https://kappers.flowsmid.nl/">
<link rel="icon" href="/assets/favicon.svg" type="image/svg+xml">
<link rel="preconnect" href="https://fonts.googleapis.com">
<link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
<link href="https://fonts.googleapis.com/css2?family=DM+Sans:opsz,wght@9..40,400;9..40,500;9..40,700;9..40,800&display=swap" rel="stylesheet">
<style>{w_css}
  {intro_css}{pagina_css}</style>
</head>
<body>
<script>
  (function () {{
    var d = document.documentElement; d.classList.add('js');
    d.classList.add('intro-aan');
  }})();
</script>

{intro_html}

{body}
{js_nav}
{js_intro}
{js_menu}
</body>
</html>
"""
uit = B / "site"
(uit / "assets").mkdir(parents=True, exist_ok=True)
(uit / "index.html").write_text(html)
for bron_naam, doel in [("logo-donker.svg", "flowsmid-logo-horizontaal-kleur-donkere-achtergrond.svg"), ("logo-licht.svg", "flowsmid-logo-horizontaal-kleur.svg"),
                        ("woordmerk-donker.svg", "flowsmid-woordmerk-kleur-donkere-achtergrond.svg"), ("favicon.svg", "favicon.svg")]:
    shutil.copy(bron / bron_naam, uit / "assets" / doel)
(uit / "img").mkdir(exist_ok=True)
for f in (B / "img").glob("*.jpg"): shutil.copy(f, uit / "img" / f.name)
print("index.html", len(html), "bytes;", sorted(p.name for p in (uit / "assets").iterdir()))
