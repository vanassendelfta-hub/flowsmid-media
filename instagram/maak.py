#!/usr/bin/env python3
"""Maakt een Instagram-post (1080 x 1350 PNG) in de Flowsmid-stijl uit een JSON-bestand.

Gebruik:  python3 maak.py post.json uit.png

post.json:
{
  "label": "Voor kappers en barbers",          kort etiket boven de kop
  "kop": "Je eigen afsprakensite,",            eerste deel van de kop (wit)
  "kop_accent": "in jouw stijl.",              tweede deel (verloop)
  "punten": ["...", "...", "..."],             hooguit 3 korte regels
  "prijs": {"bedrag": "€ 49", "eenheid": "per maand", "klein": "regel onder het blok"},   optioneel
  "telefoon": "beeld/tel-jouwlogo.png",        optioneel; zonder telefoon wordt de tekst breder en groter
  "voet_links": "Vraag je gratis demo aan",
  "voet_rechts": "kappers.flowsmid.nl"
}
"""
import asyncio, html, json, pathlib, shutil, sys

HIER = pathlib.Path(__file__).resolve().parent
CSS = """
*{box-sizing:border-box}html,body{margin:0}
body{width:1080px;height:1350px;font-family:"DM Sans",system-ui,sans-serif;background:#13111C;color:#fff;position:relative;overflow:hidden}
.raster{position:absolute;inset:0;background-image:linear-gradient(rgba(196,181,253,.07) 1px,transparent 1px),linear-gradient(90deg,rgba(196,181,253,.07) 1px,transparent 1px);background-size:72px 72px;-webkit-mask-image:radial-gradient(ellipse 85% 60% at 50% 20%,#000 30%,transparent 80%)}
.g1{position:absolute;width:760px;height:760px;border-radius:50%;background:#6D28D9;filter:blur(150px);opacity:.55;top:-260px;right:-240px}
.g2{position:absolute;width:640px;height:640px;border-radius:50%;background:#3B82F6;filter:blur(150px);opacity:.28;bottom:-240px;left:-260px}
.in{position:absolute;inset:0;padding:76px 80px 70px;display:flex;flex-direction:column}
.logo{height:54px;width:auto;align-self:flex-start}
.label{margin-top:58px;align-self:flex-start;display:inline-flex;align-items:center;gap:12px;font-size:25px;font-weight:500;padding:10px 24px 10px 16px;border-radius:999px;background:rgba(196,181,253,.1);border:1.5px solid rgba(196,181,253,.25);color:#C4B5FD}
.label i{width:13px;height:13px;border-radius:50%;background:#3B82F6;box-shadow:0 0 0 6px rgba(59,130,246,.25)}
h1{font-size:98px;line-height:1.02;letter-spacing:-.035em;font-weight:800;margin:30px 0 0;text-wrap:balance}
h1 span{background:linear-gradient(90deg,#C4B5FD,#A78BFA 50%,#60A5FA);-webkit-background-clip:text;color:transparent}
.lang h1{font-size:82px}
.rij{flex:1;display:grid;grid-template-columns:1fr 318px;gap:48px;align-items:end;margin-top:20px;min-height:0}
.rij.zonder{grid-template-columns:1fr}
ul{list-style:none;margin:0 0 6px;padding:0;display:grid;gap:22px;font-size:33px;font-weight:500;color:rgba(255,255,255,.86)}
.zonder ul{font-size:40px;gap:30px}
li{display:flex;gap:18px;align-items:center}
li::before{content:"";flex:none;width:34px;height:34px;border-radius:50%;background:rgba(196,181,253,.14) url("data:image/svg+xml,%3Csvg xmlns='http://www.w3.org/2000/svg' viewBox='0 0 24 24' fill='none' stroke='%23C4B5FD' stroke-width='3.2' stroke-linecap='round' stroke-linejoin='round'%3E%3Cpath d='M6 12.5l4 4 8-9'/%3E%3C/svg%3E") center/20px no-repeat}
.prijs{margin-top:40px;display:inline-flex;align-items:baseline;gap:14px;padding:20px 30px;border-radius:26px;background:linear-gradient(90deg,#6D28D9,#5B4FE6 55%,#3B82F6);box-shadow:0 24px 60px -20px rgba(109,40,217,.9)}
.prijs b{font-size:60px;font-weight:800;letter-spacing:-.03em;line-height:1}.prijs span{font-size:26px;font-weight:500}
.klein{margin:16px 0 0;font-size:23px;line-height:1.35;color:rgba(255,255,255,.62)}
.tel{padding:10px;border-radius:52px;background:linear-gradient(160deg,#2A2540,#15121F);border:1.5px solid rgba(196,181,253,.3);box-shadow:0 50px 100px -30px rgba(109,40,217,.8);transform:rotate(3deg) translateY(-6px)}
.tel img{display:block;width:100%;height:556px;object-fit:cover;object-position:top;border-radius:42px}
.voet{margin-top:42px;display:flex;justify-content:space-between;align-items:center;gap:24px;font-size:27px;color:rgba(255,255,255,.7);border-top:1.5px solid rgba(196,181,253,.16);padding-top:28px}
.voet b{color:#fff;font-weight:700}
"""

def bouw(p):
    e = html.escape
    punten = "".join(f"<li>{e(x)}</li>" for x in p.get("punten", [])[:3])
    prijs = ""
    if p.get("prijs"):
        pr = p["prijs"]
        prijs = f'<div class="prijs"><b>{e(pr["bedrag"])}</b><span>{e(pr.get("eenheid",""))}</span></div>'
        if pr.get("klein"):
            prijs += '<p class="klein">' + "<br>".join(e(r) for r in pr["klein"].split("\n")) + "</p>"
    tel = f'<div class="tel"><img src="{e(p["telefoon"])}" alt=""></div>' if p.get("telefoon") else ""
    lang = " lang" if len(p["kop"] + p.get("kop_accent", "")) > 44 else ""
    return f"""<!doctype html><html lang="nl"><head><meta charset="utf-8"><style>{CSS}</style></head>
<body class="{lang.strip()}"><div class="raster"></div><div class="g1"></div><div class="g2"></div>
<div class="in">
  <img class="logo" src="beeld/logo.svg" alt="">
  <span class="label"><i></i>{e(p["label"])}</span>
  <h1>{e(p["kop"])}<br><span>{e(p.get("kop_accent",""))}</span></h1>
  <div class="rij{'' if tel else ' zonder'}"><div><ul>{punten}</ul>{prijs}</div>{tel}</div>
  <div class="voet"><span>{e(p.get("voet_links",""))}</span><b>{e(p.get("voet_rechts","flowsmid.nl"))}</b></div>
</div></body></html>"""

async def render(bron, uit):
    from playwright.async_api import async_playwright
    async with async_playwright() as pw:
        chrome = shutil.which("google-chrome") or shutil.which("chromium") or shutil.which("chromium-browser")
        b = await pw.chromium.launch(executable_path=chrome, args=["--no-sandbox", "--allow-file-access-from-files"]) if chrome else await pw.chromium.launch()
        pg = await b.new_page(viewport={"width": 1080, "height": 1350})
        await pg.goto(bron.as_uri()); await pg.wait_for_timeout(700)
        past = await pg.evaluate("(() => { const b = s => document.querySelector(s).getBoundingClientRect(); const tel = document.querySelector('.tel'), links = document.querySelector('.rij > div').lastElementChild.getBoundingClientRect(); return b('.voet').bottom <= 1300 && b('ul').top >= b('h1').bottom + 10 && b('h1').right <= 1010 && b('.label').right <= 1010 && links.bottom <= b('.voet').top - 10 && (!tel || (tel.getBoundingClientRect().bottom <= b('.voet').top + 8 && tel.getBoundingClientRect().top >= b('h1').bottom - 40)); })()")
        await pg.screenshot(path=str(uit)); await b.close()
        return past

if __name__ == "__main__":
    p = json.loads(pathlib.Path(sys.argv[1]).read_text())
    bron = HIER / "_post.html"; bron.write_text(bouw(p))
    past = asyncio.run(render(bron, pathlib.Path(sys.argv[2]).resolve()))
    print("klaar:", sys.argv[2], "| alles past" if past else "| LET OP: de tekst past niet, maak de kop of de punten korter")
