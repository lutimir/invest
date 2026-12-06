# Portfólio z Trading 212 – prehľad, analýzy a skilly pre Claude

Lokálny nástroj v Pythone: z tvojich dát z **Trading 212** spraví prehľad v prehliadači (HTML panel) aj v Exceli –
ročný prehľad vkladov, nákupov a predajov, zisk metódou FIFO, **akcie predané skôr ako po 1 roku** (slovenský časový test),
**dividendy po rokoch**, aktuálnu hodnotu a nerealizovaný zisk. S **Claude Code** máš navyše skilly na analýzy
(`/analyza`, `/padle-anjely`, `/rakety`) a obchodovanie s potvrdením (`/nakup`, `/predaj`).

Všetko beží len na tvojom počítači. API kľúč ide iba do Trading 212. Tvoje dáta (`vstupy/`, `vystup/`, `analyzy/`)
sú v `.gitignore`.

## Rýchly štart (s Claude Code – odporúčané)

1. Stiahni projekt: zelené tlačidlo **Code → Download ZIP** (a rozbaľ), alebo `git clone https://github.com/lutimir/invest.git`.
2. Nainštaluj [Python](https://www.python.org/downloads/) – pri inštalácii zaškrtni **Add python.exe to PATH**.
3. Otvor priečinok vo **VS Code** s rozšírením **Claude Code** a do chatu napíš:

   ```
   start
   ```

   Claude skontroluje Python, povie ti, kde v Trading 212 vytvoriť API kľúč a do ktorého súboru ho vložiť,
   stiahne celú históriu, otvorí prehľad a ukáže všetky príkazy.

## Bez Claude

1. Dvojklik na `AKTUALIZUJ.bat` – pri prvom spustení vytvorí súbor `vstupy\t212_kluc.txt`.
2. Do neho vlož API kľúč a secret (návod a potrebné oprávnenia sú priamo v súbore) – alebo daj do `vstupy\` CSV exporty z T212.
3. Znova dvojklik na `AKTUALIZUJ.bat` → otvorí sa panel na `http://127.0.0.1:8212`. Podrobnosti v [NAVOD.txt](NAVOD.txt).

## Príkazy pre Claude

| Príkaz | Čo robí |
|---|---|
| `start` | prvé nastavenie – kľúč, stiahnutie dát, prehľad |
| `/aktualizuj` | stiahne najnovšie dáta a povie, čo sa zmenilo |
| `/analyza` | rozhovor o portfóliu, čo kúpiť / orezať; report v HTML do `analyzy/` |
| `/padle-anjely` | prepadnuté kvalitné firmy, ktoré sa začínajú otáčať |
| `/rakety` | vysoko rizikové stávky s úprimnou pravdepodobnosťou |
| `/nakup`, `/predaj`, `/prikazy` | príkazy cez T212 API – vždy náhľad + potvrdenie, poistka 100 € |

## Bezpečnosť

- `vstupy/t212_kluc.txt` nikomu neposielaj a nevkladaj kľúč do chatu – kto má kľúč, vidí tvoj účet.
- Na samotný prehľad stačí kľúč **bez** oprávnenia *Orders - Execute*. Zapni ho len, ak chceš obchodovať cez `/nakup`.
- Panel počúva len na `127.0.0.1` a sprístupní iba `vystup/` a `analyzy/`.

## Upozornenie

Výpočty sú orientačné (FIFO, 1-ročný test podľa dátumu nákupu) – nie je to daňové poradenstvo.
Analýzy sú investičný výskum, nie investičné poradenstvo. Pri akciách môžeš prísť o vložený kapitál.
