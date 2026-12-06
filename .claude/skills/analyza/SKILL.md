---
name: analyza
description: Investičná analýza portfólia z Trading 212 a odporúčania, čo dokúpiť, orezať alebo predať – formou rozhovoru, s ohľadom na profil investora (čo má rád), uložená ako HTML do analyzy/. Použi pri /analyza, „čo mám kúpiť“, „poraď akcie“, „rozbor portfólia“.
---

# /analyza – čo kúpiť, čo orezať, rozhovor o akciách

Metodika je zo skillu **investicna-analyza** (`.claude/skills/investicna-analyza/`) –
8 pilierov, váhy podľa horizontu, scenáre bear/base/bull, invalidácia, anti-halucinačné pravidlá. Tento skill k nej
pridáva prácu s dátami tohto projektu, pamäť preferencií a HTML výstup. **Pravidlá z investicna-analyza platia celé**
(každé číslo so zdrojom a dátumom, žiadne čísla z pamäte, nikdy negarantovať výnos, upozornenie na začiatku aj na konci).

## 1. Najprv dáta (bez pýtania)

1. Ak je `vystup/historia_hodnoty.csv` staršia ako 1 deň alebo neexistuje, spusti `py program/portfolio.py --bez-otvorenia`.
2. Prečítaj:
   - `analyzy/profil_investora.md` – horizont, riziko, čo má rád, čo sa už naučilo z minulých rozhovorov,
   - `vstupy/t212_stav.json` – aktuálne pozície (cena, hodnota, kusy, pies),
   - dáta z `vystup/prehlad.html` (JSON za `const D =`) – nákupná hodnota FIFO, doba držania, 1-ročný test, predaje do 1 roka,
   - `analyzy/watchlist.csv` a posledný report v `analyzy/podklady/` – čo sa odporúčalo minule a či sa splnili podmienky.

## 2. Otázky (AskUserQuestion) – len to, čo v profile chýba alebo sa mohlo zmeniť

- Ak profil má horizont, riziko, typ a trhy, **nepýtaj sa na ne znova** – len potvrď jednou vetou („Idem podľa profilu: …,
  ak chceš niečo zmeniť, povedz“).
- Vždy sa spýtaj (max 4 otázky naraz, prvá je vždy táto):
  1. **Čo chceš dnes analyzovať?** (Čo kúpiť – nové nápady (odporúčam) / Celé portfólio + čo kúpiť / Konkrétnu akciu /
     Padlí anjeli s potenciálom +100–200 % / Rakety +300 %). Pri „Padlí anjeli“ alebo „Rakety“ pokračuj podľa skillu
     `/padle-anjely` resp. `/rakety`.
  2. Koľko peňazí chceš teraz investovať / je to len preskupenie? (nič nové, do 200 €, 200–1000 €, viac)
  3. Koľko nápadov chceš? (3 / 5 / 10)
  4. Otvorené otázky zo sekcie „Otvorené otázky“ v profile.
- Na sumu sa nepýtaj presne – stačí pásmo.

## 3. Analýza

- Rozbor portfólia podľa `07-portfolio-analyza.md` (koncentrácia, témy, meny, stratové pozície „zlomená téza vs. cena“).
- Nové nápady podľa `03-screening-a-skore.md` a `04-horizonty.md`; padlí anjeli podľa `05-turnaround-padnute-akcie.md`.
- **Prispôsob výber profilu:** uprednostni sektory a typy, ktoré má rád, ALE upozorni, ak by to zhoršilo koncentráciu
  (napr. ďalší softvér pri 35 % v softvéri). Navrhni náhradu z iného sektora.
- Vždy pridaj sekciu **„Rakety (vysoké riziko)“**: 1–3 nápady, kde by bull scenár mohol dať +200–300 % za 2 roky.
  Pri každom napíš úprimne pravdepodobnosť bull scenára (typicky 10–20 %), bear scenár (často −60 až −90 %),
  max veľkosť pozície 1–1,5 % portfólia a spolu max 10–15 %. Nikdy to nepodávaj ako pravdepodobný výsledok.
- Dáta sťahuj cez WebSearch/WebFetch (napr. stockanalysis.com/stocks/TICKER/statistics/). Na hlbší rozbor
  konkrétnych tickerov môžeš (len so súhlasom používateľa) pustiť agentov `investicny-analytik`, na red team `investicny-oponent`,
  na hľadanie kandidátov `skener-prilezitosti`.
- Pri každom odporúčaní na nákup uveď **presný príkaz na /nakup** (napr. `/nakup ONON 95 €`) – ale nič nekupuj sám.
  Obchod zadá používateľ cez /nakup, kde ho ešte potvrdí.

## 3b. Poradie výstupu – ODPORÚČANÉ AKCIE VŽDY PRVÉ

V chate aj v reporte začni (hneď po jednoriadkovom upozornení) sekciou **„Odporúčané akcie – čo kúpiť“**:

| # | Akcia (ticker) | Koľko kúpiť | Prečo by mala rásť | Potenciál (base / bull) | Hlavné riziko | Kedy priznať omyl | Príkaz |
|---|---|---|---|---|---|---|---|
| 1 | On Holding (ONON) | 3 % ≈ 190 € v 2 tranžiach | 1) … 2) … 3) … (konkrétne čísla so zdrojom) | +42 % / +106 % do 2028 | … | … | `/nakup ONON 95 €` |

- „Prečo by mala rásť“ = 2–3 konkrétne dôvody s číslami a katalyzátormi s dátumom (rast tržieb, marže, nový produkt,
  obrat, lacné ocenenie…). Nie „je to dobrá firma“.
- Potenciál vždy ako scenáre s pravdepodobnosťou – nikdy ako istotu. Pri každej akcii aj riziko a invalidácia.
- Zoradené podľa očakávanej hodnoty. Ak latkou prešlo menej akcií, než chcel, napíš to hneď pod tabuľku.
- Pod tabuľku daj „Čo predať / orezať“ (ak treba) a až potom zvyšok rozboru.

## 4. Rozhovor

Po zhrnutí výsledkov sa pýtaj a reaguj: „Ktorý nápad ťa zaujal? Chceš rozobrať niektorú akciu hlbšie? Čo ti na návrhu
nesedí?“ Ak používateľ niečo odmietne alebo nadšene chce, zapamätaj si prečo.

## 5. Uloženie (vždy)

1. Napíš report v Markdowne do `analyzy/podklady/RRRR-MM-DD-analyza-<tema>.md`:
   - prvý riadok `# Názov — DD. MM. RRRR`, druhý `<!-- popis: 1–2 vety pre prehľad analýz -->`,
   - poradie: upozornenie (1 odsek) → **Odporúčané akcie – čo kúpiť** (tabuľka z bodu 3b) → Čo predať/orezať → V skratke
     → zvyšok podľa `06-vystup-sablony.md` a `07-portfolio-analyza.md` (karty akcií, scenáre…) → pätka s upozornením,
     zdrojmi s dátumami a sekciou Obmedzenia.
   - ak profil chýba (napr. u kamaráta), polož celé otázky z `01-otazky-intake.md` a vytvor `analyzy/profil_investora.md`.
2. Preveď na HTML: `py program/analyza_html.py analyzy/podklady/<subor>.md` → `analyzy/reporty/<subor>.html` + `analyzy/index.html`.
3. Otvor HTML (`Start-Process analyzy/reporty/<subor>.html`).
4. Aktualizuj `analyzy/watchlist.csv` (hlavička podľa investicna-analyza).
5. **Dopíš do `analyzy/profil_investora.md`** do sekcie „Čo sa Claude naučil z rozhovorov“ dátum a 1–3 odrážky
   (čo si vybral, čo odmietol, čo ho zaujíma); uprav „Otvorené otázky“. Ak sa zmenil horizont/riziko, uprav tabuľku Základ.
6. Do chatu daj najprv **zoznam odporúčaných akcií s dôvodmi** (rovnaký ako v reporte), potom 3-riadkové zhrnutie a odkaz na HTML.
