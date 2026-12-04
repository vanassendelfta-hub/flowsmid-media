#!/usr/bin/env python3
"""Maakt een Instagram-reel (1080 x 1920, 30 fps, 9 seconden, MP4) in de Flowsmid-stijl uit een JSON-bestand.

Gebruik:  python3 maak_video.py post.json uit.mp4
Schrijft ook uit.png: het laatste beeld, als omslag en als voorbeeld in de app.

post.json heeft dezelfde velden als bij maak.py: label, kop, kop_accent, punten (hooguit 3),
voet_links en voet_rechts. De velden prijs en telefoon worden hier niet gebruikt.
De tekst komt in stappen in beeld: kop, dan de punten één voor één, dan de afsluiter.
Er zit geen muziek in: die kiest Anthony in Instagram zelf.
"""
import asyncio, html, json, pathlib, shutil, subprocess, sys

HIER = pathlib.Path(__file__).resolve().parent
FPS, DUUR = 30, 9.0
CSS = """
*{box-sizing:border-box}html,body{margin:0}
body{width:1080px;height:1920px;font-family:"DM Sans",system-ui,sans-serif;background:#13111C;color:#fff;position:relative;overflow:hidden}
.raster{position:absolute;inset:0;background-image:linear-gradient(rgba(196,181,253,.07) 1px,transparent 1px),linear-gradient(90deg,rgba(196,181,253,.07) 1px,transparent 1px);background-size:72px 72px;-webkit-mask-image:radial-gradient(ellipse 85% 55% at 50% 25%,#000 30%,transparent 80%)}
.g1{position:absolute;width:900px;height:900px;border-radius:50%;background:#6D28D9;filter:blur(170px);opacity:.55;top:-260px;right:-300px}
.g2{position:absolute;width:760px;height:760px;border-radius:50%;background:#3B82F6;filter:blur(170px);opacity:.28;bottom:-240px;left:-300px}
.in{position:absolute;inset:0;padding:250px 80px 350px;display:flex;flex-direction:column}
.logo{height:60px;width:auto;align-self:flex-start}
.label{margin-top:70px;align-self:flex-start;display:inline-flex;align-items:center;gap:12px;font-size:29px;font-weight:500;padding:12px 28px 12px 18px;border-radius:999px;background:rgba(196,181,253,.1);border:1.5px solid rgba(196,181,253,.25);color:#C4B5FD}
.label i{width:14px;height:14px;border-radius:50%;background:#3B82F6;box-shadow:0 0 0 6px rgba(59,130,246,.25)}
h1{font-size:104px;line-height:1.03;letter-spacing:-.035em;font-weight:800;margin:36px 0 0;text-wrap:balance}
h1 span{display:block}
h1 .ac{background:linear-gradient(90deg,#C4B5FD,#A78BFA 50%,#60A5FA);-webkit-background-clip:text;color:transparent;padding-bottom:.12em}
.lang h1{font-size:88px}
ul{list-style:none;margin:70px 0 0;padding:0;display:grid;gap:22px;font-size:42px;font-weight:500;color:rgba(255,255,255,.92)}
li{display:flex;gap:22px;align-items:center;padding:26px 30px;border-radius:26px;background:rgba(196,181,253,.08);border:1.5px solid rgba(196,181,253,.18)}
li::before{content:"";flex:none;width:42px;height:42px;border-radius:50%;background:rgba(196,181,253,.16) url("data:image/svg+xml,%3Csvg xmlns='http://www.w3.org/2000/svg' viewBox='0 0 24 24' fill='none' stroke='%23C4B5FD' stroke-width='3.2' stroke-linecap='round' stroke-linejoin='round'%3E%3Cpath d='M6 12.5l4 4 8-9'/%3E%3C/svg%3E") center/24px no-repeat}
.voet{margin-top:auto;display:flex;flex-direction:column;align-items:flex-start;gap:22px}
.knop{font-size:38px;font-weight:700;padding:26px 40px;border-radius:26px;background:linear-gradient(90deg,#6D28D9,#5B4FE6 55%,#3B82F6);box-shadow:0 24px 60px -20px rgba(109,40,217,.9)}
.adres{font-size:34px;font-weight:700;color:#fff;padding-left:6px}
[data-t]{opacity:0;will-change:transform,opacity}
"""
JS = """
const els=[...document.querySelectorAll('[data-t]')], g1=document.querySelector('.g1'), g2=document.querySelector('.g2');
const ease=x=>1-Math.pow(1-Math.min(1,Math.max(0,x)),3);
window.zet=t=>{for(const el of els){const k=ease((t-parseFloat(el.dataset.t))/0.55);el.style.opacity=k;el.style.transform=`translateY(${(1-k)*46}px)`;}
  g1.style.transform=`translate(${-t*9}px,${t*7}px)`;g2.style.transform=`translate(${t*8}px,${-t*6}px)`;};
"""

def bouw(p):
    e = html.escape
    pt = p.get("punten", [])[:3]
    punten = "".join(f'<li data-t="{2.5 + i * 1.0}">{e(x)}</li>' for i, x in enumerate(pt))
    slot = 2.5 + len(pt) * 1.0 + 0.3
    lang = "lang" if len(p["kop"] + p.get("kop_accent", "")) > 40 else ""
    return f"""<!doctype html><html lang="nl"><head><meta charset="utf-8"><style>{CSS}</style></head>
<body class="{lang}"><div class="raster"></div><div class="g1"></div><div class="g2"></div>
<div class="in">
  <img class="logo" data-t="0.15" src="beeld/logo.svg" alt="">
  <span class="label" data-t="0.45"><i></i>{e(p["label"])}</span>
  <h1><span data-t="0.85">{e(p["kop"])}</span><span class="ac" data-t="1.45">{e(p.get("kop_accent",""))}</span></h1>
  <ul>{punten}</ul>
  <div class="voet"><span class="knop" data-t="{slot}">{e(p.get("voet_links","Vraag je gratis demo aan"))}</span><span class="adres" data-t="{slot + 0.35}">{e(p.get("voet_rechts","flowsmid.nl"))}</span></div>
</div><script>{JS}</script></body></html>"""

async def render(bron, uit):
    from playwright.async_api import async_playwright
    tijdelijk = uit.with_name(uit.stem + ".bezig.mp4")
    ff = subprocess.Popen(["ffmpeg", "-y", "-loglevel", "error", "-f", "image2pipe", "-framerate", str(FPS), "-c:v", "mjpeg", "-i", "-",
                           "-f", "lavfi", "-i", "anullsrc=r=44100:cl=stereo", "-shortest",
                           "-c:v", "libx264", "-crf", "18", "-preset", "veryfast", "-pix_fmt", "yuv420p", "-c:a", "aac", "-b:a", "96k",
                           "-movflags", "+faststart", str(tijdelijk)], stdin=subprocess.PIPE)
    async with async_playwright() as pw:
        chrome = shutil.which("google-chrome") or shutil.which("chromium") or shutil.which("chromium-browser")
        b = await pw.chromium.launch(executable_path=chrome, args=["--no-sandbox", "--allow-file-access-from-files"]) if chrome else await pw.chromium.launch()
        pg = await b.new_page(viewport={"width": 1080, "height": 1920})
        await pg.goto(bron.as_uri()); await pg.wait_for_timeout(700)
        await pg.evaluate(f"zet({DUUR})")
        past = await pg.evaluate("(() => { const b = s => document.querySelector(s).getBoundingClientRect(); return b('h1').right <= 1010 && b('.label').right <= 1010 && b('ul').right <= 1010 && b('.knop').right <= 1010 && b('ul').bottom <= b('.voet').top - 30 && b('.voet').bottom <= 1580; })()")
        await pg.screenshot(path=str(uit.with_suffix(".png")))
        for i in range(int(FPS * DUUR)):
            await pg.evaluate(f"zet({i / FPS})")
            ff.stdin.write(await pg.screenshot(type="jpeg", quality=92))
        await b.close()
    ff.stdin.close()
    if ff.wait() != 0:
        raise SystemExit("ffmpeg mislukte")
    tijdelijk.rename(uit)
    return past

if __name__ == "__main__":
    p = json.loads(pathlib.Path(sys.argv[1]).read_text())
    bron = HIER / "_video.html"; bron.write_text(bouw(p))
    uit = pathlib.Path(sys.argv[2]).resolve()
    past = asyncio.run(render(bron, uit)); bron.unlink()
    print("klaar:", uit.name, "en", uit.with_suffix(".png").name, "| alles past" if past else "| LET OP: de tekst past niet, maak de kop of de punten korter")
