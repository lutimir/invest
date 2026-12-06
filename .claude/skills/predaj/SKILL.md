---
name: predaj
description: Zadá predajný príkaz na Trading 212 cez API – s náhľadom, kontrolou 1-ročného daňového testu a výslovným potvrdením. Spúšťa sa len príkazom /predaj (napr. „/predaj target všetko“, „/predaj COIN 100 €“).
disable-model-invocation: true
---

# /predaj – predaj akcie cez Trading 212 API

Ide o **reálne peniaze**. Spúšťa sa len vtedy, keď používateľ sám napíše /predaj.

## Postup

1. Z argumentov: akcia, a buď „všetko“, počet kusov, alebo suma v EUR; voliteľne limitná cena.
2. Náhľad:
   ```
   py program/t212_obchod.py predaj <akcia> --vsetko        # alebo --ks <počet> / --eur <suma>, voliteľne --limit <cena>
   ```
   Kusy v „pies“ sa cez API predať nedajú – program predá len voľné kusy a povie koľko je v pie.
3. **Daňová kontrola (1-ročný test, SR)** – z `vystup/prehlad.html` (JSON za `const D =`, pole `nakupy` pre danú akciu,
   stav ≠ „predané“) zisti, ktoré kusy sú držané menej ako rok a kedy prekročia 1 rok (`rok_od`), a či sú v zisku.
   Ak je predaj v zisku a niektoré kusy prekročia 1 rok do 60 dní, výslovne to povedz (dátum a odhad zisku), ako upozornenie –
   nie daňové poradenstvo. Nikdy neodporúčaj držať zlomenú tézu len kvôli dani.
4. **Potvrdenie cez AskUserQuestion – vždy.** Uveď: LIVE/DEMO, akciu, počet kusov (a koľko ostane v pie), odhad v EUR,
   typ príkazu, otvorenie burzy (víkend → vykoná sa pri otvorení), daňovú poznámku. Možnosti: „Áno, odoslať“ / „Zmeniť“ / „Zrušiť“.
5. Až po „Áno“: rovnaký príkaz s `--potvrdit`. Pri chybe spojenia neopakuj naslepo – najprv `py program/t212_obchod.py prikazy`.
6. Výsledok (id, stav), pripomenúť `/prikazy` na zrušenie a `obchody/dennik_obchodov.csv`; ponúkni zápis do `analyzy/rozhodnutia.md`.

Nikdy nepredávaj z vlastnej iniciatívy ani na základe analýzy bez /predaj a potvrdenia.
