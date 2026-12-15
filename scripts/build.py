#!/usr/bin/env python3
"""Generează paginile, codurile QR (SVG) și PDF-urile A4 ale site-ului.

Cerințe: Python 3, pachetul `qrcode`, un browser cu `--print-to-pdf`.
Rulare: python3 scripts/build.py
"""
import json
import re
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import content  # noqa: E402
import qrcode  # noqa: E402
import qrcode.image.svg  # noqa: E402

ROOT = Path(__file__).resolve().parent.parent
SITE = "https://execwise.github.io"
VERIFICAT = "15.12.2026"
LASTMOD = "2026-12-15"
CHROME = "/Applications/Google Chrome.app/Contents/MacOS/Google Chrome"
SITE_NAME = "Trusa executorului"
INDEX_LEAD = "Fișe imprimabile pentru birourile de executori judecătorești: verificări, grile și matrice, gata de bifat, completat și tipărit."
INDEX_DESC = "Trusa executorului: cinci fișe imprimabile pentru birourile de executori judecătorești din România. Perimare, onorariu, alegerea aplicației, portabilitatea datelor, roluri."

LOGO = '<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 32 32"><rect width="32" height="32" rx="8" fill="#10606d"/><text x="16" y="23" text-anchor="middle" font-family="Georgia,serif" font-weight="700" font-size="20" fill="#fff">E</text></svg>\n'


def esc(s):
    return s.replace("&", "&amp;").replace('"', "&quot;").replace("<", "&lt;")


def jsonld(name, url, desc):
    data = {
        "@context": "https://schema.org",
        "@type": "WebPage",
        "name": name,
        "url": url,
        "description": desc,
        "inLanguage": "ro",
        "dateModified": LASTMOD,
        "license": "https://creativecommons.org/licenses/by/4.0/",
        "isPartOf": {"@type": "WebSite", "name": SITE_NAME, "url": SITE + "/"},
        "publisher": {
            "@type": "Organization",
            "name": "ExecWise",
            "url": "https://execwise.ro",
            "sameAs": ["https://github.com/execwise"],
        },
    }
    return json.dumps(data, ensure_ascii=False, indent=2)


def layout(*, root, title, desc, path, h1, main, qr=None, current=None, wide=False):
    """root: prefixul relativ spre rădăcină ('' sau '../'); path: calea canonică ('' sau 'perimare/')."""
    url = f"{SITE}/{path}"
    nav = "".join(
        f'<a href="{root}{p["slug"]}/"{" aria-current=\"page\"" if p["slug"] == current else ""}>{p["short"]}</a>'
        for p in content.PAGES
    )
    qr_css = f'<style media="print">@page{{@bottom-right{{content:url("{root}assets/qr/{qr}.svg")}}}}</style>\n' if qr else ""
    full_title = f"{title} · {SITE_NAME}" if path else f"{SITE_NAME} · fișe imprimabile pentru birourile de executori judecătorești"
    return f"""<!DOCTYPE html>
<html lang="ro">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{esc(full_title)}</title>
<meta name="description" content="{esc(desc)}">
<link rel="canonical" href="{url}">
<link rel="icon" href="{root}assets/favicon.svg" type="image/svg+xml">
<meta property="og:type" content="website">
<meta property="og:locale" content="ro_RO">
<meta property="og:site_name" content="{SITE_NAME}">
<meta property="og:title" content="{esc(full_title)}">
<meta property="og:description" content="{esc(desc)}">
<meta property="og:url" content="{url}">
<meta name="twitter:card" content="summary">
<link rel="stylesheet" href="{root}assets/css/style.css">
{qr_css}<script type="application/ld+json">
{jsonld(title if path else SITE_NAME, url, desc)}
</script>
</head>
<body>
<header class="topbar"><div class="in">
<a class="brand" href="{root or './'}"><img src="{root}assets/favicon.svg" alt="" width="32" height="32"><span>{SITE_NAME}</span></a>
<nav aria-label="Fișe">{nav}</nav>
</div></header>
<main class="wrap{" wide" if wide else ""}">
{main}
</main>
<footer class="site-foot"><div class="in">{SITE_NAME} · ExecWise · <a href="https://creativecommons.org/licenses/by/4.0/deed.ro">CC BY 4.0</a> · <a href="https://execwise.ro">execwise.ro</a></div></footer>
</body>
</html>
"""


def tool_main(p, body, temei):
    temei_li = "".join(f"<li>{t}</li>" for t in temei)
    return f"""<p class="crumb"><a href="../">{SITE_NAME}</a> / {p["short"]}</p>
<h1>{p["title"]}</h1>
<p class="lead">{p["lead"]}</p>
<div class="actions no-print">
<button class="btn p" type="button" onclick="window.print()">Tipărește / PDF</button>
<a class="btn s" href="../assets/pdf/{p["pdf"]}.pdf" download>Descarcă PDF</a>
</div>
<p class="verified">Verificat la {VERIFICAT}</p>
{body}
<section class="temei" aria-labelledby="temei-h">
<h2 id="temei-h">Temei legal</h2>
<ul>{temei_li}</ul>
<p class="t" style="margin:10px 0 0">Verificat la {VERIFICAT}</p>
</section>
<p class="guide no-print">Ghid complet pe execwise.ro: <a href="{p["guide_url"]}">{p["guide_title"]}</a></p>"""


def index_main():
    cards = "".join(
        f'<a class="tool" href="{p["slug"]}/"><span class="n">{i:02d}</span><h2>{p["title"]}</h2><p>{p["card"]}</p><span class="go">Deschide fișa →</span></a>'
        for i, p in enumerate(content.PAGES, 1)
    )
    return f"""<div class="hero">
<h1>{SITE_NAME}</h1>
<p class="lead">{INDEX_LEAD}</p>
</div>
<div class="grid">{cards}</div>
<p class="t" style="margin-top:32px">Fiecare fișă se tipărește pe A4, cu cod QR spre pagina ei, sau se descarcă în PDF.</p>"""


def make_qr(slug, url):
    qr = qrcode.QRCode(error_correction=qrcode.constants.ERROR_CORRECT_M, border=1, box_size=10)
    qr.add_data(url)
    qr.make(fit=True)
    img = qr.make_image(image_factory=qrcode.image.svg.SvgPathImage)
    out = ROOT / "assets" / "qr" / f"{slug}.svg"
    img.save(str(out))
    out.write_text(re.sub(r'width="[\d.]+mm" height="[\d.]+mm"', 'width="16mm" height="16mm"', out.read_text()))


def write(path, text):
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(text, encoding="utf-8")


def make_pdf(p):
    src = ROOT / p["slug"] / "index.html"
    dst = ROOT / "assets" / "pdf" / f'{p["pdf"]}.pdf'
    dst.parent.mkdir(parents=True, exist_ok=True)
    if dst.exists():
        dst.unlink()
    with tempfile.TemporaryDirectory() as prof:
        cmd = [CHROME, "--headless=new", "--disable-gpu", "--no-sandbox", f"--user-data-dir={prof}",
               "--no-pdf-header-footer", f"--print-to-pdf={dst}", f"file://{src}"]
        r = subprocess.run(cmd, capture_output=True, text=True, timeout=120)
    if not dst.exists() or dst.stat().st_size < 2000:
        raise SystemExit(f"PDF eșuat pentru {p['slug']}: {r.stderr[-500:]}")
    print(f"  PDF: {dst.relative_to(ROOT)} ({dst.stat().st_size // 1024} KB)")


def main():
    # favicon + QR
    write(ROOT / "assets" / "favicon.svg", LOGO)
    for p in content.PAGES:
        make_qr(p["slug"], f'{SITE}/{p["slug"]}/')
    make_qr("index", SITE + "/")
    print("QR: 6 fișiere în assets/qr/")

    # pagini
    write(ROOT / "index.html", layout(root="", title=SITE_NAME, desc=INDEX_DESC, path="", h1=SITE_NAME, main=index_main(), wide=True))
    for p in content.PAGES:
        body, temei = p["fn"]()
        main_html = tool_main(p, body, temei)
        write(ROOT / p["slug"] / "index.html",
              layout(root="../", title=p["title"], desc=p["desc"], path=f'{p["slug"]}/', h1=p["title"],
                     main=main_html, qr=p["slug"], current=p["slug"]))
    print("HTML: index + 5 pagini")

    # 404 (căi absolute, fiindcă se servește de la orice adresă)
    nf = layout(root="/", title="Pagina nu există", desc="Pagina căutată nu există. Reveniți la Trusa executorului.", path="404.html",
                h1="Pagina nu există",
                main='<h1>Pagina nu există</h1><p class="lead">Adresa nu duce la nicio fișă. Alegeți una din meniu sau reveniți la <a href="/">pagina principală</a>.</p>')
    nf = nf.replace('<a class="brand" href="/">', '<a class="brand" href="/">').replace('<meta name="description"', '<meta name="robots" content="noindex">\n<meta name="description"')
    write(ROOT / "404.html", nf)

    # sitemap, robots, llms
    urls = [SITE + "/"] + [f'{SITE}/{p["slug"]}/' for p in content.PAGES]
    sm = '<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n'
    sm += "".join(f"  <url><loc>{u}</loc><lastmod>{LASTMOD}</lastmod></url>\n" for u in urls) + "</urlset>\n"
    write(ROOT / "sitemap.xml", sm)
    write(ROOT / "robots.txt", f"User-agent: *\nAllow: /\n\nSitemap: {SITE}/sitemap.xml\n")
    ll = f"# {SITE_NAME}\n\n> {INDEX_LEAD} Limba: română. Licență: CC BY 4.0. Editor: ExecWise (https://execwise.ro).\n\n## Fișe\n\n"
    ll += "".join(f'- [{p["title"]}]({SITE}/{p["slug"]}/): {p["card"]} PDF: {SITE}/assets/pdf/{p["pdf"]}.pdf\n' for p in content.PAGES)
    ll += f"\n## Date\n\n- Grila onorariului și cotele TVA vin din depozitul de date executare-silita-ro (onorariu-grila.json, cote-tva.json), publicat de ExecWise pe https://github.com/execwise/executare-silita-ro.\n"
    write(ROOT / "llms.txt", ll)

    # PDF
    print("PDF:")
    for p in content.PAGES:
        make_pdf(p)
    print("Gata.")


if __name__ == "__main__":
    main()
