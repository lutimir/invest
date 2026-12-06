---
name: padle-anjely
description: Hľadá AKTUÁLNYCH „padlých anjelov“ – kvalitné firmy po prepade 40–80 %, ktoré už ukazujú dôkaz obratu a majú potenciál vrátiť sa hore o +100–200 % za 2–4 roky; dostupné na Trading 212. Odporúčané akcie dá na začiatok aj s dôvodmi, prečo môžu rásť; report do HTML. Použi pri /padle-anjely, „prepadnuté akcie“, „fallen angels“, „turnaround“, „čo môže buchnúť“.
---

# /padle-anjely – prepadnuté akcie, ktoré sa môžu vrátiť hore

Metodika: modul `05-turnaround-padnute-akcie.md` zo skillu **investicna-analyza**
(`.claude/skills/investicna-analyza/`) – **všetkých 7 brán musí prejsť**. Platia všetky anti-halucinačné
pravidlá: všetky čísla stiahnuté **teraz** (WebSearch/WebFetch), so zdrojom a dátumom, nič z pamäte.

## Cieľ

Nájsť firmy, ktoré dnes stoja 40–80 % pod maximom, ale biznis sa už otáča – a ak sa obrat dotiahne, akcia sa môže vrátiť
k predchádzajúcim cenám (**+100–200 %** za 2–4 roky). Úprimne: väčšina prepadnutých akcií sa neotočí; preto platí 7 brán,
malé pozície a invalidácia.

## Postup

1. Prečítaj `analyzy/profil_investora.md` a `vstupy/t212_stav.json` (čo už vlastní – nenavrhuj duplicitu, ale vlastnené
   prepadnuté akcie otestuj tiež: „kúpil by som ju dnes?“).
2. Spýtaj sa (AskUserQuestion, max 3 otázky, ak nie sú v profile): koľko nápadov (3 / 5 / 8), koľko peňazí, sektory vylúčiť?
3. **Longlist 15–25 aktuálnych kandidátov**: prepad 40–80 % od 52-týždňového (alebo 3-ročného) maxima, kapitalizácia nad
   300 mil. USD, objem nad 3 mil. USD denne. Zdroje: stockanalysis/finviz screener, WebSearch „stocks down 50% from high
   turnaround <mesiac rok>“, „fallen angel stocks <rok>“; so súhlasom agent `skener-prilezitosti`.
4. Brány: (1) príčina prepadu – cyklická/opraviteľná ÁNO, štrukturálny úpadok NIE; (2) dôkaz obratu v číslach aspoň
   2 kvartály (marže, FCF, rast sa vracia); (3) rozvaha prežije 24 mesiacov; (4) test value trapu; (5) datovaný katalyzátor;
   (6) prestala padať (cena nad 200 DMA alebo báza 3+ mesiace – nechytaj padajúci nôž); (7) vyčíslený potenciál.
5. Ku každej, čo prešla: skóre 8 pilierov, scenáre bear/base/bull s pravdepodobnosťami, **potenciál k predchádzajúcemu
   maximu** (cena teraz vs. 52t/3r maximum), invalidácia, veľkosť (vysoká konvikcia 3 %, stredná 2 %, nízka 1 %), vstup
   v 3 tranžiach viazaných na potvrdenie (výsledky, prienik nad 200 DMA).

## Výstup – ODPORÚČANÉ AKCIE VŽDY PRVÉ

V chate aj v reporte hneď na začiatku:

| # | Akcia (ticker) | Cena / od maxima | Prečo môže rásť | Potenciál base / bull (k maximu) | Šanca bull | Hlavné riziko | Kedy priznať omyl | Koľko | Príkaz |
|---|---|---|---|---|---|---|---|---|---|

- „Prečo môže rásť“ = 2–3 konkrétne dôvody s číslami: čo sa pokazilo a čo sa už zlepšuje (napr. „marža stúpla z 8 % na 13 %
  za 2 kvartály“), katalyzátor s dátumom, ocenenie vs. história.
- Potom: watchlist (prepadnuté, ale bez dôkazu obratu – čo musí nastať), vyradené s jednou vetou prečo, a až potom karty.
- Ak prešlo menej akcií, než chcel, napíš to a nedopĺňaj zoznam slabšími.
- Nikdy nekupuj sám – len navrhni príkaz `/nakup TICKER X €`.

Uloženie: `analyzy/podklady/RRRR-MM-DD-padle-anjely.md` (prvý riadok `# Názov — dátum`, druhý `<!-- popis: … -->`) →
`py program/analyza_html.py analyzy/podklady/<subor>.md` → otvoriť HTML → aktualizovať `analyzy/watchlist.csv` →
dopísať do `analyzy/profil_investora.md`, ktoré nápady ho zaujali.
