# Oceňovanie — DCF, reverse DCF, comps, SOTP, EPV

Skóre z 8 pilierov hovorí, či je firma dobrá. Oceňovanie hovorí, či je cena dobrá.
Sú to dve rôzne otázky a väčšina strát vzniká zo zámeny jednej za druhú.

**Pravidlo triangulácie:** ku každej akcii v shortliste použi **aspoň dve
nezávislé metódy**. Ak sa výsledky líšia o viac než 50 %, nerozumieš biznisu
dosť na to, aby si mal názor — napíš to a zaraď akciu na watchlist.

---

## A. Reverse DCF — najsilnejší nástroj v celom skille

Namiesto „koľko to má hodnotu" (kde si odpoveď ľahko naklameš) sa pýtaj:
**„čo už dnešná cena predpokladá a je to uveriteľné?"**

Toto rob **vždy**, aj keď nerobíš plný DCF. Je to najrýchlejšia cesta
k tomu, aby si nekúpil príbeh za cenu zázraku.

### Rýchla verzia (Gordon skratka, 2 minúty)

```
implikovaný_trvalý_rast ≈ WACC − (FCF za posledných 12 mes. / EV)
```

Príklad: EV 12,0 mld., FCF 500 mil. → FCF/EV = 4,2 %. Pri WACC 9 %:
`g = 9 % − 4,2 % = 4,8 % navždy`.

Interpretácia: trh cení, že táto firma bude rásť **4,8 % ročne donekonečna**.
To je nad dlhodobým nominálnym rastom svetovej ekonomiky — teda náročné,
ale nie nemožné pre kvalitnú firmu. Nad 6 % je to už silné tvrdenie,
nad 8 % takmer vždy prehnané.

### Plná verzia (dvojfázový model)

Rieš `g`, pri ktorom sa modelová hodnota rovná trhovej:

```
EV = Σ(t=1..10) [ FCF₀ × (1+g)^t / (1+w)^t ]  +  [ FCF₁₀ × (1+gₜ) / (w − gₜ) ] / (1+w)^10
```

kde `w` = WACC, `gₜ` = terminálny rast (max 2,5–3 %).
Postup: metódou polenia intervalu iteruj `g` v rozsahu −10 % až +40 %,
kým sa modelové EV nezhodne s trhovým EV do 1 %.

Výstup napíš vždy touto vetou:

> Aby dnešná cena dávala zmysel, firma musí rásť **X % ročne 10 rokov**
> a potom **3 % navždy**, pri WACC **Y %**.

A potom to posúď oproti realite:
- Aký bol jej skutočný rast za posledných 5 a 10 rokov?
- Rastie celý trh, na ktorom pôsobí, aspoň takto rýchlo?
- Koľko firiem v tomto odvetví taký rast udržalo desať rokov po sebe?
  (Odpoveď je takmer vždy „veľmi málo" — dlhodobo vysoký rast je vzácny.
  Ak chceš uviesť konkrétne číslo, over si ho zdrojom.)

### Reverse DCF na maržu (pre turnaroundy)

Pri turnaroundoch je zaujímavejšia otázka marža, nie rast. Zafixuj rast tržieb
na konsenzus a rieš **prevádzkovú maržu**, ktorú cena implikuje:

> Dnešná cena implikuje, že sa prevádzková marža vráti len na 6 %.
> Firma mala 15 % v rokoch 2019–2022 a dnes má 4 %. Trh teda neverí ani
> polovičnému návratu — to je asymetria v náš prospech.

Toto je najužitočnejší jediný výpočet pri prepadnutých akciách.

---

## B. DCF — keď ho robiť a ako ho nenaklamať

**Rob DCF len vtedy**, keď vieš odhadnúť cash flow s rozumnou istotou:
firma je zisková, má stabilný biznis model a históriu aspoň 5 rokov.
Pri pred-ziskových firmách a cyklikách je DCF divadlo s presnosťou na desatiny.

### Štruktúra

1. **Explicitné obdobie 5 rokov** (10 pri firmách s dlhou viditeľnosťou).
2. **Terminálna hodnota** cez Gordona alebo exit násobok — spočítaj oboma
   a porovnaj; ak sa výrazne líšia, tvoje predpoklady sú vnútorne nekonzistentné.
3. **Voľný cash flow do firmy (FCFF)**:
   `FCFF = EBIT × (1 − daňová sadzba) + odpisy − capex − zmena pracovného kapitálu`
4. **Diskontuj cez WACC** → hodnota firmy (EV) → `− čistý dlh` → hodnota vlastného
   imania → `/ zriedený počet akcií` → hodnota na akciu.

### WACC — postav ho, nehádaj

```
Re (náklad vlastného kapitálu) = Rf + β × ERP + prirážka za veľkosť + prirážka za krajinu
Rd (náklad dlhu) = úrokové náklady / priemerný celkový dlh
WACC = E/(D+E) × Re + D/(D+E) × Rd × (1 − daňová sadzba)
```

| Vstup | Ako ho získať |
|---|---|
| `Rf` | **stiahni** aktuálny výnos 10-ročného štátneho dlhopisu (USA/Nemecko) — nikdy z pamäte |
| `ERP` | 4,5–5,5 % pre rozvinuté trhy; ak vieš, stiahni aktuálny odhad (Damodaran) |
| `β` | 5-ročná mesačná beta; orež ju do rozsahu 0,7–2,0 (extrémy sú štatistický šum) |
| Prirážka za veľkosť | kapitalizácia pod 2 mld. +1 až +2 p.b.; pod 500 mil. +2 až +3 p.b. |
| Prirážka za krajinu | rozvíjajúce sa trhy +1 až +5 p.b. podľa rizika |
| Váhy `E`, `D` | v **trhových**, nie účtovných hodnotách |

Typický výsledok: 7–9 % veľká stabilná firma, 9–12 % stredná rastová,
12–15 % malá alebo riziková. Ak ti vyjde WACC pod 6 % alebo nad 18 %,
máš niekde chybu.

### Tvrdé zábrany proti sebeklamu

| Pravidlo | Prečo |
|---|---|
| Terminálny rast max 2,5–3 % | nikto nerastie navždy rýchlejšie než ekonomika |
| Terminálna hodnota max 75 % celkovej hodnoty | ak je vyššia, DCF nič nemeria — použi comps alebo EPV |
| Marže nesmú prekročiť historické maximum firmy | bez doloženého štrukturálneho dôvodu |
| Exit násobok max = 5-ročný medián firmy | najčastejší spôsob, ako si model nakresliť pekne |
| Zarátaj SBC ako reálny náklad | „adjusted" zisk bez SBC nie je zisk akcionára |
| Zarátaj dilúciu | počet akcií o 5 rokov, nie dnešný |
| Výsledok zaokrúhli na 5 % | cieľová cena 47,23 predstiera presnosť, ktorá neexistuje |

### Citlivostná tabuľka (povinná)

Nikdy nedávaj jednu cieľovú cenu. Vždy maticu:

```markdown
| Hodnota na akciu | WACC 8 % | 9 % | 10 % | 11 % |
|------------------|----------|-----|------|------|
| terminálny rast 2,0 % | 52 | 44 | 38 | 33 |
| terminálny rast 2,5 % | 57 | 47 | 40 | 35 |
| terminálny rast 3,0 % | 63 | 52 | 43 | 37 |
```

Ak je akcia lacná len v jednom rohu tabuľky, nie je lacná.

---

## C. Porovnávacia analýza (comps)

### Výber porovnateľných firiem

Neber SIC kód ani „sektor" zo screenera. Vyber 5–8 firiem s **rovnakým
biznis modelom**: podobná ziskovosť, rast, kapitálová náročnosť a cyklickosť.
Lepšie 4 skutočne porovnateľné než 12 formálnych.

### Harmonizácia (toto robí rozdiel)

Firmy vykazujú rôzne. Pred porovnaním zjednoť:
- **Leasingy** — pripočítaj k dlhu, ak ich niektorá vykazuje inak (IFRS 16 vs US GAAP).
- **SBC** — buď ho odpočítaj u všetkých, alebo u nikoho.
- **Jednorazové položky** — vyčisti reštrukturalizácie, odpisy goodwillu, súdne vyrovnania.
- **Rôzne fiškálne roky** — porovnávaj rovnaké obdobie, nie „posledný rok".
- **Menové rozdiely** — prepočítaj na jednu menu jedným kurzom, kurz uveď.

### Ktorý násobok použiť

| Situácia | Násobok |
|---|---|
| Rôzna kapitálová štruktúra | EV/EBIT alebo EV/EBITDA (nie P/E) |
| Kapitálovo náročné odvetvia | EV/EBITDA (ale pozor: EBITDA ignoruje capex, ktorý je tam reálny) |
| Stabilné, podobne zadlžené firmy | P/E |
| Firmy s vysokým FCF | EV/FCF alebo FCF yield |
| Pred-ziskové s rastom | EV/Sales v kontexte rastu a hrubej marže |
| Banky, poisťovne | P/B v kontexte ROE |
| Reality | P/FFO, P/AFFO, prémia/diskont k NAV |

### Použi medián, nie priemer

Jedna extrémne ocenená firma vytiahne priemer a naklame záver.
A vždy sa spýtaj, **prečo** je cieľová firma lacnejšia než peer skupina —
väčšinou na to existuje dôvod a tvojou úlohou je zistiť, či je dočasný.

### Chudobná verzia regresie

Zoraď peers podľa rastu a marže a pozri, či cieľová firma leží pod priamkou.
Ak má firma rast 12 % pri EV/EBITDA 7×, kým peers s rastom 10 % majú 11×,
je to signál. Ak má rast 3 % a peers 15 %, nižší násobok je zaslúžený,
nie príležitosť.

---

## D. Sum-of-the-parts (SOTP)

Použi pri konglomerátoch, holdingoch a firmách so segmentmi s odlišnou ekonomikou.

1. Rozober segmenty zo segmentovej poznámky vo výkaze.
2. Oceň každý vlastným násobkom podľa jeho odvetvia.
3. Spočítaj, odpočítaj čistý dlh a náklady centrály (kapitalizované cez WACC).
4. Aplikuj holdingový diskont 10–25 % (trh ho aplikuje takmer vždy — je nesprávne
   predpokladať, že zmizne, pokiaľ nie je ohlásený rozdelenie firmy).

Katalyzátor pri SOTP býva **spin-off alebo predaj divízie** — vtedy sa diskont
uzatvára a to je merateľný, datovateľný katalyzátor.

---

## E. Earnings Power Value (EPV) — dobrá spodná hranica

Greenwaldova metóda. Odpovedá na: *koľko firma stojí, ak už nikdy nevyrastie?*

```
EPV = normalizovaný EBIT × (1 − daň) / WACC − čistý dlh
```

Normalizovaný EBIT = priemerná prevádzková marža za celý cyklus (7–10 rokov)
× dnešné tržby.

Použitie:
- **Cyklické firmy a turnaroundy** — ukáže hodnotu bez optimizmu o zotavení.
- Ak sa akcia obchoduje **pod EPV**, dostávaš rast zadarmo. To je najlepšia
  asymetria, aká v investovaní existuje.
- Rozdiel `DCF − EPV` = hodnota, ktorú trh priraďuje budúcemu rastu.
  Ak je to 80 % ceny, kupuješ nádej, nie firmu.

---

## F. Majetkové ocenenie (NAV)

Pre ťažobné firmy, reality, holdingy a firmy v problémoch:
- **NAV** = trhová hodnota aktív − záväzky.
- Pre ťažbu: hodnota zásob pri konzervatívnej cene komodity, diskontovaná.
- Pre reality: hodnota portfólia pri trhovej výnosovej miere (cap rate).
- **Likvidačná hodnota** je poistka pri turnaroundoch: koľko zostane akcionárom,
  ak sa firma rozpredá? Ak je to viac než trhová kapitalizácia, riziko trvalej
  straty je nízke.

---

## G. Ktorú metódu kedy

| Typ firmy | Primárna metóda | Doplnková | Nepoužívaj |
|---|---|---|---|
| Stabilná zisková | DCF | comps, reverse DCF | — |
| Rastová zisková | reverse DCF | comps, DCF | čisté P/E |
| Pred-zisková | reverse DCF na maržu | EV/Sales vs rast | DCF |
| Cyklická | EPV, normalizované zisky | P/B, comps cez cyklus | P/E na aktuálnom zisku |
| Turnaround | EPV + scenáre | NAV ako poistka, reverse DCF na maržu | DCF |
| Banka | P/B vs ROE, dividendový model | — | EV/EBITDA, DCF |
| Poisťovňa | P/B, kombinovaný pomer | vnútorná hodnota | EV/EBITDA |
| REIT | P/AFFO, prémia/diskont k NAV | dividendový model | P/E |
| Ťažba | NAV, P/NAV | EV/EBITDA pri strednej cene komodity | P/E |
| Konglomerát | SOTP | comps po segmentoch | konsolidované P/E |
| Biotech pred príjmami | rizikom vážený NPV podľa fáz | — | čokoľvek s násobkami |

---

## H. Ako oceňovanie zapísať do reportu

Do každej karty akcie patrí tento blok:

```markdown
**Ocenenie**
| Metóda | Hodnota/akcia | Predpoklady |
|--------|---------------|-------------|
| Reverse DCF | — | dnešná cena implikuje rast 11 % p.a. 10 rokov pri WACC 9,5 % |
| DCF (base) | 41 | tržby +9 % p.a., marža 12 % → 15 %, terminálny rast 2,5 % |
| Comps (medián EV/EBIT 12×) | 38 | 5 porovnateľných firiem, harmonizované o leasingy a SBC |
| EPV | 22 | normalizovaná marža 9 % za cyklus 2016–2025 |
| **Triangulácia** | **36–42** | dnešná cena 24,10 → potenciál +50 až +74 % |

**Čo musí byť pravda, aby to vyšlo:** (1) ..., (2) ..., (3) ...
**Čo cena už predpokladá:** <výstup reverse DCF jednou vetou>
```

Riadok **„Čo musí byť pravda"** je najdôležitejší v celej karte.
Je to zoznam podmienok, ktoré si potom overuješ pri každých výsledkoch.
