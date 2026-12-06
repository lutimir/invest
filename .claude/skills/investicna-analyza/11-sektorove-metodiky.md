# Sektorové metodiky

Univerzálne P/E je pre polovicu trhu nezmysel. Banka, REIT, ťažiar a SaaS firma
sa oceňujú úplne inak a majú iné varovné signály. Pred analýzou zisti sektor
a použi príslušnú sekciu.

Ak firma spadá medzi dva sektory (napr. fintech = banka aj softvér),
použi obe metodiky a napíš, ktorá dominuje.

---

## Softvér a SaaS

| Metrika | Čo hľadať | Kde |
|---|---|---|
| Rast tržieb + Rule of 40 | rast % + FCF marža % ≥ 40 | výkazy |
| Net Revenue Retention (NRR) | nad 110 % výborné, pod 100 % problém | prezentácia pre investorov |
| Hrubá marža | 75–85 % pri čistom SaaS; nižšia = je v tom služba alebo hardvér | výkaz |
| Návratnosť CAC | pod 18 mesiacov | dopočítaj |
| SBC ako % tržieb | nad 15 % je vážny problém | cash flow výkaz |
| Zriedený počet akcií | rast nad 3 % ročne zožerie výnos | výkaz |
| Backlog / RPO | rastie rýchlejšie než tržby = dobré | poznámky |

**Oceňovanie:** EV/Sales v kontexte rastu a hrubej marže; pri ziskových EV/FCF.
**Červené vlajky:** klesajúce NRR, rast len cez akvizície, „adjusted" marže bez SBC,
predlžujúca sa doba inkasa pohľadávok, rast tržieb pri klesajúcom počte zákazníkov.
**AI test (kriticky dôležitý):** je tento softvér vrstva, ktorú AI nahradí?
Nástroje na jednoduché generovanie obsahu, základné analytické dashboardy a lacný
outsourcing sú ohrozené. Naopak systémy zapísané v procesoch (ERP, účtovníctvo,
compliance, dáta zákazníkov) sú odolné.

---

## Polovodiče a hardvér

| Metrika | Čo hľadať |
|---|---|
| Book-to-bill | nad 1,0 = objednávky rastú rýchlejšie než dodávky |
| Vyťaženie kapacít | pod 70 % = dno cyklu, nad 95 % = vrchol |
| Zásoby u odberateľov | klesajúce = koniec destockingu = najlepší vstup |
| Hrubá marža vs vlastný cyklus | porovnávaj s minimom a maximom cyklu, nie s minulým rokom |
| Capex ako % tržieb | vysoký = tlak na FCF, ale aj budúca kapacita |
| Koncentrácia zákazníkov | často extrémna (jeden zákazník 20–40 %) |

**Oceňovanie:** P/E na **normalizovanom** zisku cez cyklus. Nikdy nie na aktuálnom.
**Kľúčové pravidlo cyklu:** polovodiče vyzerajú najlacnejšie na vrchole (nízke P/E
na rekordných ziskoch) a najdrahšie na dne (vysoké P/E na stlačených ziskoch).
**Kupovať sa má pri vysokom P/E na dne cyklu** — to je proti intuícii a preto to
väčšina ľudí urobí naopak.

---

## Banky

| Metrika | Čo hľadať |
|---|---|
| ROE a ROTE | nad 12 % dobré; porovnaj s nákladom kapitálu |
| Čistá úroková marža (NIM) | trend dôležitejší než úroveň; citlivosť na sadzby |
| CET1 kapitálový pomer | nad regulatórnym minimom s rezervou 2+ p.b. |
| Pomer nákladov k výnosom | pod 55 % efektívne |
| Náklady na úverové riziko | rastúce opravné položky = zhoršujúce sa portfólio |
| Podiel zlyhaných úverov (NPL) | trend + krytie rezervami |
| Štruktúra vkladov | podiel stabilných retailových vs veľkých nepoistených |
| Nerealizované straty v portfóliu dlhopisov | zabíjač bánk pri rastúcich sadzbách |

**Oceňovanie:** P/B v kontexte ROE. Približné pravidlo: `férové P/B ≈ (ROE − g) / (Re − g)`.
Banka s ROE 15 % si zaslúži P/B okolo 1,5×; banka s ROE 6 % patrí pod 1,0×.
**Nepoužívaj:** EV/EBITDA, DCF cez FCFF, P/E bez kontextu kapitálu.
**Červené vlajky:** rýchly rast úverov (nad 20 % ročne — rastie sa vždy do horších
klientov), koncentrácia na komerčné reality, závislosť od veľkých vkladov,
odchod risk manažéra.

---

## Poisťovne

| Metrika | Čo hľadať |
|---|---|
| Kombinovaný pomer | pod 100 % = poistenie samo je ziskové; nad 100 % = zarába len investičné portfólio |
| Vývoj rezerv | uvoľňovanie rezerv z minulých rokov nafukuje dnešný zisk — jednorazové |
| Rast predpísaného poistného vs cenový cyklus | „tvrdý trh" = rastúce ceny = dobré obdobie |
| Kvalita investičného portfólia | durácia, kreditné riziko |
| Vnútorná hodnota (životné poistenie) | |

**Oceňovanie:** P/B, pri životnom P/EV. **Červené vlajky:** rast podielu na trhu
cez nízke ceny, opakované posilňovanie rezerv (podceňovali riziko), expozícia
voči katastrofám bez zaistenia.

---

## Reality a REIT

| Metrika | Čo hľadať |
|---|---|
| FFO a AFFO na akciu | AFFO je bližšie realite (odpočíta udržiavací capex) |
| Obsadenosť a rast nájmov (same-store NOI) | |
| Výnosová miera (cap rate) portfólia vs trhová | |
| LTV a splatnosti dlhu | pri rastúcich sadzbách existenčné |
| Vážená priemerná splatnosť nájmov (WALE) | dlhšia = predvídateľnejšie |
| Prémia/diskont k NAV | |
| Výplatná kvóta z AFFO | nad 90 % = dividenda je ohrozená |

**Oceňovanie:** P/AFFO, diskont k NAV. **Nepoužívaj P/E** (odpisy skresľujú zisk).
**Červené vlajky:** kancelárie v druhotriednych lokalitách, refinancovanie
v najbližších 24 mesiacoch pri výrazne vyšších sadzbách, dividenda krytá dlhom.

---

## Biotech a farmácia

| Metrika | Čo hľadať |
|---|---|
| Fáza klinického vývoja | fáza I ~10 % šanca na schválenie, fáza II ~30 %, fáza III ~60 % (over si aktuálne miery úspešnosti zdrojom) |
| Runway hotovosti | pod 24 mesiacov = takmer istá dilúcia |
| Patentový útes | dátum vypršania exkluzivity kľúčového lieku |
| Koncentrácia produktov | jeden liek nad 50 % tržieb = binárne riziko |
| Naplnenie klinických štúdií | oneskorenie náboru = odklad všetkého |

**Oceňovanie:** rizikom vážený NPV podľa fáz. Pri komerčných farmaceutických
firmách bežné P/E, ale s odpočtom hodnoty liekov po patentovom útese.
**Pravidlo:** pred-príjmový biotech je binárna stávka. Do zoznamu patrí len pri
špekulatívnom profile a s pozíciou pod 1,5 %. Nikdy nepiš „nízke riziko"
o firme čakajúcej na výsledok jednej štúdie.

---

## Maloobchod a spotrebné značky

| Metrika | Čo hľadať |
|---|---|
| Porovnateľné tržby (same-store sales) | rozdeľ na počet transakcií vs priemerný účet |
| Tržby na m² / na predajňu | |
| Obrátka zásob a starnutie zásob | rastúce zásoby pred sezónou = budúce zľavy = tlak na maržu |
| Podiel online a jeho ziskovosť | |
| Hrubá marža vs miera zliav | |
| Nájomné záväzky | u IFRS 16 skrytý dlh |

**Červené vlajky:** rast tržieb len otváraním predajní pri klesajúcich
porovnateľných tržbách, zásoby rastúce rýchlejšie než tržby, značka strácajúca
relevanciu u mladších zákazníkov, závislosť od jedného distribučného kanála.

---

## Priemysel a strojárstvo

| Metrika | Čo hľadať |
|---|---|
| Objednávky a book-to-bill | predstihový ukazovateľ 2–4 kvartály dopredu |
| Backlog a jeho marža | |
| Podiel servisu a náhradných dielov | vysokomaržový, stabilný — čím vyšší, tým lepšia firma |
| Prevádzková páka | ako rastie zisk pri raste tržieb o 10 % |
| Vyťaženie kapacít | |

**Oceňovanie:** EV/EBIT cez cyklus. **Najlepšia podskupina:** firmy s vysokým
podielom servisného príjmu (inštalovaná základňa) — majú stabilitu, ktorú trh
oceňuje ako cyklickú. Tam býva neefektivita.

---

## Energetika, ťažba a komodity

| Metrika | Čo hľadať |
|---|---|
| Náklady na jednotku (position na nákladovej krivke) | prvý kvartil prežije každý cyklus |
| Životnosť zásob v rokoch | |
| Bod zvratu voľného cash flow pri cene komodity | najdôležitejšie číslo |
| Capex: udržiavací vs rozvojový | |
| Disciplína kapitálovej alokácie | história odvetvia je katastrofálna |
| Náklady na uzavretie a ekologické záväzky | často podcenené v súvahe |

**Oceňovanie:** NAV / P/NAV, EV/EBITDA pri konzervatívnej cene komodity.
**Pravidlo:** nikdy nemodeluj dnešnú cenu komodity donekonečna. Použi
dlhodobú priemernú alebo hraničnú cenu producenta. Cyklus vždy príde.

---

## Telekomunikácie a utility

| Metrika | Čo hľadať |
|---|---|
| ARPU a odliv zákazníkov | |
| Capex ako % tržieb (intenzita siete) | |
| Čistý dlh / EBITDA | typicky 2,5–4×, pozor pri rastúcich sadzbách |
| Regulovaná návratnosť (utility) | |
| FCF po dividende | dividenda krytá dlhom je časovaná bomba |

**Oceňovanie:** EV/EBITDA, dividendový model. **Červené vlajky:** dividenda
vyššia než FCF, konkurenčná cenová vojna, regulačný zásah do cien.

---

## Automobilky a doprava

| Metrika | Čo hľadať |
|---|---|
| Prevádzková marža segmentu (bez finančnej divízie) | finančná divízia je banka a treba ju oceniť zvlášť |
| Objemy vs ceny (mix) | |
| Zásoby u dílerov v dňoch predaja | nad 70 dní = prídu zľavy |
| Capex a náklady na vývoj | |
| Aerolinky: obsadenosť, výnos na sedadlo-km (RASM), náklad na sedadlo-km (CASM), zabezpečenie paliva | |

**Pravidlo:** ide o kapitálovo náročné, cyklické odvetvia s historicky slabou
návratnosťou kapitálu. Do dlhodobého portfólia patria len výnimočne a takmer
vždy ako cyklická stávka, nie ako compounder.

---

## Holdingy a konglomeráty

Použi SOTP (`10-ocenovanie.md`, sekcia D). Sleduj:
- históriu kapitálovej alokácie manažmentu (najdôležitejšie),
- náklady centrály ako % hodnoty,
- holdingový diskont a či existuje katalyzátor na jeho uzavretie,
- vlastnícku štruktúru — rodinné holdingy majú iný horizont a to môže byť výhoda.

---

## Rýchla tabuľka: primárny násobok podľa sektora

| Sektor | Primárny násobok | Doplnkový | Nepoužívaj |
|---|---|---|---|
| SaaS ziskový | EV/FCF | EV/Sales, Rule of 40 | P/E |
| SaaS neziskový | EV/Sales vs rast | Rule of 40 | P/E, DCF |
| Polovodiče | normalizované P/E | EV/EBITDA cez cyklus | aktuálne P/E |
| Banky | P/B vs ROE | P/E | EV/EBITDA |
| Poisťovne | P/B, kombinovaný pomer | P/EV | EV/EBITDA |
| REIT | P/AFFO, k NAV | dividendový výnos | P/E |
| Biotech | rizikom vážený NPV | — | násobky |
| Retail | EV/EBIT | P/E, EV/Sales | EV/EBITDA (nájmy) |
| Priemysel | EV/EBIT cez cyklus | P/E | — |
| Ťažba | P/NAV | EV/EBITDA | P/E |
| Utility | EV/EBITDA | dividendový model | EV/Sales |
| Konglomerát | SOTP | — | konsolidované P/E |
