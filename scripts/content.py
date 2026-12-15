"""Conținutul paginilor. Datele onorariului vin din ../executare-silita-ro/date/*.json."""
import json
import math
from decimal import Decimal, ROUND_FLOOR
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
DATE = ROOT.parent / "executare-silita-ro" / "date"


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
        assert (net, tva, tot) == (Decimal(ex["onorariu_net"]), Decimal(ex["tva"]), Decimal(ex["total"])), ex

    rows = []
    for t in g["transe"]:
        lo, hi = t["creanta_de_la_exclusiv"], t["creanta_pana_la_inclusiv"]
        if lo == 0:
            interval = f"până la {fmt(hi)} lei, inclusiv"
        elif hi is None:
            interval = f"peste {fmt(lo)} lei"
        else:
            interval = f"peste {fmt(lo)} lei, până la {fmt(hi)} lei inclusiv"
        rows.append(f"<tr><td>{interval}</td><td>{t['formula']}</td></tr>")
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
            per = f"până la {d(p['pana_la'])}"
        elif p["pana_la"] is None:
            per = f"de la {d(p['de_la'])}"
        else:
            per = f"{d(p['de_la'])} – {d(p['pana_la'])}"
        tva_rows.append(f'<tr><td>{per}</td><td class="num">{p["cota_procentuala"]}%</td></tr>')
    tva_rows.append(f'<tr><td>Executor neplătitor de TVA</td><td class="num">{v["neplatitor_tva"]["cota_procentuala"]}%</td></tr>')
    tabel_tva = (
        '<div class="tw"><table><thead><tr><th>Data calculului</th><th class="num">Cota TVA</th></tr></thead><tbody>'
        + "".join(tva_rows) + "</tbody></table></div>"
    )

    ex_html = ""
    for i, ex in enumerate(g["exemple"], 1):
        t = [x for x in g["transe"] if (ex["creanta"] > x["creanta_de_la_exclusiv"] and (x["creanta_pana_la_inclusiv"] is None or ex["creanta"] <= x["creanta_pana_la_inclusiv"]))][0]
        ordin = {"pana-la-50000": "prima", "50000-80000": "a doua", "80000-100000": "a treia", "peste-100000": "ultima"}[t["id"]]
        parts = ex["detaliu"].split("; ")
        ex_html += f"""<div class="example"><p><strong>Exemplul {i}.</strong> Creanță de {fmt(ex["creanta"])} lei, calcul la {d(ex["data_calcul"])}, executor plătitor de TVA. Creanța intră în {ordin} tranșă.</p>
<p>{parts[0]} lei<br>{parts[1]} lei</p>
<p><strong>Onorariu fără TVA: {fmt(ex["onorariu_net"])} lei. TVA {ex["cota_tva"]}%: {fmt(ex["tva"])} lei. Total cu TVA: {fmt(ex["total"])} lei.</strong></p></div>"""

    reguli = "".join(f"<li>{r}</li>" for r in g["reguli"])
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
    temei = [f"{t}" for t in g["temei"]] + [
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


# ---------------------------------------------------------------- registru pagini
GUIDE = "https://execwise.ro/"
PAGES = [
    dict(slug="perimare", short="Perimare", pdf="perimare",
         title="Fișa de verificare a perimării executării silite",
         lead="Listă de bifat cu ce verifică biroul în fiecare dosar, ca executarea să nu se perime din termenul de 6 luni.",
         desc="Fișă imprimabilă pentru birourile de executori: ce verificați în dosar pentru perimare (art. 697 C.proc.civ.), solicitarea scrisă, suspendarea, comunicările. Fără calcul de date.",
         card="Ce verifică biroul în fiecare dosar ca executarea să nu se perime.",
         guide_title="Perimarea executării silite: termenul de 6 luni și cum îl țineți sub control",
         guide_url="https://execwise.ro/ghiduri/perimarea-executarii-silite", fn=perimare),
    dict(slug="onorariu", short="Onorariu", pdf="onorariu",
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
]
