#!/usr/bin/env python3
"""Rebuilds the site. Add a program: put its files in downloads/, copy programs/glowdeck.json, edit it, run this."""
import json, hashlib, html, pathlib
R = pathlib.Path(__file__).parent
SITE, URL, REPO = "KatsTools", "https://katstools.github.io", "https://github.com/KatsTools/KatsTools.github.io"
e = html.escape

def size(n): return f"{n/1048576:.1f} MB" if n >= 1048576 else f"{round(n/1024)} KB"

def page(title, desc, body, up, wall=False, image="glowdeck-home.webp"):
    script = f'<script src="{up}assets/wall.js" defer></script>\n' if wall else ""
    return f"""<!doctype html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{e(title)}</title>
<meta name="description" content="{e(desc)}">
<meta property="og:title" content="{e(title)}">
<meta property="og:description" content="{e(desc)}">
<meta property="og:image" content="{URL}/assets/{image}">
<link rel="icon" href="{up}assets/icon.svg">
<link rel="preload" href="{up}assets/font.woff2" as="font" type="font/woff2" crossorigin>
<link rel="stylesheet" href="{up}assets/style.css">
{script}</head>
<body>
<a class="skip" href="#main">Skip to content</a>
<header class="top"><a class="brand" href="{up or './'}">{SITE}</a><nav><a href="{up or './'}#programs">Programs</a><a href="{REPO}">GitHub</a></nav></header>
<main id="main">
{body}
</main>
<footer><p>{SITE} makes free Windows programs. This site has no ads, cookies or tracking.</p><p><a href="{REPO}/issues">Report a problem</a></p></footer>
</body>
</html>
"""

def files(p):
    out = []
    for d in p["downloads"]:
        b = (R / "downloads" / d["file"]).read_bytes()
        out.append({**d, "size": size(len(b)), "sha": hashlib.sha256(b).hexdigest()})
    return out

WALL = """<div class="stage" data-wall><canvas role="img" aria-label="A wall of lights showing the selected Glowdeck theme"></canvas>
<div class="picks" role="group" aria-label="Try a theme"></div></div>"""

def picture(c, up, cls="", lazy=True): # [file, description, width, height]
    w, h = (c[2], c[3]) if len(c) > 3 else (1092, 690)
    return f'<img{cls} src="{up}assets/{c[0]}" alt="{e(c[1])}" width="{w}" height="{h}"{" loading=" + chr(34) + "lazy" + chr(34) if lazy else ""}>'

progs = [json.loads(f.read_text("utf-8")) for f in sorted((R / "programs").glob("*.json"))]
items = ""
for p in progs:
    items += f"""<article class="program">
{WALL if p.get("wall") else f'<a class="cover" href="{p["slug"]}/" tabindex="-1" aria-hidden="true">{picture(p["cover"], "")}</a>' if p.get("cover") else ""}
<div class="about"><img src="assets/{p['icon']}" width="64" height="64" alt=""><div><h2><a href="{p['slug']}/">{e(p['name'])}</a></h2><p>{e(p['summary'])}</p></div>
<div class="act"><a class="btn" href="{p['slug']}/">Get {e(p['name'])}</a><small>{files(p)[0]['size']}, {e(p['needs'])}</small></div></div>
</article>
"""
(R / "index.html").write_text(page(f"{SITE}: free Windows programs", "Simple tools that get the job done.", f"""<section class="intro"><h1>Simple tools that get the job done.</h1></section>
<section id="programs" aria-label="Programs">
{items}</section>""", "", any(p.get("wall") for p in progs)), "utf-8")

for p in progs:
    fs = files(p); m = fs[0]; dl = "../downloads/"
    feats = "".join(f"<div><dt>{e(a)}</dt><dd>{e(b)}</dd></div>" for a, b in p["features"])
    shots = '<section class="shots" aria-label="Screenshots">' + "".join(picture(x, "../") for x in p["shots"]) + "</section>" if p["shots"] else ""; q = p.get("proof")
    proof = f'<section class="proof">{picture(q, "../")}<div><h2>{e(q[4])}</h2><p>{e(q[5])}</p></div></section>' if q else ""
    t = p.get("table"); tab = ""
    if t:
        tab = f"<section><h2>{e(t['title'])}</h2><table><thead><tr>" + "".join(f'<th scope="col">{e(h)}</th>' for h in t["head"]) + "</tr></thead><tbody>" + "".join(f"<tr><td>{e(a)}</td><td>{e(b)}</td></tr>" for a, b in t["rows"]) + "</tbody></table></section>"
    listing = lambda fl: "".join(f'<li><a href="{dl}{f["file"]}" download>{e(f["file"])}</a> <span>{f["size"]}</span><code>{f["sha"]}</code></li>' for f in fl)
    news = f"<p>{e(p['news'])}</p>" if p.get("news") else ""
    older = "".join(f'<section id="v{o["version"]}"><h2>Older version: {o["version"]}</h2><p>{e(o["about"])}</p><p>Released {e(o["released"])}.</p><ul class="files">{listing(files(o))}</ul></section>' for o in p.get("older", []))
    prev = f' <a href="#v{p["older"][0]["version"]}">Get {p["older"][0]["version"]} instead</a>.' if p.get("older") else ""
    alt = f'<a class="alt" href="{dl}{fs[1]["file"]}" download>{e(fs[1]["label"])}</a>' if len(fs) > 1 else ""
    steps = "".join(f"<li>{e(x)}</li>" for x in p["install"]) if p.get("install") else """<li>Run the installer. It installs just for you, so Windows won't ask for an admin password. You can pick any drive.</li><li>Windows may say "Windows protected your PC" because the app isn't signed with a paid certificate. If you're happy with where you got it, choose More info, then Run anyway.</li><li>To remove it later, exit it from the tray, then uninstall it from Windows Settings. Your saved profiles are kept unless you tick the box to delete them.</li>"""
    body = f"""<section class="hero"><div class="pitch"><h1>{e(p['name'])}</h1><p class="lead">{e(p['tagline'])}</p><p>{e(p['summary'])}</p>
<div class="act"><a class="btn" href="{dl}{m['file']}" download>{e(m['label'])}</a>{alt}</div>
<small>Version {p['version']}, {m['size']}. {e(p['needs'])}.{prev}</small></div>
{WALL if p.get("wall") else '<div class="cover">' + picture(p["cover"], "../", "", False) + "</div>" if p.get("cover") else ""}</section>
<section class="note"><p>{e(p['note'])}</p></section>
{shots}
{proof}
<section><h2>What it does</h2><dl class="features">{feats}</dl></section>
{tab}
<section><h2>{e(p.get('install_title', 'Installing it'))}</h2><ol class="steps">{steps}</ol></section>
<section><h2>Version {p['version']} files</h2>{news}<p>Released {e(p['released'])}. The long code under each file is its SHA-256 checksum, for checking that your download is intact.</p><ul class="files">{listing(fs)}</ul><p>{e(p['licence'])}</p></section>
{older}"""
    (R / p["slug"]).mkdir(exist_ok=True)
    (R / p["slug"] / "index.html").write_text(page(f"{p['name']}: {p['tagline']}", p["summary"], body, "../", p.get("wall"), p["cover"][0] if p.get("cover") else "glowdeck-home.webp"), "utf-8")

(R / "404.html").write_text(page("Page not found", "This page does not exist.", '<section class="intro"><h1>That page isn\'t here.</h1><p><a href="/">See all programs</a></p></section>', "/"), "utf-8")
print("built", len(progs), "program(s)")
