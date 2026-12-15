"""Conținutul paginilor. Datele onorariului vin din ../executare-silita-ro/date/*.json."""
import datetime
import html
import json
import math
from decimal import Decimal, ROUND_FLOOR
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
DATE = ROOT.parent / "executare-silita-ro" / "date"


def h(x):
    """Escape pentru orice valoare venită din JSON sau din liste externe."""
    return html.escape(str(x), quote=True)


def chk(text, tag=None, kind=None):
    t = ""
    if tag:
        cls = "tag l" if kind == "lege" else "tag"
        t = f' <span class="{cls}">{tag}</span>'
    return f'<li><label class="chk"><input type="checkbox"><span class="tx">{text}{t}</span></label></li>'


def chk_list(items):
    return '<ul class="chk-list">' + "".join(items) + "</ul>"


def blank_rows(n, cols):
    return "".join("<tr>" + "<td></td>" * cols + "</tr>" for _ in range(n))


def fmt(n):
    """12345.5 -> 12.345,50 ; 5300 -> 5.300"""
    d = Decimal(str(n))
    if d == d.to_integral():
        s = f"{int(d):,}".replace(",", ".")
        return s
    s = f"{d:,.2f}".replace(",", "X").replace(".", ",").replace("X", ".")
    return s


# ---------------------------------------------------------------- perimare
def perimare():
    s1 = chk_list([
        chk("În dosar există o solicitare scrisă a executorului către creditor, pentru un act sau un demers necesar executării. Fără ea nu începe termenul de perimare.", "art. 697 alin. (1)", "lege"),
        chk("Solicitarea arată precis ce act sau demers i se cere creditorului.", "practică de birou"),
        chk("Solicitarea a fost comunicată creditorului, iar dovada comunicării este în dosar.", "practică de birou"),
        chk("Data solicitării scrise și data comunicării ei către creditor sunt trecute în fișa dosarului. Cele 6 luni se raportează la actul sau demersul cerut astfel.", "art. 697 alin. (1)", "lege"),
    ])
    s2 = chk_list([
        chk("Creditorul a îndeplinit actul sau demersul cerut? Dacă da, notați data și ce a depus.", "practică de birou"),
        chk("Dacă nu l-a îndeplinit, notați în dosar împrejurările din care rezultă că neîndeplinirea îi aparține creditorului. Perimarea cere ca cele 6 luni să treacă din culpa creditorului.", "art. 697 alin. (1)", "lege"),
    ])
    s3 = chk_list([
        chk("Executarea a fost suspendată în acest dosar? Dacă da, termenul de 6 luni curge de la încetarea suspendării. Notați data încetării.", "art. 697 alin. (2)", "lege"),
        chk("Suspendarea a fost cerută de creditor? Atunci termenul nu se suspendă: suspendarea cerută de creditor nu oprește perimarea.", "art. 697 alin. (2) teza a doua", "lege"),
    ])
    s4 = chk_list([
        chk("Ultimul act de executare din dosar: data și felul lui sunt notate. Legea leagă termenul de perimare de actul sau demersul cerut în scris creditorului, nu de ultimul act de executare, deci verificați ambele date.", "art. 697 alin. (1)", "lege"),
        chk("Ultimele comunicări către creditor (data, modul, dovada) sunt în dosar.", "practică de birou"),
        chk("Încasările din dosar sunt trecute în registru. Dacă executarea se perimă, rămân actele care au dus la realizarea, în parte, a creanței din titlul executoriu și a accesoriilor ei.", "art. 698 alin. (2)", "lege"),
    ])
    s5 = chk_list([
        chk("Biroul stabilește cât de des trece prin dosarele cu solicitare scrisă fără răspuns.", "se stabilește în birou"),
        chk("Dosarele cu termen în curs sunt într-o singură listă, cu data solicitării scrise și data de la care se numără.", "practică de birou"),
        chk("Fiecare dosar aflat aproape de 6 luni este văzut de executor, care hotărăște pasul următor.", "practică de birou"),
    ])
    reg = (
        '<div class="tw"><table class="blank"><thead><tr>'
        '<th>Nr. dosar</th><th>Solicitarea scrisă (data)</th><th>Act sau demers cerut creditorului</th>'
        '<th>Comunicată creditorului (data)</th><th>Suspendare: cine a cerut, data încetării</th><th>Verificat (data, inițiale)</th>'
        "</tr></thead><tbody>" + blank_rows(8, 6) + "</tbody></table></div>"
    )
    body = f"""
<div class="rule">
<p><strong>Regula.</strong> Executarea silită se perimă de drept dacă, din culpa creditorului, trec 6 luni fără un act sau demers necesar executării, cerut în scris de executorul judecătoresc (art. 697 alin. (1) din Codul de procedură civilă). Cele trei condiții trebuie îndeplinite împreună: 6 luni din culpa creditorului, act sau demers necesar executării neîndeplinit, act sau demers cerut în scris de executor.</p>
<p>Fișa nu calculează date și nu dă termene pentru un dosar. Ea arată ce se verifică, dosar cu dosar, înainte să se împlinească termenul.</p>
</div>
<h2>1. Solicitarea scrisă a executorului</h2>
{s1}
<h2>2. Răspunsul creditorului</h2>
{s2}
<h2>3. Suspendarea executării</h2>
{s3}
<h2>4. Ultimul act, comunicările și încasările</h2>
{s4}
<h2>5. Controlul periodic în birou</h2>
{s5}
<h2>6. Dacă termenul s-a împlinit</h2>
<ul>
<li><strong>Constatarea.</strong> Perimarea o constată instanța de executare, la cererea executorului sau a părții interesate, prin încheiere, cu citarea părților în termen scurt (art. 698 alin. (1)).</li>
<li><strong>Efectul.</strong> Perimarea desființează actele de executare, în afară de cele care au dus la realizarea, în parte, a creanței din titlul executoriu și a accesoriilor ei (art. 698 alin. (2)).</li>
<li><strong>După perimare.</strong> Creditorul face, în interiorul termenului de prescripție, o nouă cerere de executare silită, căreia i se aplică în mod corespunzător art. 665 și 666 (art. 699 alin. (1)). După încuviințare, executorul comunică debitorului încheierea instanței și o nouă somație, fără titlul care se execută (art. 699 alin. (2)).</li>
<li><strong>Prescripția.</strong> Dreptul de a obține executarea silită se prescrie în 3 ani (10 ani la titlurile emise în materia drepturilor reale), potrivit art. 706 alin. (1). Dacă executarea s-a perimat, prescripția nu este întreruptă (art. 709 alin. (3)).</li>
</ul>
<h2>Evidența dosarelor cu solicitare scrisă</h2>
<p class="t">Completați la mână, câte o linie pe dosar. Fiecare dată se trece din actele din dosar.</p>
{reg}
"""
    temei = [
        "Codul de procedură civilă, art. 697 alin. (1) și (2): perimarea executării silite, termenul de 6 luni, cursul lui după suspendare",
        "Codul de procedură civilă, art. 698 alin. (1) și (2): constatarea perimării și efectele ei",
        "Codul de procedură civilă, art. 699 alin. (1) și (2): noua cerere de executare după perimare",
        "Codul de procedură civilă, art. 706 alin. (1) și art. 709 alin. (3): prescripția dreptului de a obține executarea; prescripția nu este întreruptă dacă executarea s-a perimat",
    ]
    return body, temei


# ---------------------------------------------------------------- onorariu
def calc(grila, creanta, cota):
    C = Decimal(str(creanta))
    net = None
    for t in grila["transe"]:
        lo = Decimal(str(t["creanta_de_la_exclusiv"]))
        hi = t["creanta_pana_la_inclusiv"]
        if C > lo and (hi is None or C <= Decimal(str(hi))):
            net = Decimal(str(t["onorariu_fix"])) + Decimal(str(t["cota_procentuala"])) / 100 * (C - lo)
            break
    total = (net * (1 + Decimal(cota) / 100)).quantize(Decimal("0.01"), rounding=ROUND_FLOOR)
    return net, total - net, total


def onorariu():
    g = json.loads((DATE / "onorariu-grila.json").read_text(encoding="utf-8"))
    v = json.loads((DATE / "cote-tva.json").read_text(encoding="utf-8"))

    # verificare: exemplele din JSON se reproduc cu formulele din JSON
    for ex in g["exemple"]:
        net, tva, tot = calc(g, ex["creanta"], ex["cota_tva"])
        if (net, tva, tot) != (Decimal(ex["onorariu_net"]), Decimal(ex["tva"]), Decimal(ex["total"])):
            raise SystemExit(f"date inconsistente: {ex}")

    rows = []
    for t in g["transe"]:
        lo, hi = t["creanta_de_la_exclusiv"], t["creanta_pana_la_inclusiv"]
        if lo == 0:
            interval = f"până la {fmt(hi)} lei, inclusiv"
        elif hi is None:
            interval = f"peste {fmt(lo)} lei"
        else:
            interval = f"peste {fmt(lo)} lei, până la {fmt(hi)} lei inclusiv"
        rows.append(f"<tr><td>{interval}</td><td>{h(t['formula'])}</td></tr>")
    tabel_grila = (
        '<div class="tw"><table><thead><tr><th>Valoarea creanței C</th><th>Onorariul maxim, fără TVA</th></tr></thead><tbody>'
        + "".join(rows) + "</tbody></table></div>"
    )

    def d(s):
        y, m, z = s.split("-")
        return f"{z}.{m}.{y}"

    tva_rows = []
    for p in v["perioade"]:
        if p["de_la"] is None:
            per = f"până la {h(d(p['pana_la']))}"
        elif p["pana_la"] is None:
            per = f"de la {h(d(p['de_la']))}"
        else:
            per = f"{h(d(p['de_la']))} – {h(d(p['pana_la']))}"
        tva_rows.append(f'<tr><td>{per}</td><td class="num">{h(p["cota_procentuala"])}%</td></tr>')
    tva_rows.append(f'<tr><td>Executor neplătitor de TVA</td><td class="num">{h(v["neplatitor_tva"]["cota_procentuala"])}%</td></tr>')
    tabel_tva = (
        '<div class="tw"><table><thead><tr><th>Data calculului</th><th class="num">Cota TVA</th></tr></thead><tbody>'
        + "".join(tva_rows) + "</tbody></table></div>"
    )

    ex_html = ""
    for i, ex in enumerate(g["exemple"], 1):
        t = [x for x in g["transe"] if (ex["creanta"] > x["creanta_de_la_exclusiv"] and (x["creanta_pana_la_inclusiv"] is None or ex["creanta"] <= x["creanta_pana_la_inclusiv"]))][0]
        ordin = {"pana-la-50000": "prima", "50000-80000": "a doua", "80000-100000": "a treia", "peste-100000": "ultima"}[t["id"]]
        parts = ex["detaliu"].split("; ")
        ex_html += f"""<div class="example"><p><strong>Exemplul {i}.</strong> Creanță de {fmt(ex["creanta"])} lei, calcul la {h(d(ex["data_calcul"]))}, executor plătitor de TVA. Creanța intră în {ordin} tranșă.</p>
<p>{h(parts[0])} lei<br>{h(parts[1])} lei</p>
<p><strong>Onorariu fără TVA: {fmt(ex["onorariu_net"])} lei. TVA {h(ex["cota_tva"])}%: {fmt(ex["tva"])} lei. Total cu TVA: {fmt(ex["total"])} lei.</strong></p></div>"""

    reguli = "".join(f"<li>{h(r)}</li>" for r in g["reguli"])
    fisa = """
<table class="blank tall"><tbody>
<tr><th>Dosar nr.</th><td></td><th>Data calculului</th><td></td></tr>
<tr><th>Creanța C (lei)</th><td></td><th>Tranșa grilei</th><td></td></tr>
<tr><th>Onorariu maxim fără TVA (lei)</th><td></td><th>Onorariul stabilit de executor, fără TVA (lei)</th><td></td></tr>
<tr><th>Cota TVA (%)</th><td></td><th>TVA (lei)</th><td></td></tr>
<tr><th>Total cu TVA (lei)</th><td></td><th>Calculat de / verificat de</th><td></td></tr>
</tbody></table>"""

    body = f"""
<div class="rule">
<p><strong>Pe scurt.</strong> Pentru creanțele bănești, onorariul maxim al executorului se calculează pe tranșe, în funcție de valoarea creanței C, în lei. Grila dă maximul legal, fără TVA. Executorul stabilește onorariul în limitele minimale și maximale, deci și sub acest maxim.</p>
</div>
<h2>Grila onorariului maxim</h2>
{tabel_grila}
<p class="t">Maximul legal este onorariul net din grilă, fără TVA.</p>
<h2>Cota TVA, după data calculului</h2>
{tabel_tva}
<h2>Cum se calculează, pas cu pas</h2>
<ol>
<li>Treceți valoarea creanței C, în lei, și data calculului.</li>
<li>Alegeți tranșa în care intră C și aplicați formula ei. Rezultatul este onorariul maxim, fără TVA.</li>
<li>Alegeți cota TVA după data calculului. Executorul neplătitor de TVA aplică 0%.</li>
<li>Total cu TVA = onorariu net × (1 + cota TVA), cu tăierea la ban în jos. TVA = total − onorariu net.</li>
</ol>
<h2>Două exemple calculate</h2>
{ex_html}
<h2>Ce trebuie știut</h2>
<ul>
<li>Executorul are dreptul la onorarii minimale și maximale stabilite de ministrul justiției, iar pentru creanțele bănești legea fixează direct onorariile maxime din grilă. Executorul nu poate condiționa punerea în executare a hotărârilor judecătorești de plata anticipată a onorariului (art. 39 alin. (1) și (3) din Legea nr. 188/2000).</li>
<li>Onorariul face parte din cheltuielile de executare (art. 670 alin. (3) pct. 2 din Codul de procedură civilă), alături de taxele de timbru, onorariul avocatului, al expertului, al traducătorului și al interpretului, cheltuielile de publicitate și de transport (art. 670 alin. (3) pct. 1 și 3–6).</li>
<li>Onorariile maximale nu includ TVA (Decizia ICCJ nr. 6/2022, recurs în interesul legii, M. Of. nr. 337 din 6 aprilie 2022).</li>
</ul>
<h2>Fișa de calcul</h2>
<p class="t">De completat la mână, câte una pe dosar.</p>
{fisa}
"""
    temei = [h(t) for t in g["temei"]] + [
        "Codul de procedură civilă, art. 670 alin. (3) pct. 2: onorariul ca parte a cheltuielilor de executare",
        "Decizia ICCJ nr. 6/2022 (recurs în interesul legii), M. Of. nr. 337 din 6 aprilie 2022: onorariile maximale nu includ TVA",
    ]
    # art. 39 alin. (3) face parte din aceeași lege; îl numim explicit
    temei[0] = temei[0].replace("art. 39 alin. (1) lit. a)–d)", "art. 39 alin. (1) lit. a)–d) și alin. (3)")
    return body, temei


# ---------------------------------------------------------------- alegerea aplicației
def alegerea():
    items = [
        ("Preluarea dosarelor existente",
         "Dați din Excel sau din programul actual câteva dosare din etape diferite: la început, în derulare, cu încasări, cu suspendare. Cereți să fie preluate în aplicație, apoi comparați, câmp cu câmp, părțile, titlul executoriu, creanța, faza și încasările cu sursa."),
        ("Dosarele aflate la jumătate",
         "Verificați că un dosar început înainte intră cu faza lui, cu termenele și cu încasările de până acum, nu ca dosar nou."),
        ("Registrul de bani",
         "Încărcați un extras real al contului biroului. Verificați că plățile ajung pe dosarele lor, că sumele din registru se leagă cu extrasul și că o operațiune greșită se anulează cu motiv, fără să dispară din istoric."),
        ("Actele Word cu antetul biroului",
         "Generați un act din modelul biroului. Verificați antetul, ștampilele, datele completate din dosar și că actul se deschide în Word, se modifică și se semnează de executor."),
        ("Termenele",
         "Alegeți un dosar cu solicitare scrisă și unul cu suspendare. Comparați termenul calculat cu cel din fișa de verificare a perimării. Verificați că fiecare termen arată actul din care pornește."),
        ("Aprobarea executorului",
         "Verificați că nimic nu se emite și nu pleacă fără decizia executorului, și că respingerea unei propuneri cere un motiv."),
        ("Exportul datelor",
         "Cereți un export complet în perioada de probă. Deschideți-l fără aplicația respectivă și numărați dosarele, părțile și sumele. Detalii în fișa de portabilitate a datelor."),
        ("Accesul pe roluri",
         "Creați câte un cont pentru fiecare rol din birou. Verificați că fiecare vede și face doar ce i s-a dat: secretariatul nu emite acte, contabilitatea vede încasările, cititorul nu modifică nimic. Vedeți matricea de roluri."),
        ("Copiile de siguranță",
         "Aflați cine le face, cât de des, unde stau și dacă sunt criptate. Cereți să se restaureze o copie în perioada de probă și verificați ce s-a recuperat."),
        ("Autentificarea în doi pași",
         "Activați-o pe contul executorului și pe cel care lucrează cu banii. Verificați că se cere la fiecare intrare, nu o singură dată."),
        ("Unde stau datele",
         "Cereți în scris țara și tipul serverului, și dacă datele biroului sunt separate de ale altor birouri."),
        ("Prelucrarea datelor personale",
         "În dosare apar date personale. Biroul este operator, iar furnizorul care prelucrează datele în numele lui este persoană împuternicită. Prelucrarea se face pe baza unui contract scris de prelucrare. Cereți contractul înainte de începerea lucrului în aplicație și citiți-l."),
    ]
    rows = ""
    for i, (a, b) in enumerate(items, 1):
        rows += f'<tr><td class="num">{i}</td><td><strong>{a}</strong></td><td>{b}</td><td class="c"><label class="chk"><input type="checkbox" aria-label="Verificat: {a}"></label><span class="line" style="min-width:3.5em"></span></td></tr>'
    body = f"""
<div class="rule">
<p><strong>Cum se folosește.</strong> Alegeți câteva dosare reale ale biroului, într-o perioadă de probă a oricărei aplicații de gestiune. Parcurgeți rândurile de mai jos pe acele dosare și bifați ce a ieșit bine. Ce rămâne nebifat se discută cu furnizorul înainte de decizie.</p>
</div>
<div class="tw"><table>
<thead><tr><th class="num">Nr.</th><th>Ce verificați</th><th>Cum verificați</th><th class="c">Notă (bifă)</th></tr></thead>
<tbody>{rows}</tbody></table></div>
<h2>Datele probei</h2>
<table class="blank tall"><tbody>
<tr><th>Aplicația probată</th><td></td><th>Perioada de probă</th><td></td></tr>
<tr><th>Dosare folosite la probă</th><td></td><th>Verificat de</th><td></td></tr>
<tr><th>Rămas de lămurit cu furnizorul</th><td colspan="3"></td></tr>
</tbody></table>
"""
    temei = [
        "Regulamentul (UE) 2016/679 (GDPR), art. 28 alin. (3) și (9): prelucrarea de către persoana împuternicită, reglementată printr-un contract scris (rândul 12)",
        "Restul rândurilor sunt practică de birou, fără temei legal propriu.",
    ]
    return body, temei


# ---------------------------------------------------------------- portabilitatea datelor
def portabilitate():
    cats = [
        ("Dosarele", "număr, an, tip, faza în care se află, executorul căruia îi aparțin", "CSV, XLSX"),
        ("Părțile", "creditori, debitori, reprezentanți, adrese, identificatori", "CSV, XLSX"),
        ("Titlul executoriu și sumele", "titlul, creanța, dobânzi, cheltuieli de executare, onorariul", "CSV, XLSX"),
        ("Încasările și distribuirile", "registrul de bani, plățile, încheierile de eliberare, stornările", "CSV, XLSX"),
        ("Actele generate", "actele de executare și încheierile, așa cum au fost emise", "DOCX, PDF"),
        ("Termenele", "perimare, prescripție, contestații, cu actul din care pornesc", "CSV, XLSX"),
        ("Istoricul", "ce s-a făcut în fiecare dosar, când și de cine", "CSV, JSON"),
    ]
    rows = "".join(f"<tr><td><strong>{a}</strong></td><td>{b}</td><td>{c}</td><td class=\"c\"><label class=\"chk\"><input type=\"checkbox\" aria-label=\"Verificat: {a}\"></label></td></tr>" for a, b, c in cats)
    clauze = chk_list([
        chk("Biroul poate cere exportul complet oricând, fără să dea un motiv.", "clauză de contract"),
        chk("Exportul se face în formate deschise, care se citesc fără aplicația furnizorului.", "clauză de contract"),
        chk("Datele rămân ale biroului pe toată durata contractului și după încetarea lui.", "clauză de contract"),
        chk("La încetarea contractului, furnizorul dă exportul complet și apoi șterge datele biroului și copiile de siguranță, în termen de <span class=\"line\" style=\"min-width:3em\"></span> zile, cu confirmare scrisă.", "clauză de contract"),
        chk("Contractul spune în scris unde stau datele (țara, tipul serverului) și dacă sunt separate de ale altor birouri.", "clauză de contract"),
        chk("Biroul este operator, iar furnizorul este persoană împuternicită și prelucrează datele numai pe baza instrucțiunilor documentate ale biroului. Prelucrarea se face pe baza unui contract scris de prelucrare, cerut înainte de începerea lucrului în aplicație.", "art. 28 GDPR", "lege"),
    ])
    verif = chk_list([
        chk("Exportul s-a deschis într-un program obișnuit, fără aplicația furnizorului."),
        chk("Numărul de dosare din export este egal cu cel din aplicație."),
        chk("Sumele (creanțe, încasări, onorarii) se leagă cu cele din aplicație, la ban."),
        chk("Diacriticele (ă â î ș ț) se văd corect."),
        chk("Fișierele se leagă între ele printr-un identificator al dosarului."),
        chk("Actele se deschid în Word și au antetul biroului."),
        chk("Exportul a costat biroului exact cât scrie în contract."),
    ])
    body = f"""
<div class="rule">
<p><strong>Regula de bază.</strong> Datele unui birou de executor sunt ale biroului. La schimbarea aplicației, biroul pleacă cu tot ce a introdus, într-un format pe care îl poate deschide oricine.</p>
</div>
<h2>Ce date trebuie să poată lua biroul</h2>
<div class="tw"><table>
<thead><tr><th>Date</th><th>Ce cuprind</th><th>Format deschis</th><th class="c">Verificat</th></tr></thead>
<tbody>{rows}</tbody></table></div>
<p class="t">Formate deschise: CSV (text cu valori separate, UTF-8), XLSX (tabel), JSON (date structurate), DOCX (act Word), PDF (act de citit și arhivat).</p>
<h2>Ce se cere în contract</h2>
{clauze}
<h2>Cum se verifică un export</h2>
{verif}
<h2>Datele verificării</h2>
<table class="blank tall"><tbody>
<tr><th>Aplicația</th><td></td><th>Data exportului</th><td></td></tr>
<tr><th>Observații</th><td colspan="3"></td></tr>
</tbody></table>
"""
    temei = [
        "Regulamentul (UE) 2016/679 (GDPR), art. 28 alin. (3) lit. a) și alin. (9): persoana împuternicită prelucrează datele numai pe baza instrucțiunilor documentate ale operatorului, pe baza unui contract scris",
        "Celelalte clauze sunt cerințe de contract ale biroului, fără temei legal propriu.",
    ]
    return body, temei


# ---------------------------------------------------------------- roluri
def roluri():
    roles = ["Executor judecătoresc", "Executor stagiar", "Consilier juridic", "Secretariat / registratură", "Contabilitate"]
    D, P, C, N = "decide", "pregătește", "consultă", "—"
    acts = [
        ("Înregistrarea dosarului", [D, P, P, P, N], "se stabilește în birou"),
        ("Actele de executare (întocmire)", [D, P, P, P, N], "regulă: întocmește executorul (sau stagiarul delegat de el); cine pregătește ciorna se stabilește în birou"),
        ("Semnarea și emiterea actelor", [D, N, N, N, N], "regulă: actele le semnează executorul; stagiarul, doar dacă executorul l-a delegat"),
        ("Încasări și registrul de bani", [D, C, C, C, P], "regulă: încheierile le semnează executorul; restul se stabilește în birou"),
        ("Interogări și măsuri propuse", [D, P, C, P, N], "regulă: măsurile le hotărăște executorul; restul se stabilește în birou"),
        ("Arhiva", [D, P, C, P, C], "se stabilește în birou"),
        ("Setări (conturi, roluri, antet)", [D, N, N, N, N], "se stabilește în birou"),
    ]
    cls = {D: "decide", P: "", C: "", N: "none"}
    head = "<tr><th>Activitate</th>" + "".join(f'<th class="c">{r}</th>' for r in roles) + "<th>Regulă sau organizare</th></tr>"
    rows = ""
    for a, cells, note in acts:
        tds = "".join(f'<td class="c {cls[c]}">{c}</td>' for c in cells)
        rows += f"<tr><td><strong>{a}</strong></td>{tds}<td class=\"t\">{note}</td></tr>"
    blank_head = "<tr><th>Activitate</th>" + "".join(f'<th class="c">{r}</th>' for r in roles) + "</tr>"
    blank_rows_html = "".join(f"<tr><td><strong>{a}</strong></td>" + "<td></td>" * 5 + "</tr>" for a, _, _ in acts)
    body = f"""
<div class="rule">
<p><strong>Regula de bază.</strong> Procesele-verbale de executare și încheierile poartă semnătura și ștampila executorului judecătoresc. Legea îi permite executorului să-l delege pe executorul stagiar pentru atribuțiile de la art. 7 lit. a)–e) din Legea nr. 188/2000 (art. 22 alin. (2)). Ceilalți oameni din birou pregătesc, consultă sau țin evidența, dar nu semnează în locul executorului.</p>
<p>Tabelul arată o împărțire obișnuită. Tot ce poartă mențiunea „se stabilește în birou” este organizare internă, nu prevedere legală.</p>
</div>
<h2>Matricea de roluri</h2>
<div class="tw"><table>
<thead>{head}</thead><tbody>{rows}</tbody></table></div>
<ul class="t">
<li><strong>decide</strong>: hotărăște și răspunde de act.</li>
<li><strong>pregătește</strong>: întocmește ciorna sau introduce datele, pentru decizia executorului.</li>
<li><strong>consultă</strong>: vede datele, fără să le modifice.</li>
<li><strong>—</strong>: nu intră în activitatea respectivă.</li>
</ul>
<h2>Matricea biroului dumneavoastră</h2>
<p class="t">Completați cu „decide”, „pregătește”, „consultă” sau „—”, apoi folosiți-o ca model pentru conturile și drepturile din aplicația biroului.</p>
<div class="tw"><table class="blank tall">
<thead>{blank_head}</thead><tbody>{blank_rows_html}</tbody></table></div>
"""
    temei = [
        "Codul de procedură civilă, art. 657 alin. (1) lit. j) și art. 679 alin. (1) lit. l) și m): încheierile și procesele-verbale de executare poartă semnătura și ștampila executorului judecătoresc",
        "Legea nr. 188/2000 privind executorii judecătorești, art. 2 alin. (2): actul executorului, cu ștampila și semnătura lui, este act de autoritate publică; art. 22 alin. (2): delegarea executorului stagiar pentru atribuțiile de la art. 7 lit. a)–e)",
        "Împărțirea pe roluri din tabel este organizare internă a biroului, fără temei legal propriu.",
    ]
    return body, temei


# ---------------------------------------------------------------- evidență Excel
EXCEL_COLS = [
    ("A", "Nr. dosar", "Numărul și anul dosarului, așa cum îl aveți în registru.", "practică de birou"),
    ("B", "Creditor", "Numele sau denumirea creditorului.", "practică de birou"),
    ("C", "Debitor", "Numele sau denumirea debitorului.", "practică de birou"),
    ("D", "Data înregistrării", "Data la care a fost înregistrată cererea de executare.", "practică de birou"),
    ("E", "Titlu executoriu", "Felul titlului și numărul lui (hotărâre, contract, alt înscris).", "art. 632 C.proc.civ."),
    ("F", "Data încuviințării", "Data încheierii prin care instanța de executare a încuviințat executarea.", "art. 666 C.proc.civ."),
    ("G", "Ultimul act de executare (data)", "Data ultimului act de executare din dosar. Ajută la o privire de ansamblu; termenul de 6 luni nu pornește de la ea.", "practică de birou"),
    ("H", "Solicitare scrisă către creditor (data)", "Data solicitării scrise a executorului către creditor, pentru un act sau un demers necesar executării. De la ea se numără zilele din coloana J.", "art. 697 alin. (1) C.proc.civ."),
    ("I", "Comunicată creditorului (data)", "Data la care solicitarea a fost comunicată creditorului. Dovada comunicării rămâne în dosar.", "practică de birou"),
    ("J", "Zile de la solicitare", "Se calculează singură: numărul de zile de la data din coloana H până azi. Nu se completează.", "formulă"),
    ("K", "Semnal", "Se calculează singură: apare „verificați” când trec 150 de zile de la solicitare. Este un semn să deschideți dosarul, nu o constatare.", "formulă"),
    ("L", "Sume încasate", "Totalul sumelor încasate în dosar, în lei, trecut din registrul de bani.", "practică de birou"),
    ("M", "Observații", "Suspendări (cine le-a cerut, data încetării), răspunsul creditorului, orice alt detaliu.", "art. 697 alin. (2) C.proc.civ."),
]


def evidenta_excel():
    rows = ""
    for lit, nume, expl, temei in EXCEL_COLS:
        tag = "tag l" if temei.startswith("art.") else "tag"
        rows += f'<tr><td class="c">{lit}</td><td><strong>{nume}</strong></td><td>{expl}</td><td><span class="{tag}" style="margin-left:0">{temei}</span></td></tr>'
    body = f"""
<div class="rule">
<p><strong>Ce primiți.</strong> Un fișier Excel cu 13 coloane și 200 de rânduri pregătite, cu antet înghețat, filtre și formate de dată. Două coloane se calculează singure: zilele de la solicitarea scrisă și un semnal care apare după 150 de zile. Primul rând este un exemplu cu nume inventate; îl ștergeți.</p>
<p>Fișierul se deschide în Excel și în orice program care citește XLSX. Nu conține scripturi (macro-uri) și nu trimite date nicăieri.</p>
</div>
<p class="no-print"><a class="btn p" href="../assets/xlsx/evidenta-dosare.xlsx" download>Descarcă șablonul Excel (XLSX)</a></p>
<h2>Cele 13 coloane</h2>
<div class="tw"><table>
<thead><tr><th class="c">Col.</th><th>Coloana</th><th>Ce se trece</th><th>Temei sau fel</th></tr></thead>
<tbody>{rows}</tbody></table></div>
<h2>Cum folosiți semnalul</h2>
<ul>
<li>Pragul de 150 de zile este o alegere de organizare: lasă biroului timp să deschidă dosarul înainte de 6 luni. Îl puteți schimba în formula din coloana K.</li>
<li>Semnalul nu spune că un dosar s-a perimat și nu înlocuiește verificarea dosarului. Perimarea cere ca, din culpa creditorului, să treacă 6 luni fără un act sau demers necesar executării, cerut în scris de executor (art. 697 alin. (1)).</li>
<li>Dacă executarea a fost suspendată, termenul de 6 luni curge de la încetarea suspendării; suspendarea cerută de creditor nu oprește termenul (art. 697 alin. (2)). Trecerea acestor date rămâne în coloana „Observații”, iar zilele din coloana J se judecă ținând cont de ele.</li>
<li>Lista de verificare pe dosar este în fișa de verificare a perimării din această trusă.</li>
</ul>
<h2>Cum îl folosiți, pe pași</h2>
<ol>
<li>Descărcați fișierul și salvați-l sub numele biroului, într-un loc cu copie de siguranță.</li>
<li>Ștergeți rândul de exemplu.</li>
<li>Treceți dosarele pe rânduri, câte unul pe rând. Datele se scriu zz.ll.aaaa.</li>
<li>Nu ștergeți formulele din coloanele J și K; la rândurile noi le copiați în jos.</li>
<li>Filtrați coloana K după „verificați” pentru lista dosarelor de deschis.</li>
</ol>
<p class="t">Cu fișierul de evidență completat, datele biroului sunt într-un format deschis și trec oricând într-o altă aplicație (vezi fișa de portabilitate a datelor).</p>
"""
    temei = [
        "Codul de procedură civilă, art. 697 alin. (1) și (2): solicitarea scrisă a executorului, termenul de 6 luni, suspendarea (coloanele H, I, M)",
        "Codul de procedură civilă, art. 632 și art. 666: titlul executoriu și încuviințarea executării (coloanele E, F)",
        "Restul coloanelor, pragul de 150 de zile și formulele sunt practică de birou, fără temei legal propriu.",
    ]
    return body, temei


# ---------------------------------------------------------------- zile nelucrătoare
ZILE = ["luni", "marți", "miercuri", "joi", "vineri", "sâmbătă", "duminică"]
LUNI = ["ianuarie", "februarie", "martie", "aprilie", "mai", "iunie", "iulie", "august", "septembrie", "octombrie", "noiembrie", "decembrie"]


def paste_ortodox(an):
    """Paștele ortodox (data gregoriană), algoritmul Meeus pentru calendarul iulian + 13 zile (valabil 1900–2099)."""
    a, b, c = an % 4, an % 7, an % 19
    d = (19 * c + 15) % 30
    e = (2 * a + 4 * b - d + 34) % 7
    luna, zi = divmod(d + e + 114, 31)
    return datetime.date(an, luna, zi + 1) + datetime.timedelta(days=13)


def sarbatori(an):
    p = paste_ortodox(an)
    z = datetime.timedelta
    D = datetime.date
    return [
        (D(an, 1, 1), "Anul Nou, prima zi"),
        (D(an, 1, 2), "Anul Nou, a doua zi"),
        (D(an, 1, 6), "Botezul Domnului (Boboteaza)"),
        (D(an, 1, 7), "Soborul Sfântului Ioan Botezătorul"),
        (D(an, 1, 24), "Ziua Unirii Principatelor Române"),
        (p - z(days=2), "Vinerea Mare"),
        (p, "Paștele ortodox, prima zi"),
        (p + z(days=1), "Paștele ortodox, a doua zi"),
        (D(an, 5, 1), "Ziua Muncii"),
        (D(an, 6, 1), "1 iunie"),
        (p + z(days=49), "Rusaliile, prima zi"),
        (p + z(days=50), "Rusaliile, a doua zi"),
        (D(an, 8, 15), "Adormirea Maicii Domnului"),
        (D(an, 11, 30), "Sfântul Apostol Andrei"),
        (D(an, 12, 1), "Ziua Națională a României"),
        (D(an, 12, 25), "Crăciunul, prima zi"),
        (D(an, 12, 26), "Crăciunul, a doua zi"),
    ]


def data_ro(d):
    return f"{d.day} {LUNI[d.month - 1]} {d.year}"


def zi_nelucratoare(d):
    if d.weekday() >= 5:
        return ZILE[d.weekday()]
    for x, nume in sarbatori(d.year):
        if x == d:
            return nume
    return None


def zile_nelucratoare():
    # verificări: Paștele ortodox 2026 și 2027
    if paste_ortodox(2026) != datetime.date(2026, 4, 12) or paste_ortodox(2027) != datetime.date(2027, 5, 2):
        raise SystemExit("date inconsistente: calculul Paștelui ortodox")
    tabele = ""
    for an in (2026, 2027):
        rows = ""
        for d, nume in sorted(sarbatori(an)):
            nota = ""
            if d.weekday() >= 5:
                nota = "cade într-o zi de weekend"
            rows += f'<tr><td>{d.day:02d}.{d.month:02d}.{d.year}</td><td>{ZILE[d.weekday()]}</td><td>{nume}</td><td class="t">{nota}</td></tr>'
        tabele += f'<h3>Sărbători legale în {an}</h3><div class="tw"><table><thead><tr><th>Data</th><th>Ziua</th><th>Sărbătoarea</th><th>Observație</th></tr></thead><tbody>{rows}</tbody></table></div>'

    # exemplu calculat
    start = datetime.date(2026, 3, 26)
    fin = start + datetime.timedelta(days=16)
    urm = fin
    while zi_nelucratoare(urm):
        urm += datetime.timedelta(days=1)
    if (fin, urm) != (datetime.date(2026, 4, 11), datetime.date(2026, 4, 14)):
        raise SystemExit("date inconsistente: exemplul de termen")
    exemplu = f"""<div class="example"><p><strong>Exemplu de calcul.</strong> Un termen de 15 zile curge de la comunicarea din {data_ro(start)} ({ZILE[start.weekday()]}). Ziua comunicării nu intră în calcul: se numără 15 zile întregi, de la 27 martie la 10 aprilie. Nici ziua în care termenul se împlinește nu intră în calcul, deci ultima zi a termenului este {data_ro(fin)} ({ZILE[fin.weekday()]}). Urmează duminica 12 aprilie (Paștele) și luni 13 aprilie (a doua zi de Paști). Termenul se prelungește până marți, {data_ro(urm)}.</p></div>"""

    script = """
<script>
(function(){
var Z=["duminică","luni","marți","miercuri","joi","vineri","sâmbătă"];
var L=["ianuarie","februarie","martie","aprilie","mai","iunie","iulie","august","septembrie","octombrie","noiembrie","decembrie"];
function paste(y){var a=y%4,b=y%7,c=y%19,d=(19*c+15)%30,e=(2*a+4*b-d+34)%7,s=d+e+114,m=Math.floor(s/31),z=s%31+1;return Date.UTC(y,m-1,z+13);}
function dayMs(y,m,d){return Date.UTC(y,m-1,d);}
function sarb(y){var p=paste(y),Dz=86400000;return [
[dayMs(y,1,1),"Anul Nou, prima zi"],[dayMs(y,1,2),"Anul Nou, a doua zi"],[dayMs(y,1,6),"Botezul Domnului (Boboteaza)"],
[dayMs(y,1,7),"Soborul Sfântului Ioan Botezătorul"],[dayMs(y,1,24),"Ziua Unirii Principatelor Române"],
[p-2*Dz,"Vinerea Mare"],[p,"Paștele ortodox, prima zi"],[p+Dz,"Paștele ortodox, a doua zi"],
[dayMs(y,5,1),"Ziua Muncii"],[dayMs(y,6,1),"1 iunie"],[p+49*Dz,"Rusaliile, prima zi"],[p+50*Dz,"Rusaliile, a doua zi"],
[dayMs(y,8,15),"Adormirea Maicii Domnului"],[dayMs(y,11,30),"Sfântul Apostol Andrei"],[dayMs(y,12,1),"Ziua Națională a României"],
[dayMs(y,12,25),"Crăciunul, prima zi"],[dayMs(y,12,26),"Crăciunul, a doua zi"]];}
function motiv(t){var w=new Date(t).getUTCDay();if(w===0||w===6){return Z[w];}
var s=sarb(new Date(t).getUTCFullYear());for(var i=0;i<s.length;i++){if(s[i][0]===t){return s[i][1];}}return null;}
function fmt(t){var d=new Date(t);return Z[d.getUTCDay()]+", "+d.getUTCDate()+" "+L[d.getUTCMonth()]+" "+d.getUTCFullYear();}
var inp=document.getElementById("zi-data"),out=document.getElementById("zi-rez");
function calc(){var v=inp.value;out.textContent="";if(!v){return;}
var p=v.split("-"),y=+p[0];if(y<2024||y>2099){out.textContent="Verificatorul acoperă anii 2024–2099.";return;}
var t=dayMs(y,+p[1],+p[2]),m=motiv(t),Dz=86400000;
if(!m){out.textContent=fmt(t)+": zi lucrătoare. Un termen care se împlinește în această zi nu se prelungește.";return;}
var n=t;while(motiv(n)){n+=Dz;}
out.textContent=fmt(t)+": zi nelucrătoare ("+m+"). Un termen care se împlinește în această zi se prelungește până în prima zi lucrătoare care urmează: "+fmt(n)+".";}
inp.addEventListener("input",calc);inp.addEventListener("change",calc);
})();
</script>"""
    verif = """<div class="verif no-print">
<h2>Verificator pentru o dată</h2>
<p class="t">Alegeți ultima zi a termenului. Calculul se face pe calculatorul dumneavoastră, fără trimitere de date.</p>
<p><label for="zi-data"><strong>Data:</strong></label> <input type="date" id="zi-data" min="2024-01-01" max="2099-12-31"></p>
<p id="zi-rez" class="verif-rez" aria-live="polite" role="status"></p>
<p class="t">Verificatorul include sâmbetele, duminicile și sărbătorile legale din art. 139 alin. (1) Codul muncii. Zilele libere stabilite prin hotărâre a Guvernului pentru sistemul bugetar (art. 139 alin. (4)) nu sunt incluse; verificați-le separat pentru anul în curs.</p>
</div>""" + script

    body = f"""
<div class="rule">
<p><strong>Regula.</strong> Când ultima zi a unui termen cade într-o zi nelucrătoare, termenul se prelungește până în prima zi lucrătoare care urmează (art. 181 alin. (2) din Codul de procedură civilă).</p>
<p>Calculul termenelor procedurale se face după art. 181 alin. (1): termenul pe zile nu include ziua de la care începe și nici ziua în care se împlinește; termenul pe săptămâni, luni sau ani se împlinește în ziua corespunzătoare din ultima săptămână, lună sau din ultimul an. Dacă ultima lună nu are zi corespunzătoare, termenul se împlinește în ultima zi a lunii.</p>
</div>
{exemplu}
{verif}
<h2>Sărbătorile legale în care nu se lucrează</h2>
<p>Art. 139 alin. (1) din Codul muncii enumeră zilele de sărbătoare legală: 1 și 2 ianuarie; 6 ianuarie (Boboteaza); 7 ianuarie (Sfântul Ioan Botezătorul); 24 ianuarie; Vinerea Mare; prima și a doua zi de Paști; 1 mai; 1 iunie; prima și a doua zi de Rusalii; Adormirea Maicii Domnului; 30 noiembrie; 1 decembrie; prima și a doua zi de Crăciun. Legea nu dă datele Paștelui, ale Rusaliilor și a Adormirii Maicii Domnului; tabelele și verificatorul folosesc calendarul ortodox.</p>
{tabele}
<p class="t">Textul legii mai prevede două zile libere pentru fiecare dintre cele 3 sărbători religioase anuale ale cultelor legale necreștine, pentru persoanele care aparțin acestora. Ele nu sunt zile nelucrătoare pentru toți și nu apar în tabele.</p>
<h2>Cum se folosește în birou</h2>
<ul>
<li>La fiecare termen din dosar se trece ultima zi calculată după art. 181 alin. (1), apoi se verifică dacă ea cade într-o zi nelucrătoare.</li>
<li>Termenele din executarea silită (perimare, contestații, poprire) sunt adunate în ghidul de termene al depozitului de date deschise.</li>
<li>Calculul unui termen dintr-un dosar rămâne al executorului; fișa arată regula și lista zilelor.</li>
</ul>
"""
    temei = [
        "Codul de procedură civilă, art. 181 alin. (1) pct. 1–3 și alin. (2): calculul termenelor; prelungirea termenului care se împlinește într-o zi nelucrătoare",
        "Codul muncii, art. 139 alin. (1): zilele de sărbătoare legală în care nu se lucrează; alin. (4): zilele libere stabilite prin hotărâre a Guvernului pentru personalul din sistemul bugetar",
        "Art. 139 alin. (1) numește Paștele, Rusaliile și Adormirea Maicii Domnului fără dată; datele din tabele sunt cele din calendarul ortodox (Paște: 12 aprilie 2026 și 2 mai 2027; Adormirea Maicii Domnului: 15 august).",
    ]
    return body, temei


# ---------------------------------------------------------------- dosarul de executare
def dosarul():
    s = []
    s.append(("1. Cererea de executare și titlul", [
        ("Cererea de executare silită a creditorului. Executarea pornește numai la cererea lui, dacă legea nu prevede altfel.", "art. 664 alin. (1)", "lege"),
        ("Cererea cuprinde numele și domiciliul sau denumirea și sediul creditorului și ale debitorului, bunul sau felul prestației datorate și modalitățile de executare cerute de creditor.", "art. 664 alin. (3)", "lege"),
        ("Titlul executoriu, în original sau în copie legalizată, atașat cererii. Fără titlu executoriu nu se efectuează executarea.", "art. 664 alin. (4), art. 632", "lege"),
        ("Dovada achitării taxelor de timbru, inclusiv timbrul judiciar, atașată cererii.", "art. 664 alin. (4)", "lege"),
        ("Dovada primirii cererii (data, modul de transmitere) și numărul de înregistrare al dosarului.", "practică de birou", None),
        ("CNP sau CUI al debitorului, trecut în fișa dosarului, pentru interogările de patrimoniu de mai târziu.", "practică de birou", None),
    ]))
    s.append(("2. Încuviințarea executării", [
        ("Cererea executorului către instanța de executare pentru încuviințarea executării, făcută în cel mult 3 zile de la înregistrarea cererii.", "art. 666 alin. (1)", "lege"),
        ("Încheierea instanței de executare prin care s-a încuviințat executarea, cu data ei. Încuviințarea îi permite creditorului să ceară executorului să recurgă la toate modalitățile de executare prevăzute de lege.", "art. 666 alin. (2) și (4)", "lege"),
    ]))
    s.append(("3. Cheltuielile de executare", [
        ("Încheierea executorului prin care se stabilesc cheltuielile de executare, pe baza dovezilor părții interesate. Încheierea este titlu executoriu pentru sumele stabilite.", "art. 670 alin. (4) și (6)", "lege"),
        ("Dovezile cheltuielilor (taxe de timbru, onorariul avocatului, expertizele, publicitatea, transportul).", "art. 670 alin. (3)", "lege"),
        ("Fișa de calcul a onorariului executorului, cu cota TVA folosită.", "art. 39 Legea nr. 188/2000", "lege"),
    ]))
    s.append(("4. Somația și comunicările", [
        ("Încheierea de încuviințare, copia certificată a titlului executoriu și, dacă legea nu prevede altfel, somația, comunicate debitorului. Comunicarea titlului executoriu și a somației este cerută sub sancțiunea nulității executării, în afara cazurilor în care legea prevede executarea fără somație ori fără comunicarea titlului.", "art. 667 alin. (1) și (2)", "lege"),
        ("Somația, prin care debitorul este somat să își îndeplinească obligația de îndată sau în termenul acordat de lege.", "art. 668", "lege"),
        ("Cazurile în care nu se comunică titlul și somația (de exemplu ordonanțele și încheierile instanței declarate de lege executorii) sunt notate în dosar.", "art. 669", "lege"),
        ("Dovada comunicării somației: data, modul și numărul confirmării de primire. De data comunicării depinde, după caz, începutul termenului de contestație.", "art. 715 alin. (1) pct. 3", "lege"),
    ]))
    s.append(("5. Interogările de patrimoniu", [
        ("Cererile executorului către instituții, bănci și alte persoane care dețin informații despre patrimoniul debitorului, cu data trimiterii.", "art. 660 alin. (1) și (2)", "lege"),
        ("Răspunsurile primite, păstrate în dosar și folosite numai pentru scopul pentru care au fost cerute.", "art. 660 alin. (4)", "lege"),
    ]))
    s.append(("6. Actele de executare", [
        ("Poprirea: adresa comunicată terțului, împreună cu încheierea de încuviințare, și dovada comunicării. Poprirea se înființează fără somație.", "art. 783 alin. (1)", "lege"),
        ("Răspunsul terțului poprit, în 5 zile de la comunicare: dovada consemnării sumei sau a indisponibilizării bunurilor.", "art. 787 alin. (1)", "lege"),
        ("Dacă terțul nu și-a îndeplinit obligațiile: cererea de validare a popririi, în cel mult o lună de la data când terțul trebuia să consemneze sau să plătească suma.", "art. 790 alin. (1)", "lege"),
        ("Sechestrul asupra bunurilor mobile: procesul-verbal de sechestru, cu somația verbală și răspunsul debitorului, descrierea și, dacă este posibil, evaluarea fiecărui bun, semnat de executor și de cei care au asistat.", "art. 732, art. 744", "lege"),
        ("Urmărirea imobiliară: comunicarea încheierii de încuviințare și, după 15 zile fără plată, actele procedurii de vânzare.", "art. 835 alin. (1)", "lege"),
        ("Publicația de vânzare a imobilelor, inclusiv în Registrul electronic de publicitate a vânzării bunurilor supuse executării silite.", "art. 839 alin. (1) și (4)", "lege"),
        ("Orice alt act de executare, cu data și dovada comunicării lui.", "practică de birou", None),
    ]))
    s.append(("7. Încasările și distribuirea", [
        ("Dovada consemnării sumelor: recipisa de consemnare sau alt înscris admis de lege, legată de contul de consemnare.", "art. 671 alin. (1) și (2)", "lege"),
        ("Extrasul contului și evidența încasărilor din dosar, trecute în registrul de bani cu data și suma.", "practică de birou", None),
        ("La un singur creditor urmăritor: încheierea de eliberare, după reținerea cheltuielilor de executare; suma rămasă se predă debitorului.", "art. 864", "lege"),
        ("La mai mulți creditori: titlurile de creanță depuse, proiectul de distribuire, comunicarea lui, eventualele obiecțiuni și încheierea executorului asupra plății sumei.", "art. 865, 869, 874, 875, 879", "lege"),
    ]))
    s.append(("8. Contestații, suspendări, solicitări către creditor", [
        ("Contestațiile la executare primite, cu data depunerii și hotărârea instanței de executare.", "art. 712, art. 715", "lege"),
        ("Încheierea de suspendare a executării, dacă există, cu data încetării suspendării.", "art. 719", "lege"),
        ("Solicitările scrise ale executorului către creditor și dovada comunicării lor (pentru termenul de perimare de 6 luni).", "art. 697 alin. (1)", "lege"),
    ]))
    s.append(("9. Încetarea executării și restituirea titlului", [
        ("Încheierea de încetare a executării, motivată în fapt și în drept, cu cauza de încetare (obligația realizată integral, lipsa bunurilor urmăribile, renunțarea creditorului, desființarea titlului, anularea executării).", "art. 703 alin. (1) și (2)", "lege"),
        ("Dovada comunicării de îndată a încheierii de încetare către creditor și debitor.", "art. 703 alin. (2)", "lege"),
        ("Titlul executoriu remis personal creditorului sau reprezentantului său, la încetarea pentru lipsa bunurilor, renunțare sau anularea executării.", "art. 703 alin. (3)", "lege"),
        ("Dacă executarea s-a perimat: încheierea instanței de executare care a constatat perimarea.", "art. 698 alin. (1)", "lege"),
    ]))
    parts = ""
    for titlu, items in s:
        parts += f"<h2>{titlu}</h2>" + chk_list([chk(t, tag, kind) for t, tag, kind in items])
    ctrl = (
        '<div class="tw"><table class="blank"><thead><tr><th>Nr. dosar</th><th>Etapa verificată</th><th>Lipsește sau se completează</th><th>Verificat (data, inițiale)</th></tr></thead><tbody>'
        + blank_rows(8, 4) + "</tbody></table></div>"
    )
    body = f"""
<div class="rule">
<p><strong>Cum se folosește.</strong> Lista arată ce trebuie să existe într-un dosar de executare, pe etapele lui. Parcurgeți-o pe fiecare dosar, la deschidere și înainte de încheiere, și bifați ce ați găsit. Ce lipsește se completează sau se explică în dosar.</p>
<p>Fiecare punct are alături temeiul legal (Codul de procedură civilă sau Legea nr. 188/2000). Punctele marcate „practică de birou” nu sunt cerute de lege în forma lor și se adaptează la modul de lucru al biroului. Nu toate punctele se aplică fiecărui dosar: poprirea, sechestrul și urmărirea imobiliară se completează doar dacă dosarul le-a folosit.</p>
</div>
{parts}
<h2>Fișa de control</h2>
<p class="t">Completați la mână, câte o linie pe dosar verificat.</p>
{ctrl}
"""
    temei = [
        "Codul de procedură civilă, art. 632 (titlul executoriu), art. 660 (informații despre patrimoniul debitorului), art. 664–666 (cererea de executare și încuviințarea), art. 667–669 (comunicarea titlului și somația)",
        "Codul de procedură civilă, art. 670 și 671 (cheltuieli de executare, consemnare), art. 697–698 (perimarea), art. 703 (încetarea executării), art. 712, 715 și 719 (contestația, suspendarea)",
        "Codul de procedură civilă, art. 732 și 744 (sechestru), art. 783–790 (poprirea), art. 835 și 839 (urmărirea imobiliară), art. 864–879 (eliberarea și distribuirea sumelor)",
        "Legea nr. 188/2000, art. 39 (onorariul executorului)",
        "Punctele marcate „practică de birou” nu au temei legal propriu.",
    ]
    return body, temei


# ---------------------------------------------------------------- registru GDPR
def registru_gdpr():
    blocuri = [
        "Dosarele de executare silită",
        "Evidența contabilă și registrul de bani",
        "Personalul biroului (salariați, executor stagiar)",
        "Corespondența și registratura",
        "Altă activitate: ______________________",
    ]
    campuri = [
        ("Scopul prelucrării", "lit. b)"),
        ("Categoriile de persoane vizate", "lit. c)"),
        ("Categoriile de date cu caracter personal", "lit. c)"),
        ("Categoriile de destinatari (inclusiv din țări terțe)", "lit. d)"),
        ("Transferuri către o țară terță sau o organizație internațională", "lit. e)"),
        ("Termenele-limită preconizate pentru ștergere", "lit. f)"),
        ("Măsurile tehnice și organizatorice de securitate (descriere generală)", "lit. g)"),
    ]
    tab = ""
    for b in blocuri:
        rows = "".join(f'<tr><th>{c} <span class="t">({l}</span></th><td></td></tr>' for c, l in campuri)
        tab += f'<div class="blk"><h3>{b}</h3><table class="blank tall"><tbody>{rows}</tbody></table></div>'
    cap = """<table class="blank tall"><tbody>
<tr><th>Operatorul (biroul): nume și date de contact <span class="t">(art. 30 alin. (1) lit. a))</span></th><td></td></tr>
<tr><th>Operator asociat, reprezentant, responsabil cu protecția datelor, dacă există <span class="t">(lit. a))</span></th><td></td></tr>
<tr><th>Data întocmirii și data ultimei actualizări</th><td></td></tr>
</tbody></table>"""
    body = f"""
<div class="rule">
<p><strong>Ce cere legea.</strong> Fiecare operator păstrează o evidență a activităților de prelucrare desfășurate sub responsabilitatea lui (art. 30 alin. (1) din Regulamentul (UE) 2016/679). Evidența se ține în scris, inclusiv în format electronic (alin. (3)), și se pune la dispoziția autorității de supraveghere, la cererea acesteia (alin. (4)).</p>
<p>Șablonul de mai jos urmărește conținutul cerut de alin. (1) lit. a)–g). Câmpurile se completează de birou, pentru fiecare activitate de prelucrare. Fișa nu conține termene de păstrare: ele se stabilesc de birou, după legea și după practica lui.</p>
</div>
<h2>Ce cuprinde registrul</h2>
<ul>
<li>numele și datele de contact ale operatorului și, după caz, ale operatorului asociat, ale reprezentantului și ale responsabilului cu protecția datelor (lit. a));</li>
<li>scopurile prelucrării (lit. b));</li>
<li>categoriile de persoane vizate și categoriile de date cu caracter personal (lit. c));</li>
<li>categoriile de destinatari cărora le sunt divulgate datele, inclusiv din țări terțe sau organizații internaționale (lit. d));</li>
<li>după caz, transferurile către o țară terță sau o organizație internațională (lit. e));</li>
<li>acolo unde este posibil, termenele-limită preconizate pentru ștergerea categoriilor de date (lit. f));</li>
<li>acolo unde este posibil, o descriere generală a măsurilor tehnice și organizatorice de securitate (lit. g)).</li>
</ul>
<h2>Cine ține registrul</h2>
<ul>
<li>Operatorul ține registrul activităților lui (alin. (1)).</li>
<li>Persoana împuternicită de operator ține, la rândul ei, o evidență a categoriilor de activități de prelucrare desfășurate în numele operatorului (alin. (2)).</li>
<li>Obligația nu se aplică unei întreprinderi sau organizații cu mai puțin de 250 de angajați, cu excepția cazului în care prelucrarea este susceptibilă să genereze un risc pentru drepturile și libertățile persoanelor vizate, nu este ocazională sau include categorii speciale de date ori date privind condamnări penale și infracțiuni (alin. (5)). Dacă biroul se încadrează în excepție se stabilește în birou, înainte de completare.</li>
</ul>
<h2>Datele operatorului</h2>
{cap}
<h2>Activitățile de prelucrare</h2>
<p class="t">Literele trimit la art. 30 alin. (1). Un bloc pentru fiecare activitate. Rândurile tipice pentru un birou de executor sunt pregătite; ultimul bloc rămâne liber.</p>
{tab}
"""
    temei = [
        "Regulamentul (UE) 2016/679 (GDPR), art. 30 alin. (1) lit. a)–g): conținutul evidenței operatorului",
        "Regulamentul (UE) 2016/679, art. 30 alin. (2)–(5): evidența persoanei împuternicite, forma scrisă sau electronică, punerea la dispoziția autorității de supraveghere, excepția pentru întreprinderile cu mai puțin de 250 de angajați",
        "Activitățile tipice din șablon sunt o propunere de organizare, fără temei legal propriu.",
    ]
    return body, temei


# ---------------------------------------------------------------- registru pagini
GUIDE = "https://execwise.ro/"
PAGES = [
    dict(slug="perimare", nav=True, short="Perimare", pdf="perimare",
         title="Fișa de verificare a perimării executării silite",
         lead="Listă de bifat cu ce verifică biroul în fiecare dosar, ca executarea să nu se perime din termenul de 6 luni.",
         desc="Fișă imprimabilă pentru birourile de executori: ce verificați în dosar pentru perimare (art. 697 C.proc.civ.), solicitarea scrisă, suspendarea, comunicările. Fără calcul de date.",
         card="Ce verifică biroul în fiecare dosar ca executarea să nu se perime.",
         guide_title="Perimarea executării silite: termenul de 6 luni și cum îl țineți sub control",
         guide_url="https://execwise.ro/ghiduri/perimarea-executarii-silite", fn=perimare),
    dict(slug="onorariu", nav=True, short="Onorariu", pdf="onorariu",
         title="Fișa imprimabilă a onorariului executorului",
         lead="Grila onorariului maxim pentru creanțe bănești, cotele TVA pe perioade, două exemple calculate și o fișă de calcul pentru dosar.",
         desc="Grila onorariului maxim al executorului judecătoresc (art. 39 Legea 188/2000), cotele TVA pe perioade, două exemple calculate și fișa de calcul, gata de tipărit.",
         card="Grila onorariului maxim, cotele TVA și fișa de calcul pe dosar.",
         guide_title="Calculatorul de onorariu al executorului judecătoresc",
         guide_url="https://execwise.ro/calculator-onorariu-executor", fn=onorariu),
    dict(slug="alegerea-aplicatiei", short="Alegerea aplicației", pdf="alegerea-aplicatiei",
         title="Caietul de probă pentru alegerea aplicației",
         lead="Ce încearcă un birou pe dosarele lui, în perioada de probă a oricărei aplicații de gestiune, înainte să o aleagă.",
         desc="Caiet de probă pentru birourile de executori: preluarea dosarelor, registrul de bani, actele Word, termenele, exportul, rolurile, copiile de siguranță, autentificarea în doi pași.",
         card="Ce se verifică pe dosarele biroului în perioada de probă a unei aplicații.",
         guide_title="Aplicație pentru executori judecătorești: 12 întrebări înainte de a alege",
         guide_url="https://execwise.ro/program-executori-judecatoresti", fn=alegerea),
    dict(slug="portabilitatea-datelor", short="Portabilitatea datelor", pdf="portabilitatea-datelor",
         title="Fișa de portabilitate a datelor biroului",
         lead="Ce date trebuie să poată lua biroul cu el la schimbarea aplicației, în ce formate și ce clauze se cer în contract.",
         desc="Fișă pentru birourile de executori: ce date se exportă la schimbarea aplicației, în ce formate deschise, ce clauze se cer în contract și cum se verifică un export.",
         card="Ce date pleacă odată cu biroul, în ce formate, și ce se scrie în contract.",
         guide_title="Unde stau datele biroului și cine are acces la ele",
         guide_url="https://execwise.ro/date-si-securitate", fn=portabilitate),
    dict(slug="roluri", short="Roluri", pdf="roluri",
         title="Matricea de roluri într-un birou de executor",
         lead="Cine decide, cine pregătește și cine consultă, pe activități, între executor, stagiar, consilier juridic, secretariat și contabilitate.",
         desc="Matrice de roluri pentru biroul de executor judecătoresc: înregistrare, acte, semnare, încasări, interogări, arhivă, setări. Încheierile și procesele-verbale le semnează executorul.",
         card="Cine decide, cine pregătește și cine consultă în fiecare activitate a biroului.",
         guide_title="Aplicație BEJ: ce face fiecare om din birou în ea",
         guide_url="https://execwise.ro/program-bej", fn=roluri),
    dict(slug="evidenta-excel", short="Evidență Excel", pdf="evidenta-excel", nav=True,
         title="Șablonul Excel de evidență a dosarelor",
         lead="Un fișier Excel gata făcut pentru lista dosarelor de executare, cu coloane pentru solicitarea scrisă către creditor și un semnal care apare după 150 de zile.",
         desc="Șablon Excel de evidență a dosarelor de executare: 13 coloane, 200 de rânduri pregătite, zile de la solicitarea scrisă și semnal de verificare. Descărcați fișierul XLSX.",
         card="Fișier Excel de evidență a dosarelor, cu zilele de la solicitarea scrisă calculate singure.",
         guide_title="Evidența dosarelor de executare: de la Excel la aplicație",
         guide_url="https://execwise.ro/ghiduri/evidenta-dosare-executare-excel", fn=evidenta_excel),
    dict(slug="zile-nelucratoare", short="Zile nelucrătoare", pdf="zile-nelucratoare", nav=True,
         title="Termenul care cade într-o zi nelucrătoare",
         lead="Regula de calcul a termenelor procedurale, lista sărbătorilor legale din 2026 și 2027 și un verificator pentru o dată.",
         desc="Termenul care se împlinește într-o zi nelucrătoare se prelungește (art. 181 C.proc.civ.). Sărbători legale 2026 și 2027, Paștele ortodox, verificator pentru o dată.",
         card="Când se prelungește un termen: regula, sărbătorile legale din 2026 și 2027 și un verificator.",
         guide_title="Termenele din executarea silită pe care le urmărește biroul",
         guide_url="https://execwise.ro/ghiduri/termene-executare-silita", fn=zile_nelucratoare),
    dict(slug="dosarul-de-executare", short="Dosarul de executare", pdf="dosarul-de-executare", nav=True,
         title="Lista de verificare a conținutului dosarului de executare",
         lead="Ce trebuie să existe într-un dosar de executare, pe etape: de la cererea de executare la încetarea executării.",
         desc="Listă de bifat pentru dosarul de executare silită: cererea și titlul, încuviințarea, cheltuielile, somația, actele de executare, încasările, încetarea. Cu articolul din C.proc.civ.",
         card="Ce trebuie să conțină dosarul de executare, pe etape, cu temeiul fiecărui punct.",
         guide_title="Fluxul unui dosar de executare",
         guide_url="https://execwise.ro/cum-lucreaza-un-birou", fn=dosarul),
    dict(slug="registru-gdpr", short="Registru GDPR", pdf="registru-gdpr",
         title="Șablonul de registru al activităților de prelucrare (GDPR art. 30)",
         lead="Ce trebuie să cuprindă registrul activităților de prelucrare și un tabel de completat pentru activitățile unui birou de executor.",
         desc="Șablon de registru al activităților de prelucrare (art. 30 GDPR) pentru birourile de executori: scopuri, categorii de date, destinatari, transferuri, termene de ștergere, securitate.",
         card="Registrul activităților de prelucrare (art. 30 GDPR), cu rânduri tipice pentru un birou.",
         guide_title="Unde stau datele biroului și cine are acces la ele",
         guide_url="https://execwise.ro/date-si-securitate", fn=registru_gdpr),
]
