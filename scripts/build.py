#!/usr/bin/env python3
"""Generează paginile, codurile QR (SVG) și PDF-urile A4 ale site-ului.

Cerințe: Python 3, pachetul `qrcode`, un browser cu `--print-to-pdf`.
Rulare: python3 scripts/build.py
"""
import datetime
import json
import re
import shutil
import subprocess
import sys
import tempfile
import xml.etree.ElementTree as ET
import zipfile
from xml.sax.saxutils import escape as xesc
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
INDEX_DESC = "Trusa executorului: nouă unelte pentru birourile de executori judecătorești din România: perimare, onorariu, alegerea aplicației, portabilitatea datelor, roluri, evidență Excel, zile nelucrătoare, dosarul de executare, registru GDPR."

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
    nav = f'<a href="{root or "./"}"{" aria-current=\"page\"" if current is None and path == "" else ""}>Toate fișele</a>' + "".join(
        f'<a href="{root}{p["slug"]}/"{" aria-current=\"page\"" if p["slug"] == current else ""}>{p["short"]}</a>'
        for p in content.PAGES if p.get("nav")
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
<p class="t" style="margin-top:32px">Fiecare fișă se tipărește pe A4, cu cod QR spre pagina ei, sau se descarcă în PDF.</p>
<p class="t">Datele deschise (glosar, termene, grila onorariului) sunt în depozitul <a href="https://github.com/execwise/executare-silita-ro">executare-silita-ro</a>.</p>"""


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


# ---------------------------------------------------------------- Excel (doar stdlib: zipfile + SpreadsheetML)
XL_HEADERS = [
    ("Nr. dosar", 14), ("Creditor", 28), ("Debitor", 28), ("Data înregistrării", 14), ("Titlu executoriu", 30),
    ("Data încuviințării", 14), ("Ultimul act de executare (data)", 18), ("Solicitare scrisă către creditor (data)", 20),
    ("Comunicată creditorului (data)", 18), ("Zile de la solicitare", 12), ("Semnal", 13), ("Sume încasate", 15), ("Observații", 42),
]
XL_ROWS = 200
XL_HOWTO = [
    "Cum se folosește șablonul de evidență a dosarelor",
    "1. Primul rând de date (marcat EXEMPLU) are nume inventate. Ștergeți-l înainte de a începe.",
    "2. Treceți fiecare dosar pe un rând. Datele se scriu zz.ll.aaaa (de exemplu 15.03.2026).",
    "3. Coloana J (Zile de la solicitare) se calculează singură, din data de la coloana H, până azi. Nu o completați.",
    "4. Coloana K (Semnal) arată „verificați” când trec 150 de zile de la solicitarea scrisă. Este un semn să deschideți dosarul, nu o constatare. Termenul de 6 luni din art. 697 C.proc.civ. se verifică în dosar, ținând cont de suspendări. Pragul de 150 de zile se poate schimba în formula din coloana K.",
    "5. Rândurile 2–201 au formule. La dosarele peste 200, copiați în jos formulele din coloanele J și K.",
    "6. Folosiți filtrele din rândul de antet, de exemplu coloana K = „verificați”. Salvați fișierul sub numele biroului și faceți copii de siguranță.",
    "Șablon din Trusa executorului, ExecWise (execwise.ro), CC BY 4.0.",
]


def _col(i):
    return "ABCDEFGHIJKLMNOPQRSTUVWXYZ"[i]


def _s(ref, text, style):
    return f'<c r="{ref}" s="{style}" t="inlineStr"><is><t xml:space="preserve">{xesc(text)}</t></is></c>'


def _serial(d):
    return (d - datetime.date(1899, 12, 30)).days


def xlsx_parts():
    last = XL_ROWS + 1
    cols = "".join(f'<col min="{i + 1}" max="{i + 1}" width="{w}" customWidth="1"/>' for i, (_, w) in enumerate(XL_HEADERS))
    head = "".join(_s(f"{_col(i)}1", n, 1) for i, (n, _) in enumerate(XL_HEADERS))
    rows = [f'<row r="1" ht="48" customHeight="1">{head}</row>']
    for r in range(2, last + 1):
        cells = []
        if r == 2:
            ex = [("A", "EXEMPLU 1/2026", 3), ("B", "Creditor Exemplu SRL", 3), ("C", "Debitor Exemplu", 3),
                  ("D", _serial(datetime.date(2026, 1, 12)), 2), ("E", "Titlu exemplu nr. 1", 3),
                  ("F", _serial(datetime.date(2026, 1, 20)), 2), ("G", _serial(datetime.date(2026, 3, 2)), 2),
                  ("H", _serial(datetime.date(2026, 6, 1)), 2), ("I", _serial(datetime.date(2026, 6, 4)), 2)]
            for c, v, st in ex:
                cells.append(_s(f"{c}{r}", v, st) if isinstance(v, str) else f'<c r="{c}{r}" s="{st}"><v>{v}</v></c>')
        else:
            for c, st in (("A", 3), ("B", 3), ("C", 3), ("D", 2), ("E", 3), ("F", 2), ("G", 2), ("H", 2), ("I", 2)):
                cells.append(f'<c r="{c}{r}" s="{st}"/>')
        cells.append(f'<c r="J{r}" s="5"><f>IF(H{r}="","",TODAY()-H{r})</f></c>')
        cells.append(f'<c r="K{r}" s="3" t="str"><f>IF(J{r}="","",IF(J{r}&gt;150,"verificați",""))</f></c>')
        cells.append(f'<c r="L{r}" s="4"/>')
        cells.append(f'<c r="M{r}" s="6"/>')
        rows.append(f'<row r="{r}">{"".join(cells)}</row>')
    sheet1 = (
        '<?xml version="1.0" encoding="UTF-8" standalone="yes"?>\n'
        '<worksheet xmlns="http://schemas.openxmlformats.org/spreadsheetml/2006/main">'
        '<sheetPr><pageSetUpPr fitToPage="1"/></sheetPr>'
        f'<dimension ref="A1:M{last}"/>'
        '<sheetViews><sheetView tabSelected="1" workbookViewId="0"><pane ySplit="1" topLeftCell="A2" activePane="bottomLeft" state="frozen"/>'
        '<selection pane="bottomLeft" activeCell="A2" sqref="A2"/></sheetView></sheetViews>'
        '<sheetFormatPr defaultRowHeight="18"/>'
        f'<cols>{cols}</cols><sheetData>{"".join(rows)}</sheetData>'
        f'<autoFilter ref="A1:M{last}"/>'
        f'<conditionalFormatting sqref="K2:K{last}"><cfRule type="cellIs" dxfId="0" priority="1" operator="equal"><formula>"verificați"</formula></cfRule></conditionalFormatting>'
        f'<dataValidations count="1"><dataValidation type="date" operator="greaterThan" allowBlank="1" showErrorMessage="1" errorTitle="Dată" error="Introduceți o dată în forma zz.ll.aaaa." sqref="D2:D{last} F2:I{last}"><formula1>36526</formula1></dataValidation></dataValidations>'
        '<pageMargins left="0.4" right="0.4" top="0.6" bottom="0.6" header="0.3" footer="0.3"/>'
        '<pageSetup paperSize="9" orientation="landscape" fitToWidth="1" fitToHeight="0"/>'
        '</worksheet>'
    )
    how = []
    for i, t in enumerate(XL_HOWTO, 1):
        how.append(f'<row r="{i}">{_s(f"A{i}", t, 8 if i == 1 else 7)}</row>')
    sheet2 = (
        '<?xml version="1.0" encoding="UTF-8" standalone="yes"?>\n'
        '<worksheet xmlns="http://schemas.openxmlformats.org/spreadsheetml/2006/main">'
        f'<dimension ref="A1:A{len(XL_HOWTO)}"/><sheetViews><sheetView workbookViewId="0"/></sheetViews>'
        '<sheetFormatPr defaultRowHeight="18"/><cols><col min="1" max="1" width="120" customWidth="1"/></cols>'
        f'<sheetData>{"".join(how)}</sheetData>'
        '<pageMargins left="0.7" right="0.7" top="0.75" bottom="0.75" header="0.3" footer="0.3"/></worksheet>'
    )
    border = '<border><left style="thin"><color rgb="FFD0CCC9"/></left><right style="thin"><color rgb="FFD0CCC9"/></right><top style="thin"><color rgb="FFD0CCC9"/></top><bottom style="thin"><color rgb="FFD0CCC9"/></bottom><diagonal/></border>'
    styles = (
        '<?xml version="1.0" encoding="UTF-8" standalone="yes"?>\n'
        '<styleSheet xmlns="http://schemas.openxmlformats.org/spreadsheetml/2006/main">'
        '<numFmts count="1"><numFmt numFmtId="164" formatCode="dd\\.mm\\.yyyy"/></numFmts>'
        '<fonts count="3"><font><sz val="11"/><name val="Calibri"/><family val="2"/></font>'
        '<font><b/><sz val="11"/><color rgb="FFFFFFFF"/><name val="Calibri"/><family val="2"/></font>'
        '<font><b/><sz val="14"/><name val="Calibri"/><family val="2"/></font></fonts>'
        '<fills count="3"><fill><patternFill patternType="none"/></fill><fill><patternFill patternType="gray125"/></fill>'
        '<fill><patternFill patternType="solid"><fgColor rgb="FF08696A"/><bgColor indexed="64"/></patternFill></fill></fills>'
        f'<borders count="2"><border><left/><right/><top/><bottom/><diagonal/></border>{border}</borders>'
        '<cellStyleXfs count="1"><xf numFmtId="0" fontId="0" fillId="0" borderId="0"/></cellStyleXfs>'
        '<cellXfs count="9">'
        '<xf numFmtId="0" fontId="0" fillId="0" borderId="0" xfId="0"/>'
        '<xf numFmtId="0" fontId="1" fillId="2" borderId="1" xfId="0" applyFont="1" applyFill="1" applyBorder="1" applyAlignment="1"><alignment horizontal="center" vertical="center" wrapText="1"/></xf>'
        '<xf numFmtId="164" fontId="0" fillId="0" borderId="1" xfId="0" applyNumberFormat="1" applyBorder="1" applyAlignment="1"><alignment horizontal="center"/></xf>'
        '<xf numFmtId="0" fontId="0" fillId="0" borderId="1" xfId="0" applyBorder="1"/>'
        '<xf numFmtId="4" fontId="0" fillId="0" borderId="1" xfId="0" applyNumberFormat="1" applyBorder="1"/>'
        '<xf numFmtId="1" fontId="0" fillId="0" borderId="1" xfId="0" applyNumberFormat="1" applyBorder="1" applyAlignment="1"><alignment horizontal="center"/></xf>'
        '<xf numFmtId="0" fontId="0" fillId="0" borderId="1" xfId="0" applyBorder="1" applyAlignment="1"><alignment wrapText="1" vertical="top"/></xf>'
        '<xf numFmtId="0" fontId="0" fillId="0" borderId="0" xfId="0" applyAlignment="1"><alignment wrapText="1" vertical="top"/></xf>'
        '<xf numFmtId="0" fontId="2" fillId="0" borderId="0" xfId="0" applyFont="1"/>'
        '</cellXfs><cellStyles count="1"><cellStyle name="Normal" xfId="0" builtinId="0"/></cellStyles>'
        '<dxfs count="1"><dxf><font><b/><color rgb="FF7A4B00"/></font><fill><patternFill><bgColor rgb="FFFFE7A8"/></patternFill></fill></dxf></dxfs>'
        '</styleSheet>'
    )
    workbook = (
        '<?xml version="1.0" encoding="UTF-8" standalone="yes"?>\n'
        '<workbook xmlns="http://schemas.openxmlformats.org/spreadsheetml/2006/main" xmlns:r="http://schemas.openxmlformats.org/officeDocument/2006/relationships">'
        '<bookViews><workbookView xWindow="0" yWindow="0" windowWidth="24000" windowHeight="12000"/></bookViews>'
        '<sheets><sheet name="Evidență" sheetId="1" r:id="rId1"/><sheet name="Cum se folosește" sheetId="2" r:id="rId2"/></sheets>'
        f'<definedNames><definedName name="_xlnm._FilterDatabase" localSheetId="0" hidden="1">\'Evidență\'!$A$1:$M${last}</definedName>'
        '<definedName name="_xlnm.Print_Titles" localSheetId="0">\'Evidență\'!$1:$1</definedName></definedNames>'
        '<calcPr calcId="191029" fullCalcOnLoad="1"/></workbook>'
    )
    rels = (
        '<?xml version="1.0" encoding="UTF-8" standalone="yes"?>\n'
        '<Relationships xmlns="http://schemas.openxmlformats.org/package/2006/relationships">'
        '<Relationship Id="rId1" Type="http://schemas.openxmlformats.org/officeDocument/2006/relationships/worksheet" Target="worksheets/sheet1.xml"/>'
        '<Relationship Id="rId2" Type="http://schemas.openxmlformats.org/officeDocument/2006/relationships/worksheet" Target="worksheets/sheet2.xml"/>'
        '<Relationship Id="rId3" Type="http://schemas.openxmlformats.org/officeDocument/2006/relationships/styles" Target="styles.xml"/>'
        '</Relationships>'
    )
    root_rels = (
        '<?xml version="1.0" encoding="UTF-8" standalone="yes"?>\n'
        '<Relationships xmlns="http://schemas.openxmlformats.org/package/2006/relationships">'
        '<Relationship Id="rId1" Type="http://schemas.openxmlformats.org/officeDocument/2006/relationships/officeDocument" Target="xl/workbook.xml"/>'
        '</Relationships>'
    )
    ctypes = (
        '<?xml version="1.0" encoding="UTF-8" standalone="yes"?>\n'
        '<Types xmlns="http://schemas.openxmlformats.org/package/2006/content-types">'
        '<Default Extension="rels" ContentType="application/vnd.openxmlformats-package.relationships+xml"/>'
        '<Default Extension="xml" ContentType="application/xml"/>'
        '<Override PartName="/xl/workbook.xml" ContentType="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet.main+xml"/>'
        '<Override PartName="/xl/worksheets/sheet1.xml" ContentType="application/vnd.openxmlformats-officedocument.spreadsheetml.worksheet+xml"/>'
        '<Override PartName="/xl/worksheets/sheet2.xml" ContentType="application/vnd.openxmlformats-officedocument.spreadsheetml.worksheet+xml"/>'
        '<Override PartName="/xl/styles.xml" ContentType="application/vnd.openxmlformats-officedocument.spreadsheetml.styles+xml"/>'
        '</Types>'
    )
    return [("[Content_Types].xml", ctypes), ("_rels/.rels", root_rels), ("xl/workbook.xml", workbook),
            ("xl/_rels/workbook.xml.rels", rels), ("xl/styles.xml", styles),
            ("xl/worksheets/sheet1.xml", sheet1), ("xl/worksheets/sheet2.xml", sheet2)]


def make_xlsx():
    dst = ROOT / "assets" / "xlsx" / "evidenta-dosare.xlsx"
    dst.parent.mkdir(parents=True, exist_ok=True)
    parts = xlsx_parts()
    with zipfile.ZipFile(dst, "w", zipfile.ZIP_DEFLATED) as z:
        for name, data in parts:
            zi = zipfile.ZipInfo(name, date_time=(2026, 12, 15, 0, 0, 0))
            zi.compress_type = zipfile.ZIP_DEFLATED
            z.writestr(zi, data.encode("utf-8"))
    # validare: arhivă întreagă, XML bine format, formule prezente
    with zipfile.ZipFile(dst) as z:
        if z.testzip() is not None:
            raise SystemExit("xlsx invalid: arhivă coruptă")
        for name in z.namelist():
            ET.fromstring(z.read(name))
        sh = z.read("xl/worksheets/sheet1.xml").decode("utf-8")
    if sh.count("<f>") != 2 * XL_ROWS:
        raise SystemExit(f"xlsx invalid: {sh.count('<f>')} formule în loc de {2 * XL_ROWS}")
    print(f"  XLSX: {dst.relative_to(ROOT)} ({dst.stat().st_size // 1024} KB, {XL_ROWS} rânduri cu formule)")


def main():
    # favicon + QR
    write(ROOT / "assets" / "favicon.svg", LOGO)
    for p in content.PAGES:
        make_qr(p["slug"], f'{SITE}/{p["slug"]}/')
    make_qr("index", SITE + "/")
    print(f"QR: {len(content.PAGES) + 1} fișiere în assets/qr/")

    # pagini
    write(ROOT / "index.html", layout(root="", title=SITE_NAME, desc=INDEX_DESC, path="", h1=SITE_NAME, main=index_main(), wide=True))
    for p in content.PAGES:
        body, temei = p["fn"]()
        main_html = tool_main(p, body, temei)
        write(ROOT / p["slug"] / "index.html",
              layout(root="../", title=p["title"], desc=p["desc"], path=f'{p["slug"]}/', h1=p["title"],
                     main=main_html, qr=p["slug"], current=p["slug"]))
    print(f"HTML: index + {len(content.PAGES)} pagini")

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
    ll += f"\n## Fișier de descărcat\n\n- [Șablonul Excel de evidență a dosarelor (XLSX)]({SITE}/assets/xlsx/evidenta-dosare.xlsx)\n"
    ll += f"\n## Date\n\n- Grila onorariului și cotele TVA vin din depozitul de date executare-silita-ro (onorariu-grila.json, cote-tva.json), publicat de ExecWise pe https://github.com/execwise/executare-silita-ro.\n"
    write(ROOT / "llms.txt", ll)

    # Excel
    make_xlsx()

    # PDF
    print("PDF:")
    for p in content.PAGES:
        make_pdf(p)
    print("Gata.")


if __name__ == "__main__":
    main()
