# Trusa executorului

Fișe imprimabile pentru birourile de executori judecătorești din România: perimare, onorariu, alegerea aplicației, portabilitatea datelor, roluri, evidență Excel, zile nelucrătoare, dosarul de executare, registru GDPR. Site static, fără framework, fără scripturi externe, fără cookie-uri.

Se publică la https://execwise.github.io/. Editor: ExecWise (https://execwise.ro). Licență: CC BY 4.0 (vezi `LICENSE`).

## Construire

```
python3 scripts/build.py
```

Cerințe: Python 3, pachetul `qrcode` și un browser care acceptă `--print-to-pdf`. Scriptul generează paginile HTML, codurile QR din `assets/qr/`, PDF-urile A4 din `assets/pdf/` și șablonul Excel din `assets/xlsx/` (generat doar cu biblioteca standard, fără openpyxl). Grila onorariului și cotele TVA se citesc din `../executare-silita-ro/date/*.json`; exemplele din fișier se recalculează la fiecare build.

