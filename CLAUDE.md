# Portfólio – prehľad investícií z Trading 212

Lokálny nástroj v Pythone. Z CSV exportov Trading 212 (sťahuje ich sám cez T212 API, alebo ručne do `vstupy/`)
spraví prehľad v HTML aj Exceli: ročný prehľad (vklady, nákupy, predaje, zisk FIFO), akcie predané skôr ako po 1 roku,
dividendy po rokoch a akciách, akcie s aktuálnou hodnotou a nerealizovaným ziskom (z API), nákupy, predaje, mesiace.

**Nový používateľ: keď napíše „start“ (alebo vo `vstupy/` nie sú dáta ani vyplnený kľúč), použi skill `start`.**
Odpovedaj po slovensky.

- **Stack:** Python 3.10+ (štandardná knižnica; `openpyxl` pre Excel). Výstup = statické HTML (vanilla JS, SVG grafy,
  bez CDN) + XLSX. Žiadna DB. Miestny panel `program/panel.py` (len 127.0.0.1, port 8212+) kvôli tlačidlu „Obnoviť dáta“.

## Štruktúra

```
├─ AKTUALIZUJ.bat            # dvojklik: (openpyxl) → program/panel.py: aktualizuje dáta → panel 127.0.0.1:8212 → otvorí
├─ NAVOD.txt                 # návod pre používateľa
├─ .claude/skills/           # start, aktualizuj, analyza, padle-anjely, rakety, nakup, predaj, prikazy, investicna-analyza (metodika)
├─ .claude/agents/           # skener-prilezitosti, investicny-analytik, investicny-oponent
├─ program/
│  ├─ portfolio.py           # parsovanie, zlúčenie exportov, FIFO, súhrny, aktuálne hodnoty, HTML + XLSX, historia_hodnoty.csv
│  ├─ t212_api.py            # T212 API: exporty, stav účtu, pozície (len čítanie)
│  ├─ t212_obchod.py         # príkazy hladaj/kup/predaj/prikazy/zrus – bez --potvrdit len náhľad, poistka 100 €
│  ├─ panel.py               # miestny server: /api/obnov (POST + token), /api/stav; sprístupní len vystup/ a analyzy/
│  ├─ analyza_html.py        # Markdown analýza → analyzy/reporty/*.html + analyzy/index.html
│  ├─ sablona.html           # šablóna dashboardu
│  ├─ temy.csv, aliasy.csv   # téma akcie, zjednotenie názvov
│  └─ vzory/                 # vzory: t212_kluc.txt, profil investora, watchlist, denník rozhodnutí
├─ vstupy/                   # OSOBNÉ (gitignore): CSV exporty, t212_kluc.txt; vstupy/<Meno>/ = ďalší človek
├─ vystup/                   # GENEROVANÉ (gitignore): prehlad.html, prehlad.xlsx, historia_hodnoty.csv
└─ analyzy/                  # OSOBNÉ (gitignore): reporty, podklady, profil_investora.md, watchlist.csv, rozhodnutia.md
```

## Spustenie

```powershell
py program\portfolio.py                     # stiahne cez API (ak je kľúč), spracuje, otvorí prehľad
py program\portfolio.py --bez-otvorenia     # bez prehliadača
py program\portfolio.py --bez-stahovania    # nesťahovať z API
py program\panel.py                         # aktualizácia + panel (to isté robí AKTUALIZUJ.bat)
```

## T212 API

- Auth: `Authorization: Basic base64(kluc:secret)`; kľúč v `vstupy/t212_kluc.txt` (`kluc=`, `secret=`, `ucet=live|demo`).
- Exporty: `POST`/`GET /api/v0/equity/history/exports` (limity 1/30 s a 1/60 s); prázdne obdobie = prázdny súbor → koniec histórie.
- Stav: `GET /api/v0/equity/account/summary`, `GET /api/v0/equity/positions` → `vstupy/t212_stav.json`.
  Rovnaký ISIN môže byť 2× (rôzne burzy) → sčítať.
- Oprávnenia na prehľad: Account data, History (všetky 4), Portfolio. Obchodovanie navyše Orders - Execute / Read.
- Obchody: `POST /api/v0/equity/orders/market` {ticker, quantity (záporné = predaj)}, `/orders/limit`; minimum ≈ 1 €,
  nákup max. 4 desatinné miesta. **API nie je idempotentné – pri chybe spojenia nikdy neopakovať POST naslepo.**

## Ako to počíta

- Kľúč akcie = ISIN, FIFO pre (broker, ISIN); splity (aj chýbajúce, z T212 `Result`), korporátne akcie s nákladom 0.
- 1-ročný test: predaj > nákup + 1 rok; zisk predaja sa delí na „do 1 roka“ / „nad 1 rok“ podľa lotov.
- Duplicitné exporty: novší/väčší export pokrývajúci starší vyhrá.
- Čas: `Time (UTC)` → CET/CEST.

## Pravidlá pre Claude

- API kľúč nikdy nevypisuj, nekopíruj a nežiadaj do chatu. `vstupy/`, `vystup/`, `analyzy/` nikdy necommituj.
- Nikdy neobchoduj z vlastnej iniciatívy. `/nakup`, `/predaj`, `/prikazy` len na príkaz používateľa, vždy náhľad +
  potvrdenie (AskUserQuestion) pri každom príkaze.
- Analýzy podľa skillu `investicna-analyza`: každé číslo so zdrojom a dátumom, žiadne čísla z pamäte, nikdy negarantovať
  výnos, upozornenie na začiatku aj na konci. Analýza nikdy sama neobchoduje – len navrhne `/nakup TICKER X €`.
