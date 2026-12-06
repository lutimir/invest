---
name: aktualizuj
description: Aktualizuje prehľad portfólia – stiahne z Trading 212 najnovšie exporty a aktuálne pozície, prepočíta HTML a Excel a povie, čo sa zmenilo. Použi, keď používateľ napíše /aktualizuj, „aktualizuj“, „stiahni nové dáta“ alebo „ako na tom som“.
---

# /aktualizuj – najnovšie dáta z Trading 212

Robí to isté ako dvojklik na `AKTUALIZUJ.bat`, ale navyše zhrnie zmeny.

## Postup

1. Prečítaj posledný riadok `vystup/historia_hodnoty.csv` (ak existuje) – to je stav z minulej aktualizácie.
2. Spusti z koreňa projektu:
   ```
   py program/portfolio.py --bez-otvorenia
   ```
   - Stiahne nové exporty (ak posledný končí pred dneškom) a aktuálne pozície cez API, prepočíta všetko.
   - Prvé stiahnutie môže trvať niekoľko minút (limity T212: 1 žiadosť o export / 30 s, 1 kontrola / min). Daj `timeout` aspoň 600000 ms.
   - Ak chýba kľúč alebo API zlyhá, program pokračuje so súbormi vo `vstupy/` – povedz to používateľovi.
3. Spusti `py program/t212_obchod.py prikazy` – čakajúce príkazy (napr. zadané cez /nakup cez víkend).
4. Prečítaj nový posledný riadok `vystup/historia_hodnoty.csv` a výpis programu.
5. Prehľad: ak beží panel (`curl -s http://127.0.0.1:8212/api/ping` vráti `portfolio-panel`), stránka v prehliadači sama
   ponúkne „načítať nové dáta“ – nič neotváraj. Inak otvor `Start-Process vystup/prehlad.html` (PowerShell), ak používateľ
   nepovie inak. Panel (s tlačidlom Obnoviť dáta) spúšťa `AKTUALIZUJ.bat` / `py program/panel.py`.

## Čo napísať používateľovi (krátko, po slovensky)

- **Hodnota portfólia teraz** a zmena od minulej aktualizácie (EUR a %), nerealizovaný zisk, hotovosť.
- **Nové pohyby** od minula: nové nákupy/predaje/dividendy/vklady (z výpisu – počet záznamov v najnovšom exporte, prípadne
  porovnaj počet pohybov v `vystup/prehlad.html` → hlavička „X pohybov“).
- **Čakajúce príkazy** (id, akcia, počet) – ak nejaké sú.
- **Upozornenia** s „!“ z výpisu (nesúlad kusov, chýbajúci export…).
- Ak niektoré akcie čoskoro prekročia 1 rok držby (záložka Prehľad v HTML), spomeň najbližšie 1–3.
- Na konci jednou vetou: „Ak chceš rozbor, čo dokúpiť, napíš /analyza.“

Nevymýšľaj čísla – ber ich len z výpisu programu a zo súborov.
