---
name: nakup
description: Zadá nákupný príkaz na Trading 212 cez API – vždy najprv náhľad a výslovné potvrdenie používateľa. Spúšťa sa len príkazom /nakup (napr. „/nakup target 1 €“, „/nakup ONON 0,5 ks limit 30“).
disable-model-invocation: true
---

# /nakup – nákup akcie cez Trading 212 API

Ide o **reálne peniaze**. Tento skill sa spúšťa len vtedy, keď používateľ sám napíše /nakup.

## Postup

1. Z argumentov zisti: akciu (ticker alebo názov), sumu v EUR **alebo** počet kusov, voliteľne limitnú cenu (v mene akcie).
   Ak niečo chýba, spýtaj sa (AskUserQuestion). Bez sumy/počtu nič nerob.
2. Náhľad (nič sa neodošle):
   ```
   py program/t212_obchod.py kup <akcia> --eur <suma>          # alebo --ks <počet>, voliteľne --limit <cena>
   ```
   - Pri akcii, ktorú nevlastní, API nevie cenu → treba `--ks` (alebo limitný príkaz). Ak používateľ dal len sumu,
     dohľadaj aktuálnu cenu cez WebSearch/stockanalysis (so zdrojom a časom), prepočítaj na kusy (max 4 desatinné miesta)
     a povedz, že ide o odhad.
   - Poistka: nad 100 € program odmietne – ak používateľ chce viac, pridaj `--max-eur <suma>` len po jeho potvrdení sumy.
3. **Potvrdenie cez AskUserQuestion – vždy, pri každom príkaze zvlášť.** V otázke uveď: LIVE/DEMO účet, akciu a ticker,
   počet kusov, odhad v EUR, typ (trhový/limitný), či je burza otvorená (víkend/noc → T212 príkaz zaradí a vykoná pri otvorení
   za vtedajšiu cenu), a že trhový príkaz môže mať sklz ceny. Možnosti: „Áno, odoslať“ / „Zmeniť“ / „Zrušiť“.
4. Až po „Áno“: rovnaký príkaz s `--potvrdit`. **Nikdy neopakuj odoslanie pri chybe spojenia** (API nie je idempotentné –
   hrozí dvojitý nákup); najprv over `py program/t212_obchod.py prikazy`.
5. Výsledok: id príkazu, stav. Ak T212 odmietol, vysvetli prečo (minimum ~1 €, max 4 desatinné miesta, chýbajúce
   oprávnenie Orders - Execute…) a ponúkni opravu – nová oprava = nové potvrdenie.
6. Pripomeň: príkaz sa dá zrušiť cez `/prikazy` kým sa nevykoná; záznam je v `obchody/dennik_obchodov.csv`.
   Ponúkni zapísať dôvod nákupu do `analyzy/rozhodnutia.md`.

## Nikdy

- nekupuj z vlastnej iniciatívy, na základe analýzy, ani „aby to bolo rýchlejšie“ bez potvrdenia,
- neodosielaj viac príkazov jedným potvrdením, pokiaľ v otázke nie sú všetky vypísané,
- nemeň kľúč ani oprávnenia v `vstupy/t212_kluc.txt`.
