---
name: start
description: Prvé spustenie pre nového používateľa – skontroluje Python, pripraví priečinky, vysvetlí, kde vytvoriť API kľúč Trading 212 a kam ho vložiť, stiahne dáta, otvorí prehľad a ukáže skilly. Použi, keď používateľ napíše „start“, „/start“, „ako začať“, „nastav mi to“, alebo keď vo vstupy/ nie sú žiadne dáta ani vyplnený kľúč.
---

# /start – prvé spustenie

Cieľ: aby nový používateľ (napr. kamarát, ktorý si stiahol projekt z GitHubu) mal za pár minút svoj prehľad
z Trading 212 a vedel, aké príkazy má k dispozícii. Píš po slovensky, krátko a po krokoch. Rob kroky za neho,
pýtaj sa len na to, čo musí urobiť on sám (kľúč v appke T212).

## Bezpečnosť – vždy

- **API kľúč a secret si NIKDY nepýtaj do chatu** a nikdy nevypisuj obsah `vstupy/t212_kluc.txt`.
  Používateľ ich vloží sám do súboru. Overuj len, či sú vyplnené (skript nižšie vypíše áno/nie).
- Kľúč ide len na `live.trading212.com` / `demo.trading212.com`. `vstupy/`, `vystup/`, `analyzy/` sú v `.gitignore`.
- Nikdy nič nekupuj ani nepredávaj. Obchody len cez `/nakup` a `/predaj` s potvrdením.

## Postup

1. **Python:** spusti `py --version` (ak nejde, `python --version`). Ak chýba, povedz: stiahni z
   https://www.python.org/downloads/ a pri inštalácii zaškrtni „Add python.exe to PATH“, potom reštartuj VS Code. Počkaj.
   Potom `py -m pip install --user --quiet openpyxl` (Excel výstup).
2. **Priečinky a vzory** (len ak chýbajú, existujúce neprepisuj):
   - `vstupy/t212_kluc.txt` ← `program/vzory/t212_kluc_vzor.txt`
   - `analyzy/profil_investora.md` ← `program/vzory/profil_investora_vzor.md`
   - `analyzy/watchlist.csv` ← `program/vzory/watchlist_vzor.csv`
   - `analyzy/rozhodnutia.md` ← `program/vzory/rozhodnutia_vzor.md`
3. **Kľúč – vysvetli používateľovi:**
   - T212 appka (alebo web) → **Nastavenia → API (Beta) → Vygenerovať kľúč**.
   - Oprávnenia **ZAPNI:** Account data, History, History - Dividends, History - Orders, History - Transactions, Portfolio.
   - **VYPNI:** Orders - Execute, Orders - Read, Pies - Read, Pies - Write, Metadata.
     (Orders - Execute a Orders - Read zapni len ak chce neskôr nakupovať cez `/nakup` – vždy s potvrdením.)
   - T212 ukáže **API key** a **API secret** (secret len raz – nech si ho skopíruje hneď).
   - Otvor mu súbor `vstupy/t212_kluc.txt` (napr. `code vstupy/t212_kluc.txt`) a povedz: vlož kľúč za `kluc=`,
     secret za `secret=`, ulož (Ctrl+S). Demo účet: `ucet=demo`.
   - Alternatíva bez kľúča: T212 → História → Exportovať → CSV po rokoch → súbory daj do `vstupy/`.
   - Potom sa spýtaj cez AskUserQuestion: „Vložil si kľúč do vstupy/t212_kluc.txt a uložil?“ (Áno / Radšej CSV / Pomôž mi).
4. **Over vyplnenie bez vypísania kľúča:**
   ```
   py -c "import sys; sys.path.insert(0,'program'); import t212_api as T; from pathlib import Path; c=T.nacitaj_kluc(Path('vstupy')); print('kluc vyplneny:', bool(c), '| secret:', bool(c and c['secret']), '| ucet:', 'demo' if c and c['demo'] else 'live')"
   ```
5. **Stiahni a spracuj:** `py program/portfolio.py --bez-otvorenia` (timeout aspoň 600000 ms). Prvé stiahnutie celej histórie
   trvá ~1–2 min na rok (limity T212). Chyby 401/403 = zlý kľúč alebo chýbajúce oprávnenie → povedz, ktoré zapnúť.
6. **Ukáž výsledok:** z výpisu povedz hodnotu portfólia, počet akcií, vklady, dividendy a predaje do 1 roka. Potom ho naveď:
   dvojklik na `AKTUALIZUJ.bat` = aktualizácia + panel v prehliadači (http://127.0.0.1:8212) s tlačidlom **⟳ Obnoviť dáta**;
   čierne okno nechať otvorené. Excel: `vystup/prehlad.xlsx`.
7. **Príkazy, ktoré môže písať do chatu:**

   | Príkaz | Čo robí |
   |---|---|
   | `/aktualizuj` | stiahne nové dáta a povie, čo sa zmenilo |
   | `/analyza` | rozhovor – čo kúpiť / orezať, uloží HTML report do `analyzy/` |
   | `/padle-anjely` | prepadnuté akcie s obratom (+100–200 % za 2–4 roky) |
   | `/rakety` | riskantné stávky (+200–300 % za 2 roky) s úprimnou šancou |
   | `/nakup`, `/predaj`, `/prikazy` | obchod cez API – vždy náhľad a potvrdenie; potrebuje Orders - Execute |

   Agenti: `skener-prilezitosti` (hľadá kandidátov), `investicny-analytik` (rozbor 1 akcie), `investicny-oponent`
   (hľadá chyby v téze) – spúšťajú sa len so súhlasom.
8. Na koniec ponúkni: „Chceš hneď prvú analýzu? Napíš /analyza.“ Analýzy sú výskum, nie investičné poradenstvo.
