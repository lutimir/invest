"""
Automatické sťahovanie CSV exportov z Trading 212 cez oficiálne API (beta).

Kľúč sa číta zo súboru `t212_kluc.txt` v priečinku človeka (vstupy/ alebo vstupy/<Meno>/):
    kluc=...        (API Key)
    secret=...      (API Secret)
    ucet=live       (alebo demo)

Postup podľa dokumentácie T212 (docs.trading212.com, sekcia Historical events):
  POST /api/v0/equity/history/exports  -> reportId      (limit 1 požiadavka / 30 s)
  GET  /api/v0/equity/history/exports  -> zoznam reportov so stavom a downloadLink (limit 1 / 60 s)
  Keď je stav "Finished", CSV sa stiahne z downloadLink.
Kľúč sa nikam neukladá ani nevypisuje; posiela sa len na live/demo.trading212.com.
"""
from __future__ import annotations

import base64
import json
import re
import time
import urllib.error
import urllib.request
from datetime import date, datetime, timezone
from pathlib import Path

LIVE = "https://live.trading212.com"
DEMO = "https://demo.trading212.com"
CESTA = "/api/v0/equity/history/exports"
UA = "portfolio-prehlad/1.0"
CAKANIE_POST = 31      # s medzi žiadosťami o export
CAKANIE_GET = 61       # s medzi kontrolami stavu
CAKANIE_PRVE = 10      # s pred prvou kontrolou
MAX_CAKANIE = 20 * 60  # s – dlhšie nečakáme
MAX_ROKOV = 12         # pri prvom stiahnutí ísť najviac toľko rokov dozadu
SUBOR_KLUCA = "t212_kluc.txt"
FROM_TO = re.compile(r"from_(\d{4}-\d{2}-\d{2})_to_(\d{4}-\d{2}-\d{2})")


class ApiChyba(Exception):
    pass


def nacitaj_kluc(priecinok: Path) -> dict | None:
    p = priecinok / SUBOR_KLUCA
    if not p.exists():
        return None
    cfg = {}
    for riadok in p.read_text(encoding="utf-8-sig").splitlines():
        riadok = riadok.strip()
        if not riadok or riadok.startswith("#") or "=" not in riadok:
            continue
        k, v = riadok.split("=", 1)
        cfg[k.strip().lower()] = v.strip().strip("\"'")
    kluc = cfg.get("kluc") or cfg.get("api_key") or cfg.get("key")
    if not kluc:
        return None
    return {"kluc": kluc, "secret": cfg.get("secret") or cfg.get("api_secret") or "",
            "demo": cfg.get("ucet", "live").lower() == "demo"}


class T212:
    def __init__(self, kluc: str, secret: str, demo: bool = False):
        self.base = DEMO if demo else LIVE
        self.auth = "Basic " + base64.b64encode(f"{kluc}:{secret}".encode()).decode() if secret else kluc

    def _volaj(self, metoda: str, telo: dict | None = None, cesta: str = CESTA):
        data = json.dumps(telo).encode() if telo is not None else None
        for _ in range(8):
            req = urllib.request.Request(self.base + cesta, data=data, method=metoda, headers={
                "Authorization": self.auth, "Content-Type": "application/json",
                "Accept": "application/json", "User-Agent": UA})
            try:
                with urllib.request.urlopen(req, timeout=60) as r:
                    txt = r.read().decode("utf-8")
                    return json.loads(txt) if txt.strip() else None
            except urllib.error.HTTPError as e:
                if e.code == 429:
                    reset = e.headers.get("x-ratelimit-reset", "")
                    cakaj = int(reset) - int(time.time()) + 1 if reset.isdigit() else CAKANIE_POST
                    time.sleep(min(max(cakaj, 3), 90))
                    continue
                if e.code == 401:
                    raise ApiChyba("T212 odmietol kľúč (401). Skontroluj kluc a secret v t212_kluc.txt.")
                if e.code == 403:
                    detail = e.read()[:200].decode("utf-8", "replace")
                    raise ApiChyba(f"Kľúč nemá potrebné oprávnenie (403: {detail}). Pri API kľúči v T212 povoľ "
                                   "Account data, History (všetky), Portfolio a Metadata.")
                raise ApiChyba(f"T212 API vrátilo chybu {e.code}: {e.read()[:200].decode('utf-8', 'replace')}")
            except urllib.error.URLError as e:
                raise ApiChyba(f"Nepodarilo sa spojiť s Trading 212 ({e.reason}).")
        raise ApiChyba("T212 API stále hlási príliš veľa požiadaviek (429), skús neskôr.")

    def poziadaj(self, od: date, do: date) -> int:
        teraz = datetime.now(timezone.utc)
        koniec = min(datetime(do.year, do.month, do.day, 23, 59, 59, tzinfo=timezone.utc), teraz)
        r = self._volaj("POST", {
            "dataIncluded": {"includeDividends": True, "includeInterest": True,
                             "includeOrders": True, "includeTransactions": True},
            "timeFrom": f"{od.isoformat()}T00:00:00Z",
            "timeTo": koniec.strftime("%Y-%m-%dT%H:%M:%SZ"),
        })
        rid = r.get("reportId") if isinstance(r, dict) else r
        if rid is None:
            raise ApiChyba(f"T212 nevrátil číslo reportu: {r!r}")
        return int(rid)

    def zoznam(self) -> list[dict]:
        r = self._volaj("GET")
        if isinstance(r, dict):
            r = r.get("items") or r.get("reports") or []
        return r or []

    def stav(self) -> dict:
        """Aktuálny stav účtu: hotovosť, hodnota investícií a otvorené pozície (len čítanie)."""
        suhrn = self._volaj("GET", cesta="/api/v0/equity/account/summary")
        time.sleep(1.2)
        pozicie = self._volaj("GET", cesta="/api/v0/equity/positions")
        if isinstance(pozicie, dict):
            pozicie = pozicie.get("items") or pozicie.get("positions") or []
        return {"cas": datetime.now(timezone.utc).isoformat(timespec="seconds"), "suhrn": suhrn, "pozicie": pozicie or []}


def _stiahni_subor(url: str, ciel: Path):
    req = urllib.request.Request(url, headers={"User-Agent": UA})  # odkaz je podpísaný, kľúč sa neposiela
    with urllib.request.urlopen(req, timeout=120) as r:
        data = r.read()
    ciel.write_bytes(data)  # prázdny súbor = v danom období žiadne pohyby (T212 vtedy nepošle ani hlavičku)


def _pokrytie(priecinok: Path) -> list[tuple[date, date, Path]]:
    out = []
    for f in priecinok.rglob("*.csv"):
        m = FROM_TO.search(f.name)
        if m:
            out.append((date.fromisoformat(m[1]), date.fromisoformat(m[2]), f))
    return out


def _pocet_riadkov(subor: Path) -> int:
    return max(0, len([r for r in subor.read_text(encoding="utf-8-sig", errors="replace").splitlines() if r.strip()]) - 1)


def _stiahni_obdobia(api: T212, obdobia: list[tuple[date, date]], priecinok: Path, log) -> list[Path]:
    ziadosti = {}
    for i, (od, do) in enumerate(obdobia):
        if i:
            time.sleep(CAKANIE_POST)
        rid = api.poziadaj(od, do)
        ziadosti[rid] = (od, do)
        log(f"    požiadal som o export {od:%d.%m.%Y} – {do:%d.%m.%Y} (report {rid})")
    hotove, start = [], time.time()
    time.sleep(CAKANIE_PRVE)
    while ziadosti:
        if time.time() - start > MAX_CAKANIE:
            raise ApiChyba("T212 export nepripravil ani po 20 minútach – skús to neskôr.")
        for rep in api.zoznam():
            rid = rep.get("reportId")
            if rid not in ziadosti:
                continue
            stav = str(rep.get("status", ""))
            if stav == "Finished" and rep.get("downloadLink"):
                od, do = ziadosti.pop(rid)
                ciel = priecinok / f"from_{od.isoformat()}_to_{do.isoformat()}_api.csv"
                _stiahni_subor(rep["downloadLink"], ciel)
                hotove.append(ciel)
                log(f"    stiahnuté: {ciel.name}")
            elif stav in ("Failed", "Canceled"):
                od, do = ziadosti.pop(rid)
                raise ApiChyba(f"T212 export {od} – {do} skončil stavom {stav}.")
        if ziadosti:
            log(f"    čakám, kým T212 pripraví export ({len(ziadosti)})…")
            time.sleep(CAKANIE_GET)
    return hotove


def _uprac(priecinok: Path, nove: list[Path], log):
    """Zmaže staršie súbory, ktoré sme sami stiahli (*_api.csv) a nový export ich celé pokrýva."""
    pok = _pokrytie(priecinok)
    for od_n, do_n, fn in [p for p in pok if p[2] in nove]:
        for od, do, f in pok:
            if f not in nove and f.name.endswith("_api.csv") and od_n <= od and do <= do_n:
                f.unlink(missing_ok=True)
                log(f"    starší export {f.name} nahradil nový – zmazaný")


def stiahni_nove(priecinok: Path, dnes: date, log=print, cfg: dict | None = None) -> list[Path]:
    """Ak je v priečinku t212_kluc.txt, stiahne chýbajúce/aktuálne exporty. Vráti zoznam nových súborov."""
    cfg = cfg or nacitaj_kluc(priecinok)
    if not cfg:
        return []
    api = T212(cfg["kluc"], cfg["secret"], cfg["demo"])
    pok = _pokrytie(priecinok)
    meno = priecinok.name
    try:
        if pok:
            posledny = max(do for _, do, _ in pok)
            if posledny >= dnes:
                log(f"  [{meno}] T212: exporty sú aktuálne (do {posledny:%d.%m.%Y}).")
                return []
            prvy_rok = posledny.year if posledny < date(posledny.year, 12, 31) else posledny.year + 1
            obdobia = [(date(y, 1, 1), min(date(y, 12, 31), dnes)) for y in range(prvy_rok, dnes.year + 1)]
            log(f"  [{meno}] T212: sťahujem nové dáta (posledný export končil {posledny:%d.%m.%Y}) – môže to trvať pár minút…")
            nove = _stiahni_obdobia(api, obdobia, priecinok, log)
        else:
            log(f"  [{meno}] T212: prvé stiahnutie celej histórie po rokoch – môže to trvať aj 10+ minút…")
            nove = []
            for y in range(dnes.year, dnes.year - MAX_ROKOV, -1):
                if nove:
                    time.sleep(CAKANIE_POST)
                f = _stiahni_obdobia(api, [(date(y, 1, 1), min(date(y, 12, 31), dnes))], priecinok, log)
                if f and _pocet_riadkov(f[0]) == 0 and y < dnes.year:
                    f[0].unlink(missing_ok=True)
                    log(f"    rok {y} je prázdny – staršie roky už nesťahujem")
                    break
                nove += f
        _uprac(priecinok, nove, log)
        return nove
    except ApiChyba as e:
        log(f"  [{meno}] ! Sťahovanie z T212 sa nepodarilo: {e}")
        log("    Pokračujem so súbormi, ktoré už sú vo vstupoch.")
        return []


SUBOR_STAVU = "t212_stav.json"


def stiahni_stav(priecinok: Path, log=print) -> dict | None:
    """Uloží aktuálne pozície a hotovosť do t212_stav.json (ak je v priečinku kľúč)."""
    cfg = nacitaj_kluc(priecinok)
    if not cfg:
        return None
    try:
        data = T212(cfg["kluc"], cfg["secret"], cfg["demo"]).stav()
    except ApiChyba as e:
        log(f"  [{priecinok.name}] ! Aktuálne pozície z T212 sa nepodarilo načítať: {e}")
        return None
    if isinstance(data.get("suhrn"), dict):
        data["suhrn"].pop("id", None)  # číslo účtu netreba ukladať
    (priecinok / SUBOR_STAVU).write_text(json.dumps(data, ensure_ascii=False, indent=1), encoding="utf-8")
    log(f"  [{priecinok.name}] T212: načítané aktuálne pozície ({len(data['pozicie'])}) a stav účtu.")
    return data
