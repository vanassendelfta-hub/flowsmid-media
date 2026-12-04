#!/usr/bin/env python3
"""Maakt een staande video (reel, 1080 x 1920, 30 beelden per seconde, zonder muziek) voor Mom's Thai Food,
in dezelfde stijl als het artwork van maak.py: zwart, goud, schreefletter, logo, gouden prijsrondje.

Gebruik:  python3 maak_video.py video.json videos/JJJJ-MM-DD/naam
Maakt:    videos/JJJJ-MM-DD/naam-reel.mp4     de video
          videos/JJJJ-MM-DD/naam-poster.jpg   stilstaand beeld voor in de app

video.json:
{
  "poster": 1,                                 nummer van de scène (vanaf 0) voor het stilstaande beeld; standaard de tweede
  "scenes": [
    {"soort": "titel",   "label": "Uit Mom's keuken", "kop": "Pad Mama Kip", "sub": "Nieuw op het menu", "duur": 2.4},
    {"soort": "gerecht", "label": "...", "kop": "Pad Mama Kip", "sub": "Gewokte noodles met kip, ei en groenten",
                         "foto": "beeld/gerechten/pad-mama-kip.jpg", "prijs": "€18,00", "prijs_label": "voor",
                         "prijs_oud": "€19,50", "strook": "Nieuw", "regels": ["...", "..."], "duur": 5},
    {"soort": "beeld",   "beeld": "pad/naar/foto.jpg of filmpje.mp4", "start": 0, "label": "...", "kop": "...", "sub": "...", "duur": 3.5},
    {"soort": "tekst",   "label": "...", "kop": "...", "regels": ["...", "...", "..."], "duur": 3.5},
    {"soort": "slot",    "kop": "Zin gekregen?", "sub": "...", "knop": "Bestel via momsthaifood.nl",
                         "voet": "Bezorgen en afhalen · Spijkenisse, Hoogvliet e.o.", "duur": 3}
  ]
}

Soorten scènes:
  titel    logo groot in het midden, met label, kop en sub (opening)
  gerecht  kop, echte foto van het gerecht (op zwart, zoals in het artwork), prijsrondje en hooguit 3 regels
  beeld    een eigen foto of filmpje beeldvullend, met onderin label, kop en sub (voor opnames uit de keuken)
  tekst    alleen tekst: kop en hooguit 3 regels
  slot     logo, kop, bestelknop en voetregel (einde)

Alleen "soort" is verplicht; "kop" bij alles behalve beeld. Een pad is relatief aan deze map of volledig.
Een filmpje wordt beeldvullend bijgesneden; is het korter dan "duur", dan wordt de scène zo lang als het filmpje.
Het script stopt met een foutmelding als tekst niet past. Maak de tekst dan korter en probeer opnieuw.
Bekijk de poster en een paar beelden uit de video altijd zelf voordat je hem klaarzet (zie README).

Beelden bekijken zonder de hele video te maken:
          python3 maak_video.py video.json /tmp/proef --proef     (maakt per scène één beeld: proef-0.jpg, proef-1.jpg, ...)
"""
import base64, html, json, mimetypes, os, pathlib, shutil, subprocess, sys, tempfile

HIER = pathlib.Path(__file__).resolve().parent
B, H, FPS = 1080, 1920, 30
DUUR = {"titel": 2.4, "gerecht": 5.0, "beeld": 3.5, "tekst": 3.5, "slot": 3.0}
FILM = {".mp4", ".mov", ".m4v", ".webm"}
X264 = ["-c:v", "libx264", "-preset", "medium", "-crf", "20", "-pix_fmt", "yuv420p", "-r", str(FPS),
        "-video_track_timescale", "15360", "-movflags", "+faststart"]

CSS = """
*{box-sizing:border-box}html,body{margin:0}
body{width:1080px;height:1920px;background:#08080c;color:#f3ead8;font-family:Georgia,Gelasio,"Liberation Serif",serif;position:relative;overflow:hidden}
body.los{background:transparent}
.gloed{position:absolute;inset:0;background:radial-gradient(ellipse 80% 46% at 50% 54%,rgba(233,169,42,.16),transparent 70%),radial-gradient(ellipse 90% 30% at 50% 0%,rgba(148,12,13,.20),transparent 70%)}
.kader{position:absolute;inset:26px;border:2px solid rgba(255,202,89,.55);border-radius:6px;z-index:5}
.kader::after{content:"";position:absolute;inset:8px;border:1px solid rgba(255,202,89,.22);border-radius:3px}
.scene{position:absolute;inset:0}
.in{position:absolute;inset:0;padding:240px 84px 340px;display:flex;flex-direction:column;align-items:center;text-align:center}
.midden-uit{justify-content:center}
.logo{height:150px;width:auto;flex:none;filter:drop-shadow(0 6px 18px rgba(0,0,0,.6))}
.logo.groot{height:330px}
.label{flex:none;margin-top:30px;font-family:"Helvetica Neue",Helvetica,"Liberation Sans",Arial,sans-serif;font-size:27px;letter-spacing:.34em;text-transform:uppercase;color:#dfbd77;display:flex;align-items:center;gap:22px;white-space:nowrap}
.label::before,.label::after{content:"";width:64px;height:1px;background:linear-gradient(90deg,transparent,#dfbd77)}
.label::after{transform:scaleX(-1)}
h1{flex:none;margin:18px 0 0;font-weight:400;font-size:118px;line-height:1.04;color:#ffca59;text-wrap:balance;text-shadow:0 2px 0 rgba(0,0,0,.5);max-width:100%}
.sub{flex:none;margin-top:18px;font-size:40px;line-height:1.25;color:#f3ead8;text-wrap:balance}
.midden{flex:1;min-height:0;width:100%;position:relative;margin:26px 0 16px;display:flex;align-items:center;justify-content:center}
.foto{max-width:100%;max-height:100%;display:block;mix-blend-mode:lighten;-webkit-mask-image:linear-gradient(90deg,transparent,#000 13%,#000 87%,transparent),linear-gradient(180deg,transparent,#000 9%,#000 91%,transparent);-webkit-mask-composite:source-in;mask-composite:intersect}
.strook{position:absolute;top:8px;left:50%;margin-left:0;background:linear-gradient(180deg,#b01214,#7d0a0b);color:#fff4de;font-family:"Helvetica Neue",Helvetica,"Liberation Sans",Arial,sans-serif;font-weight:700;font-size:32px;letter-spacing:.06em;text-transform:uppercase;padding:14px 32px;border-radius:8px;box-shadow:0 10px 30px rgba(0,0,0,.55);white-space:nowrap;z-index:3}
.prijs{position:absolute;right:0;bottom:6px;width:250px;height:250px;border-radius:50%;background:radial-gradient(circle at 35% 28%,#ffe7ad,#ffca59 45%,#e9a92a);color:#1a1206;display:flex;flex-direction:column;align-items:center;justify-content:center;box-shadow:0 14px 40px rgba(0,0,0,.6),inset 0 0 0 5px rgba(255,255,255,.28);z-index:3}
.prijs small{font-family:"Helvetica Neue",Helvetica,"Liberation Sans",Arial,sans-serif;font-size:23px;letter-spacing:.2em;text-transform:uppercase;font-weight:700;opacity:.8}
.prijs b{font-size:64px;line-height:1.02;font-weight:700}
.prijs s{font-size:34px;opacity:.72}
.regels{flex:none;display:grid;gap:14px;font-size:39px;line-height:1.28;color:#f3ead8;text-wrap:balance;max-width:900px}
.tekst .regels{font-size:52px;gap:34px;margin-top:60px}
.tekst .regels div{padding-bottom:34px;border-bottom:1px solid rgba(255,202,89,.25)}
.tekst .regels div:last-child{border-bottom:0;padding-bottom:0}
.knop{flex:none;margin-top:54px;background:linear-gradient(180deg,#ffd77d,#f2b43c);color:#1a1206;font-family:"Helvetica Neue",Helvetica,"Liberation Sans",Arial,sans-serif;font-weight:700;font-size:42px;padding:26px 58px;border-radius:999px;box-shadow:0 12px 34px rgba(233,169,42,.35);white-space:nowrap}
.voet{flex:none;margin-top:34px;font-family:"Helvetica Neue",Helvetica,"Liberation Sans",Arial,sans-serif;font-size:25px;letter-spacing:.12em;text-transform:uppercase;color:#bdb5a8;white-space:nowrap}
/* Beeldvullende foto of filmpje met tekst onderin */
.vol{position:absolute;inset:0;overflow:hidden}
.vol img{width:100%;height:100%;object-fit:cover;display:block}
.sluier{position:absolute;inset:0;background:linear-gradient(180deg,rgba(8,8,12,.72),rgba(8,8,12,0) 24%,rgba(8,8,12,0) 46%,rgba(8,8,12,.86) 76%,rgba(8,8,12,.94))}
.onderin{position:absolute;left:84px;right:84px;bottom:350px;display:flex;flex-direction:column;align-items:center;text-align:center}
.onderin h1{font-size:92px;text-shadow:0 3px 18px rgba(0,0,0,.8)}
.onderin .sub{text-shadow:0 2px 12px rgba(0,0,0,.9)}
.bovenin{position:absolute;left:0;right:0;top:236px;display:flex;justify-content:center}
.bovenin .logo{height:128px}
/* Beweging: alles staat stil tot het script de tijd zet */
.a{animation:op .65s cubic-bezier(.2,.8,.2,1) both;animation-delay:calc(var(--d)*1s)}
.logo.a{animation-name:logoIn;animation-duration:.8s;animation-timing-function:cubic-bezier(.2,.9,.3,1.15)}
.prijs.a{animation-name:pop;animation-duration:.6s;animation-timing-function:cubic-bezier(.2,.9,.3,1.3)}
.strook.a{animation-name:strook;animation-duration:.5s}
.foto.a{animation:zoom calc(var(--duur)*1s) linear both,vervaag .8s ease both;animation-delay:0s,calc(var(--d)*1s)}
.vol.a{animation-name:zoom;animation-duration:calc(var(--duur)*1s);animation-timing-function:linear;animation-delay:0s}
.vol.terug.a{animation-name:zoomuit}
.scene.wissel{background:#08080c;animation:wissel calc(var(--duur)*1s) linear both}
.scene.wissel.eerste{animation-name:wisselEerste}
.scene.wissel.laatste{animation-name:wisselLaatste}
*{animation-play-state:paused!important}
@keyframes op{from{opacity:0;transform:translateY(46px)}to{opacity:1;transform:none}}
@keyframes logoIn{from{opacity:0;transform:scale(.5) rotate(-10deg)}to{opacity:1;transform:none}}
@keyframes pop{from{opacity:0;transform:scale(.2) rotate(-20deg)}to{opacity:1;transform:rotate(6deg)}}
@keyframes strook{from{opacity:0;transform:translateX(-50%) rotate(-2deg) scale(1.5)}to{opacity:1;transform:translateX(-50%) rotate(-2deg)}}
@keyframes vervaag{from{opacity:0}to{opacity:1}}
@keyframes zoom{from{transform:scale(1)}to{transform:scale(1.09)}}
@keyframes zoomuit{from{transform:scale(1.09)}to{transform:scale(1)}}
@keyframes wissel{0%{opacity:0}PIN%{opacity:1}PUIT%{opacity:1}100%{opacity:0}}
@keyframes wisselEerste{0%{opacity:1}PUIT%{opacity:1}100%{opacity:0}}
@keyframes wisselLaatste{0%{opacity:0}PIN%{opacity:1}100%{opacity:1}}
"""

JS = """
(function(){
  var an=document.getAnimations();
  window.zet=function(t){for(var i=0;i<an.length;i++)an[i].currentTime=t*1000;};
  window.zet(RUST);
  var f=[],h1=document.querySelector('h1');
  function regels(el){return Math.round(el.getBoundingClientRect().height/parseFloat(getComputedStyle(el).lineHeight));}
  if(h1){var g=parseFloat(getComputedStyle(h1).fontSize);
    while((regels(h1)>2||h1.scrollWidth>h1.clientWidth+1)&&g>64){g-=4;h1.style.fontSize=g+'px';}
    if(regels(h1)>2)f.push('de kop is te lang');}
  var m=document.querySelector('.midden');
  if(m&&m.getBoundingClientRect().height<470)f.push('te weinig ruimte voor de foto (maak sub of regels korter)');
  var i=document.querySelector('.in');
  if(i&&i.lastElementChild&&i.lastElementChild.getBoundingClientRect().bottom>1610)f.push('de tekst loopt onder uit het beeld');
  if(i&&i.firstElementChild&&i.firstElementChild.getBoundingClientRect().top<200)f.push('te veel tekst: het loopt boven uit het beeld');
  var o=document.querySelector('.onderin');
  if(o&&o.getBoundingClientRect().top<900)f.push('te veel tekst onderin het beeld');
  document.querySelectorAll('.strook,.knop,.voet,.label,.sub,.regels').forEach(function(e){var r=e.getBoundingClientRect();if(r.left<50||r.right>1030)f.push('te breed: '+e.className);});
  document.documentElement.setAttribute('data-controle',f.length?f.join('; '):'goed');
})();
"""


def data_uri(pad: pathlib.Path) -> str:
    soort = mimetypes.guess_type(pad.name)[0] or "image/jpeg"
    return f"data:{soort};base64," + base64.b64encode(pad.read_bytes()).decode()


def vind(pad: str) -> pathlib.Path:
    p = pathlib.Path(pad)
    if not p.is_absolute(): p = HIER / p
    if not p.is_file(): sys.exit(f"Bestand niet gevonden: {pad}")
    return p


def is_film(s: dict) -> bool:
    return s["soort"] == "beeld" and pathlib.Path(s["beeld"]).suffix.lower() in FILM


def pagina(s: dict, plek: str, los: bool = False) -> str:
    """De HTML van één scène. plek: "eerste", "tussen" of "laatste". los: alleen de tekstlaag, doorzichtig (voor over een filmpje)."""
    e = lambda t: html.escape(str(t))
    duur, soort = s["duur"], s["soort"]
    logo = data_uri(HIER / "beeld/logo.png")
    stap = [-0.5 if plek == "eerste" else 0.0]      # de eerste scène begint met het logo al in beeld
    def a(extra: float = 0.0, wacht: float = 0.22) -> str:
        d = stap[0] + extra; stap[0] += wacht
        return f'style="--d:{d:.2f}"'
    label = lambda: f'<div class="label a" {a()}>{e(s["label"])}</div>' if s.get("label") else ""
    kop = lambda: f'<h1 class="a" {a()}>{e(s["kop"])}</h1>' if s.get("kop") else ""
    sub = lambda: f'<div class="sub a" {a()}>{e(s["sub"])}</div>' if s.get("sub") else ""
    def regels() -> str:
        if not s.get("regels"): return ""
        return '<div class="regels">' + "".join(f'<div class="a" {a(wacht=.4)}>{e(r)}</div>' for r in s["regels"][:3]) + "</div>"

    if soort == "titel":
        inhoud = f'<div class="in midden-uit"><img class="logo groot a" {a(wacht=.35)} src="{logo}" alt="">{label()}{kop()}{sub()}</div>'
    elif soort == "gerecht":
        delen = [f'<img class="logo a" {a()} src="{logo}" alt="">', label(), kop(), sub()]
        foto = f'<img class="foto a" {a(.05, 0)} src="{data_uri(vind(s["foto"]))}" alt="">'
        strook = f'<div class="strook a" {a(.5, 0)}>{e(s["strook"])}</div>' if s.get("strook") else ""
        stap[0] += .25
        prijs = ""
        if s.get("prijs"):
            prijs = (f'<div class="prijs a" {a(.2)}>' + (f'<small>{e(s["prijs_label"])}</small>' if s.get("prijs_label") else "")
                     + f'<b>{e(s["prijs"])}</b>' + (f'<s>{e(s["prijs_oud"])}</s>' if s.get("prijs_oud") else "") + "</div>")
        delen.append(f'<div class="midden">{foto}{strook}{prijs}</div>')
        delen.append(regels())
        inhoud = f'<div class="in">{"".join(delen)}</div>'
    elif soort == "beeld":
        media = "" if (los or is_film(s)) else f'<div class="vol a{" terug" if s.get("terug") else ""}"><img src="{data_uri(vind(s["beeld"]))}" alt=""></div>'
        stap[0] = .35
        inhoud = (f'{media}<div class="sluier"></div><div class="bovenin"><img class="logo" src="{logo}" alt=""></div>'
                  f'<div class="onderin">{label()}{kop()}{sub()}</div>')
    elif soort == "tekst":
        inhoud = f'<div class="in midden-uit tekst"><img class="logo a" {a()} src="{logo}" alt="">{label()}{kop()}{regels()}</div>'
    elif soort == "slot":
        knop = f'<div class="knop a" {a(.1)}>{e(s["knop"])}</div>' if s.get("knop") else ""
        voet = f'<div class="voet a" {a(.1)}>{e(s["voet"])}</div>' if s.get("voet") else ""
        inhoud = f'<div class="in midden-uit"><img class="logo groot a" {a(wacht=.3)} src="{logo}" alt="">{kop()}{sub()}{knop}{voet}</div>'
    else:
        sys.exit(f'Onbekende soort scène: {soort}')

    wissel = .32
    css = CSS.replace("PIN", f"{wissel / duur * 100:.3f}").replace("PUIT", f"{(1 - wissel / duur) * 100:.3f}")
    rust = min(duur - .5, max(duur * .75, stap[0] + .8))            # moment waarop alles in beeld staat
    js = JS.replace("RUST", f"{rust:.2f}")
    achter = "" if los else '<div class="gloed"></div>'
    if stap[0] + .6 > duur - .3: sys.exit(f'Scène van soort {soort} is te kort voor zoveel tekst: maak "duur" minstens {stap[0] + 1.4:.1f}')
    klasse = "" if los else f"wissel {plek}"
    return (f'<!doctype html><html lang="nl"><head><meta charset="utf-8"><style>{css}</style></head>'
            f'<body class="{"los" if los else ""}" style="--duur:{duur}"><div class="scene {klasse}">{achter}{inhoud}</div>'
            f'<div class="kader"></div><script>{js}</script></body></html>'), rust


def ffmpeg(args: list, invoer=None):
    r = subprocess.run(["ffmpeg", "-hide_banner", "-loglevel", "error", "-y"] + args, input=invoer, capture_output=True)
    if r.returncode != 0: sys.exit("ffmpeg: " + r.stderr.decode(errors="replace")[-800:])


def filmduur(pad: pathlib.Path) -> float:
    r = subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", str(pad)], capture_output=True, text=True)
    try: return float(r.stdout.strip())
    except ValueError: sys.exit(f"Dit filmpje is niet te lezen: {pad.name}")


def controleer(page, naam: str):
    c = page.evaluate("document.documentElement.getAttribute('data-controle')")
    if c != "goed": sys.exit(f"Past niet (scène {naam}): {c}")


def maak(video: dict, doel: pathlib.Path, proef: bool):
    from playwright.sync_api import sync_playwright
    scenes = video.get("scenes") or []
    if not scenes: sys.exit('"scenes" ontbreekt in video.json')
    for s in scenes:
        if s.get("soort") not in DUUR: sys.exit(f'Onbekende soort scène: {s.get("soort")}')
        if s["soort"] != "beeld" and not s.get("kop"): sys.exit(f'"kop" ontbreekt in een scène van soort {s["soort"]}')
        if s["soort"] == "gerecht" and not s.get("foto"): sys.exit('"foto" ontbreekt in een scène van soort gerecht (gebruik anders soort tekst)')
        if s["soort"] == "beeld" and not s.get("beeld"): sys.exit('"beeld" ontbreekt in een scène van soort beeld')
        s["duur"] = float(s.get("duur") or DUUR[s["soort"]])
        if is_film(s):
            over = filmduur(vind(s["beeld"])) - float(s.get("start") or 0)
            if over < 1.2: sys.exit(f'Het filmpje {s["beeld"]} is te kort vanaf "start"')
            s["duur"] = min(s["duur"], round(over - .05, 2))
        if not 1.2 <= s["duur"] <= 12: sys.exit("Een scène duurt tussen 1,2 en 12 seconden")
    totaal = sum(s["duur"] for s in scenes)
    if totaal > 60: sys.exit(f"De video wordt {totaal:.0f} seconden; houd het onder de 60")
    poster_nr = int(video.get("poster", 1 if len(scenes) > 1 else 0))
    if not 0 <= poster_nr < len(scenes): poster_nr = 0
    doel.parent.mkdir(parents=True, exist_ok=True)
    uit_mp4, uit_jpg = doel.with_name(doel.name + "-reel.mp4"), doel.with_name(doel.name + "-poster.jpg")

    with tempfile.TemporaryDirectory() as tmp, sync_playwright() as pw:
        tmp = pathlib.Path(tmp)
        browser = pw.chromium.launch()
        page = browser.new_page(viewport={"width": B, "height": H}, device_scale_factor=1)
        delen = []
        for n, s in enumerate(scenes):
            plek = "eerste" if n == 0 else "laatste" if n == len(scenes) - 1 else "tussen"
            film = is_film(s)
            bron, rust = pagina(s, plek, los=film)
            (tmp / "s.html").write_text(bron, encoding="utf-8")
            page.goto((tmp / "s.html").as_uri()); page.wait_for_function("typeof window.zet==='function'")
            page.evaluate("document.fonts.ready.then(()=>1)")
            controleer(page, f"{n} ({s['soort']})")
            deel, klad = tmp / f"deel{n}.mp4", tmp / f"deel{n}.klad.mp4"
            if film:
                laag = tmp / f"laag{n}.png"
                page.screenshot(path=str(laag), omit_background=True)
                d, w = s["duur"], .32
                wis = (f",fade=t=in:st=0:d={w}:color=0x08080c" if n else "") + (f",fade=t=out:st={d - w:.2f}:d={w}:color=0x08080c" if plek != "laatste" else "")
                filt = (f"[0:v]scale={B}:{H}:force_original_aspect_ratio=increase,crop={B}:{H},fps={FPS},setsar=1[v];"
                        f"[1:v]format=rgba,loop=-1:1,fps={FPS},fade=t=in:st=0.25:d=0.5:alpha=1[o];"
                        f"[v][o]overlay=shortest=0,trim=duration={d},format=yuv420p{wis}[uit]")
                if proef:
                    ffmpeg(["-ss", str(float(s.get("start") or 0) + rust), "-i", str(vind(s["beeld"])), "-i", str(laag), "-filter_complex",
                            f"[0:v]scale={B}:{H}:force_original_aspect_ratio=increase,crop={B}:{H}[v];[v][1:v]overlay[uit]", "-map", "[uit]", "-frames:v", "1", "-q:v", "3",
                            str(doel.with_name(f"{doel.name}-{n}.jpg"))])
                    continue
                ffmpeg(["-ss", str(float(s.get("start") or 0)), "-t", str(d + .2), "-i", str(vind(s["beeld"])), "-i", str(laag),
                        "-filter_complex", filt, "-map", "[uit]", "-an", "-t", str(d)] + X264 + [str(klad)])
                if n == poster_nr:
                    ffmpeg(["-ss", f"{rust:.2f}", "-i", str(klad), "-frames:v", "1", "-q:v", "3", str(uit_jpg)])
            else:
                if proef:
                    page.evaluate(f"zet({rust})")
                    page.screenshot(path=str(doel.with_name(f"{doel.name}-{n}.jpg")), type="jpeg", quality=92)
                    continue
                beelden = round(s["duur"] * FPS)
                p = subprocess.Popen(["ffmpeg", "-hide_banner", "-loglevel", "error", "-y", "-f", "image2pipe", "-c:v", "mjpeg", "-framerate", str(FPS), "-i", "-", "-an", "-vf", "scale=in_range=full:out_range=tv,format=yuv420p", "-color_range", "tv"] + X264 + [str(klad)],
                                     stdin=subprocess.PIPE, stderr=subprocess.PIPE)
                for i in range(beelden):
                    page.evaluate(f"zet({i / FPS:.4f})")
                    p.stdin.write(page.screenshot(type="jpeg", quality=92))
                p.stdin.close()
                if p.wait() != 0: sys.exit("ffmpeg: " + p.stderr.read().decode(errors="replace")[-800:])
                if n == poster_nr:
                    page.evaluate(f"zet({rust})")
                    page.screenshot(path=str(uit_jpg), type="jpeg", quality=90)
            os.replace(klad, deel)
            delen.append(deel)
            print(f"  scène {n} ({s['soort']}, {s['duur']:.1f} s) klaar", flush=True)
        browser.close()
        if proef:
            print(f"Proefbeelden: {doel.name}-0.jpg t/m {doel.name}-{len(scenes) - 1}.jpg"); return
        lijst = tmp / "lijst.txt"
        lijst.write_text("".join(f"file '{d}'\n" for d in delen), encoding="utf-8")
        stil, klad = tmp / "stil.mp4", tmp / "uit.klad.mp4"
        ffmpeg(["-f", "concat", "-safe", "0", "-i", str(lijst), "-c", "copy", str(stil)])
        # Een stille geluidsband erbij: sommige apps weigeren een video zonder geluidsspoor.
        ffmpeg(["-i", str(stil), "-f", "lavfi", "-i", "anullsrc=channel_layout=stereo:sample_rate=44100", "-map", "0:v", "-map", "1:a",
                "-c:v", "copy", "-c:a", "aac", "-b:a", "64k", "-shortest", "-movflags", "+faststart", str(klad)])
        shutil.move(str(klad), uit_mp4)
    print(f"{uit_mp4}  {uit_mp4.stat().st_size // 1024} kB  {filmduur(uit_mp4):.1f} s")
    print(f"{uit_jpg}  {uit_jpg.stat().st_size // 1024} kB")


if __name__ == "__main__":
    args = [x for x in sys.argv[1:] if x != "--proef"]
    if len(args) != 2: sys.exit(__doc__)
    maak(json.loads(pathlib.Path(args[0]).read_text(encoding="utf-8")), pathlib.Path(args[1]), "--proef" in sys.argv)
