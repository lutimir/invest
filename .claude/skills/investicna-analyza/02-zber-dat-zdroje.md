# Fáza 1 — Zber dát: zdroje, poradie, makro obraz

## Zlaté pravidlo

Nič, čo si nestiahol v tejto session, sa nesmie objaviť ako fakt.
Pri každom čísle uveď `(zdroj, dátum)`. Ak zdroj nemá dátum, uveď dátum stiahnutia.

## Poradie práce

1. **Makro a režim trhu** (10 minút, raz na začiatku) — určuje, aký typ akcií
   má vôbec zmysel hľadať.
2. **Screening** — vygeneruj longlist podľa filtrov.
3. **Per-ticker fetch** — pre každého kandidáta stiahni fundamenty.
4. **Overenie sporných čísel** z druhého zdroja alebo priamo z výkazu.

## Zdroje dát — poradie, v akom skúšaj

Skús zhora. Ak stránka neodpovedá alebo blokuje, choď na ďalšiu.
Neuvádzaj URL, ktoré si reálne neotvoril.

### Prehľad firmy, fundamenty, násobky

| Priorita | Zdroj | URL vzor | Čo z toho ber |
|---|---|---|---|
| 1 | stockanalysis.com | `stockanalysis.com/stocks/TICKER/` a `/financials/`, `/statistics/` | výsledovka, súvaha, cash flow, násobky, história — najrýchlejšie a najkompletnejšie |
| 2 | Yahoo Finance | `finance.yahoo.com/quote/TICKER/key-statistics` | cena, kapitalizácia, násobky, beta, short % |
| 3 | Finviz | `finviz.com/quote.ashx?t=TICKER` | jednostranový snapshot + insideri |
| 4 | Macrotrends | `macrotrends.net/stocks/charts/TICKER/.../revenue` | dlhá história (10–20 rokov) marží a rastu |
| 5 | SEC EDGAR | `sec.gov/cgi-bin/browse-edgar?action=getcompany&CIK=TICKER&type=10-K` | primárny zdroj — 10-K, 10-Q, 8-K; sem choď pri sporných číslach |
| 6 | SEC XBRL API | `data.sec.gov/api/xbrl/companyconcept/CIK##########/us-gaap/Revenues.json` | strojové čítanie konkrétnej položky |

Pre európske firmy: web firmy → sekcia Investor Relations → výročná správa.
Ďalej `marketscreener.com`, `boerse-frankfurt.de`, `euronext.com`.
Pre SK/CZ: `bsse.sk`, `pse.cz`, weby firiem.

### Screening (hľadanie kandidátov)

| Zdroj | URL vzor / použitie |
|---|---|
| Finviz screener | `finviz.com/screener.ashx?v=111&f=<filtre>&o=<zoradenie>` — najlepší na rýchly longlist US akcií |
| stockanalysis.com screener | `stockanalysis.com/stocks/screener/` |
| TradingView screener | `tradingview.com/screener/` — funguje aj pre EU burzy |
| WebSearch | doplnkovo: „best turnaround stocks 2026", „stocks down 50% improving margins", sektorové prehľady |

Príklady finviz filtrov (skladajú sa cez `,`):
- `cap_smallover` kapitalizácia nad 300 mil.
- `fa_pe_u15` P/E pod 15
- `fa_debteq_u0.5` debt/equity pod 0,5
- `fa_roic_o15` ROIC nad 15 %
- `ta_perf_52w_-50to-20` výkon za rok medzi -50 % a -20 %
- `ta_sma200_pa` cena nad 200-dennou priemernou
- `sh_avgvol_o500` priemerný objem nad 500 tis. kusov
- `fa_epsqoq_o20` rast EPS q/q nad 20 %

**Over výsledok screenera** — screenery mávajú zastarané alebo chybné dáta.
Každý ticker, ktorý sa dostane do shortlistu, over aspoň dvoma metrikami
z primárneho zdroja.

### Špecializované

| Čo | Zdroj |
|---|---|
| Insider nákupy | `openinsider.com` — filtre na klastrové nákupy CEO/CFO |
| Short interest | `fintel.io/ss/us/TICKER`, `nasdaq.com/market-activity/stocks/TICKER/short-interest` |
| Earnings kalendár | `nasdaq.com/market-activity/earnings`, `investing.com/earnings-calendar/` |
| Prepis z earnings callu | `seekingalpha.com`, `motleyfool.com/earnings-call-transcripts/`, IR web firmy |
| Makro dáta | `fred.stlouisfed.org` (sadzby, výnosová krivka, CPI, nezamestnanosť, ISM, kreditné spready) |
| ETF holdingy a prekryvy | `etf.com`, `justetf.com` (EU), stránka emitenta |
| Analytické ciele | `stockanalysis.com/stocks/TICKER/forecast/` — ber ako sentiment, nie ako pravdu |

## Makro checklist (Fáza 1)

Stiahni a zhrň do 8 riadkov. Bez toho nemá 1–2 ročný zoznam zmysel.

| Ukazovateľ | Kde | Prečo to rozhoduje |
|---|---|---|
| Kľúčová úroková sadzba Fed / ECB + očakávaný smer | FRED, weby centrálnych bánk | klesajúce sadzby prajú rastovým, malým firmám a firmám s dlhom |
| Výnos 10-ročného štátneho dlhopisu + tvar krivky | FRED (`DGS10`, `T10Y2Y`) | diskontná sadzba pre všetky ocenenia; inverzia = varovanie |
| Inflácia (CPI, core CPI, trend) | FRED (`CPIAUCSL`) | tlačí na marže a na politiku centrálnej banky |
| Kreditné spready (high yield) | FRED (`BAMLH0A0HYM2`) | najlepší včasný indikátor stresu; rozširovanie = von zo špekulácií |
| Ziskové revízie a rast EPS indexu | FactSet Earnings Insight, WebSearch | či trh ide do recesie ziskov |
| Ocenenie indexu (fwd P/E S&P 500) vs 10r priemer | WebSearch, multpl.com | koľko optimizmu je už v cene |
| Sektorová rotácia za 3 a 6 mesiacov | finviz mapa výkonnosti sektorov | kam tečú peniaze |
| USD index (DXY) | WebSearch, FRED | silný dolár tlačí EM a exportérov |

Z toho napíš **jednu vetu o režime trhu**, napr.:
> Režim: sadzby klesajú, kreditné spready úzke, ziskové revízie kladné →
> prostredie prajúce rastu a menším firmám; turnaroundy s dlhom majú vietor v chrbte.

A z režimu odvoď **naklonenie zoznamu**:

| Režim | Čo preferovať | Čomu sa vyhnúť |
|---|---|---|
| Klesajúce sadzby, zdravá ekonomika | rast, malé firmy, cyklické, firmy s dlhom | defenzívne s vysokým P/E |
| Rastúce sadzby, vysoká inflácia | firmy s cenovou silou, net cash, krátka doba návratnosti | pred-ziskové, zadlžené, dlhé duračné rastové |
| Rozširujúce sa kreditné spready | kvalita, net cash, defenzíva | špekulácie, refinancujúce sa firmy |
| Recesia ziskov | firmy s vlastnými katalyzátormi nezávislými od cyklu | cyklické na vrchole marží |

## Čo stiahnuť ku každému kandidátovi (minimum)

Bez týchto položiek nesmie ticker ísť do shortlistu:

1. Cena, mena, burza, trhová kapitalizácia, priemerný denný objem — s dátumom.
2. Tržby a ich medziročný rast za posledné 4 kvartály + 3 roky.
3. Hrubá marža, prevádzková marža, čistá marža — trend za 8 kvartálov.
4. Voľný cash flow (FCF) a FCF marža — posledných 12 mesiacov aj trend.
5. Čistý dlh, net debt / EBITDA, hotovosť, splatnosti dlhu v najbližších 24 mes.
6. Počet akcií — rastie (dilúcia) alebo klesá (buybacky)? Za 3 roky.
7. Ocenenie: P/E fwd, EV/EBITDA, EV/Sales, FCF yield — a to isté ako **medián
   za posledných 5 rokov** a **medián sektora**.
8. Cena vs 52-týždňové maximum a minimum, vs 200-dennú kĺzavú priemernú.
9. Najbližší dátum výsledkov + guidance manažmentu z posledného callu.
10. Insider transakcie za 6 mesiacov, short interest.

Ak niektorá položka chýba, napíš `n/a` a zníž skóre príslušného piliera —
nepočítaj s ňou, ako keby bola dobrá.

## Rozpočet na fetchovanie

Aby analýza netrvala večne:

- Makro: max 6 fetchov.
- Screening: max 5 fetchov (screenery + 1–2 tematické vyhľadávania).
- Longlist (25–40 tickerov): 1 fetch na ticker — len snapshot na rýchle vyradenie.
- Shortlist (N tickerov): 3–5 fetchov na ticker.

Ak sa blíži limit, radšej **skráť shortlist**, než by si zhoršil kvalitu dát.
Lepšie 5 poriadne overených akcií než 20 povrchných.
