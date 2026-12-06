# Fáza 6 — Analýza portfólia používateľa

Spusti sa, keď používateľ pošle portfólio — v akomkoľvek formáte.

## Prijímané formáty

| Formát | Čo urob |
|---|---|
| Text v chate (`AAPL 10 ks @ 180 USD`) | rozparsuj priamo |
| CSV / TSV export z brokera | prečítaj cez Read; ak sú stĺpce po anglicky, namapuj |
| XLSX export | použi skill `xlsx` |
| PDF výpis | použi skill `pdf` |
| Screenshot z appky brokera | prečítaj cez Read (obrázok), prepíš do tabuľky a **daj používateľovi skontrolovať** — z obrázka sa dá zle prečítať číslo |

## Čo potrebuješ vedieť

Minimum na akúkoľvek analýzu:
- ticker (a burza, ak nie je US),
- počet kusov,
- priemerná nákupná cena a mena.

Užitočné navyše:
- dátum nákupu (dôležité kvôli 1-ročnému daňovému testu na Slovensku),
- broker (dostupnosť ďalších titulov, poplatky),
- či ide o ETF alebo jednotlivú akciu,
- hotovosť mimo pozícií.

Ak niečo chýba, dopýtaj sa **jednou správou na všetko naraz**, nie po jednom údaji.
Ak používateľ nechce uviesť sumy, pracuj len s percentami — funguje to rovnako dobre.

**Nikdy nežiadaj prihlasovacie údaje k brokerovi, API kľúče ani čísla účtov.**
Ak ich používateľ pošle sám, upozorni ho, nech ich nikam neposiela, a nepracuj s nimi.

---

## Čo vypočítať

### A. Základný prehľad

Pre každú pozíciu stiahni aktuálnu cenu (so zdrojom a dátumom) a spočítaj:

```markdown
| Ticker | Firma | Ks | Nákup | Aktuálne | Hodnota | Váha | Zisk/strata | % | Sektor | Mena |
|--------|-------|----|----|----------|---------|------|-------------|---|--------|------|
```

Súčty: celková hodnota, celkový nezrealizovaný zisk/strata absolútne aj v %.
Ak máš dátumy nákupu, dopočítaj aj ročný výnos (nie len celkový) — inak sa
porovnávajú neporovnateľné veci.

### B. Diagnostika štruktúry

| Test | Ako | Limit / signál |
|---|---|---|
| Koncentrácia | váha najväčšej pozície; súčet top 3 | jedna nad 15 % alebo top 3 nad 45 % = riziko |
| Počet pozícií | | pod 8 = koncentrované; nad 30 = strácaš prehľad |
| Sektorové rozloženie | súčet váh podľa sektora | žiadny sektor nad 25–30 % |
| Geografické rozloženie | podľa sídla a hlavného trhu tržieb | pozor: „európska" firma s 70 % tržieb v USA je americká expozícia |
| Menové riziko | podiel USD/EUR/iné | pri EUR investorovi je USD expozícia nad 70 % samostatné riziko |
| Prekryv ETF a akcií | stiahni top 10 holdingov každého ETF | najčastejšia skrytá koncentrácia — S&P 500 ETF + jednotlivé US tech akcie = dvojitá stávka na to isté |
| Prekryv medzi ETF | | dva ETF s 60 %+ zhodou = zbytočná duplicita a dvojité poplatky |
| Faktorová expozícia | rast vs hodnota, veľké vs malé | celé portfólio v jednom faktore = jedna stávka |
| Náklady | TER každého ETF, FX poplatky brokera | TER nad 0,5 % pri širokom indexovom ETF je drahé |
| Korelácia | odhad podľa sektorov a citlivosti na sadzby | ak všetko padá naraz, nemáš 15 pozícií, máš jednu |
| Odhad prepadu | citlivosť portfólia na −30 % trh | povedz konkrétne číslo v eurách/percentách — to je najužitočnejšie číslo v celom rozbore |

### C. Rozbor jednotlivých pozícií

Pre každú pozíciu urob rovnaké skórovanie ako pre nových kandidátov
(`03-screening-a-skore.md`) a zaraď do jednej zo štyroch skupín:

| Skupina | Kritérium | Návrh |
|---|---|---|
| **Držať / dokupovať** | skóre nad 65, téza platí, ocenenie rozumné | ponechať, prípadne pridať pri prepade |
| **Držať bez dokupovania** | skóre 50–65, téza platí, ale ocenenie napäté | nezvyšovať váhu |
| **Zvážiť orez** | pozícia narástla nad limit koncentrácie, alebo skóre pod 50 | znížiť na cieľovú váhu |
| **Zvážiť uzavretie** | téza zlomená, invalidačná podmienka splnená, skóre pod 40 | zdôvodni konkrétne |

### D. Test stratových pozícií — najdôležitejšia otázka

Pri každej pozícii v strate rozhodni, či ide o **zlomenú tézu** alebo **zlomenú cenu**:

```
Otázka: Ak by som túto akciu nevlastnil, kúpil by som ju dnes za túto cenu?

ÁNO  → cena je zlomená, nie téza. Pozícia je kandidát na dokúpenie.
NIE  → téza je zlomená. Držať ju len preto, aby si sa „dostal na nulu",
       je najdrahšia chyba v investovaní. Nákupná cena je informácia,
       ktorú trh nepozná a nezaujíma ho.
NEVIEM → chýbajú dáta, treba dorobiť analýzu.
```

Konkrétne skontroluj, či od nákupu:
- klesli tržby alebo marže oproti očakávaniu,
- zvýšil sa dlh alebo prišla dilúcia,
- odišiel kľúčový manažment,
- zmenilo sa konkurenčné prostredie,
- alebo len klesol násobok pri nezmenených fundamentoch (= zlomená cena).

### E. Daňová poznámka (Slovensko)

Uveď ako **upozornenie, nie ako daňové poradenstvo**:

> Na Slovensku existuje časový test — pri cenných papieroch obchodovaných na
> regulovanom trhu, držaných viac než 1 rok, býva príjem z predaja oslobodený
> od dane z príjmu. Dividendy a ETF majú vlastný režim. Konkrétne podmienky si
> over v aktuálnom znení zákona o dani z príjmov alebo s daňovým poradcom —
> nie som daňový poradca a pravidlá sa menia.

Praktický dopad, ktorý stojí za zmienku: ak je pozícia tesne pred dovŕšením roka
držby, je vhodné to zohľadniť v načasovaní predaja. **Ale nikdy neodporúčaj držať
zlomenú tézu len kvôli dani.** Daň sa platí zo zisku; strata sa nedaní.

Ak používateľ nie je zo SR, spýtaj sa na krajinu a napíš, že daňový režim treba
overiť lokálne.

### F. Integrácia s novým zoznamom

Toto je hlavná pridaná hodnota, keď má používateľ aj portfólio aj nový zoznam:

1. **Vyhoď z nového zoznamu duplicity** — akcie, ktoré už vlastní, alebo tie,
   ktoré má už nepriamo cez ETF vo významnej váhe.
2. **Skontroluj, či nový zoznam nezhoršuje koncentráciu** — ak má už 40 % v technológiách,
   nedávaj mu 8 ďalších technologických akcií, aj keby mali najlepšie skóre.
   Napíš to explicitne a ponúkni náhrady z iných sektorov.
3. **Označ, čo nový nápad nahrádza** — ak je nový kandidát v rovnakom sektore
   a má výrazne lepšie skóre než existujúca pozícia, uveď to ako alternatívu
   („namiesto pridávania kapitálu zvážiť presun z X do Y").
4. **Navrhni poradie nákupov** podľa toho, čo portfóliu najviac chýba
   (sektor, geografia, horizont), nie len podľa skóre.

---

## Výstup rozboru portfólia

Ulož do `investicie/portfolio/RRRR-MM-DD-portfolio-rozbor.md` v tomto poradí:

1. Prehľadová tabuľka pozícií so ziskom/stratou
2. Diagnostika štruktúry (koncentrácia, sektory, meny, prekryvy, odhad prepadu)
3. Tri veci, ktoré fungujú dobre — buď konkrétny, nie zdvorilý
4. Tri najväčšie riziká portfólia, zoradené podľa závažnosti
5. Pozície po skupinách (držať / nedokupovať / orezať / zvážiť uzavretie)
6. Rozbor stratových pozícií (zlomená téza vs zlomená cena)
7. Integrácia s novým zoznamom nápadov
8. Konkrétny akčný plán: 3–5 krokov v poradí dôležitosti
9. Pätka s upozornením

Buď priamy. Ak je portfólio nadmerne koncentrované alebo drží niečo so zlomenou
tézou, napíš to jasne v prvých troch riadkoch — nie schované v odseku 6.
