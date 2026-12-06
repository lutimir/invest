# Fáza 0 — Otázky pred analýzou (intake)

Cieľ: za 3 volania nástroja **AskUserQuestion** zistiť všetko, čo mení výsledok.
Bez toho je zoznam akcií generický a bezcenný.

## Pravidlá kladenia otázok

- Používaj nástroj **AskUserQuestion**, nie voľný text. Max 4 otázky na volanie,
  2–4 možnosti na otázku. Používateľ vždy môže zvoliť „Other".
- Odporúčanú možnosť daj **prvú** a pridaj `(odporúčam)` do labelu.
- Nepýtaj sa na to, čo už používateľ napísal. Zisti si to z jeho správy a preskoč.
- Po batchi 2 už máš dosť na prácu. Batch 3 je doplnkový — ak používateľ
  netrpezlivo tlačí na výsledok, batch 3 preskoč a použi defaulty.
- Odpovede na konci zhrň do **„Zadanie"** boxu (6–8 riadkov) a napíš, že podľa
  neho ideš pracovať. Ten box vlož aj do hlavičky výsledného reportu.

---

## Batch 1 — jadro zadania (vždy)

### Otázka 1 — Investičný horizont
`header: Horizont`, `multiSelect: true`

| Label | Description |
|---|---|
| 3–5 rokov (odporúčam) | Najlepší pomer medzi predvídateľnosťou a výnosom. Fundamenty stihnú zapracovať, ale ešte vieš odhadnúť svet. |
| 1–2 roky | Krátkodobé príležitosti: obrat cyklu, katalyzátory, prepredané kvalitné firmy. Vyššia volatilita, väčší vplyv makra. |
| 10 rokov | Compoundery a megatrendy. Rozhoduje kvalita biznisu a moat, nie dnešná cena. |
| Mix všetkých horizontov | Rozdelím zoznam na krátke / stredné / dlhé nápady s odlišnými kritériami. |

### Otázka 2 — Koľko akcií vypísať
`header: Počet`, `multiSelect: false`

| Label | Description |
|---|---|
| 10 akcií (odporúčam) | Dosť na výber a diverzifikáciu, stále sa dá každú poriadne rozobrať. |
| 5 akcií | Len najsilnejšie presvedčenie, každá s veľmi hlbokou analýzou. |
| 20 akcií | Široký prehľad trhu, karty budú stručnejšie. |
| 30+ (skener) | Longlist v tabuľke bez hlbokých kariet, na vlastný ďalší výber. |

### Otázka 3 — Rizikový profil
`header: Riziko`, `multiSelect: false`

| Label | Description |
|---|---|
| Vyvážený (odporúčam) | Kvalitné firmy za rozumnú cenu, časť v raste. Cieľ zhruba 10–15 % ročne, prepad portfólia -25 až -35 % v zlom roku. |
| Konzervatívny | Veľké stabilné firmy, dividendy, nízky dlh. Cieľ 6–10 % ročne, menšie prepady. |
| Agresívny | Rastové firmy, menšie kapitalizácie, turnaroundy. Cieľ 15–25 % ročne, reálne prepady -50 % a viac. |
| Špekulatívny | Vysoká volatilita, malé firmy, pred-ziskové. Časť pozícií skončí blízko nuly. Len s peniazmi, ktoré môžeš stratiť. |

### Otázka 4 — Aký typ príležitostí ťa zaujíma
`header: Typ`, `multiSelect: true`

| Label | Description |
|---|---|
| Prepadnuté akcie s obratom (odporúčam) | Firmy -50 % a viac od maxima, kde už vidno dôkaz obratu (marže, FCF, nový manažment). Najväčší potenciál, najvyššie riziko value trapu. |
| Kvalitný rast za rozumnú cenu | Rastúce firmy s reálnym ziskom a moatom, ktoré nie sú extrémne drahé. |
| Hodnotové / podhodnotené | Lacné násobky voči vlastnej histórii a sektoru, silná rozvaha. |
| Dividendy a cash flow | Stabilný príjem, rastúca dividenda, nízka výplatná kvóta. |

Ak chce viac typov, poznač si pomer (napr. 50 % turnaround, 30 % kvalitný rast,
20 % dividendy) a v zozname to dodrž.

---

## Batch 2 — trhy, obmedzenia, hĺbka

### Otázka 5 — Trhy a regióny
`header: Trhy`, `multiSelect: true`

| Label | Description |
|---|---|
| USA (odporúčam) | Najväčšia ponuka firiem, najlepšia dostupnosť dát, najvyššia likvidita. |
| Európa vrátane SK/CZ | Nižšie ocenenia, dostupnejšie cez EU brokerov, slabšie pokrytie dátami. |
| Rozvíjajúce sa trhy | Vyšší rast aj politické riziko (Čína, India, LATAM). |
| Bez obmedzenia | Hľadám najlepšie príležitosti kdekoľvek, riešim dostupnosť až potom. |

### Otázka 6 — Čo vylúčiť
`header: Vylúčiť`, `multiSelect: true`

| Label | Description |
|---|---|
| Nič nevylučujem (odporúčam) | Maximálny výber príležitostí. |
| Zbrane, tabak, hazard, ropa | Etické vylúčenie celých odvetví. |
| Firmy bez zisku | Len firmy, ktoré už zarábajú (žiadne pred-ziskové story akcie). |
| Čínske firmy a ADR | Vyhnúť sa politickému riziku, VIE štruktúram a riziku delistingu. |

### Otázka 7 — Kapitál a spôsob nákupu
`header: Kapitál`, `multiSelect: false`

| Label | Description |
|---|---|
| Pravidelne mesačne (odporúčam) | DCA — rozložím nákupy v čase, zoznam bude fungovať ako priebežný watchlist. |
| Jednorazová väčšia suma | Rieši sa načasovanie vstupu a tranže. Poviem, ako sumu rozdeliť. |
| Kombinácia | Časť teraz, časť postupne. |
| Zatiaľ len sledujem | Nechcem nakupovať, chcem prehľad a watchlist. |

Ak používateľ dobrovoľne uvedie konkrétnu sumu, použi ju na veľkosti pozícií.
**Nepýtaj sa na sumu priamo** — je to citlivý údaj a stačia percentá.

### Otázka 8 — Hĺbka výstupu
`header: Hĺbka`, `multiSelect: false`

| Label | Description |
|---|---|
| Plný report (odporúčam) | Tabuľka + karta ku každej akcii + scenáre + katalyzátory + alokácia. Dlhší výstup, uložím ho aj do súboru. |
| Stručne | Len tabuľka so skóre a jednou vetou odôvodnenia na akciu. |
| Extra hĺbka | K tomu ešte konkurenčné porovnanie, citácie z výkazov a red-team oponentúra. |

---

## Batch 3 — doplnky (preskočiteľné)

### Otázka 9 — Portfólio
`header: Portfólio`, `multiSelect: false`

| Label | Description |
|---|---|
| Pošlem ho neskôr (odporúčam) | Dokončím zoznam nápadov a portfólio zapracujem, keď ho pošleš. |
| Pošlem ho hneď teraz | Počkám a zoznam rovno prispôsobím tomu, čo už máš (bez zbytočných duplicít). |
| Nemám portfólio | Začínam od nuly, navrhnem aj štartovaciu kostru. |

Ak pošle portfólio: povedz mu, že stačí zoznam v tvare
`ticker; počet kusov; priemerná nákupná cena; mena; dátum nákupu`
alebo CSV/XLSX export z brokera, alebo screenshot. Podrobnosti v `07-portfolio-analyza.md`.

### Otázka 10 — Paralelná analýza cez subagentov
`header: Agenti`, `multiSelect: false`

| Label | Description |
|---|---|
| Nie, rob to v jednom vlákne (odporúčam) | Prehľadnejšie, lacnejšie, vidíš každý krok. |
| Áno, spusti subagentov | Rýchlejšie pri 10+ akciách: každý agent rozoberie iný ticker paralelne. Spotrebuje výrazne viac kreditu. |

### Otázka 11 — Broker a dostupnosť
`header: Broker`, `multiSelect: false`

| Label | Description |
|---|---|
| Bežný EU broker (odporúčam) | XTB / Trading212 / Degiro a podobné — obmedzená ponuka menších US akcií, riešim dostupnosť. |
| Interactive Brokers alebo podobný | Prístup takmer kdekoľvek, vrátane menších burz. |
| Neviem / je mi to jedno | Nebudem filtrovať podľa dostupnosti, pri exotických tickeroch upozorním. |

---

## Ako spracovať odpovede

Zostav interné zadanie a vypíš ho používateľovi:

```
ZADANIE
Horizont:          3–5 rokov (+ 20 % nápadov na 1–2 roky)
Počet akcií:       10
Rizikový profil:   agresívny — cieľ 15–25 % p.a., akceptovaný prepad -50 %
Typ:               50 % turnaround / 30 % kvalitný rast / 20 % hodnotové
Trhy:              USA + Európa
Vylúčené:          tabak, zbrane
Kapitál:           mesačné DCA
Hĺbka:             plný report
Portfólio:         príde neskôr
Subagenti:         nie
```

Z tohto zadania odvoď:

| Vstup | Čo mení v analýze |
|---|---|
| Horizont | váhy 8 pilierov (`04-horizonty.md`), dĺžku prognózy, dôležitosť momenta |
| Počet akcií | veľkosť longlistu (3× počet) a dĺžku kariet |
| Rizikový profil | minimálnu trhovú kapitalizáciu, max prípustný dlh, limit na pred-ziskové firmy |
| Typ | pomer v shortliste + či zapnúť turnaround modul |
| Trhy | ktoré screenery a burzy použiť, menové riziko |
| Vylúčené | tvrdý filter pred skórovaním |
| Kapitál | tranže vstupu, veľkosti pozícií, či riešiť likviditu |
| Hĺbka | rozsah kariet a či púšťať oponenta |

### Tvrdé filtre podľa rizikového profilu

| | Konzervatívny | Vyvážený | Agresívny | Špekulatívny |
|---|---|---|---|---|
| Min. trhová kapitalizácia | 10 mld. | 2 mld. | 300 mil. | 50 mil. |
| Min. denný objem obchodov | 50 mil. | 10 mil. | 3 mil. | 1 mil. |
| Firmy bez zisku | nie | max 10 % zoznamu | max 30 % | bez limitu |
| Net debt / EBITDA max | 2,0× | 3,0× | 4,0× | bez limitu, ale flagni |
| Min. história na burze | 10 rokov | 5 rokov | 3 roky | 1 rok |
| Turnaroundy v zozname | 0 % | max 20 % | max 50 % | bez limitu |

(Kapitalizácia a objem v mene daného trhu; pri EUR/USD prepočítaj a uveď kurz.)
