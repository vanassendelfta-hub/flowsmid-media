#!/usr/bin/env python3
"""Maakt het artwork voor één social post van Mom's Thai Food, in de stijl van @moms_thaifood:
zwart, goud, schreefletter, logo bovenaan, gouden prijsrondje en een gouden bestelknop.

Gebruik:  python3 maak.py post.json posts/JJJJ-MM-DD/naam
Maakt:    posts/JJJJ-MM-DD/naam-post.jpg   (1080 x 1350, feed van Instagram en Facebook)
          posts/JJJJ-MM-DD/naam-story.jpg  (1080 x 1920, story)

post.json (alleen "kop" is verplicht):
{
  "label": "Uit Mom's keuken",                 klein etiket boven de kop
  "kop": "Chicken Wings",                      de grote gouden kop, 1 tot 5 woorden
  "sub": "6 krokante chicken wings",           regel onder de kop
  "foto": "beeld/gerechten/chicken-wings.jpg", echte foto van het gerecht; zonder foto wordt het een tekstpost
  "prijs": "€5,00",                            in het gouden rondje
  "prijs_label": "nu",                         klein woord boven de prijs ("voor", "nu", "vanaf")
  "prijs_oud": "€5,75",                        doorgestreept onder de prijs
  "strook": "Actie t/m zondag 6 december",     rood lint boven de foto (actie, nieuw, laatste dag)
  "regels": ["...", "..."],                    hooguit 3 korte regels onder de foto (bij een tekstpost: de inhoud)
  "knop": "Bestel via momsthaifood.nl",
  "voet": "Bezorgen en afhalen · Spijkenisse, Hoogvliet e.o."
}

Het script stopt met een foutmelding als de tekst niet past. Maak de tekst dan korter en probeer opnieuw.
Bekijk beide afbeeldingen altijd zelf voordat je ze klaarzet.
"""
import base64, html, json, mimetypes, pathlib, re, shutil, subprocess, sys, tempfile

HIER = pathlib.Path(__file__).resolve().parent

CSS = """
*{box-sizing:border-box}html,body{margin:0}
body{width:1080px;height:VAR_Hpx;background:#08080c;color:#f3ead8;font-family:Georgia,Gelasio,"Liberation Serif",serif;position:relative;overflow:hidden}
.gloed{position:absolute;inset:0;background:radial-gradient(ellipse 80% 46% at 50% 54%,rgba(233,169,42,.16),transparent 70%),radial-gradient(ellipse 90% 30% at 50% 0%,rgba(148,12,13,.20),transparent 70%)}
.kader{position:absolute;inset:26px;border:2px solid rgba(255,202,89,.55);border-radius:6px}
.kader::after{content:"";position:absolute;inset:8px;border:1px solid rgba(255,202,89,.22);border-radius:3px}
.in{position:absolute;inset:0;padding:PAD_Tpx 84px PAD_Bpx;display:flex;flex-direction:column;align-items:center;text-align:center}
.logo{height:LOGOpx;width:auto;flex:none;filter:drop-shadow(0 6px 18px rgba(0,0,0,.6))}
.label{flex:none;margin-top:26px;font-family:"Helvetica Neue",Helvetica,"Liberation Sans",Arial,sans-serif;font-size:25px;letter-spacing:.34em;text-transform:uppercase;color:#dfbd77;display:flex;align-items:center;gap:22px}
.label::before,.label::after{content:"";width:64px;height:1px;background:linear-gradient(90deg,transparent,#dfbd77)}
.label::after{transform:scaleX(-1)}
h1{flex:none;margin:16px 0 0;font-weight:400;font-size:112px;line-height:1.04;color:#ffca59;text-wrap:balance;text-shadow:0 2px 0 rgba(0,0,0,.5);max-width:100%}
.sub{flex:none;margin-top:16px;font-size:36px;line-height:1.25;color:#f3ead8;text-wrap:balance}
.midden{flex:1;min-height:0;width:100%;position:relative;margin:18px 0 10px;display:flex;align-items:center;justify-content:center}
.foto{max-width:100%;max-height:100%;display:block;mix-blend-mode:lighten;-webkit-mask-image:linear-gradient(90deg,transparent,#000 13%,#000 87%,transparent),linear-gradient(180deg,transparent,#000 9%,#000 91%,transparent);-webkit-mask-composite:source-in;mask-composite:intersect}
.foto.vol{width:100%;height:100%;object-fit:cover;border-radius:28px}
.strook{position:absolute;top:8px;left:50%;transform:translateX(-50%) rotate(-2deg);background:linear-gradient(180deg,#b01214,#7d0a0b);color:#fff4de;font-family:"Helvetica Neue",Helvetica,"Liberation Sans",Arial,sans-serif;font-weight:700;font-size:30px;letter-spacing:.06em;text-transform:uppercase;padding:13px 30px;border-radius:8px;box-shadow:0 10px 30px rgba(0,0,0,.55);white-space:nowrap;z-index:3}
.prijs{position:absolute;right:6px;bottom:10px;width:228px;height:228px;border-radius:50%;background:radial-gradient(circle at 35% 28%,#ffe7ad,#ffca59 45%,#e9a92a);color:#1a1206;display:flex;flex-direction:column;align-items:center;justify-content:center;box-shadow:0 14px 40px rgba(0,0,0,.6),inset 0 0 0 5px rgba(255,255,255,.28);transform:rotate(6deg);z-index:3}
.prijs small{font-family:"Helvetica Neue",Helvetica,"Liberation Sans",Arial,sans-serif;font-size:21px;letter-spacing:.2em;text-transform:uppercase;font-weight:700;opacity:.8}
.prijs b{font-size:58px;line-height:1.02;font-weight:700}
.prijs s{font-size:31px;opacity:.72}
.regels{flex:none;display:grid;gap:10px;font-size:35px;line-height:1.28;color:#f3ead8;text-wrap:balance;max-width:880px}
.tekstpost .midden{flex:none;display:none}
.tekstpost .regels{flex:1;align-content:center;font-size:46px;gap:26px;margin:26px 0}
.tekstpost .regels div{padding-bottom:26px;border-bottom:1px solid rgba(255,202,89,.25)}
.tekstpost .regels div:last-child{border-bottom:0;padding-bottom:0}
.tekstpost .prijs{position:static;transform:rotate(-4deg);margin:10px auto 0}
.knop{flex:none;margin-top:26px;background:linear-gradient(180deg,#ffd77d,#f2b43c);color:#1a1206;font-family:"Helvetica Neue",Helvetica,"Liberation Sans",Arial,sans-serif;font-weight:700;font-size:35px;padding:21px 50px;border-radius:999px;box-shadow:0 12px 34px rgba(233,169,42,.35)}
.voet{flex:none;margin-top:20px;font-family:"Helvetica Neue",Helvetica,"Liberation Sans",Arial,sans-serif;font-size:24px;letter-spacing:.12em;text-transform:uppercase;color:#bdb5a8}
.vlag{position:absolute;left:0;right:0;height:10px;background:linear-gradient(180deg,#a51931 0 20%,#f4f5f8 20% 40%,#2d2a4a 40% 60%,#f4f5f8 60% 80%,#a51931 80%);opacity:.0}
"""

JS = """
(function(){
  var f=[],h1=document.querySelector('h1'),g=parseFloat(getComputedStyle(h1).fontSize);
  function regels(el){return Math.round(el.getBoundingClientRect().height/parseFloat(getComputedStyle(el).lineHeight));}
  while((regels(h1)>2||h1.scrollWidth>h1.clientWidth+1)&&g>64){g-=4;h1.style.fontSize=g+'px';}
  if(regels(h1)>2)f.push('de kop is te lang');
  var m=document.querySelector('.midden');
  if(m&&getComputedStyle(m).display!=='none'&&m.getBoundingClientRect().height<MINFOTO)f.push('te weinig ruimte voor de foto (maak sub of regels korter)');
  var i=document.querySelector('.in'),laatste=i.lastElementChild.getBoundingClientRect();
  if(laatste.bottom>document.body.clientHeight-40)f.push('de tekst loopt onder uit het beeld');
  document.querySelectorAll('.strook,.knop,.voet,.label').forEach(function(e){var r=e.getBoundingClientRect();if(r.left<40||r.right>1040)f.push('te breed: '+e.className);});
  document.documentElement.setAttribute('data-controle',f.length?f.join('; '):'goed');
})();
"""


def data_uri(pad: pathlib.Path) -> str:
    soort = mimetypes.guess_type(pad.name)[0] or "image/jpeg"
    return f"data:{soort};base64," + base64.b64encode(pad.read_bytes()).decode()


def pagina(p: dict, hoogte: int) -> str:
    e = lambda s: html.escape(str(s))
    story = hoogte > 1500
    css = (CSS.replace("VAR_H", str(hoogte)).replace("PAD_T", "250" if story else "70")
           .replace("PAD_B", "300" if story else "66").replace("LOGO", "210" if story else "170"))
    foto = p.get("foto")
    delen = [f'<img class="logo" src="{data_uri(HIER / "beeld/logo.png")}" alt="">']
    if p.get("label"): delen.append(f'<div class="label">{e(p["label"])}</div>')
    delen.append(f'<h1>{e(p["kop"])}</h1>')
    if p.get("sub"): delen.append(f'<div class="sub">{e(p["sub"])}</div>')
    prijs = ""
    if p.get("prijs"):
        prijs = '<div class="prijs">' + (f'<small>{e(p["prijs_label"])}</small>' if p.get("prijs_label") else "") + f'<b>{e(p["prijs"])}</b>' + (f'<s>{e(p["prijs_oud"])}</s>' if p.get("prijs_oud") else "") + "</div>"
    strook = f'<div class="strook">{e(p["strook"])}</div>' if p.get("strook") else ""
    regels = '<div class="regels">' + "".join(f"<div>{e(r)}</div>" for r in (p.get("regels") or [])[:3]) + "</div>" if p.get("regels") else ""
    if foto:
        fp = HIER / foto
        if not fp.is_file(): sys.exit(f"Foto niet gevonden: {foto}")
        vol = " vol" if p.get("foto_vullend") else ""
        delen.append(f'<div class="midden"><img class="foto{vol}" src="{data_uri(fp)}" alt="">{strook}{prijs}</div>')
        if regels: delen.append(regels)
    else:
        if strook: delen.append(f'<div style="position:relative;height:84px;width:100%;flex:none;margin-top:22px">{strook}</div>')
        delen.append(regels or '<div class="regels"></div>')
        if prijs: delen.append(prijs)
    if p.get("knop"): delen.append(f'<div class="knop">{e(p["knop"])}</div>')
    if p.get("voet"): delen.append(f'<div class="voet">{e(p["voet"])}</div>')
    klasse = "" if foto else "tekstpost"
    js = JS.replace("MINFOTO", "430" if story else "330")
    return f'<!doctype html><html lang="nl"><head><meta charset="utf-8"><style>{css}</style></head><body class="{klasse}"><div class="gloed"></div><div class="kader"></div><div class="in">{"".join(delen)}</div><script>{js}</script></body></html>'


def chrome() -> str:
    for naam in ("google-chrome", "chromium", "chromium-browser", "google-chrome-stable"):
        if shutil.which(naam): return naam
    sys.exit("Chrome ontbreekt. Installeer het met: pip install playwright --break-system-packages && playwright install chromium (en pas chrome() aan), of gebruik een omgeving met google-chrome.")


def maak(p: dict, uit: pathlib.Path, hoogte: int):
    from PIL import Image
    with tempfile.TemporaryDirectory() as tmp:
        bron = pathlib.Path(tmp) / "a.html"; png = pathlib.Path(tmp) / "a.png"
        bron.write_text(pagina(p, hoogte), encoding="utf-8")
        basis = [chrome(), "--headless=new", "--no-sandbox", "--disable-gpu", "--hide-scrollbars", f"--window-size=1080,{hoogte}", "--force-device-scale-factor=1"]
        dom = subprocess.run(basis + ["--virtual-time-budget=3000", "--dump-dom", bron.as_uri()], capture_output=True, text=True, timeout=120).stdout
        m = re.search(r'data-controle="([^"]*)"', dom)
        if not m: sys.exit("Controle van de opmaak is mislukt (Chrome gaf geen pagina terug).")
        if m.group(1) != "goed": sys.exit(f"Past niet ({uit.name}): {html.unescape(m.group(1))}")
        subprocess.run(basis + ["--virtual-time-budget=3000", f"--screenshot={png}", bron.as_uri()], capture_output=True, timeout=120)
        if not png.is_file(): sys.exit("Chrome maakte geen afbeelding.")
        im = Image.open(png).convert("RGB")
        if im.size != (1080, hoogte): im = im.crop((0, 0, 1080, hoogte))
        uit.parent.mkdir(parents=True, exist_ok=True)
        im.save(uit, quality=92, optimize=True)
    print(f"{uit}  {uit.stat().st_size // 1024} kB")


if __name__ == "__main__":
    if len(sys.argv) != 3: sys.exit(__doc__)
    post = json.loads(pathlib.Path(sys.argv[1]).read_text(encoding="utf-8"))
    if not post.get("kop"): sys.exit('"kop" ontbreekt in post.json')
    doel = pathlib.Path(sys.argv[2])
    maak(post, doel.with_name(doel.name + "-post.jpg"), 1350)
    maak(post, doel.with_name(doel.name + "-story.jpg"), 1920)
