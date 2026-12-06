---
name: prikazy
description: Ukáže čakajúce príkazy na Trading 212 a na požiadanie ich zruší (so súhlasom). Spúšťa sa príkazom /prikazy (napr. „/prikazy“, „/prikazy zrus 123456789“).
disable-model-invocation: true
---

# /prikazy – čakajúce príkazy a ich zrušenie

1. Zobraz čakajúce príkazy: `py program/t212_obchod.py prikazy` a vypíš ich ako tabuľku
   (id, nákup/predaj, akcia, kusy, typ, limit, od kedy). Doplň z `obchody/dennik_obchodov.csv`, ktoré boli zadané cez /nakup alebo /predaj.
2. Ak chce používateľ zrušiť príkaz: over id v zozname, **potvrď cez AskUserQuestion** („Zrušiť príkaz <id>: <popis>?“),
   potom `py program/t212_obchod.py zrus <id> --potvrdit`. Zrušenie nie je zaručené, ak sa príkaz práve vykonáva –
   po pár sekundách skontroluj zoznam znova.
3. Príkazy, ktoré dlho visia (napr. predaj staršej akcie, ktorá sa neobchoduje), spomeň zvlášť – môžu byť na delistovanom
   alebo pozastavenom titule.
