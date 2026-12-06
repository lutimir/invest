# Šablóny výstupu

Používaj presne tieto formáty. Konzistencia umožňuje porovnávať reporty v čase.
Žiadne emoji — používaj `[+]`, `[-]`, `[!]`, `[?]`.

---

## 1. Hlavička reportu

```markdown
# Investičná analýza — 31.07.2026

## Zadanie
Horizont: 3–5 rokov (+ 20 % na 1–2 roky) | Počet: 10 | Profil: agresívny
Typ: 50 % turnaround / 30 % kvalitný rast / 20 % hodnota
Trhy: USA + Európa | Vylúčené: tabak, zbrane | Kapitál: mesačné DCA

## Režim trhu (31.07.2026)
Sadzby: <hodnota + smer> | 10r výnos: <hodnota> | Kreditné spready: <hodnota>
Fwd P/E indexu: <hodnota> vs 10r priemer <hodnota>
Zhrnutie: <jedna veta, čo z toho vyplýva pre výber akcií>

## Ako čítať tento report
Skóre 0–100 podľa 8 pilierov s váhami pre zvolený horizont.
Zoradené podľa očakávanej hodnoty (pravdepodobnosťou vážený výnos), nie podľa bull scenára.
Ku každej akcii je invalidačná podmienka — fakt, pri ktorom sa téza priznáva ako mŕtva.
```

---

## 2. Hlavná tabuľka

Vždy zoraď podľa **očakávanej hodnoty**, nie podľa skóre a nie podľa bull scenára.

```markdown
| # | Ticker | Firma | Burza/Mena | Sektor | Cena | Skóre | Horiz. | Typ | Base cieľ | Očak. hodnota | Hlavný dôvod | Hlavné riziko |
|---|--------|-------|-----------|--------|------|-------|--------|-----|-----------|---------------|--------------|---------------|
| 1 | XXXX | ... | NASDAQ/USD | Polovodiče | 14,20 | 78 | 3r | Turnaround | 35,00 | +64 % | Marže 3 kvartály rastú, FCF v pluse | Refinancovanie 2028 |
```

Pod tabuľkou vždy: `Ceny k DD.MM.RRRR, zdroj: <zdroj>.`

### Rozpad skóre (samostatná tabuľka)

```markdown
| Ticker | Ocenenie | Rast | Kvalita | Fin. zdravie | Momentum | Katalyz. | Moat | Sentiment | Penalizácia | Spolu |
|--------|----------|------|---------|--------------|----------|----------|------|-----------|-------------|-------|
| XXXX | 9 | 5 | 4 | 6 | 7 | 9 | 5 | 8 | −7 | 78 |
```

---

## 3. Karta akcie (deep dive)

Jedna karta na akciu. Pri hĺbke „stručne" použi len sekcie Téza, Čísla a Riziko.

```markdown
### 1. XXXX — Názov firmy
NASDAQ | USD | Kapitalizácia 1,8 mld. | Sektor: Polovodiče | Skóre 78/100 | Horizont 3 roky

**Téza v troch vetách**
1. Čo firma robí a prečo je dnes lacná.
2. Čo sa konkrétne mení (s číslom z výkazu).
3. Koľko to môže znamenať a v akom čase.

**Kľúčové čísla** (zdroj, DD.MM.RRRR)
| Metrika | Hodnota | 5r medián firmy | Medián sektora | Hodnotenie |
|---------|---------|-----------------|----------------|------------|
| Cena | 14,20 | | | |
| P/E fwd | 11,3× | 18,5× | 22,1× | [+] zľava 39 % |
| EV/EBITDA | 6,8× | 11,2× | 13,4× | [+] |
| FCF yield | 9,1 % | 4,2 % | 3,8 % | [+] |
| Rast tržieb r/r | +6,4 % | | | [?] práve sa otočil |
| Hrubá marža | 35,1 % | 38,0 % | 41,2 % | [?] zotavuje sa |
| Net debt/EBITDA | 2,4× | | | [-] zvýšený |
| Cena vs 52t max | −58 % | | | |
| Cena vs 200 DMA | +4 % | | | [+] nad priemerom |

**Býčí prípad** — 3 odrážky, každá s číslom.
**Medvedí prípad** — 3 odrážky, píš ich úprimne a silne. Ak nevieš napísať
presvedčivý medvedí prípad, nerozumieš firme dosť na to, aby si ju odporučil.

**Scenáre**
| Scenár | Pravdep. | Predpoklady | Cieľ | Výnos | Ročne |
|--------|----------|-------------|------|-------|-------|
| Bear | 30 % | marže sa nevrátia, násobok 8× | 9,50 | −33 % | −12 % |
| Base | 50 % | marže na 12 %, násobok 15× | 35,00 | +146 % | +35 % |
| Bull | 20 % | marže na 15 %, nový zákazník, násobok 18× | 52,00 | +266 % | +54 % |
| **Očakávaná hodnota** | | | | **+116 %** | **+29 %** |

**Katalyzátory**
| Kedy | Čo | Odhadovaný dopad |
|------|----|------------------|
| 10/2026 | Q3 výsledky — potvrdenie marže nad 35 % | ±20 % na cene |
| 1H 2027 | Spustenie výroby novej generácie | +15 % tržieb |

**Riziká** — 3 odrážky, každá s odhadom závažnosti [nízke/stredné/vysoké].

**Invalidácia (kedy priznať omyl)**
> Konkrétny, overiteľný fakt. Napr.: hrubá marža klesne pod 33 % v ktoromkoľvek
> z ďalších dvoch kvartálov, alebo firma ohlási emisiu akcií nad 5 %.

**Návrh pozície:** max 2,5 % portfólia, vstup v 3 tranžiach (teraz / po Q3 / po prekonaní 18).

**Čo overiť pred nákupom:** dostupnosť u brokera, mena a menové riziko,
dátum najbližších výsledkov (nekupuj deň pred nimi väčšiu tranžu).
```

---

## 4. Blok alokácie

```markdown
## Návrh rozdelenia (nie je to odporúčanie, je to model)

| Kategória | Podiel | Akcie | Zdôvodnenie |
|-----------|--------|-------|-------------|
| Jadro (10r compoundery) | 40 % | AAA, BBB, CCC | stabilita, nižšia volatilita |
| Rast 3–5r | 35 % | DDD, EEE, FFF | hlavný motor výnosu |
| Turnaroundy | 15 % | GGG, HHH | max 2,5 % na pozíciu |
| Hotovosť / rezerva | 10 % | | na dokupovanie pri prepadoch |

Kontrola koncentrácie:
- Najväčšia pozícia: X % (limit Y %)
- Najväčší sektor: X % (limit 25 %)
- Najväčšia mena: X %
- Počet pozícií: X (odporúčané 12–25 pre agresívny profil)
```

---

## 5. Watchlist (CSV)

Zapíš do `investicie/watchlist.csv`, hlavička presne:

```csv
ticker,firma,burza,mena,skore,horizont,typ,cena_pri_zapise,datum_zapisu,cielova_cena_base,invalidacia,co_cakam,poznamka
```

`co_cakam` = konkrétna podmienka, po ktorej sa akcia presunie z watchlistu do zoznamu
(napr. „druhý kvartál rastúcej marže" alebo „prekonanie 200 DMA").

---

## 6. Plán monitoringu (na konci reportu)

```markdown
## Čo sledovať a kedy

| Dátum | Ticker | Udalosť | Na čo sa pozrieť |
|-------|--------|---------|------------------|
| 15.10.2026 | XXXX | Q3 výsledky | hrubá marža nad 35 %, FCF kladný |
| 02.11.2026 | YYYY | Deň investorov | nový strednodobý cieľ marže |

Kvartálna kontrola (raz za 3 mesiace, 30 minút):
1. Prešla niektorá pozícia invalidačnou podmienkou? → riešiť okamžite
2. Zmenili sa fundamenty oproti téze? → aktualizovať scenáre
3. Narástla niektorá pozícia nad limit? → zvážiť orez
4. Je stále platný režim trhu z tohto reportu?
```

---

## 7. Pätka reportu (povinná)

```markdown
---
**Upozornenie:** Toto je investičný výskum a analýza dát, nie personalizované
investičné poradenstvo. Nie som licencovaný finančný poradca. Rozhodnutie a riziko
sú na tebe. Minulé výnosy negarantujú budúce. Pri akciách môžeš prísť o celý
vložený kapitál.

**Zdroje a dátumy:** <zoznam použitých zdrojov s dátumom stiahnutia>
**Obmedzenia tejto analýzy:** <čo sa nepodarilo overiť, kde chýbali dáta, aké
predpoklady sú najkrehkejšie>
```

Sekciu **Obmedzenia** neprepisuj naprázdno. Napíš tam skutočné slabiny —
napr. „nepodarilo sa overiť splátkový kalendár dlhu u dvoch firiem",
„odhady marží pre roky 2028+ sú vlastné, konsenzus tak ďaleko nesiaha".

---

## 8. Po dokončení

1. Ulož report do `investicie/analyzy/RRRR-MM-DD-<profil>-<horizont>.md`.
2. Aktualizuj `investicie/watchlist.csv`.
3. Pošli report používateľovi cez **SendUserFile**.
4. Napíš 5-riadkové zhrnutie do chatu: koľko kandidátov prešlo, čo je najsilnejší
   nápad a prečo, čo je najväčšie riziko celého zoznamu, čo chýbalo v dátach,
   čo navrhuješ ako ďalší krok.
5. Ak používateľ ešte neposlal portfólio, pripomeň mu to jednou vetou.
