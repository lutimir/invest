# Rozdelenie na prompty — na kopírovanie

Celú analýzu sa dá spustiť jedným slovom `INV`. Ale ak chceš mať kontrolu nad
každým krokom (a lepšiu kvalitu, lebo do každej fázy vieš zasiahnuť), použi
tieto prompty postupne. Každý je samostatný — Claude si medzi nimi drží kontext.

Prompty 1 a 2 sú povinné. Zvyšok podľa potreby.

---

## Prompt 1 — Zadanie

```
INV
```

To je celé. Claude ti položí 3 sady otázok (horizont, počet akcií, rizikový profil,
typ príležitostí, trhy, vylúčenia, kapitál, hĺbka, portfólio, subagenti, broker)
a na konci ti ukáže box so zadaním na potvrdenie.

Ak chceš preskočiť otázky, napíš zadanie rovno:

```
INV — horizont 3-5 rokov, 10 akcií, agresívny profil, hlavne prepadnuté akcie
s obratom, trhy USA + Európa, bez tabaku a zbraní, mesačné DCA, plný report
```

---

## Prompt 2 — Makro obraz a longlist

```
Fáza 1 a 2: Stiahni aktuálny makro obraz (sadzby, 10-ročný výnos, kreditné
spready, inflácia, ocenenie indexu, sektorová rotácia) a napíš jednou vetou,
aký je režim trhu a čo z neho vyplýva pre výber akcií.

Potom postav longlist 30 kandidátov z troch nezávislých zdrojov (screener,
tematické hľadanie, dodávatelia/konkurenti). Ukáž mi longlist v tabuľke
s ticker, firma, sektor, kapitalizácia, cena vs 52t max, dôvod zaradenia.
Zatiaľ neskóruj.
```

---

## Prompt 3 — Skórovanie a shortlist

```
Fáza 3: Oskóruj longlist 8-pilierovým modelom s váhami pre môj horizont.
Ukáž rozpad skóre po pilieroch a rizikovú penalizáciu pre každý ticker.
Vyber shortlist podľa môjho zadania a napíš, kto tesne nepostúpil a prečo.
Ak nemáš dosť kandidátov nad 65 bodov, nedopĺňaj slabšími — povedz mi to.
```

---

## Prompt 4 — Deep dive karty

```
Fáza 4: Urob plné karty pre shortlist podľa šablóny 06-vystup-sablony.md:
téza v 3 vetách, tabuľka čísel s porovnaním voči 5-ročnému mediánu firmy
a mediánu sektora, býčí a medvedí prípad, tri scenáre s pravdepodobnosťami
a očakávanou hodnotou, katalyzátory s dátumami, riziká, invalidačná podmienka,
návrh veľkosti pozície.

Každé číslo so zdrojom a dátumom. Kde dáta nemáš, napíš n/a.
```

---

## Prompt 5 — Red team (oponentúra)

```
Fáza 5: Spusti agenta investicny-oponent na top 5 akcií zo zoznamu.
Nech sa každú tézu pokúsi zabiť. Potom mi ukáž, ktoré tézy oponentúru prežili,
ktoré sa oslabili a či sa mení poradie zoznamu.
```

Toto je najhodnotnejší krok celého procesu. Ak máš spraviť len jeden krok
navyše, sprav tento.

---

## Prompt 6 — Portfólio

```
Fáza 6: Tu je moje portfólio:

TICKER; počet ks; priemerná nákupná cena; mena; dátum nákupu
AAPL; 12; 178,40; USD; 03/2024
...

Sprav plný rozbor: aktuálne hodnoty a zisk/strata, koncentrácia, sektory,
meny, prekryvy medzi ETF a akciami, odhad prepadu pri -30 % trhu.
Pri každej stratovej pozícii rozhodni, či je zlomená téza alebo len cena.
Potom zosúlaď nový zoznam s portfóliom — vyhoď duplicity a povedz, či mi
nový zoznam nezhoršuje koncentráciu.
```

Namiesto textu môžeš poslať aj CSV/XLSX export z brokera alebo screenshot.

---

## Prompt 7 — Alokácia a akčný plán

```
Fáza 7: Navrhni konkrétne rozdelenie: koľko percent do ktorej akcie,
rozdelené podľa horizontu (krátky / stredný / dlhý) a podľa typu.
Dodrž limity koncentrácie pre môj profil. Pridaj poradie nákupov,
rozdelenie na tranže a hotovostnú rezervu.

Na konci mi napíš 5 krokov, ktoré mám urobiť ako prvé, v poradí.
```

---

## Prompt 8 — Watchlist a monitoring

```
Fáza 8: Ulož report do investicie/analyzy/ a watchlist do investicie/watchlist.csv.
Do watchlistu pridaj aj tých kandidátov, čo nepostúpili, s podmienkou,
čo sa musí stať, aby postúpili.

Vytvor kalendár sledovania: dátumy výsledkov každej firmy a čo presne
si mám na nich všimnúť. A pošli mi report ako súbor.
```

---

## Priebežné prompty (kedykoľvek neskôr)

### Aktualizácia po výsledkoch
```
XXXX zverejnil výsledky. Stiahni ich, porovnaj s predpokladmi z mojej tézy
v poslednom reporte a povedz, či téza stále platí, či sa dotkla invalidačnej
podmienky a či sa menia scenáre.
```

### Kvartálna kontrola
```
Kvartálna kontrola portfólia podľa 08-rizika-a-pravidla.md: prešla niektorá
pozícia invalidáciou, zmenili sa fundamenty, prekročila niektorá pozícia limit
koncentrácie, zmenil sa režim trhu? Porovnaj ma aj s benchmarkom.
```

### Rozbor jednej akcie
```
Sprav mi plnú kartu na TICKER pre horizont 5 rokov podľa investičného skillu.
```

### Porovnanie dvoch akcií
```
Porovnaj TICKER1 a TICKER2 na horizont 3 roky: rozpad skóre po pilieroch,
scenáre, a povedz, ktorú by si zaradil do zoznamu a prečo tú druhú nie.
```

### Prepadnuté akcie (samostatne)
```
Nájdi mi 10 akcií, ktoré padli aspoň 50 % od maxima, ale prešli všetkými
7 bránami turnaround modulu. Ukáž mi tabuľku brán pre každú z nich.
```

### Prečo som stratil
```
Prejdi investicie/denniky/rozhodnutia.md, porovnaj tézy so skutočnosťou
a nájdi vzorec v mojich chybách. Buď priamy.
```

---

## Poznámka k spotrebe

Plný beh so všetkými fázami pre 10 akcií je náročný (desiatky fetchov).
Ak chceš šetriť:

- Prompt 2 obmedz na 15 kandidátov namiesto 30.
- Prompt 5 (oponentúru) spusti len na top 3.
- Nepúšťaj subagentov — v jednom vlákne je to lacnejšie.
- Deep dive karty rob po častiach (5 akcií naraz).
