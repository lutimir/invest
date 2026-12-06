---
name: rakety
description: Hľadá vysoko rizikové akcie s asymetrickým potenciálom (bull scenár +200–300 % za 2 roky) s úprimnými pravdepodobnosťami, veľkosťou pozícií a invalidáciou; report do HTML. Použi pri /rakety, „čo môže urobiť 300 %“, „špekulácie“, „moonshot“, „asymetrické stávky“.
---

# /rakety – asymetrické stávky (vysoké riziko)

Cieľ: nájsť 3–5 akcií, kde **bull scenár** môže priniesť +200–300 % do 2 rokov, a povedať úprimne, aká je šanca
a koľko sa dá stratiť. Metodika a anti-halucinačné pravidlá zo skillu **investicna-analyza**
(`.claude/skills/investicna-analyza/`), horizont 1–2 roky (`04-horizonty.md`).

## Pravidlá, ktoré sa nevyjednávajú

- Na začiatku reportu aj v chate: realisticky väčšina takýchto stávok skončí v strate; +300 % je bull scenár s typickou
  pravdepodobnosťou 10–20 %, nie očakávanie. Bear scenár býva −60 až −100 %.
- **Max 1–1,5 % portfólia na jednu raketu, spolu max 10–15 %** (alebo čo je v profile). Prepočítaj na EUR podľa
  aktuálnej hodnoty z `vstupy/t212_stav.json`.
- Zoradenie podľa **očakávanej hodnoty** (pravdepodobnosťou vážený výnos), nie podľa bull scenára.
- Červené vlajky z `08-rizika-a-pravidla.md` (runway pod 12 mesiacov, reverzný split, pump & dump, dilúcia nad 30 %…)
  = vyradiť bez ohľadu na príbeh.
- Musí byť konkrétny, datovaný katalyzátor (schválenie, výsledky, spustenie produktu, prvý ziskový kvartál…).

## Postup

1. Prečítaj `analyzy/profil_investora.md` (koľko chce do špekulácií, čo má rád) a aktuálne pozície – nezvyšuj tému,
   v ktorej je už koncentrovaný (napr. krypto), a ak už drží rakety v strate, najprv ich otestuj „kúpil by som ju dnes?“.
2. Ak treba, spýtaj sa (AskUserQuestion): koľko % portfólia na rakety, témy (AI, biotech, energia, krypto, space…), počet.
3. Longlist z tematických vyhľadávaní a screenerov (malé a stredné firmy, rýchly rast tržieb, blízko zlomu do zisku),
   prípadne agent `skener-prilezitosti` so súhlasom.
4. Ku každej: téza v 3 vetách, čo sa musí stať pre +300 %, kľúčové čísla so zdrojom a dátumom, runway/dlh, katalyzátory
   s dátumom, scenáre bear/base/bull s pravdepodobnosťami a výnosom, invalidácia, veľkosť v % a EUR, príkaz `/nakup TICKER X €`.
4b. **Odporúčané rakety vždy prvé** (v chate aj v reporte, hneď po upozornení): tabuľka
   `# | Akcia (ticker) | Prečo môže buchnúť (2–3 dôvody s číslami a dátumom katalyzátora) | Bull +X % (šanca Y %) | Bear −Z % | Kedy priznať omyl | Koľko (% a €) | Príkaz`.
   Až potom karty a vyradené.
5. Uloženie ako v `/analyza` bod 5: `analyzy/podklady/RRRR-MM-DD-rakety.md` → `py program/analyza_html.py …` → otvoriť →
   watchlist → dopísať do profilu.

Nikdy nekupuj sám – obchod zadá používateľ cez `/nakup` s potvrdením.
