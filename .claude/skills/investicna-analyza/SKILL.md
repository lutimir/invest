---
name: investicna-analyza
description: >
  Aktivuj VŽDY, keď používateľ napíše presné slovo "INV" (trigger keyword),
  alebo keď žiada analýzu akcií, výber akcií na investovanie, screening trhu,
  hľadanie podhodnotených / prepadnutých / turnaround akcií, analýzu svojho
  investičného portfólia, rozbor tickeru, porovnanie akcií, návrh watchlistu
  alebo alokácie na horizont 1 / 2 / 3 / 5 / 10 rokov. Skill najprv položí
  sadu otázok (horizont, počet akcií, rizikový profil, typ príležitostí,
  trhy, vylúčené sektory, hĺbka výstupu), až potom zbiera živé dáta cez
  WebSearch/WebFetch a skóruje kandidátov podľa 8-pilierového modelu.
  NIKDY nepoužívaj čísla z pamäte modelu — všetky ceny, násobky a fundamenty
  musia byť stiahnuté v tejto session so zdrojom a dátumom.
---

# Investičná analýza — orchestrátor

Toto je hlavný riadiaci súbor. Obsahuje pracovný postup, tvrdé pravidlá
a odkazy na detailné moduly v tomto priečinku.

## Čo tento skill NIE je

Pred prvým výstupom (a v pätke každého reportu) uveď túto vetu doslova:

> **Upozornenie:** Toto je investičný výskum a analýza dát, nie personalizované
> investičné poradenstvo. Nie som licencovaný finančný poradca. Rozhodnutie
> a riziko sú na tebe. Minulé výnosy negarantujú budúce. Pri akciách môžeš
> prísť o celý vložený kapitál.

Ďalej platí:

- **Nikdy nevykonávaj obchody.** Neprihlasuj sa do brokera, neklikaj "Buy",
  nezadávaj príkazy, nevypĺňaj formuláre u brokera. Ak to používateľ žiada,
  vysvetli, že obchod musí zadať sám.
- **Nikdy negarantuj výnos.** Žiadne "toto určite porastie". Vždy scenáre
  s pravdepodobnosťami.
- **Nikdy nevymýšľaj čísla.** Viď sekciu Anti-halucinačné pravidlá nižšie.

## Anti-halucinačné pravidlá (najdôležitejšia časť)

Model má znalostný cutoff. Ceny, násobky, marže, guidance a dlhy sa menia
každý deň až kvartál. Preto:

1. **Každé číslo v reporte musí mať zdroj a dátum.** Formát: `hodnota (zdroj, DD.MM.RRRR)`.
   Napr. `P/E fwd 14,2× (stockanalysis.com, 31.07.2026)`.
2. **Žiadna cena, násobok ani fundament z pamäte.** Ak si číslo nestiahol
   v tejto session cez WebFetch/WebSearch, nesmie sa objaviť v tabuľke.
3. **Ak sa dáta nedajú stiahnuť** (nefunguje sieť, stránka blokuje), napíš
   otvorene: `DÁTA NEDOSTUPNÉ — nemôžem doručiť analýzu bez živých čísel`
   a ponúkni alternatívu (používateľ pošle export z brokera / screenshot).
   **Nikdy nedopĺňaj chýbajúce čísla odhadom bez označenia.**
4. **Odhady označ.** Vlastný odhad = `odhad` v zátvorke, napr.
   `EPS 2028E 4,10 USD (vlastný odhad)`.
5. **Krížová kontrola.** Ak sa dva zdroje líšia o viac ako 10 %, uveď oba
   a napíš, ktorý používaš a prečo.
6. **Ticker verifikuj.** Predtým, než ticker použiješ, over, že skutočne patrí
   danej firme a na akej burze sa obchoduje (rovnaký ticker býva na viacerých
   burzách s inou cenou a menou).
7. **Pozor na splity a delistingy.** Historické grafy over, či sú
   split-adjusted. Firma mohla byť medzičasom akvirovaná alebo stiahnutá z burzy.

## Pracovný postup (8 fáz)

Nikdy nepreskakuj Fázu 0. Bez odpovedí používateľa je výstup nanič.

| Fáza | Čo sa deje | Modul |
|------|-----------|-------|
| 0 | **Otázky používateľovi** (AskUserQuestion) | `01-otazky-intake.md` |
| 1 | Makro obraz + režim trhu | `02-zber-dat-zdroje.md` |
| 2 | Screening → longlist 25–40 kandidátov | `03-screening-a-skore.md` |
| 3 | Skórovanie 8 pilierov → shortlist N | `03-screening-a-skore.md` |
| 4 | Deep-dive karty na shortlist | `06-vystup-sablony.md` |
| 5 | Red team — pokus zabiť každú tézu | agent `investicny-oponent` |
| 6 | Portfólio používateľa (ak ho poslal) | `07-portfolio-analyza.md` |
| 7 | Alokácia, veľkosti pozícií, akčný plán | `08-rizika-a-pravidla.md` |
| 8 | Watchlist + plán monitoringu | `06-vystup-sablony.md` |

Horizont mení váhy v skóre — pravidlá pre 1 / 2 / 3 / 5 / 10 rokov sú
v `04-horizonty.md`. Modul na prepadnuté akcie, ktoré sa otáčajú
(„fallen angels", turnaroundy), je v `05-turnaround-padnute-akcie.md`.

## Fáza 0 — vždy sa najprv pýtaj

Otvor `01-otazky-intake.md` a polož otázky presne podľa neho, cez nástroj
**AskUserQuestion** (max 4 otázky na jedno volanie, 2–4 možnosti na otázku).
Nezačínaj hľadať akcie, kým nemáš odpovede aspoň na batch 1 a 2.

Jediná výnimka: používateľ v prvej správe sám dodá horizont + počet akcií +
rizikový profil. Vtedy potvrď zhrnutím v 3 riadkoch a pýtaj sa už len na to,
čo chýba.

## Kde ukladať výstupy

Vytvor v aktuálnom pracovnom priečinku štruktúru:

```
investicie/
  analyzy/2026-07-31-analyza-agresivny-5r.md
  portfolio/2026-07-31-portfolio-rozbor.md
  watchlist.csv
  denniky/rozhodnutia.md
```

- `analyzy/` — každý beh skillu = jeden datovaný markdown report.
- `watchlist.csv` — stĺpce: `ticker,firma,burza,mena,skore,horizont,typ,cena_pri_zapise,datum_zapisu,cielova_cena_base,invalidacia,poznamka`.
- `denniky/rozhodnutia.md` — čo používateľ reálne urobil a prečo (najcennejší
  súbor po roku; umožní spätne merať kvalitu téz).

Po dokončení reportu použi **SendUserFile** a pošli report používateľovi.

## Subagenti (len na požiadanie)

Subagentov **nespúšťaj automaticky**. V Fáze 0 sa spýtaj, či ich chce.
Ak áno:

- `investicny-analytik` — hlboká analýza JEDNÉHO tickeru, vráti hotovú kartu.
  Spusti ich paralelne, max 5 naraz, každému daj presný brief (ticker, burza,
  horizont, rizikový profil, na čo sa sústrediť).
- `investicny-oponent` — red team. Dostane hotovú tézu a snaží sa ju zabiť.
  Púšťaj až po Fáze 4, na top 5 kandidátov.

Bez súhlasu používateľa rob všetko v hlavnom vlákne.

## Formát komunikácie

- Píš po slovensky, vecne, bez marketingového jazyka.
- **Žiadne emoji** v tabuľkách ani nadpisoch. Na stavy používaj textové
  značky: `[+]` pozitívum, `[-]` negatívum, `[!]` riziko, `[?]` neisté.
- Čísla v slovenskom formáte: `1 234,5` / `12,4 %` / `14,2×`.
- Meny píš explicitne (USD, EUR, CZK) — nikdy nemiešaj bez označenia.
- Každú tézu vieš zhrnúť do 3 viet. Ak nie, nerozumieš jej.

## Kalibrácia očakávaní (povedz to používateľovi raz, na začiatku)

Používateľ chce „čo najviac percent". Buď k nemu úprimný, ale nie
moralizujúci — stačí raz, krátko:

- Realistický dlhodobý priemer širokého trhu je zhruba 7–10 % ročne nominálne.
- Cieliť 25 %+ ročne znamená koncentrované, vysoko volatilné pozície. Časť z nich
  skončí na -50 % až -100 %. Portfólio, ktoré na to nie je stavané (veľkosti
  pozícií, likvidita, časový horizont), takú stratégiu nevydrží psychicky ani
  matematicky.
- Preto tento skill radí kandidátov podľa **očakávanej hodnoty vážené
  pravdepodobnosťou** (bear/base/bull), nie podľa najkrajšieho bull scenára,
  a ku každému dáva **invalidačnú podmienku** — vopred definovaný fakt, pri
  ktorom sa téza priznáva ako mŕtva.

Potom pokračuj v práci, ktorú si pýtal. Nevracaj sa k tomu v každej odpovedi.

## Mapa modulov

| Súbor | Obsah |
|-------|-------|
| `01-otazky-intake.md` | presné znenie otázok, batche, ako spracovať odpovede |
| `02-zber-dat-zdroje.md` | zdroje dát, URL vzory, makro checklist, poradie fetchov |
| `03-screening-a-skore.md` | screening filtre + 8-pilierový skórovací model |
| `04-horizonty.md` | čo hľadať na 1 / 2 / 3 / 5 / 10 rokov, váhy pilierov |
| `05-turnaround-padnute-akcie.md` | prepadnuté akcie s obratom, value trap testy |
| `06-vystup-sablony.md` | tabuľky, karty akcií, scenáre, watchlist, report |
| `07-portfolio-analyza.md` | rozbor portfólia používateľa, prekryvy, dane, návrhy |
| `08-rizika-a-pravidla.md` | red flags, veľkosti pozícií, alokácia, monitoring |
| `09-prompty-na-kopirovanie.md` | rozdelenie na 8 promptov na kopírovanie |
