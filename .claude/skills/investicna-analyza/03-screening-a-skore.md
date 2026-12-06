# Fázy 2–3 — Screening a skórovací model

## Fáza 2 — Longlist

Cieľ: **3× toľko kandidátov, koľko akcií chce používateľ** (chce 10 → longlist 30).

### Postup

1. **Tvrdé filtre** z rizikového profilu (`01-otazky-intake.md`) — kapitalizácia,
   objem, dlh, zisk, vylúčené sektory. Toto je binárne: nespĺňa = von.
2. **Naklonenie podľa režimu trhu** z Fázy 1.
3. **Tri nezávislé zdroje kandidátov** — nespoliehaj sa na jeden screener:
   - kvantitatívny screener (finviz / stockanalysis / TradingView),
   - tematické vyhľadávanie podľa typu, ktorý chce používateľ
     (napr. „stocks down 60% from high with improving free cash flow 2026"),
   - odvodenie z reťazca: dodávatelia a konkurenti firiem, ktoré už prešli filtrom.
4. **Deduplikuj** a vyhoď firmy, kde ti chýbajú základné dáta.
5. **Prvý orez** — 1 fetch na ticker, vyhoď tie s okamžitým red flagom
   (`08-rizika-a-pravidla.md`).

Longlist vypíš do tabuľky a používateľovi ukáž len jej zhrnutie (koľko kandidátov,
z akých sektorov). Detailná práca ide na shortlist.

---

## Fáza 3 — Skórovací model (8 pilierov, 0–100 bodov)

Každý pilier ohodnoť **0–10 bodov** podľa rubriky nižšie. Potom vynásob váhou
podľa horizontu (`04-horizonty.md`) a spočítaj. Nakoniec odrátaj rizikovú penalizáciu.

```
SKÓRE = Σ (body_piliera × váha_piliera / 10) − riziková_penalizácia
```

Do reportu vždy vypíš rozpad skóre po pilieroch. Skóre bez rozpadu je nepoužiteľné —
používateľ musí vidieť, kde je akcia silná a kde slabá.

---

### Pilier 1 — Ocenenie

Porovnávaj **vždy dvojmo**: voči vlastnému 5-ročnému mediánu firmy a voči mediánu sektora.
Absolútne P/E samo o sebe nič nehovorí.

| Body | Kritérium |
|---|---|
| 9–10 | Zľava nad 40 % voči vlastnému 5r mediánu aj sektoru, pozitívny FCF, FCF yield nad 8 % |
| 7–8 | Zľava 20–40 % aspoň voči jednej referencii, FCF yield 5–8 % |
| 5–6 | Zhruba v line s históriou aj sektorom |
| 3–4 | Prémia 20–40 %, ale ospravedlnená vyšším rastom alebo maržami (PEG pod 1,5) |
| 1–2 | Prémia nad 40 % bez zodpovedajúceho rastu |
| 0 | EV/Sales nad 15× bez rastu nad 40 %, alebo záporný FCF s drahým ocenením |

Pre firmy bez zisku použi **Rule of 40** (rast tržieb % + FCF marža % ≥ 40) a EV/Sales
voči rastu. Firma s rastom 20 % a maržou -30 % je drahá pri akomkoľvek násobku.

Poznámky:
- Cyklické firmy vyzerajú najlacnejšie na vrchole cyklu (nízke P/E na rekordných
  ziskoch). Používaj **normalizovaný zisk** cez celý cyklus, nie posledných 12 mesiacov.
- Banky a poisťovne oceňuj cez P/B a ROE, nie P/E. Reality cez P/FFO. Ťažba cez P/NAV.

---

### Pilier 2 — Rast

| Body | Kritérium |
|---|---|
| 9–10 | Tržby rastú nad 25 % r/r, rast **zrýchľuje**, EPS rastie rýchlejšie ako tržby, guidance zvyšovaný |
| 7–8 | Tržby 15–25 %, stabilné, zisk rastie aspoň tak rýchlo |
| 5–6 | Tržby 5–15 %, predvídateľné |
| 3–4 | Tržby 0–5 %, rast len cez akvizície alebo buybacky |
| 1–2 | Tržby klesajú, ale manažment má konkrétny plán s prvými dôkazmi |
| 0 | Tržby klesajú, žiadny plán, guidance znižovaný |

Sleduj **druhú deriváciu** — zrýchľovanie/spomaľovanie rastu je silnejší signál
než úroveň rastu. Rast z 10 % na 18 % je lepší signál než stabilných 25 %.
Rozlíš organický rast od akvizičného.

---

### Pilier 3 — Kvalita a ziskovosť

| Body | Kritérium |
|---|---|
| 9–10 | ROIC nad 20 % a aspoň 10 p.b. nad WACC, hrubá marža stabilná/rastúca, FCF marža nad 15 %, SBC pod 5 % tržieb |
| 7–8 | ROIC 12–20 % nad WACC, marže stabilné, FCF marža 8–15 % |
| 5–6 | ROIC zhruba na úrovni WACC, marže bez trendu |
| 3–4 | ROIC pod WACC (firma ničí hodnotu), ale marže sa zlepšujú |
| 1–2 | Trvalo záporné prevádzkové marže |
| 0 | Prepaľuje hotovosť, marže sa zhoršujú, SBC nad 20 % tržieb |

Kontroly:
- **Hrubá marža je najpravdivejšie číslo** vo výkaze — ťažko sa účtovne kozmetizuje.
  Klesajúca hrubá marža pri rastúcich tržbách = firma kupuje rast zľavami.
- Porovnaj **čistý zisk vs prevádzkový cash flow** za 3 roky. Ak zisk trvale
  prevyšuje cash flow, kvalita zisku je nízka (rastúce pohľadávky, kapitalizované náklady).
- Odčítaj SBC. „Adjusted EPS" bez SBC nie je zisk akcionára.

---

### Pilier 4 — Finančné zdravie

| Body | Kritérium |
|---|---|
| 9–10 | Čistá hotovosť (net cash), krytie úrokov nad 10×, žiadne splatnosti do 3 rokov |
| 7–8 | Net debt/EBITDA pod 1,5×, krytie úrokov nad 6× |
| 5–6 | Net debt/EBITDA 1,5–3×, krytie 3–6× |
| 3–4 | Net debt/EBITDA 3–4,5×, krytie 2–3×, splatnosť do 24 mesiacov ale refinancovateľná |
| 1–2 | Net debt/EBITDA nad 4,5×, krytie pod 2× |
| 0 | Runway pod 12 mesiacov a potreba emisie akcií, alebo pochybnosť o pokračovaní činnosti |

Pre pred-ziskové firmy počítaj **runway** = hotovosť / štvrťročné pálenie hotovosti.
Pod 18 mesiacov = takmer istá dilúcia = zníž skóre na max 3.

Sleduj **dilúciu**: rast počtu akcií nad 5 % ročne bez akvizície zožerie výnos akcionára.
Rovnako sleduj, či sú buybacky reálne (klesá počet akcií) alebo len kompenzujú SBC.

---

### Pilier 5 — Momentum a technika

Nie je to veštenie z grafu. Je to overenie, či trh už začal príbeh oceňovať —
kľúčové pri krátkom horizonte a pri turnaroundoch, aby si nechytal padajúci nôž.

| Body | Kritérium |
|---|---|
| 9–10 | Cena nad 50 aj 200 DMA, 200 DMA sa otáča hore, relatívna sila voči indexu za 3 aj 6 mes. kladná, prienik z konsolidácie na vyššom objeme |
| 7–8 | Cena nad 200 DMA, séria vyšších miním, po výsledkoch akcia rástla |
| 5–6 | Cena okolo 200 DMA, bez jasného trendu, ale prestala klesať (báza 3+ mesiace) |
| 3–4 | Pod 200 DMA, ale prvé známky obratu (vyššie minimum, klesajúci objem na poklesoch) |
| 1–2 | Zreteľný klesajúci trend, nové minimá |
| 0 | Voľný pád, každé výsledky sprevádza pokles, kapitulačné objemy stále prebiehajú |

Pri turnaroundoch je tento pilier **filter, nie doplnok** — viď `05-turnaround-padnute-akcie.md`.

---

### Pilier 6 — Katalyzátory

Katalyzátor musí byť **konkrétny, datovateľný a kvantifikovateľný**.
„Zlepšujúci sa sentiment" nie je katalyzátor.

| Body | Kritérium |
|---|---|
| 9–10 | 3+ katalyzátory v rámci horizontu, aspoň jeden s dátumom, potenciálny dopad nad 20 % na zisk alebo ocenenie |
| 7–8 | 2 konkrétne katalyzátory s odhadnuteľným dopadom |
| 5–6 | 1 jasný katalyzátor |
| 3–4 | Katalyzátory existujú, ale bez načasovania |
| 1–2 | Len všeobecné „malo by sa to zlepšiť" |
| 0 | Žiadny — investícia stojí len na tom, že je akcia lacná |

Typy katalyzátorov, ktoré reálne hýbu cenou:
- ukončenie zásobového cyklu (destocking) / obrat cyklu v odvetví,
- spustenie nového produktu alebo schválenie (regulátor, FDA, licencia),
- reštrukturalizácia, predaj alebo oddelenie divízie (spin-off),
- nový CEO/CFO s doloženou históriou obratov,
- koniec veľkej investičnej fázy → skokový nárast FCF,
- refinancovanie dlhu za lepších podmienok,
- prvý štvrťrok kladného FCF alebo prvý ziskový kvartál,
- zaradenie do indexu, začatie buybackov, iniciácia dividendy,
- ukončenie súdneho sporu alebo regulačného tlaku,
- aktivistický investor v akcionárskej štruktúre.

Ku každému katalyzátoru napíš **dátum alebo okno** a **odhad dopadu**.

---

### Pilier 7 — Konkurenčná výhoda a dlhodobý trend

| Body | Kritérium |
|---|---|
| 9–10 | Preukázateľná cenová sila (marže vydržali infláciu), rastúci podiel na trhu, vysoké náklady na prechod ku konkurencii, obrovský priestor na rast (penetrácia trhu pod 20 %) |
| 7–8 | Jasná výhoda (značka, sieťový efekt, škála, patenty), stabilný podiel |
| 5–6 | Solídna pozícia bez trvalej výhody |
| 3–4 | Komoditný biznis, konkurencia cez cenu |
| 1–2 | Stráca podiel na trhu |
| 0 | Odvetvie v štrukturálnom úpadku (nie cyklickom) |

Test cenovej sily: **udržala si firma hrubú maržu počas inflačného obdobia?**
Ak áno, má cenovú silu. Ak marža klesla, nemá ju — bez ohľadu na to, čo tvrdí manažment.

Pri 10-ročnom horizonte je tento pilier najdôležitejší. Pýtaj sa:
*Existuje táto firma o 10 rokov a bude väčšia? Kto ju môže zabiť?*
Nezabudni na AI ako disruptívny faktor — u softvéru, služieb, médií, callcentier
a agentúr sa pýtaj, či nie je práve tento biznis modelom, ktorý AI nahradí.

---

### Pilier 8 — Sentiment a insideri

| Body | Kritérium |
|---|---|
| 9–10 | Klastrové nákupy insiderov (3+ osôb vrátane CEO/CFO za 6 mes.), reálne buybacky, rastúci podiel inštitúcií, analytici zvyšujú odhady |
| 7–8 | Významný insider nákup alebo aktívny buyback program |
| 5–6 | Bez výrazných signálov |
| 3–4 | Mierne insider predaje (pozor: predaje bývajú plánované, majú menšiu výpovednú hodnotu než nákupy) |
| 1–2 | Vysoký short interest s klesajúcim trendom fundamentov, analytici znižujú odhady |
| 0 | Masívne insider predaje + emisia akcií + retailový hype |

Pravidlá:
- **Insider nákup je oveľa silnejší signál než insider predaj.** Predávať sa dá
  z desiatich dôvodov, kupovať z jedného.
- Vysoký short interest je dvojsečný: pri zlepšujúcich sa fundamentoch palivo na
  rast (short squeeze), pri zhoršujúcich potvrdenie problému. Nikdy nekupuj len
  kvôli short interestu.

---

## Riziková penalizácia (0 až −25 bodov)

Odrátaj od skóre. Každú položku vypíš, aby bolo vidieť prečo.

| Bodov | Riziko |
|---|---|
| −8 | Pochybnosť o pokračovaní činnosti, oprava už zverejnených výkazov, odchod audítora |
| −6 | Odchod CFO alebo CEO počas krízy, opakovaná zmena vedenia |
| −5 | Vyšetrovanie regulátora, žaloba s existenčným dopadom |
| −5 | Dilúcia nad 15 % ročne alebo ohlásená emisia akcií |
| −4 | Jeden zákazník tvorí nad 30 % tržieb |
| −4 | Čínska VIE štruktúra alebo riziko delistingu ADR |
| −3 | Nad 60 % tržieb z jednej politicky rizikovej krajiny |
| −3 | Priemerný denný objem pod limitom rizikového profilu (nelikvidita) |
| −3 | Cena pod 5 (USD/EUR) pri malej kapitalizácii — riziko penny stock správania |
| −2 | Firma na burze kratšie než 2 roky (chýba história, doznieva lock-up po IPO) |
| −2 | Účtovné anomálie: rastúce pohľadávky alebo zásoby výrazne rýchlejšie než tržby |
| −2 | Extrémny retailový hype (meme akcia) — cena odtrhnutá od fundamentov |

---

## Pásma skóre a zaradenie

| Skóre | Zaradenie | Čo s tým |
|---|---|---|
| 80–100 | Vysoká konvikcia | Patrí do zoznamu, vyššia váha pozície |
| 65–79 | Solídny kandidát | Patrí do zoznamu, štandardná váha |
| 50–64 | Watchlist | Nedávaj do hlavného zoznamu; napíš, čo sa musí stať, aby postúpila |
| pod 50 | Vyradiť | Do reportu len ak ju používateľ vlastní alebo sa na ňu pýtal |

Ak po skórovaní nemáš dosť akcií nad 65, **nedopĺňaj zoznam slabšími**.
Napíš úprimne: „Nad hranicou skončilo len 6 z 10 hľadaných; zvyšné 4 by boli
kompromis. Chceš znížiť latku, rozšíriť trhy alebo počkať?"

## Výpočet potenciálu (upside)

Ku každej akcii v shortliste urob **tri scenáre**. Bez nich zoznam nie je hotový.

```
Cieľová cena = očakávaný EPS (alebo FCF/akciu) v cieľovom roku × ospravedlnený násobok
```

Pravidlá:
- Násobok v cieľovom roku **nesmie byť vyšší** než 5-ročný medián firmy, pokiaľ
  nemáš doložený dôvod (marže sa štrukturálne zlepšili, zmenil sa mix biznisu).
  Toto je najčastejší spôsob, ako si analýzu naklamať pekne.
- Zohľadni zmenu počtu akcií (dilúcia zníži EPS, buybacky zvýšia).
- Pravdepodobnosti troch scenárov musia dať dokopy 100 %.
- **Očakávaná hodnota** = Σ (pravdepodobnosť × výnos scenára). Zoznam zoraď podľa
  očakávanej hodnoty, nie podľa bull scenára.

| Scenár | Ako ho postaviť | Typická pravdepodobnosť |
|---|---|---|
| Bear | Katalyzátor nevyjde, marže zostanú, násobok klesne na 5r minimum | 25–35 % |
| Base | Konsenzus alebo mierne pod ním, násobok = 5r medián | 45–55 % |
| Bull | Katalyzátor vyjde, marže sa vrátia na cieľ manažmentu, násobok na 5r priemer+ | 15–25 % |

Ak je bear scenár horší než −40 % a pravdepodobnosť nad 30 %, akcia patrí
maximálne do špekulatívnej časti portfólia bez ohľadu na skóre.
