#!/usr/bin/env python3
"""
Portfólio – automatický prehľad investícií z Trading 212.

POUŽITIE
  1. Do priečinka `vstupy/` daj CSV exporty z Trading 212 (Menu -> História -> Exportovať),
     ideálne po rokoch – ALEBO do `vstupy/t212_kluc.txt` zapíš API kľúč a exporty sa stiahnu samé.
     Ak sa exporty prekrývajú, novší (väčší) nahradí starší; čiastočné prekrytie sa zlúči bez duplikátov.
  2. Dvojklik na AKTUALIZUJ.bat (alebo `py program/portfolio.py`).
  3. Výsledok: vystup/prehlad.html (prehľad v prehliadači) a vystup/prehlad.xlsx (Excel).

VIAC ĽUDÍ
  Každý podpriečinok vo `vstupy/` je samostatný človek: vstupy/Kamos/*.csv -> vystup/Kamos/prehlad.html

ĎALŠIE (nepovinné)
  * HTML z histórie T212 (.txt/.html) – použije sa len pre obdobie, ktoré nepokrýva CSV.
  * Ručné záznamy (iný broker, opravy): CSV s hlavičkou `datum;typ;broker;nazov;pocet;suma_eur;poznamka`
    (vzor: program/manualne_vzor.csv) – stačí ho dať do vstupov.
  * program/aliasy.csv – zjednotenie názvov / kategórie.
Potrebuje len Python 3.10+ (openpyxl voliteľne – bez neho sa nevytvorí .xlsx).
"""
from __future__ import annotations

import argparse
import csv
import io
import json
import os
import re
import sys
import unicodedata
import webbrowser
from collections import Counter, defaultdict
from dataclasses import dataclass, field
from datetime import date, datetime, time, timedelta
from html.parser import HTMLParser
from pathlib import Path

PROGRAM = Path(__file__).resolve().parent
ROOT = PROGRAM.parent
VSTUPY = ROOT / "vstupy"
VYSTUP = ROOT / "vystup"
SABLONA = PROGRAM / "sablona.html"
ALIASY = PROGRAM / "aliasy.csv"
SUBOR_KLUCA = "t212_kluc.txt"

T212 = "Trading 212"
TYPY = ("nakup", "predaj", "vklad", "vyber", "bonus", "dividenda", "urok", "darcek", "korpakcia",
        "poplatok", "split", "ine")
NAKUPNE = ("nakup", "darcek", "korpakcia")
EPS = 1e-9

# ============================================================================
# Pomocné funkcie
# ============================================================================


def cislo(s) -> float | None:
    """'−1 234,56 €' / '+⁠0⁠,⁠32' / '12.5' / '2.500E-7' -> float."""
    if s is None:
        return None
    if isinstance(s, (int, float)):
        return float(s)
    t = str(s)
    for ch in ("⁠", "​", "\xa0", " ", " ", "€", "$", "£", "EUR", "USD"):
        t = t.replace(ch, "")
    t = t.replace("−", "-").strip()
    if t in ("", "-", "+"):
        return None
    if re.fullmatch(r"[-+]?\d+(\.\d+)?[eE][-+]?\d+", t):
        return float(t)
    if "," in t and "." in t:
        if t.rfind(",") > t.rfind("."):
            t = t.replace(".", "").replace(",", ".")
        else:
            t = t.replace(",", "")
    elif "," in t:
        t = t.replace(",", ".")
    try:
        return float(t)
    except ValueError:
        return None


def kluc(nazov: str) -> str:
    t = unicodedata.normalize("NFKD", nazov or "").encode("ascii", "ignore").decode().lower()
    return re.sub(r"\s+", " ", t).strip()


def pekny(nazov: str) -> str:
    return re.sub(r"\s+", " ", (nazov or "").replace("⁠", "")).strip()


def pridaj_rok(d: date) -> date:
    try:
        return d.replace(year=d.year + 1)
    except ValueError:
        return d.replace(year=d.year + 1, day=28)


def koniec_mesiaca(d: date) -> date:
    return date(d.year + (d.month == 12), d.month % 12 + 1, 1) - timedelta(days=1)


def utc_na_lokal(dt: datetime) -> datetime:
    """UTC -> stredoeurópsky čas (SK/CZ) vrátane letného času."""
    def posledna_nedela(mes):
        d = date(dt.year, mes, 31)
        return d - timedelta(days=(d.weekday() + 1) % 7)
    leto_od = datetime.combine(posledna_nedela(3), time(1))
    leto_do = datetime.combine(posledna_nedela(10), time(1))
    return dt + timedelta(hours=2 if leto_od <= dt < leto_do else 1)


def cas_parse(s: str, utc: bool) -> datetime | None:
    m = re.match(r"^(\d{4})-(\d{2})-(\d{2})[ T](\d{2}):(\d{2})(?::(\d{2}))?", (s or "").strip())
    if not m:
        return None
    dt = datetime(*(int(x or 0) for x in m.groups()))
    if utc or s.strip().endswith(("+00:00", "Z")):
        dt = utc_na_lokal(dt)
    return dt


def datum_parse(s: str) -> tuple[date | None, str | None]:
    s = (s or "").strip()
    if not s:
        return None, None
    try:
        m = re.match(r"^(\d{4})-(\d{1,2})-(\d{1,2})", s)
        if m:
            return date(int(m[1]), int(m[2]), int(m[3])), "den"
        m = re.match(r"^(\d{1,2})\.\s*(\d{1,2})\.\s*(\d{4})", s)
        if m:
            return date(int(m[3]), int(m[2]), int(m[1])), "den"
        m = re.match(r"^(\d{1,2})/(\d{1,2})/(\d{4})", s)
        if m:
            return date(int(m[3]), int(m[2]), int(m[1])), "den"
        m = re.match(r"^(\d{4})-(\d{1,2})$", s)
        if m:
            return date(int(m[1]), int(m[2]), 15), "mesiac"
        m = re.match(r"^(\d{1,2})[./](\d{4})$", s)
        if m:
            return date(int(m[2]), int(m[1]), 15), "mesiac"
        m = re.match(r"^(\d{4})$", s)
        if m:
            return date(int(m[1]), 12, 31), "rok"
    except ValueError:
        pass
    return None, None


def typ_z_textu(*texty: str) -> str | None:
    for t in texty:
        k = kluc(t or "")
        if not k:
            continue
        if "divid" in k:
            return "dividenda"
        if "kupen" in k or "nakup" in k or "buy" in k:
            return "nakup"
        if "predan" in k or "predaj" in k or "sell" in k:
            return "predaj"
        if "vklad" in k or "deposit" in k:
            return "vklad"
        if "vyber" in k or "withdraw" in k:
            return "vyber"
        if "urok" in k or "interest" in k:
            return "urok"
        if "darcek" in k or "free share" in k or "zadarmo" in k:
            return "darcek"
        if "bonus" in k:
            return "bonus"
        if "poplat" in k or "fee" in k:
            return "poplatok"
        if "split" in k:
            return "split"
    return None


def citaj_text(path: Path) -> str:
    raw = path.read_bytes()
    for enc in ("utf-8-sig", "cp1250", "latin-1"):
        try:
            return raw.decode(enc)
        except UnicodeDecodeError:
            continue
    return raw.decode("utf-8", errors="replace")


def citaj_csv(text: str) -> list[list[str]]:
    prvy = text.splitlines()[0] if text.strip() else ""
    delim = ";" if prvy.count(";") > prvy.count(",") else ","
    return list(csv.reader(io.StringIO(text), delimiter=delim))


# ============================================================================
# Dátový model
# ============================================================================


@dataclass
class Tx:
    datum: date
    typ: str
    broker: str = T212
    nazov: str = ""
    pocet: float | None = None
    suma: float | None = None        # obchody/vklady: kladná; dividendy/úroky: so znamienkom
    presnost: str = "den"
    cas: datetime | None = None
    podtyp: str = ""
    kod: str = ""
    isin: str = ""
    ik: str = ""                     # kľúč nástroja (ISIN alebo n:názov)
    zdroj: str = ""
    subor: str = ""
    poznamka: str = ""
    t212_vysledok: float | None = None
    dan: float | None = None         # zrazená daň z dividendy (v mene účtu)
    ext_id: str = ""
    kategoria: str = ""
    preskocit: bool = False

    @property
    def zoradenie(self) -> datetime:
        return self.cas or datetime.combine(self.datum, time(12))


@dataclass
class Zdroj:
    subor: str
    druh: str
    od: date | None = None
    do: date | None = None
    pocet: int = 0
    poznamka: str = ""
    mtime: float = 0.0


# ============================================================================
# CSV export z Trading 212
# ============================================================================

FROM_TO = re.compile(r"from_(\d{4}-\d{2}-\d{2})_to_(\d{4}-\d{2}-\d{2})")


def akcia_csv(a: str) -> tuple[str | None, str]:
    a = a.lower()
    if a.startswith("stock split open"):
        return "split", "open"
    if a.startswith("stock split close"):
        return "split", "close"
    if "buy" in a:
        return "nakup", ""
    if "sell" in a:
        return "predaj", ""
    if "dividend" in a:
        return "dividenda", "uprava" if "adjustment" in a else ""
    if "deposit" in a:
        return "vklad", ""
    if "withdraw" in a:
        return "vyber", ""
    if "lending" in a:
        return "urok", "lending"
    if "interest" in a:
        return "urok", "hotovost"
    if "conversion" in a or "card" in a or "cashback" in a:
        return None, ""
    if any(k in a for k in ("distribution", "spin", "acquisition", "free share", "bonus share")):
        return "korpakcia", ""
    if "fee" in a or "charge" in a or "tax" in a:
        return "poplatok", ""
    return "ine", ""


def parse_t212_csv(path: Path, rows: list[list[str]], upozornenia: list) -> tuple[list[Tx], Zdroj, Counter]:
    hdr = [h.strip().lower() for h in rows[0]]

    def col(*names):
        for n in names:
            if n in hdr:
                return hdr.index(n)
        for n in names:
            for i, h in enumerate(hdr):
                if h.startswith(n):
                    return i
        return None

    C = {k: col(*v) for k, v in {
        "act": ("action",), "time": ("time",), "isin": ("isin",), "tick": ("ticker",), "name": ("name",),
        "notes": ("notes",), "id": ("id",), "qty": ("no. of shares",), "price": ("price / share",),
        "pcur": ("currency (price / share)",), "er": ("exchange rate",), "res": ("result",),
        "tot": ("total",), "tcur": ("currency (total)",), "acc": ("total (account ccy)",),
        "wht": ("withholding tax",), "wcur": ("currency (withholding tax)",),
    }.items()}
    utc = "utc" in (hdr[C["time"]] if C["time"] is not None else "")

    def g(r, k):
        i = C[k]
        return r[i].strip() if i is not None and i < len(r) else ""

    meny = Counter(g(r, "tcur") for r in rows[1:] if g(r, "tcur"))
    mena = meny.most_common(1)[0][0] if meny else "EUR"
    txs, ignor = [], Counter()
    for r in rows[1:]:
        if not r or not any(x.strip() for x in r):
            continue
        akcia = g(r, "act")
        typ, podtyp = akcia_csv(akcia)
        if typ is None:
            ignor[akcia] += 1
            continue
        cas = cas_parse(g(r, "time"), utc)
        if cas is None:
            continue
        # suma v mene účtu
        suma = cislo(g(r, "acc"))
        if suma is None:
            suma = cislo(g(r, "tot"))
            if suma is not None and g(r, "tcur") and g(r, "tcur") != mena:
                er = cislo(g(r, "er"))
                if er and g(r, "tcur") == g(r, "pcur"):
                    suma = suma * er if typ in ("dividenda", "poplatok") else suma / er
        notes = g(r, "notes")
        pozn = []
        if typ == "vklad" and "free share" in notes.lower():
            typ = "bonus"
            pozn.append("bonus od T212 (akcia zadarmo)")
        dan = None
        if typ == "dividenda":
            w = cislo(g(r, "wht"))
            if w:
                wc, er = g(r, "wcur"), cislo(g(r, "er"))
                dan = abs(w) if (not wc or wc == mena) else (abs(w) * er if er else None)
        if typ in ("ine", "korpakcia"):
            pozn.append(akcia)
        if notes and typ != "urok" and not notes.lower().startswith(("transaction id", "free shares")):
            pozn.append(notes)
        qty = cislo(g(r, "qty"))
        znam = typ in ("dividenda", "urok", "ine")
        txs.append(Tx(
            datum=cas.date(), cas=cas, typ=typ, podtyp=podtyp, broker=T212,
            nazov=pekny(g(r, "name")), kod=g(r, "tick"), isin=g(r, "isin"),
            pocet=abs(qty) if (qty is not None and typ in ("nakup", "predaj", "split", "korpakcia")) else None,
            suma=(suma if znam else abs(suma)) if suma is not None else None,
            zdroj="csv", subor=path.name, poznamka="; ".join(pozn),
            t212_vysledok=cislo(g(r, "res")) if typ == "predaj" else None,
            dan=dan, ext_id=g(r, "id"),
        ))
    if ignor:
        upozornenia.append(("info", f"{path.name}: vynechané pohyby, ktoré nie sú investície: "
                            + ", ".join(f"{k} ×{v}" for k, v in ignor.items())))
    m = FROM_TO.search(path.name)
    ds = [t.datum for t in txs]
    od = date.fromisoformat(m[1]) if m else (min(ds) if ds else None)
    do = date.fromisoformat(m[2]) if m else (max(ds) if ds else None)
    return txs, Zdroj(path.name, "T212 CSV", od, do, len(txs), mtime=path.stat().st_mtime), meny


# ============================================================================
# HTML z histórie Trading 212 (záložný zdroj)
# ============================================================================

VOID = {"area", "base", "br", "col", "embed", "hr", "img", "input", "link", "meta", "param", "source", "track", "wbr"}


class T212HtmlParser(HTMLParser):
    def __init__(self, export_date: date):
        super().__init__(convert_charrefs=True)
        self.export_date = export_date
        self.stack: list[tuple[str, str]] = []
        self.item: dict | None = None
        self.item_depth = 0
        self.field: str | None = None
        self.field_depth = 0
        self.cur_date: date | None = None
        self.items: list[dict] = []

    def handle_starttag(self, tag, attrs):
        if tag in VOID:
            return
        tid = dict(attrs).get("data-testid") or ""
        self.stack.append((tag, tid))
        depth = len(self.stack)
        if self.item is None and tid.startswith("history."):
            self.item = {"kind": tid, "date": self.cur_date, "f": {}, "code": ""}
            self.item_depth = depth
        elif self.item is not None:
            if tid.startswith("instrument-avatar-"):
                self.item["code"] = tid[len("instrument-avatar-"):]
            elif tid.startswith("item-") and self.field is None:
                self.field, self.field_depth = tid, depth
                self.item["f"].setdefault(tid, "")

    def handle_endtag(self, tag):
        if tag in VOID or not self.stack:
            return
        idx = len(self.stack) - 1
        while idx >= 0 and self.stack[idx][0] != tag:
            idx -= 1
        if idx < 0:
            return
        while len(self.stack) > idx:
            depth = len(self.stack)
            if self.field and depth == self.field_depth:
                self.field = None
            if self.item is not None and depth == self.item_depth:
                self.items.append(self.item)
                self.item = None
            self.stack.pop()

    def handle_data(self, data):
        if self.item is not None:
            if self.field:
                self.item["f"][self.field] += data
            return
        t = pekny(data)
        if not t:
            return
        tl = kluc(t)
        if tl in ("dnes", "today"):
            self.cur_date = self.export_date
        elif tl in ("vcera", "yesterday"):
            self.cur_date = self.export_date - timedelta(days=1)
        else:
            m = re.fullmatch(r"(\d{1,2})\.\s*(\d{1,2})\.\s*(\d{4})?", t)
            if m:
                y = int(m[3]) if m[3] else self.export_date.year
                try:
                    d = date(y, int(m[2]), int(m[1]))
                    if not m[3] and d > self.export_date:
                        d = d.replace(year=y - 1)
                    self.cur_date = d
                except ValueError:
                    pass


def datum_z_nazvu(stem: str) -> date | None:
    for pat, order in ((r"(\d{4})[._-](\d{1,2})[._-](\d{1,2})", (1, 2, 3)), (r"(\d{1,2})[._-](\d{1,2})[._-](\d{2,4})", (3, 2, 1))):
        m = re.search(pat, stem)
        if m:
            y, mo, d = (int(m[i]) for i in order)
            y = y + 2000 if y < 100 else y
            try:
                return date(y, mo, d)
            except ValueError:
                pass
    return None


def parse_t212_html(path: Path, text: str, upozornenia: list) -> tuple[list[Tx], Zdroj]:
    export = datum_z_nazvu(path.stem) or datetime.fromtimestamp(path.stat().st_mtime).date()
    p = T212HtmlParser(export)
    p.feed(text)
    p.close()
    txs, nezname = [], Counter()
    for it in p.items:
        f = {k: pekny(v) for k, v in it["f"].items()}
        heading, sub = f.get("item-heading", ""), f.get("item-sub-heading", "")
        if it["kind"] == "history.instrument":
            typ = typ_z_textu(sub)
        else:
            typ = typ_z_textu(it["kind"].split(".")[-1], heading, sub)
        if typ is None:
            typ = "ine"
            nezname[sub or heading or it["kind"]] += 1
        suma = cislo(f.get("item-main-info"))
        pocet = cislo(f.get("item-additional-info")) if typ in ("nakup", "predaj", "darcek") else None
        txs.append(Tx(
            datum=it["date"] or export, typ=typ, nazov=heading if it["kind"] == "history.instrument" else "",
            pocet=pocet, suma=(abs(suma) if typ not in ("dividenda", "urok") else suma) if suma is not None else None,
            kod=re.sub(r"(_US)?_EQ$", "", it["code"]), zdroj="html", subor=path.name,
            poznamka="" if typ != "ine" else f"nerozpoznaný typ: {sub or heading}",
        ))
    for lab, n in nezname.items():
        upozornenia.append(("pozor", f"{path.name}: {n}× nerozpoznaný typ pohybu „{lab}“."))
    ds = [t.datum for t in txs]
    return txs, Zdroj(path.name, "T212 HTML", min(ds) if ds else None, max(ds) if ds else None, len(txs),
                      f"export {export:%d. %m. %Y}")


# ============================================================================
# Ručné záznamy
# ============================================================================


def parse_manual(path: Path, rows: list[list[str]], upozornenia: list) -> list[Tx]:
    hdr = [kluc(h).replace(" ", "_") for h in rows[0]]

    def ix(*names):
        for n in names:
            if n in hdr:
                return hdr.index(n)
        return None

    c = {k: ix(*v) for k, v in {
        "datum": ("datum",), "presnost": ("presnost",), "typ": ("typ",), "broker": ("broker",),
        "nazov": ("nazov", "akcia"), "pocet": ("pocet", "ks"), "suma": ("suma_eur", "suma"),
        "poznamka": ("poznamka",), "isin": ("isin",),
    }.items()}
    out = []
    for n, r in enumerate(rows[1:], start=2):
        if not r or not any(x.strip() for x in r) or r[0].strip().startswith("#"):
            continue

        def g(key):
            i = c[key]
            return r[i].strip() if i is not None and i < len(r) else ""

        d, pres = datum_parse(g("datum"))
        typ = kluc(g("typ"))
        if typ not in TYPY:
            typ = typ_z_textu(typ) or typ
        if d is None or typ not in TYPY:
            upozornenia.append(("pozor", f"{path.name}, riadok {n}: neviem prečítať dátum alebo typ – preskočené."))
            continue
        if kluc(g("presnost")) in ("mesiac", "rok", "den"):
            pres = kluc(g("presnost"))
        suma = cislo(g("suma"))
        out.append(Tx(
            datum=d, typ=typ, broker=g("broker") or T212, nazov=pekny(g("nazov")), isin=g("isin"),
            pocet=cislo(g("pocet")),
            suma=(abs(suma) if typ not in ("dividenda", "urok") else suma) if suma is not None else None,
            presnost=pres or "den", zdroj="manual", subor=path.name, poznamka=g("poznamka"),
        ))
    return out


def nacitaj_temy() -> dict:
    """program/temy.csv: názov akcie -> téma (vlastné zaradenie). Chýbajúce = „Ostatné“."""
    p = PROGRAM / "temy.csv"
    if not p.exists():
        return {}
    out = {}
    for r in citaj_csv(citaj_text(p))[1:]:
        if len(r) >= 2 and r[0].strip() and not r[0].strip().startswith("#"):
            out[kluc(r[0])] = r[1].strip()
    return out


def zoznam_analyz(out: Path) -> list[dict]:
    """Zoznam HTML reportov v analyzy/reporty (pre záložku Analýzy), s relatívnou cestou od prehľadu."""
    rep = ROOT / "analyzy" / "reporty"
    if not rep.exists():
        return []
    try:
        hore = "../" * len(out.resolve().relative_to(ROOT.resolve()).parts)
    except ValueError:
        hore = "../"
    vysl = []
    for f in sorted(rep.glob("*.html"), reverse=True):
        t = f.read_text(encoding="utf-8", errors="replace")[:4000]
        nazov = re.search(r"<title>(.*?)</title>", t, re.S)
        popis = re.search(r'<meta name="popis" content="(.*?)">', t)
        vysl.append({"subor": f.name, "cesta": f"{hore}analyzy/reporty/{f.name}",
                     "nazov": html_unescape(nazov[1]) if nazov else f.stem, "popis": html_unescape(popis[1]) if popis else "",
                     "datum": f.name[:10] if re.match(r"\d{4}-\d{2}-\d{2}", f.name) else ""})
    return vysl


def html_unescape(s: str) -> str:
    import html as _h
    return _h.unescape(s)


def nacitaj_aliasy() -> tuple[dict, dict]:
    aliasy, kategorie = {}, {}
    p = ALIASY
    if not p.exists():
        return aliasy, kategorie
    for r in citaj_csv(citaj_text(p))[1:]:
        if not r or r[0].strip().startswith("#"):
            continue
        var = r[0].strip()
        spravny = r[1].strip() if len(r) > 1 else ""
        kat = r[2].strip() if len(r) > 2 else ""
        if var and spravny:
            aliasy[kluc(var)] = spravny
        if kat:
            kategorie[kluc(spravny or var)] = kat
    return aliasy, kategorie


def odhadni_kategoriu(nazov: str) -> str:
    n = nazov.lower()
    if re.search(r"graniteshares|leverage shares|\b[2-5]x (long|short)\b|daily etp", n):
        return "ETP s pákou"
    if re.search(r"\((acc|dist)\)|\betf\b|ishares|vanguard|vaneck|xtrackers|spdr|amundi|invesco|lyxor|ucits", n):
        return "ETF"
    return "akcia"


# ============================================================================
# Načítanie a zlúčenie zdrojov jedného človeka
# ============================================================================


def nacitaj_osobu(subory: list[Path], upozornenia: list) -> tuple[list[Tx], list[Zdroj], str]:
    zdroje: list[Zdroj] = []
    html_files, csv_files, manual = [], [], []
    meny = Counter()
    for path in subory:
        text = citaj_text(path)
        if 'data-testid="history.' in text:
            html_files.append(parse_t212_html(path, text, upozornenia))
            continue
        rows = citaj_csv(text)
        hdr = [h.strip().lower() for h in rows[0]] if rows else []
        if "action" in hdr and any(h.startswith("time") for h in hdr):
            txs, z, m = parse_t212_csv(path, rows, upozornenia)
            csv_files.append((txs, z))
            meny += m
        elif "datum" in [kluc(h) for h in hdr]:
            txs = parse_manual(path, rows, upozornenia)
            manual += txs
            ds = [t.datum for t in txs]
            zdroje.append(Zdroj(path.name, "ručné záznamy", min(ds) if ds else None, max(ds) if ds else None, len(txs)))
        else:
            upozornenia.append(("pozor", f"Súbor {path.name} som nerozpoznal (nie je to export z T212 ani ručný CSV)."))
    mena = meny.most_common(1)[0][0] if meny else "EUR"

    # --- CSV: export, ktorý celý pokrýva iný (napr. celý 2026 vs. 2026 do 14.11.), ho nahradí ---
    def nahradza(a: Zdroj, b: Zdroj) -> bool:   # a nahrádza b?
        if not (a.od and b.od and a.od <= b.od and b.do <= a.do):
            return False
        if (a.od, a.do) != (b.od, b.do):
            return True
        return (a.mtime, a.subor) > (b.mtime, b.subor)
    platne = []
    for txs, z in csv_files:
        novsi = next((z2 for _, z2 in csv_files if z2 is not z and nahradza(z2, z)), None)
        if novsi:
            zdroje.append(Zdroj(z.subor, "T212 CSV (nahradený)", z.od, z.do, 0, f"nahradil ho {novsi.subor}"))
        else:
            platne.append((txs, z))
    csv_files = platne

    # --- CSV: duplicity medzi čiastočne prekrývajúcimi sa exportmi ---
    csv_txs, videne_id = [], set()
    bez_id: dict[tuple, tuple[int, list[Tx]]] = {}
    for txs, z in sorted(csv_files, key=lambda x: x[1].od or date.min):
        zdroje.append(z)
        grp = defaultdict(list)
        for t in txs:
            if t.ext_id:
                if t.ext_id in videne_id:
                    continue
                videne_id.add(t.ext_id)
                csv_txs.append(t)
            else:
                grp[(t.zoradenie, t.typ, t.podtyp, t.isin, t.nazov, t.pocet, t.suma, t.dan)].append(t)
        for k, lst in grp.items():
            if k not in bez_id or len(lst) > bez_id[k][0]:
                bez_id[k] = (len(lst), lst)
    for _, lst in bez_id.values():
        csv_txs += lst
    csv_rozsahy = [(z.od, z.do) for _, z in csv_files if z.od]

    # --- HTML: duplicity medzi snímkami + vynechanie obdobia pokrytého CSV ---
    najlepsie: dict[tuple, tuple[int, list[Tx]]] = {}
    for txs, z in html_files:
        zdroje.append(z)
        grp = defaultdict(list)
        for t in txs:
            grp[(t.datum, t.typ, t.kod or kluc(t.nazov), round(t.suma or 0, 2), round(t.pocet or 0, 8))].append(t)
        for k, lst in grp.items():
            if k not in najlepsie or len(lst) > najlepsie[k][0]:
                najlepsie[k] = (len(lst), lst)
    html_txs = [t for _, lst in najlepsie.values() for t in lst]
    pred = len(html_txs)
    html_txs = [t for t in html_txs if not any(a <= t.datum <= b for a, b in csv_rozsahy)]
    if html_files and pred - len(html_txs):
        upozornenia.append(("info", f"{pred - len(html_txs)} pohybov z HTML vynechaných – to obdobie pokrýva presnejší CSV export."))

    vsetko = csv_txs + html_txs + manual

    # --- kľúč nástroja (ISIN) a zjednotenie názvov ---
    aliasy, kategorie = nacitaj_aliasy()
    for t in vsetko:
        if t.nazov:
            t.nazov = pekny(aliasy.get(kluc(t.nazov), t.nazov))
    meno_isin, tick_isin = {}, {}
    for t in sorted(csv_txs, key=lambda x: x.zoradenie):
        if t.isin:
            meno_isin[kluc(t.nazov)] = t.isin
            if t.kod:
                tick_isin[t.kod.upper()] = t.isin
    for t in vsetko:
        if not (t.nazov or t.isin):
            continue
        if t.isin:
            t.ik = t.isin
        elif kluc(t.nazov) in meno_isin:
            t.ik = meno_isin[kluc(t.nazov)]
        elif t.kod and t.kod.upper() in tick_isin:
            t.ik = tick_isin[t.kod.upper()]
        else:
            t.ik = "n:" + kluc(t.nazov)
    zobraz, prior = {}, {"csv": 0, "html": 1, "manual": 2}
    for t in sorted(vsetko, key=lambda x: (-prior.get(x.zdroj, 3), x.zoradenie)):
        if t.ik and t.nazov:
            zobraz[t.ik] = t.nazov  # posledný (najnovší, najpresnejší) vyhráva
    for t in vsetko:
        if t.ik:
            t.nazov = zobraz.get(t.ik, t.nazov)
            t.kategoria = kategorie.get(kluc(t.nazov)) or odhadni_kategoriu(t.nazov)
    vsetko.sort(key=lambda t: (t.zoradenie, {"vklad": 0, "bonus": 0}.get(t.typ, 1)))
    return vsetko, zdroje, mena


# ============================================================================
# FIFO – loty, predaje, splity, korporátne akcie, 1-ročný test
# ============================================================================


@dataclass
class Lot:
    tx: Tx
    pocet: float | None        # pôvodne nakúpené kusy
    pocet_akt: float | None    # to isté prepočítané cez splity
    zostava: float | None      # zostávajúce kusy (aktuálne jednotky)
    naklad: float
    odhad: bool = False
    odhad_z: str = ""
    faktor: float = 1.0
    spotreba: list = field(default_factory=list)   # (datum, naklad) – kedy a koľko nákladu odišlo

    @property
    def zostava_naklad(self) -> float:
        if self.pocet_akt in (None, 0):
            return self.naklad if self.zostava is None else 0.0
        return self.naklad * max(self.zostava or 0.0, 0.0) / self.pocet_akt


def nad_rok(nakup: date, predaj: date) -> bool:
    return predaj > pridaj_rok(nakup)


def fifo(vsetko: list[Tx], dnes: date, upozornenia: list):
    skupiny = defaultdict(list)
    for t in vsetko:
        if t.typ in NAKUPNE + ("predaj", "split") and t.ik:
            skupiny[(t.broker, t.ik)].append(t)

    loty_vsetky, predaje = [], []
    for (broker, ik), lst in skupiny.items():
        def poradie(t):
            if t.typ == "split":
                return 0 if t.podtyp == "close" else 1
            if t.typ in NAKUPNE:
                return 2
            return 3 if t.pocet else 4
        lst.sort(key=lambda t: (t.zoradenie, poradie(t)))

        # technický prevod: predaj za 0 a hneď pripísanie rovnakého počtu kusov -> pokračovanie držby
        for i, t in enumerate(lst):
            if t.typ == "predaj" and (t.suma or 0) < 0.005 and t.pocet and not t.preskocit:
                for u in lst[i + 1:]:
                    if (u.zoradenie - t.zoradenie) > timedelta(days=1):
                        break
                    if u.typ == "korpakcia" and not u.preskocit and u.pocet and abs(u.pocet - t.pocet) <= 1e-6 * t.pocet:
                        t.preskocit = u.preskocit = True
                        t.poznamka = u.poznamka = "technický prevod (predaj za 0 + pripísanie) – držba pokračuje"
                        upozornenia.append(("info", f"{t.nazov}: {t.datum:%d. %m. %Y} T212 akcie „predal“ za 0 a hneď pripísal späť "
                                            "– beriem to ako pokračovanie držby (pôvodný dátum aj nákupná cena ostávajú)."))
                        break
        otvorenia = {t.zoradenie: t for t in lst if t.typ == "split" and t.podtyp == "open"}

        refs = [(t.datum, t.suma / t.pocet, id(t), t.typ) for t in lst
                if t.typ in ("nakup", "predaj") and t.pocet and t.suma and t.pocet > 0 and t.suma > 0]

        def cena(d, vynechaj, typy):
            c = [(abs((rd - d).days), p) for rd, p, i, ty in refs if i != vynechaj and ty in typy]
            return min(c)[1] if c else None

        loty: list[Lot] = []
        Qa, Ca = 0.0, 0.0   # paralelne priemerná cena (ako ju počíta T212) – na odhalenie chýbajúcich splitov

        def preskaluj(f):
            nonlocal Qa
            for l in loty:
                if l.zostava and l.zostava > EPS:
                    l.zostava *= f
                    l.pocet_akt *= f
                    l.faktor *= f
            Qa *= f

        for t in lst:
            if t.preskocit:
                continue
            if t.typ in NAKUPNE:
                q, odhad, odhad_z = t.pocet, False, ""
                if not q and t.suma:
                    p, odhad_z = cena(t.datum, id(t), ("nakup",)), "nakup"
                    if not p:
                        p, odhad_z = cena(t.datum, id(t), ("predaj",)), "predaj"
                    if p:
                        q, odhad = t.suma / p, True
                    else:
                        odhad_z = ""
                naklad = 0.0 if t.typ == "darcek" else (t.suma or 0.0)
                loty.append(Lot(t, q, q, q, naklad, odhad, odhad_z))
                if q:
                    Qa, Ca = Qa + q, Ca + naklad
                continue

            if t.typ == "split":
                if t.podtyp == "open":
                    continue  # spracované spolu s close
                op = otvorenia.get(t.zoradenie)
                drzim = sum(l.zostava for l in loty if l.zostava and l.zostava > EPS)
                if op and op.pocet and drzim > EPS:
                    f = op.pocet / drzim
                    preskaluj(f)
                    if t.pocet and abs(drzim - t.pocet) > max(1e-6, t.pocet * 1e-3):
                        upozornenia.append(("info", f"{t.nazov}: pri splite {t.datum:%d. %m. %Y} T212 uvádza {t.pocet:g} ks, podľa histórie "
                                            f"som mal {drzim:g} ks – prepočítal som na {op.pocet:g} ks podľa T212."))
                    continue
                if op:
                    continue
                # close bez open = pozícia zanikla (konsolidácia/delisting) -> odpis za 0
                t = Tx(datum=t.datum, cas=t.cas, typ="predaj", broker=t.broker, nazov=t.nazov, ik=t.ik, suma=0.0,
                       pocet=None, zdroj=t.zdroj, subor=t.subor, kategoria=t.kategoria,
                       poznamka="zánik pozície (konsolidácia/delisting bez nových akcií) – odpis za 0")

            # ---------------- predaj ----------------
            # chýbajúci (reverse) split v exporte: priemerná cena podľa T212 nesedí s našou -> dopočítaj pomer
            if t.t212_vysledok is not None and t.suma and t.pocet and Qa > EPS and Ca > 0.01                     and all(l.zostava is not None for l in loty):
                naklad_t212 = t.suma - t.t212_vysledok
                if naklad_t212 >= 0.2:
                    f = (Ca / Qa) / (naklad_t212 / t.pocet)
                    if f < 0.6 or f > 1.67:
                        drzim_pred = sum(l.zostava for l in loty if l.zostava and l.zostava > EPS)
                        if drzim_pred > EPS and abs(drzim_pred * f - t.pocet) <= 0.03 * t.pocet:
                            f = t.pocet / drzim_pred  # zaokrúhlenie výsledku na centy – ide o predaj celej pozície
                        preskaluj(f)
                        upozornenia.append(("info", f"{t.nazov}: v exporte chýba split/konsolidácia pred predajom {t.datum:%d. %m. %Y} "
                                            f"– podľa výsledku T212 som prepočítal {drzim_pred:g} ks na {drzim_pred * f:g} ks."))
            q, q_odhad, cely = t.pocet, False, False
            if not q and t.suma:
                p = cena(t.datum, id(t), ("predaj", "nakup"))
                if p:
                    q, q_odhad = t.suma / p, True
            if not q:
                cely = True
            zostava = q or 0.0
            casti = []
            for lot in loty:
                if lot.zostava is None:
                    casti.append((lot, None, lot.naklad))
                    lot.spotreba.append((t.datum, lot.naklad))
                    lot.zostava = 0.0
                    if not cely:
                        zostava = 0.0
                        break
                    continue
                if lot.zostava <= EPS:
                    continue
                vezmi = lot.zostava if cely else min(lot.zostava, zostava)
                naklad = lot.naklad * vezmi / lot.pocet_akt if lot.pocet_akt else 0.0
                casti.append((lot, vezmi, naklad))
                lot.zostava -= vezmi
                lot.spotreba.append((t.datum, naklad))
                if not cely:
                    zostava -= vezmi
                    if zostava <= max(EPS, (q or 0) * 1e-6):
                        zostava = 0.0
                        break
            sparovane = sum(c[1] or 0 for c in casti)
            if Qa > EPS:
                podiel = min(1.0, (q or sparovane or 0) / Qa) if not cely else 1.0
                Ca -= Ca * podiel
                Qa = max(0.0, Qa - (q or sparovane or 0)) if not cely else 0.0
            if cely:
                q, zostava = (sparovane or None), 0.0
            nesparovane = zostava if zostava > max(1e-6, (q or 0) * 1e-4) else 0.0
            naklady = sum(c[2] for c in casti)
            trzba_sp = None
            if t.suma is not None:
                trzba_sp = t.suma if not nesparovane or not q else t.suma * (q - nesparovane) / q
            dovod = ""
            if q_odhad:
                dovod = "pri predaji chýba počet kusov"
            elif cely and t.suma is None:
                dovod = "pri predaji chýba suma aj počet kusov"
            elif any(c[1] is None or c[0].odhad_z == "predaj" for c in casti):
                dovod = "pri nákupe chýba počet kusov"
            elif not casti:
                dovod = "nákup nie je v dátach"
            zisk = (trzba_sp - naklady) if (casti and trzba_sp is not None and not dovod) else None

            vahy = [(c[1] if c[1] is not None else 1.0) for c in casti]
            sv = sum(vahy) or 1.0
            nad = [nad_rok(c[0].tx.datum, t.datum) for c in casti]
            skup = {n: {"ks": 0.0, "trzba": 0.0, "naklad": 0.0, "dni": [], "od": []} for n in (True, False)}
            for c, v, n in zip(casti, vahy, nad):
                s = skup[n]
                s["ks"] += c[1] or 0.0
                s["trzba"] += (trzba_sp or 0.0) * v / sv
                s["naklad"] += c[2]
                s["dni"].append((t.datum - c[0].tx.datum).days)
                s["od"].append(c[0].tx.datum)
            vsetky_dni = skup[True]["dni"] + skup[False]["dni"]
            nr = "?" if not casti else ("áno" if all(nad) else ("nie" if not any(nad) else "čiastočne"))
            odhad = q_odhad or cely or t.presnost != "den" or \
                any(c[0].odhad or c[1] is None or c[0].tx.presnost != "den" for c in casti)
            zaz = {
                "datum": t.datum, "presnost": t.presnost, "broker": broker, "ik": ik, "nazov": t.nazov,
                "kategoria": t.kategoria, "pocet": q, "pocet_odhad": q_odhad or cely, "trzba": t.suma,
                "naklady": naklady if (casti and not dovod) else None, "zisk": zisk,
                "zisk_pct": (zisk / naklady * 100) if (zisk is not None and naklady > 0) else None,
                "zisk_dovod": dovod, "nesparovane_ks": nesparovane,
                "drzane_od": min(c[0].tx.datum for c in casti) if casti else None,
                "dni_min": min(vsetky_dni) if vsetky_dni else None, "dni_max": max(vsetky_dni) if vsetky_dni else None,
                "nad_rok": nr, "odhad": odhad, "t212_vysledok": t.t212_vysledok, "zdroj": t.zdroj,
                "poznamka": t.poznamka,
                "loty": [{"datum": c[0].tx.datum, "presnost": c[0].tx.presnost, "ks": c[1], "naklad": c[2],
                          "dni": (t.datum - c[0].tx.datum).days, "nad_rok": n} for c, n in zip(casti, nad)],
            }
            for n, pref in ((False, "do"), (True, "nad")):
                s = skup[n]
                ok = zisk is not None and bool(s["dni"])
                zaz[f"ks_{pref}"] = s["ks"] if s["dni"] else 0.0
                zaz[f"trzba_{pref}"] = s["trzba"] if ok else None
                zaz[f"naklad_{pref}"] = s["naklad"] if ok else None
                zaz[f"zisk_{pref}"] = (s["trzba"] - s["naklad"]) if ok else None
                zaz[f"dni_{pref}_min"] = min(s["dni"]) if s["dni"] else None
                zaz[f"dni_{pref}_max"] = max(s["dni"]) if s["dni"] else None
                zaz[f"od_{pref}"] = min(s["od"]) if s["od"] else None
            predaje.append(zaz)
        for lot in loty:
            if lot.spotreba and lot.zostava is not None and lot.pocet_akt and lot.zostava_naklad < 0.01 \
                    and lot.zostava < lot.pocet_akt * 1e-3:
                lot.zostava = 0.0
        loty_vsetky += loty

    nakupy = []
    for lot in loty_vsetky:
        t = lot.tx
        if lot.pocet is None:
            stav = "predané" if lot.spotreba else "držím"
        elif (lot.zostava or 0) <= EPS:
            stav = "predané"
        elif lot.zostava < lot.pocet_akt * (1 - 1e-6):
            stav = "čiastočne predané"
        else:
            stav = "držím"
        koniec = dnes if stav != "predané" else max((d for d, _ in lot.spotreba), default=dnes)
        nakupy.append({
            "datum": t.datum, "presnost": t.presnost, "broker": t.broker, "ik": t.ik, "nazov": t.nazov,
            "kategoria": t.kategoria, "typ": t.typ, "pocet": lot.pocet, "pocet_odhad": lot.odhad, "suma": t.suma,
            "naklad": lot.naklad, "cena_ks": (t.suma / lot.pocet) if (t.suma and lot.pocet and not lot.odhad) else None,
            "zostava": lot.zostava, "zostava_naklad": lot.zostava_naklad, "faktor": lot.faktor, "stav": stav,
            "dni": (koniec - t.datum).days, "nad_rok": nad_rok(t.datum, koniec),
            "rok_od": pridaj_rok(t.datum) + timedelta(days=1), "zdroj": t.zdroj, "poznamka": t.poznamka,
            "_spotreba": lot.spotreba,
        })
    nakupy.sort(key=lambda x: (x["datum"], x["nazov"]))
    predaje.sort(key=lambda x: (x["datum"], x["nazov"]))
    return nakupy, predaje


# ============================================================================
# Súhrny
# ============================================================================


def pozicie(vsetko, nakupy, predaje, dnes):
    P = {}

    def get(broker, ik, nazov, kat):
        k = (broker, ik)
        if k not in P:
            P[k] = {"nazov": nazov, "broker": broker, "ik": ik, "kategoria": kat, "nakupene": 0.0, "darceky": 0,
                    "predane": 0.0, "zisk": 0.0, "n_zisk": 0, "zisk_neuplny": False, "dividendy": 0.0,
                    "zostava_ks": 0.0, "zostava_naklad": 0.0, "ks_neznamy": False, "ks_odhad": False,
                    "prvy_nakup": None, "prvy_nakup_pres": "den", "prvy_otv": None, "prvy_otv_pres": "den",
                    "posledny_predaj": None, "n_nakupov": 0, "n_predajov": 0, "naklad_nad_rok": 0.0,
                    "najblizsi_rok": None, "chyba_nakup": False, "split": False}
        return P[k]

    for n in nakupy:
        p = get(n["broker"], n["ik"], n["nazov"], n["kategoria"])
        p["n_nakupov"] += 1
        if n["typ"] != "nakup":
            p["darceky"] += 1
        p["nakupene"] += n["naklad"] or 0
        p["split"] |= abs(n["faktor"] - 1) > 1e-9
        if p["prvy_nakup"] is None or n["datum"] < p["prvy_nakup"]:
            p["prvy_nakup"], p["prvy_nakup_pres"] = n["datum"], n["presnost"]
        if n["stav"] != "predané":
            if n["pocet"] is None:
                p["ks_neznamy"] = True
            else:
                p["zostava_ks"] += n["zostava"] or 0
            p["ks_odhad"] |= n["pocet_odhad"]
            p["zostava_naklad"] += n["zostava_naklad"]
            if p["prvy_otv"] is None or n["datum"] < p["prvy_otv"]:
                p["prvy_otv"], p["prvy_otv_pres"] = n["datum"], n["presnost"]
            if nad_rok(n["datum"], dnes):
                p["naklad_nad_rok"] += n["zostava_naklad"]
            elif p["najblizsi_rok"] is None or n["rok_od"] < p["najblizsi_rok"]:
                p["najblizsi_rok"] = n["rok_od"]
    for s in predaje:
        p = get(s["broker"], s["ik"], s["nazov"], s["kategoria"])
        p["n_predajov"] += 1
        p["predane"] += s["trzba"] or 0
        if s["zisk"] is not None:
            p["zisk"] += s["zisk"]
            p["n_zisk"] += 1
        if s["zisk"] is None or s["nesparovane_ks"]:
            p["zisk_neuplny"] = True
        if s["nesparovane_ks"] or not s["loty"]:
            p["chyba_nakup"] = True
        if p["posledny_predaj"] is None or s["datum"] > p["posledny_predaj"]:
            p["posledny_predaj"] = s["datum"]
    for t in vsetko:
        if t.typ == "dividenda" and t.ik:
            get(t.broker, t.ik, t.nazov, t.kategoria)["dividendy"] += t.suma or 0
    out = []
    for p in P.values():
        drzim = p["zostava_naklad"] > 0.01 or p["ks_neznamy"] or p["zostava_ks"] > 1e-6
        if p["n_nakupov"] == 0:
            p["chyba_nakup"] = True
        if drzim:
            p["stav"] = "držím"
            p["dni"] = (dnes - p["prvy_otv"]).days if p["prvy_otv"] else None
        elif p["n_nakupov"] == 0:
            p["stav"] = "chýba nákup" if not p["n_predajov"] else "predané"
            p["dni"] = None
        else:
            p["stav"] = "predané"
            p["dni"] = ((p["posledny_predaj"] or dnes) - p["prvy_nakup"]).days
        p["priem_cena"] = p["zostava_naklad"] / p["zostava_ks"] if (drzim and p["zostava_ks"] > 1e-9 and not p["ks_neznamy"]) else None
        p["podiel_nad_rok"] = (p["naklad_nad_rok"] / p["zostava_naklad"]) if p["zostava_naklad"] > 0.005 else None
        out.append(p)
    out.sort(key=lambda p: (p["stav"] != "držím", -p["zostava_naklad"], p["nazov"].lower()))
    return out


POLIA = ("vklady", "bonusy", "vybery", "nakupy", "predaje", "dividendy", "dan_div", "uroky", "poplatky")
MAPA = {"vklad": "vklady", "bonus": "bonusy", "vyber": "vybery", "nakup": "nakupy", "predaj": "predaje",
        "dividenda": "dividendy", "urok": "uroky", "poplatok": "poplatky"}


def prazdny():
    return {**{p: 0.0 for p in POLIA}, "n_nakupov": 0, "n_predajov": 0, "n_div": 0}


def pricitaj(acc: dict, t: Tx):
    pole = MAPA.get(t.typ)
    if not pole or t.preskocit:
        return
    acc[pole] += t.suma or 0
    if t.typ == "dividenda":
        acc["dan_div"] += t.dan or 0
        acc["n_div"] += t.podtyp != "uprava"
    acc["n_nakupov"] += t.typ == "nakup"
    acc["n_predajov"] += t.typ == "predaj"


def mesacne(vsetko, nakupy):
    M = defaultdict(lambda: {**prazdny(), "zdroje": set()})
    for t in vsetko:
        if t.presnost == "rok":
            continue
        m = M[f"{t.datum.year:04d}-{t.datum.month:02d}"]
        pricitaj(m, t)
        m["zdroje"].add({"html": "T212 HTML", "csv": "T212 CSV", "manual": "ručne"}.get(t.zdroj, t.zdroj))
    if not M:
        return []
    ks = sorted(M)
    y, mo = map(int, ks[0].split("-"))
    ye, me = map(int, ks[-1].split("-"))
    while (y, mo) <= (ye, me):
        _ = M[f"{y:04d}-{mo:02d}"]
        y, mo = y + (mo == 12), mo % 12 + 1
    udalosti = []
    for n in nakupy:
        udalosti.append((n["datum"], n["naklad"]))
        udalosti += [(d, -c) for d, c in n["_spotreba"]]
    udalosti.sort(key=lambda x: x[0])
    out, kv, i, drzane = [], 0.0, 0, 0.0
    for k in sorted(M):
        v = M[k]
        y, mo = map(int, k.split("-"))
        kon = koniec_mesiaca(date(y, mo, 1))
        while i < len(udalosti) and udalosti[i][0] <= kon:
            drzane += udalosti[i][1]
            i += 1
        kv += v["vklady"] - v["vybery"]
        out.append({"mesiac": k, **{p: round(v[p], 4) for p in POLIA}, "n_nakupov": v["n_nakupov"],
                    "n_predajov": v["n_predajov"], "n_div": v["n_div"], "zdroje": sorted(v["zdroje"]),
                    "kum_vklady": round(kv, 2), "drzane_naklad": round(max(drzane, 0), 2)})
    return out


def rocne(vsetko, predaje):
    R = defaultdict(lambda: {**prazdny(), "trzba_do": 0.0, "naklad_do": 0.0, "zisk_do": 0.0, "zisky_do": 0.0,
                             "straty_do": 0.0, "n_do": 0, "trzba_nad": 0.0, "naklad_nad": 0.0, "zisk_nad": 0.0,
                             "n_nad": 0, "zisk": 0.0, "n_nezaradene": 0})
    for t in vsetko:
        pricitaj(R[t.datum.year], t)
    for s in predaje:
        r = R[s["datum"].year]
        if s["zisk"] is None:
            r["n_nezaradene"] += 1
            continue
        r["zisk"] += s["zisk"]
        if s["zisk_do"] is not None:
            r["trzba_do"] += s["trzba_do"]
            r["naklad_do"] += s["naklad_do"]
            r["zisk_do"] += s["zisk_do"]
            r["zisky_do" if s["zisk_do"] >= 0 else "straty_do"] += s["zisk_do"]
            r["n_do"] += 1
        if s["zisk_nad"] is not None:
            r["trzba_nad"] += s["trzba_nad"]
            r["naklad_nad"] += s["naklad_nad"]
            r["zisk_nad"] += s["zisk_nad"]
            r["n_nad"] += 1
        if s["nesparovane_ks"]:
            r["n_nezaradene"] += 1
    return [{"rok": y, **{k: (round(v, 4) if isinstance(v, float) else v) for k, v in d.items()}} for y, d in sorted(R.items())]


def dividendy_podla_akcii(vsetko):
    D = {}
    for t in vsetko:
        if t.typ != "dividenda" or t.preskocit:
            continue
        k = t.ik or "uprava"
        if k not in D:
            D[k] = {"nazov": t.nazov or "Úpravy zrážkovej dane", "ik": t.ik, "roky": defaultdict(float),
                    "dan": 0.0, "spolu": 0.0, "n": 0}
        D[k]["roky"][str(t.datum.year)] += t.suma or 0
        D[k]["dan"] += t.dan or 0
        D[k]["spolu"] += t.suma or 0
        D[k]["n"] += 1
    out = sorted(D.values(), key=lambda x: -x["spolu"])
    for x in out:
        x["roky"] = dict(x["roky"])
    return out


def kontrola_dat(vsetko, zdroje, predaje, poz, upozornenia, dnes):
    csvz = sorted((z for z in zdroje if z.druh == "T212 CSV" and z.od), key=lambda z: z.od)
    if csvz:
        koniec = csvz[0].do
        for z in csvz[1:]:
            if z.od > koniec + timedelta(days=1):
                upozornenia.append(("pozor", f"Chýba export za obdobie {koniec + timedelta(days=1):%d. %m. %Y} – {z.od - timedelta(days=1):%d. %m. %Y}. "
                                    "Stiahni z T212 CSV za toto obdobie a daj ho do vstupov."))
            koniec = max(koniec, z.do)
        if koniec < dnes - timedelta(days=3):
            upozornenia.append(("info", f"Posledný export končí {koniec:%d. %m. %Y}. Pre aktuálne čísla stiahni nový export "
                                f"(napr. od 1. 1. {koniec.year} po dnes) a daj ho do vstupov – starý môžeš nechať, duplicity sa odstránia."))
    else:
        upozornenia.append(("pozor", "Nemám žiadny CSV export z T212 – čísla sú len z HTML/ručných záznamov a môžu byť neúplné."))
    nespar = [s for s in predaje if s["nesparovane_ks"] or not s["loty"]]
    if nespar:
        mena = sorted({s["nazov"] for s in nespar})
        upozornenia.append(("pozor", f"{len(nespar)} predajov nemá (celý) nákup v dátach – zisk a doba držania sú pri nich neúplné: "
                            + ", ".join(mena[:20]) + (" …" if len(mena) > 20 else "")))
    bez = sorted(p["nazov"] for p in poz if p["n_nakupov"] == 0 and p["dividendy"] > 0)
    if bez:
        upozornenia.append(("info", "Dividendy z akcií, ktorých nákup v dátach nie je: " + ", ".join(bez)))
    for t in vsetko:
        if t.typ == "ine":
            upozornenia.append(("info", f"{t.datum:%d. %m. %Y}: pohyb „{t.poznamka}“ ({t.suma}) – nezapočítaný do súčtov."))


# ============================================================================
# Výstupy
# ============================================================================


def jsonable(o):
    if isinstance(o, datetime):
        return o.isoformat(timespec="minutes")
    if isinstance(o, date):
        return o.isoformat()
    if isinstance(o, float):
        return round(o, 8)
    if isinstance(o, dict):
        return {k: jsonable(v) for k, v in o.items() if not str(k).startswith("_")}
    if isinstance(o, (list, tuple, set)):
        return [jsonable(v) for v in o]
    return o


def tx_dict(t: Tx, temy: dict | None = None) -> dict:
    return {"datum": t.datum, "cas": t.cas.strftime("%H:%M") if t.cas else "", "presnost": t.presnost, "typ": t.typ,
            "podtyp": t.podtyp, "broker": t.broker, "nazov": t.nazov, "ik": t.ik, "kategoria": t.kategoria,
            "pocet": t.pocet, "suma": t.suma, "dan": t.dan, "zdroj": t.zdroj, "subor": t.subor,
            "kod": t.kod, "isin": t.isin, "poznamka": t.poznamka, "preskocit": t.preskocit,
            "tema": (temy or {}).get(kluc(t.nazov), "Ostatné") if t.nazov else ""}


def zapis_xlsx(data: dict, path: Path) -> bool:
    try:
        from openpyxl import Workbook
        from openpyxl.styles import Alignment, Font, PatternFill
        from openpyxl.utils import get_column_letter
    except ImportError:
        return False
    mena = data["meta"]["mena"]
    sym = {"EUR": "€", "CZK": "Kč", "USD": "$", "GBP": "£", "PLN": "zł"}.get(mena, mena)
    MON = f'#,##0.00 "{sym}";[Red]-#,##0.00 "{sym}"'
    KS, PCT, DAT = "0.########", "0.0%", "d.m.yyyy"
    wb = Workbook()
    H_FONT, H_FILL = Font(bold=True, color="FFFFFF"), PatternFill("solid", fgColor="2A78D6")
    SUB_FILL, BOLD = PatternFill("solid", fgColor="EFEEE9"), Font(bold=True)
    prvy = [True]

    def d(x):
        return date.fromisoformat(x) if isinstance(x, str) and re.fullmatch(r"\d{4}-\d{2}-\d{2}", x) else x

    def harok(nazov, stlpce, riadky, poznamka=None):
        ws = wb.active if prvy[0] else wb.create_sheet()
        prvy[0] = False
        ws.title = nazov[:31]
        start = 1
        if poznamka:
            ws.cell(row=1, column=1, value=poznamka).font = Font(italic=True, color="52514E")
            start = 3
        for i, s in enumerate(stlpce, start=1):
            c = ws.cell(row=start, column=i, value=s[0])
            c.font, c.fill = H_FONT, H_FILL
            c.alignment = Alignment(vertical="center", wrap_text=True)
        for r in riadky:
            ws.append([(s[1](r) if callable(s[1]) else d(r.get(s[1]))) for s in stlpce])
            if r.get("_sub"):
                for c in ws[ws.max_row]:
                    c.font, c.fill = BOLD, SUB_FILL
        for i, s in enumerate(stlpce, start=1):
            fmt = s[2] if len(s) > 2 else None
            if fmt:
                for row in ws.iter_rows(min_row=start + 1, min_col=i, max_col=i):
                    row[0].number_format = fmt
            w = max([min(len(str(s[0])), 18)] + [len(str(ws.cell(row=j, column=i).value or "")) for j in range(start + 1, min(ws.max_row, 400) + 1)])
            ws.column_dimensions[get_column_letter(i)].width = min(max(9, w + 2), 55)
        ws.freeze_panes = ws.cell(row=start + 1, column=1)
        ws.auto_filter.ref = f"A{start}:{get_column_letter(len(stlpce))}{max(ws.max_row, start)}"
        return ws

    def dat(r, k="datum"):
        v = r.get(k)
        if not v:
            return None
        if r.get("presnost") == "mesiac" and k == "datum":
            return v[5:7] + "/" + v[:4]
        return date.fromisoformat(v)

    def rok_label(y):
        if str(y) == data["meta"]["data_do"][:4] and not data["meta"]["rok_kompletny"]:
            return f"{y} (do {data['meta']['data_do_txt']})"
        return y

    R = data["roky"]
    tot = {k: sum(r[k] for r in R) for k in R[0] if k != "rok"} if R else {}
    spolu = [{**tot, "_sub": True}] if R else []
    harok("Po rokoch", [
        ("Rok", lambda r: "SPOLU" if r.get("_sub") else rok_label(r["rok"])), ("Vklady", "vklady", MON), ("Výbery", "vybery", MON),
        ("Čisté vklady", lambda r: r["vklady"] - r["vybery"], MON), ("Bonusy od T212", "bonusy", MON),
        ("Nakúpené", "nakupy", MON), ("Predané", "predaje", MON),
        ("Zisk z predajov (FIFO)", "zisk", MON), ("z toho držané do 1 roka", "zisk_do", MON), ("z toho nad 1 rok", "zisk_nad", MON),
        ("Dividendy (čisté)", "dividendy", MON), ("Zrazená daň z dividend", "dan_div", MON),
        ("Úroky (požičiavanie akcií)", "uroky", MON), ("Poplatky", "poplatky", MON),
        ("Počet nákupov", "n_nakupov"), ("Počet predajov", "n_predajov"),
    ], R + spolu, "Prehľad po rokoch. Zisk z predajov je metódou FIFO (najskôr sa predávajú najstaršie kúpené kusy).")

    K = data["kratkodobe"]
    rows = []
    for y in sorted({k["datum"][:4] for k in K}, reverse=True):
        ky = sorted((k for k in K if k["datum"][:4] == y), key=lambda k: k["datum"])
        rows += ky
        rows.append({"_sub": True, "nazov": f"Spolu {rok_label(int(y))}", "trzba_do": sum(k["trzba_do"] for k in ky),
                     "naklad_do": sum(k["naklad_do"] for k in ky), "zisk_do": sum(k["zisk_do"] for k in ky)})
        rows.append({"_blank": True})
    harok("Predané do 1 roka", [
        ("Rok", lambda r: None if r.get("_sub") or r.get("_blank") else int(r["datum"][:4])),
        ("Dátum predaja", lambda r: None if r.get("_sub") or r.get("_blank") else dat(r), DAT),
        ("Akcia", "nazov"), ("Kusov", "ks_do", KS), ("Tržba", "trzba_do", MON), ("Nákupná cena", "naklad_do", MON),
        ("Zisk / strata", "zisk_do", MON),
        ("Kúpené (najstarší kus)", lambda r: None if r.get("_sub") or r.get("_blank") else d(r.get("od_do")), DAT),
        ("Držané dní", lambda r: None if r.get("_sub") or r.get("_blank") else
         (r["dni_do_min"] if r["dni_do_min"] == r["dni_do_max"] else f'{r["dni_do_min"]}–{r["dni_do_max"]}')),
    ], rows, "Predaje kusov, ktoré si držal najviac 1 rok (párovanie FIFO). Orientačné – nie je to daňové poradenstvo.")

    agg = defaultdict(lambda: {"n": 0, "ks": 0.0, "trzba": 0.0, "naklad": 0.0, "zisk": 0.0, "dmax": 0})
    for k in K:
        a = agg[(k["datum"][:4], k["nazov"])]
        a["n"] += 1
        a["ks"] += k["ks_do"] or 0
        a["trzba"] += k["trzba_do"]
        a["naklad"] += k["naklad_do"]
        a["zisk"] += k["zisk_do"]
        a["dmax"] = max(a["dmax"], k["dni_do_max"] or 0)
    harok("Do 1 roka podľa akcií", [
        ("Rok", "rok"), ("Akcia", "nazov"), ("Počet predajov", "n"), ("Kusov", "ks", KS), ("Tržba", "trzba", MON),
        ("Nákupná cena", "naklad", MON), ("Zisk / strata", "zisk", MON), ("Najdlhšie držané (dní)", "dmax"),
    ], [{"rok": int(y), "nazov": n, **a} for (y, n), a in sorted(agg.items(), key=lambda x: (-int(x[0][0]), x[1]["zisk"]))])

    harok("Dividendy po rokoch", [
        ("Rok", lambda r: "SPOLU" if r.get("_sub") else rok_label(r["rok"])), ("Dividendy čisté (prišlo na účet)", "dividendy", MON),
        ("Zrazená daň", "dan_div", MON), ("Hrubé dividendy", lambda r: r["dividendy"] + r["dan_div"], MON),
        ("Počet výplat", "n_div"), ("Úroky z požičiavania akcií", "uroky", MON),
        ("Dividendy + úroky", lambda r: r["dividendy"] + r["uroky"], MON),
    ], R + spolu)

    DV = data["dividendy_akcie"]
    roky = sorted({y for x in DV for y in x["roky"]})
    harok("Dividendy podľa akcií", [("Akcia", "nazov")]
          + [(y, (lambda yy: lambda r: r["roky"].get(yy) or None)(y), MON) for y in roky]
          + [("Spolu", "spolu", MON), ("Zrazená daň spolu", "dan", MON), ("Počet výplat", "n")], DV)

    harok("Akcie", [
        ("Akcia", "nazov"), ("Téma", "tema"), ("Typ", "kategoria"), ("Stav", "stav"), ("Váha", "vaha", PCT), ("Kusov teraz", "zostava_ks", KS),
        ("Nákupná hodnota držaných", "zostava_naklad", MON), ("Hodnota teraz (T212)", "hodnota", MON),
        ("Nerealizovaný zisk", "nerealizovany", MON),
        ("Nerealizovaný zisk %", lambda r: r["nerealizovany_pct"] / 100 if r.get("nerealizovany_pct") is not None else None, PCT),
        ("Cena teraz", "teraz_cena", "0.00##"), ("Mena", "teraz_mena"), ("Priem. nákupná cena", "priem_cena", MON),
        ("Nakúpené spolu", "nakupene", MON), ("Predané spolu", "predane", MON),
        ("Zisk z predajov", lambda r: r["zisk"] if r["n_zisk"] else None, MON),
        ("Dividendy", "dividendy", MON), ("Prvý nákup", lambda r: d(r["prvy_nakup"]), DAT), ("Držím od", lambda r: d(r["prvy_otv"]), DAT),
        ("Posledný predaj", lambda r: d(r["posledny_predaj"]), DAT), ("Držané dní", "dni"),
        ("Podiel nad 1 rok", "podiel_nad_rok", PCT), ("Najbližší kus cez 1 rok", lambda r: d(r["najblizsi_rok"]), DAT),
        ("Broker", "broker"), ("ISIN", lambda r: r["ik"] if not str(r["ik"]).startswith("n:") else ""),
    ], data["pozicie"])
    tot_t = sum(t["hodnota"] or 0 for t in data.get("temy", [])) or 1
    harok("Témy", [
        ("Téma", "tema"), ("Počet akcií", "pocet"), ("Hodnota teraz", "hodnota", MON), ("Nákupná hodnota", "naklad", MON),
        ("Zisk / strata", lambda r: (r["hodnota"] or 0) - r["naklad"], MON), ("Váha", lambda r: (r["hodnota"] or 0) / tot_t, PCT),
    ], data.get("temy", []), "Rozloženie držaných akcií podľa tém (vlastné zaradenie v program/temy.csv).")
    harok("Nákupy", [
        ("Dátum", dat, DAT), ("Akcia", "nazov"),
        ("Typ", lambda r: {"nakup": "nákup", "darcek": "zadarmo", "korpakcia": "korp. akcia"}.get(r["typ"], r["typ"])),
        ("Kusov", "pocet", KS), ("Suma", "suma", MON), ("Cena za kus", "cena_ks", MON), ("Stav", "stav"),
        ("Zostáva kusov (po splitoch)", "zostava", KS), ("Držané dní", "dni"), ("Nad 1 rok", lambda r: "áno" if r["nad_rok"] else "nie"),
        ("Od kedy nad 1 rok", lambda r: d(r["rok_od"]), DAT), ("Poznámka", "poznamka"),
    ], data["nakupy"])
    harok("Predaje", [
        ("Dátum", dat, DAT), ("Akcia", "nazov"), ("Kusov", "pocet", KS), ("Tržba", "trzba", MON), ("Nákupná cena (FIFO)", "naklady", MON),
        ("Zisk / strata", "zisk", MON), ("Zisk %", lambda r: r["zisk_pct"] / 100 if r["zisk_pct"] is not None else None, PCT),
        ("Kúpené od", lambda r: d(r["drzane_od"]), DAT), ("Držané dní (min)", "dni_min"), ("Držané dní (max)", "dni_max"),
        ("Nad 1 rok", "nad_rok"), ("Zisk – kusy do 1 roka", "zisk_do", MON), ("Zisk – kusy nad 1 rok", "zisk_nad", MON),
        ("Výsledok podľa T212", "t212_vysledok", MON), ("Poznámka", lambda r: "; ".join(x for x in (r["zisk_dovod"], r["poznamka"]) if x)),
    ], data["predaje"])
    harok("Mesačne", [
        ("Mesiac", lambda r: r["mesiac"][5:] + "/" + r["mesiac"][:4]), ("Vklady", "vklady", MON), ("Výbery", "vybery", MON),
        ("Nákupy", "nakupy", MON), ("Predaje", "predaje", MON), ("Dividendy", "dividendy", MON), ("Úroky", "uroky", MON),
        ("Počet nákupov", "n_nakupov"), ("Počet predajov", "n_predajov"),
        ("Čisté vklady kumulatívne", "kum_vklady", MON), ("Nákupná hodnota držaných akcií", "drzane_naklad", MON),
    ], data["mesiace"])
    TYPN = {"nakup": "nákup", "predaj": "predaj", "vklad": "vklad", "vyber": "výber", "bonus": "bonus", "dividenda": "dividenda",
            "urok": "úrok", "darcek": "zadarmo", "korpakcia": "korp. akcia", "poplatok": "poplatok", "split": "split", "ine": "iné"}
    harok("Všetky pohyby", [
        ("Dátum", dat, DAT), ("Čas", "cas"), ("Typ", lambda r: TYPN.get(r["typ"], r["typ"])), ("Akcia", "nazov"), ("ISIN", "isin"),
        ("Kusov", "pocet", KS), ("Suma", "suma", MON), ("Zrazená daň", "dan", MON), ("Súbor", "subor"), ("Poznámka", "poznamka"),
    ], data["transakcie"])
    ws = wb.create_sheet("Upozornenia")
    ws.append(["Úroveň", "Upozornenie"])
    for lvl, txt in data["upozornenia"]:
        ws.append([lvl, txt])
    ws.column_dimensions["B"].width = 150
    wb.save(path)
    return True


# ============================================================================
# Spracovanie jedného človeka
# ============================================================================


def pripoj_stav(poz: list, priecinok: Path | None, upozornenia: list) -> dict | None:
    """Doplní k pozíciám aktuálnu cenu a hodnotu z t212_stav.json (stiahnuté cez API)."""
    if not priecinok or not (priecinok / "t212_stav.json").exists():
        return None
    try:
        st = json.loads((priecinok / "t212_stav.json").read_text(encoding="utf-8"))
    except (OSError, ValueError):
        return None
    api = {}   # rovnaký ISIN môže byť na viacerých burzách (napr. Temenos v CHF aj EUR) -> sčítať
    for a in st.get("pozicie") or []:
        isin = (a.get("instrument") or {}).get("isin")
        if not isin:
            continue
        if isin not in api:
            api[isin] = json.loads(json.dumps(a))
            continue
        x, wi_a = api[isin], a.get("walletImpact") or {}
        wi_x = x.setdefault("walletImpact", {})
        if (wi_a.get("currentValue") or 0) > (wi_x.get("currentValue") or 0):
            x["currentPrice"], x["instrument"] = a.get("currentPrice"), a.get("instrument")
        x["quantity"] = (x.get("quantity") or 0) + (a.get("quantity") or 0)
        for k in ("currentValue", "totalCost", "unrealizedProfitLoss"):
            wi_x[k] = (wi_x.get(k) or 0) + (wi_a.get(k) or 0)
    nesedia, chyba_u_nas = [], []
    pouzite = set()
    for p in poz:
        a = api.get(p["ik"]) if p["broker"] == T212 else None
        if not a:
            if p["stav"] == "držím" and p["broker"] == T212:
                nesedia.append(f"{p['nazov']} (podľa T212 ju už nemáš)")
            continue
        pouzite.add(p["ik"])
        wi = a.get("walletImpact") or {}
        hodnota = wi.get("currentValue")
        p["teraz_ks"] = a.get("quantity")
        p["teraz_cena"] = a.get("currentPrice")
        p["teraz_mena"] = (a.get("instrument") or {}).get("currency")
        p["hodnota"] = hodnota
        p["nerealizovany"] = (hodnota - p["zostava_naklad"]) if hodnota is not None else None
        p["nerealizovany_pct"] = (p["nerealizovany"] / p["zostava_naklad"] * 100) if (hodnota is not None and p["zostava_naklad"] > 0.01) else None
        p["t212_zisk"] = wi.get("unrealizedProfitLoss")
        if p["teraz_ks"] is not None and abs(p["teraz_ks"] - p["zostava_ks"]) > max(1e-4, 0.002 * p["teraz_ks"]):
            nesedia.append(f"{p['nazov']} (u mňa {p['zostava_ks']:.6g} ks, T212 {p['teraz_ks']:.6g} ks)")
    for isin, a in api.items():
        if isin not in pouzite:
            chyba_u_nas.append((a.get("instrument") or {}).get("name") or isin)
    cas = st.get("cas", "")[:16].replace("T", " ")
    if nesedia:
        upozornenia.append(("pozor", f"Počet kusov nesedí s aktuálnym stavom v T212 ({cas} UTC): " + "; ".join(nesedia[:15])
                            + (" …" if len(nesedia) > 15 else "") + ". Možno chýba najnovší export."))
    if chyba_u_nas:
        upozornenia.append(("pozor", "Tieto akcie máš v T212, ale v exportoch k nim nemám nákup: " + ", ".join(chyba_u_nas[:15])))
    if not nesedia and not chyba_u_nas:
        upozornenia.append(("info", f"Kontrola s T212 ({cas} UTC): počty kusov všetkých {len(api)} pozícií sedia s výpočtom z exportov."))
    s = st.get("suhrn") or {}
    inv, cash = s.get("investments") or {}, s.get("cash") or {}
    return {"cas": st.get("cas"), "hodnota": inv.get("currentValue"), "naklad_t212": inv.get("totalCost"),
            "zisk_nereal_t212": inv.get("unrealizedProfitLoss"), "zisk_real_t212": inv.get("realizedProfitLoss"),
            "hotovost": (cash.get("availableToTrade") or 0) + (cash.get("inPies") or 0), "spolu": s.get("totalValue"),
            "pocet": len(api)}


def zapis_historiu(path: Path, dnes: date, stav: dict, kpi: dict):
    """Jeden riadok za deň – vývoj hodnoty portfólia v čase (používa ho aj /aktualizuj na porovnanie)."""
    hlavicka = ["datum", "hodnota", "naklad_fifo", "nerealizovany", "hotovost", "realizovany_fifo", "dividendy", "pocet_akcii"]
    riadky = []
    if path.exists():
        riadky = [r for r in csv.reader(path.read_text(encoding="utf-8-sig").splitlines(), delimiter=";")][1:]
    riadky = [r for r in riadky if r and r[0] != dnes.isoformat()]
    f = lambda x: f"{x:.2f}".replace(".", ",")
    riadky.append([dnes.isoformat(), f(stav["hodnota"]), f(kpi["investovane"]), f(kpi["nerealizovany"] or 0),
                   f(stav.get("hotovost") or 0), f(kpi["zisk"]), f(kpi["dividendy"]), str(kpi["otvorene"])])
    riadky.sort(key=lambda r: r[0])
    with open(path, "w", encoding="utf-8-sig", newline="") as fh:
        w = csv.writer(fh, delimiter=";")
        w.writerow(hlavicka)
        w.writerows(riadky)


def spracuj(meno: str, subory: list[Path], out: Path, dnes: date, priecinok: Path | None = None) -> dict | None:
    upozornenia: list[tuple[str, str]] = []
    vsetko, zdroje, mena = nacitaj_osobu(subory, upozornenia)
    if not vsetko:
        print(f"  [{meno or 'vstupy'}] žiadne dáta – preskakujem")
        return None
    nakupy, predaje = fifo(vsetko, dnes, upozornenia)
    poz = pozicie(vsetko, nakupy, predaje, dnes)
    stav = pripoj_stav(poz, priecinok, upozornenia)
    mesiace = mesacne(vsetko, nakupy)
    roky = rocne(vsetko, predaje)
    kontrola_dat(vsetko, zdroje, predaje, poz, upozornenia, dnes)
    kratkodobe = [s for s in predaje if s["zisk_do"] is not None]
    temy = nacitaj_temy()
    for zoz in (poz, nakupy, predaje):
        for x in zoz:
            x["tema"] = temy.get(kluc(x["nazov"]), "Ostatné")
    spolu_hodnota = sum(p.get("hodnota") or 0 for p in poz if p["stav"] == "držím")
    for p in poz:
        p["vaha"] = (p["hodnota"] / spolu_hodnota) if (p.get("hodnota") and spolu_hodnota) else None
    sum_temy = {}
    for p in poz:
        if p["stav"] != "držím":
            continue
        t = sum_temy.setdefault(p["tema"], {"tema": p["tema"], "hodnota": 0.0, "naklad": 0.0, "pocet": 0})
        t["hodnota"] += p.get("hodnota") or 0
        t["naklad"] += p["zostava_naklad"]
        t["pocet"] += 1
    csv_do = max((z.do for z in zdroje if z.druh == "T212 CSV" and z.do), default=None)
    data_do = csv_do or max(t.datum for t in vsetko)

    def s(typ):
        return sum(t.suma or 0 for t in vsetko if t.typ == typ and not t.preskocit)

    otvorene = [p for p in poz if p["stav"] == "držím"]
    kpi = {
        "vklady": s("vklad"), "vybery": s("vyber"), "bonusy": s("bonus"), "nakupy": s("nakup"), "predaje": s("predaj"),
        "dividendy": s("dividenda"), "dan_div": sum(t.dan or 0 for t in vsetko if t.typ == "dividenda"),
        "uroky": s("urok"), "poplatky": s("poplatok"),
        "zisk": sum(x["zisk"] for x in predaje if x["zisk"] is not None),
        "zisk_do": sum(x["zisk_do"] for x in predaje if x["zisk_do"] is not None),
        "zisk_neuplny": any(x["zisk"] is None or x["nesparovane_ks"] for x in predaje),
        "otvorene": len(otvorene), "investovane": sum(p["zostava_naklad"] for p in otvorene),
        "n_nakupov": sum(1 for t in vsetko if t.typ == "nakup"), "n_predajov": len(predaje),
        "od": min(t.datum for t in vsetko), "do": data_do,
        "stav": stav,
        "nerealizovany": sum(p.get("nerealizovany") or 0 for p in otvorene) if stav else None,
    }
    data = {
        "meta": {"meno": meno, "vygenerovane": datetime.now().strftime("%d. %m. %Y %H:%M"), "dnes": dnes, "mena": mena,
                 "data_do": data_do, "data_do_txt": f"{data_do.day}. {data_do.month}.",
                 "rok_kompletny": data_do >= date(data_do.year, 12, 31),
                 "zdroje": [{"subor": z.subor, "druh": z.druh, "od": z.od, "do": z.do, "pocet": z.pocet, "poznamka": z.poznamka} for z in zdroje]},
        "kpi": kpi, "roky": roky, "mesiace": mesiace, "pozicie": poz, "nakupy": nakupy, "predaje": predaje,
        "kratkodobe": kratkodobe, "dividendy_akcie": dividendy_podla_akcii(vsetko),
        "transakcie": [tx_dict(t, temy) for t in vsetko], "upozornenia": upozornenia,
        "temy": sorted(sum_temy.values(), key=lambda t: -(t["hodnota"] or t["naklad"])),
        "analyzy": zoznam_analyz(out), "historia": [],
    }
    out.mkdir(parents=True, exist_ok=True)
    if stav and stav.get("hodnota") is not None:
        zapis_historiu(out / "historia_hodnoty.csv", dnes, stav, kpi)
    hist = out / "historia_hodnoty.csv"
    if hist.exists():
        rr = list(csv.DictReader(hist.read_text(encoding="utf-8-sig").splitlines(), delimiter=";"))
        data["historia"] = [{"datum": r["datum"], "hodnota": cislo(r["hodnota"]), "naklad": cislo(r["naklad_fifo"]),
                             "nerealizovany": cislo(r["nerealizovany"])} for r in rr]
    dj = jsonable(data)
    sablona = SABLONA.read_text(encoding="utf-8")
    js = json.dumps(dj, ensure_ascii=False).replace("</", "<\\/")
    (out / "prehlad.html").write_text(sablona.replace("/*__DATA__*/null", js), encoding="utf-8")
    xlsx = False
    try:
        xlsx = zapis_xlsx(dj, out / "prehlad.xlsx")
    except PermissionError:
        print("  ! prehlad.xlsx je otvorený v Exceli – zatvor ho a spusti znova (HTML sa aktualizoval).")

    def m(x):
        return f"{x:,.2f}".replace(",", " ").replace(".", ",")
    print("=" * 74)
    print(f" PORTFÓLIO{(' – ' + meno) if meno else ''}   |   dáta do {data_do:%d. %m. %Y}   |   mena: {mena}")
    print("=" * 74)
    for z in zdroje:
        rng = f"{z.od:%d.%m.%Y} – {z.do:%d.%m.%Y}" if z.od else ""
        print(f"  [{z.druh}] {z.subor[:44]:44} {z.pocet:>5} záznamov  {rng}")
    print("-" * 74)
    print(f"  {'Rok':<6}{'Čisté vklady':>14}{'Nakúpené':>12}{'Zisk z predajov':>17}{'z toho ≤1 rok':>15}{'Dividendy':>11}")
    for r in roky:
        print(f"  {r['rok']:<6}{m(r['vklady'] - r['vybery']):>14}{m(r['nakupy']):>12}{m(r['zisk']):>17}{m(r['zisk_do']):>15}{m(r['dividendy']):>11}")
    print("-" * 74)
    print(f"  Držím {kpi['otvorene']} akcií, nákupná hodnota {m(kpi['investovane'])} {mena}")
    if stav and stav.get("hodnota") is not None:
        print(f"  Hodnota teraz (T212): {m(stav['hodnota'])} {mena}, nerealizovaný zisk {m(kpi['nerealizovany'])} {mena}, hotovosť {m(stav['hotovost'])} {mena}")
    for lvl, txt in upozornenia:
        if lvl == "pozor":
            print(f"  ! {txt[:170]}{'…' if len(txt) > 170 else ''}")
    print(f"  Prehľad: {out / 'prehlad.html'}")
    if xlsx:
        print(f"  Excel:   {out / 'prehlad.xlsx'}")
    elif not (out / "prehlad.xlsx").exists():
        print("  (Excel sa nevytvoril – chýba knižnica openpyxl: py -m pip install openpyxl)")
    print()
    return data


def najdi_osoby() -> list[tuple[str, list[Path], Path, Path]]:
    VSTUPY.mkdir(exist_ok=True)
    ok = (".csv", ".txt", ".html", ".htm")

    def subory(p: Path, rekurzivne: bool):
        it = p.rglob("*") if rekurzivne else p.iterdir()
        return sorted(f for f in it if f.is_file() and f.suffix.lower() in ok
                      and not f.name.startswith(("~", ".")) and not f.name.lower().startswith("t212_kluc"))

    osoby = []
    hlavne = subory(VSTUPY, False)
    if hlavne:
        osoby.append(("", hlavne, VYSTUP, VSTUPY))
    for d in sorted(p for p in VSTUPY.iterdir() if p.is_dir() and not p.name.startswith((".", "_"))):
        f = subory(d, True)
        if f:
            osoby.append((d.name, f, VYSTUP / d.name, d))
    return osoby


def main():
    try:
        sys.stdout.reconfigure(encoding="utf-8", errors="replace")
    except Exception:
        pass
    ap = argparse.ArgumentParser(description="Prehľad investícií z Trading 212")
    ap.add_argument("--bez-otvorenia", action="store_true", help="neotvárať prehľad v prehliadači")
    ap.add_argument("--dnes", help="dátum pre výpočty (YYYY-MM-DD)")
    ap.add_argument("--bez-stahovania", action="store_true", help="nesťahovať nové exporty cez T212 API")
    args = ap.parse_args()
    dnes = date.fromisoformat(args.dnes) if args.dnes else date.today()
    VSTUPY.mkdir(exist_ok=True)
    vzor = PROGRAM / "vzory" / "t212_kluc_vzor.txt"
    if vzor.exists() and not (VSTUPY / SUBOR_KLUCA).exists() and not any(VSTUPY.glob("*.csv")):
        (VSTUPY / SUBOR_KLUCA).write_text(vzor.read_text(encoding="utf-8"), encoding="utf-8")
        print(f"Vytvoril som {VSTUPY / SUBOR_KLUCA} – vyplň doň API kľúč z Trading 212 (návod je priamo v súbore).")
    if not args.bez_stahovania:
        import t212_api
        priecinky = [VSTUPY] + sorted(p for p in VSTUPY.iterdir() if p.is_dir() and not p.name.startswith((".", "_")))
        for pr in priecinky:
            if (pr / SUBOR_KLUCA).exists():
                t212_api.stiahni_nove(pr, date.today(), log=print)
                t212_api.stiahni_stav(pr, log=print)
    osoby = najdi_osoby()
    if not osoby:
        print("Priečinok 'vstupy' je prázdny. Daj tam CSV export z Trading 212 (alebo API kľúč do vstupy/t212_kluc.txt) a spusti znova.")
        return 1
    hotove = []
    for meno, subory, out, priecinok in osoby:
        if spracuj(meno, subory, out, dnes, priecinok):
            hotove.append(out / "prehlad.html")
    if not (args.bez_otvorenia or os.environ.get("PORTFOLIO_BEZ_OTVORENIA")):
        for p in hotove:
            try:
                if hasattr(os, "startfile"):
                    os.startfile(p)  # type: ignore[attr-defined]
                else:
                    webbrowser.open(p.as_uri())
            except Exception:
                pass
    return 0


if __name__ == "__main__":
    sys.exit(main())
