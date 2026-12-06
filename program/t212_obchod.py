"""
Zadávanie príkazov na Trading 212 cez API – NÁKUP / PREDAJ / ZRUŠENIE.

BEZPEČNOSŤ
  * Bez prepínača --potvrdit sa NIČ neodošle (len náhľad).
  * Poistka: príkaz nad --max-eur (predvolene 100 EUR) sa odmietne.
  * Príkaz sa pri chybe spojenia NEopakuje (T212 API nie je idempotentné – hrozil by dvojitý nákup).
  * Každý pokus sa zapíše do obchody/dennik_obchodov.csv.
  * Kľúč musí mať oprávnenie Orders - Execute (a Orders - Read na zoznam príkazov).

PRÍKLADY
  py program/t212_obchod.py hladaj target
  py program/t212_obchod.py kup target --eur 1                 # náhľad
  py program/t212_obchod.py kup target --eur 1 --potvrdit      # odošle trhový príkaz
  py program/t212_obchod.py predaj target --vsetko --potvrdit
  py program/t212_obchod.py kup target --ks 0.12 --limit 10 --potvrdit   # limitný príkaz (cena v mene akcie)
  py program/t212_obchod.py prikazy                            # čakajúce príkazy
  py program/t212_obchod.py zrus 123456789 --potvrdit
  py program/t212_obchod.py test target --potvrdit             # limit ďaleko od trhu + okamžité zrušenie
"""
from __future__ import annotations

import argparse
import csv
import json
import math
import sys
import time
from datetime import datetime, timezone
from pathlib import Path

PROGRAM = Path(__file__).resolve().parent
ROOT = PROGRAM.parent
sys.path.insert(0, str(PROGRAM))
import t212_api as T  # noqa: E402

VSTUPY = ROOT / "vstupy"
DENNIK = ROOT / "obchody" / "dennik_obchodov.csv"
INSTRUMENTY = VSTUPY / "t212_instrumenty.json"


def api() -> tuple[T.T212, str]:
    cfg = T.nacitaj_kluc(VSTUPY)
    if not cfg:
        sys.exit("Chýba API kľúč vo vstupy/t212_kluc.txt.")
    return T.T212(cfg["kluc"], cfg["secret"], cfg["demo"]), ("DEMO" if cfg["demo"] else "LIVE")


def zapis_dennik(**z):
    DENNIK.parent.mkdir(exist_ok=True)
    nove = not DENNIK.exists()
    stlpce = ["cas", "ucet", "akcia", "ticker", "nazov", "pocet", "typ", "limit", "odhad_eur", "vysledok", "id", "stav", "sprava"]
    with open(DENNIK, "a", encoding="utf-8-sig", newline="") as f:
        w = csv.DictWriter(f, fieldnames=stlpce, delimiter=";")
        if nove:
            w.writeheader()
        w.writerow({k: z.get(k, "") for k in stlpce})


def instrumenty(a: T.T212) -> list[dict]:
    if INSTRUMENTY.exists() and time.time() - INSTRUMENTY.stat().st_mtime < 7 * 86400:
        return json.loads(INSTRUMENTY.read_text(encoding="utf-8"))
    data = a._volaj("GET", cesta="/api/v0/equity/metadata/instruments") or []
    INSTRUMENTY.write_text(json.dumps(data, ensure_ascii=False), encoding="utf-8")
    return data


def najdi(a: T.T212, text: str) -> tuple[dict, dict | None, str]:
    """Vráti (nástroj, pozícia alebo None, mena účtu). Najprv hľadá medzi držanými akciami."""
    stav = a.stav()
    mena_uctu = (stav.get("suhrn") or {}).get("currency", "EUR")
    t = text.strip().lower()
    poz = stav["pozicie"]
    kand = [p for p in poz if p["instrument"]["ticker"].lower() == t or p["instrument"]["ticker"].lower().split("_")[0] == t]
    kand = kand or [p for p in poz if t in p["instrument"]["name"].lower()]
    if len(kand) >= 1:
        # pri viacerých burzách vezmi tú v mene účtu, inak najväčšiu
        kand.sort(key=lambda p: (p["instrument"]["currency"] != mena_uctu, -(p.get("quantityAvailableForTrading") or 0)))
        return kand[0]["instrument"], kand[0], mena_uctu
    time.sleep(1)
    ins = instrumenty(a)
    kand = [i for i in ins if i.get("ticker", "").lower() == t or i.get("ticker", "").lower().split("_")[0] == t
            or (i.get("shortName") or "").lower() == t]
    kand = kand or [i for i in ins if t in (i.get("name") or "").lower()]
    if not kand:
        sys.exit(f"Nenašiel som akciu „{text}“.")
    kand.sort(key=lambda i: (i.get("type") != "STOCK" and i.get("type") != "ETF", i.get("currencyCode") != mena_uctu, len(i.get("name", ""))))
    i = kand[0]
    return {"ticker": i["ticker"], "name": i.get("name"), "isin": i.get("isin"), "currency": i.get("currencyCode")}, None, mena_uctu


def eur_za_kus(poz: dict | None) -> float | None:
    if not poz or not poz.get("quantity"):
        return None
    wi = poz.get("walletImpact") or {}
    return (wi.get("currentValue") or 0) / poz["quantity"] if wi.get("currentValue") else None


def vypis_nahlad(ucet, akcia, ins, poz, pocet, limit, odhad, mena_uctu):
    print(f"\n  NÁHĽAD PRÍKAZU ({ucet} účet)")
    print(f"  Akcia:      {akcia}")
    print(f"  Nástroj:    {ins.get('name')}  [{ins['ticker']}]  ISIN {ins.get('isin')}  mena {ins.get('currency')}")
    print(f"  Počet:      {abs(pocet):.8f} ks")
    print(f"  Typ:        {'limitný, cena ' + str(limit) + ' ' + str(ins.get('currency')) if limit else 'trhový (za aktuálnu cenu)'}")
    if odhad is not None:
        print(f"  Odhad:      ~{odhad:.2f} EUR")
    if poz:
        print(f"  Držíš:      {poz['quantity']:.8f} ks, z toho voľne obchodovateľných {poz.get('quantityAvailableForTrading') or 0:.8f}"
              f" (v pies {poz.get('quantityInPies') or 0:.8f} – tie sa cez API predať nedajú)")
    if ins.get("currency") and ins.get("currency") != mena_uctu:
        print(f"  Mena:       akcia je v {ins.get('currency')}, T212 zúčtuje v {mena_uctu} (overené 14. 11. 2026 – funguje)")


def odosli(a, ucet, akcia, ins, pocet, limit, odhad):
    if limit:
        telo, cesta = {"ticker": ins["ticker"], "quantity": pocet, "limitPrice": limit, "timeValidity": "DAY"}, "/api/v0/equity/orders/limit"
    else:
        telo, cesta = {"ticker": ins["ticker"], "quantity": pocet, "extendedHours": False}, "/api/v0/equity/orders/market"
    zaklad = dict(cas=datetime.now().isoformat(timespec="seconds"), ucet=ucet, akcia=akcia, ticker=ins["ticker"], nazov=ins.get("name"),
                  pocet=f"{pocet:.8f}", typ="LIMIT" if limit else "MARKET", limit=limit or "", odhad_eur=f"{odhad:.2f}" if odhad else "")
    try:
        r = a._volaj("POST", telo, cesta=cesta)   # 429 sa opakuje (príkaz neprešiel), chyba spojenia NIE
    except T.ApiChyba as e:
        zapis_dennik(**zaklad, vysledok="ODMIETNUTÉ", sprava=str(e))
        print(f"\n  ✗ T212 príkaz ODMIETOL: {e}")
        if "min-quantity" in str(e):
            print("    T212 má minimálnu veľkosť príkazu (približne 1 EUR) – zadaj trochu viac kusov alebo vyššiu sumu.")
        if "precision" in str(e):
            print("    T212 nepustí toľko desatinných miest – zaokrúhli počet kusov (pri nákupe overené max. 4 desatinné miesta).")
        return None
    zapis_dennik(**zaklad, vysledok="PRIJATÉ", id=r.get("id"), stav=r.get("status"), sprava=json.dumps(r, ensure_ascii=False)[:300])
    print(f"\n  ✓ Príkaz prijatý: id {r.get('id')}, stav {r.get('status')}, {r.get('side')} {r.get('quantity')} ks {r.get('ticker')}")
    return r


def main():
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")
    ap = argparse.ArgumentParser(description="Príkazy na Trading 212 (s náhľadom a poistkou)")
    ap.add_argument("akcia", choices=["hladaj", "kup", "predaj", "prikazy", "zrus", "test"])
    ap.add_argument("co", nargs="?", help="ticker alebo názov akcie (pri 'zrus' číslo príkazu)")
    ap.add_argument("--ks", type=float, help="počet kusov")
    ap.add_argument("--eur", type=float, help="suma v EUR (len pri akcii, ktorú držíš – inak treba --ks)")
    ap.add_argument("--vsetko", action="store_true", help="predať všetky voľne obchodovateľné kusy")
    ap.add_argument("--limit", type=float, help="limitná cena v mene akcie (inak trhový príkaz)")
    ap.add_argument("--max-eur", type=float, default=100.0, help="poistka – maximálna hodnota príkazu v EUR")
    ap.add_argument("--potvrdit", action="store_true", help="naozaj odoslať (bez toho len náhľad)")
    args = ap.parse_args()
    a, ucet = api()

    if args.akcia == "prikazy":
        r = a._volaj("GET", cesta="/api/v0/equity/orders") or []
        if not r:
            print("Žiadne čakajúce príkazy.")
        for o in r:
            print(f"  id {o.get('id')}: {o.get('side')} {o.get('quantity')} {o.get('ticker')} {o.get('type')} "
                  f"limit {o.get('limitPrice')} stav {o.get('status')} od {o.get('createdAt')}")
        return
    if args.akcia == "zrus":
        if not args.co or not args.co.isdigit():
            sys.exit("Zadaj číslo príkazu: zrus 123456 --potvrdit")
        if not args.potvrdit:
            print(f"Náhľad: zruším príkaz {args.co}. Pridaj --potvrdit.")
            return
        a._volaj("DELETE", cesta=f"/api/v0/equity/orders/{args.co}")
        zapis_dennik(cas=datetime.now().isoformat(timespec="seconds"), ucet=ucet, akcia="ZRUŠENIE", id=args.co, vysledok="POŽIADANÉ")
        print(f"Požiadavka na zrušenie príkazu {args.co} prijatá.")
        return
    if not args.co:
        sys.exit("Zadaj akciu (ticker alebo názov).")
    ins, poz, mena_uctu = najdi(a, args.co)
    cena = eur_za_kus(poz)

    if args.akcia == "hladaj":
        vypis_nahlad(ucet, "—", ins, poz, poz["quantity"] if poz else 0, None, None, mena_uctu)
        if cena:
            print(f"  Cena:       ~{cena:.2f} EUR za kus (podľa hodnoty pozície)")
        return

    if args.akcia == "test":
        # limitný NÁKUP hlboko pod trhom (nevyplní sa) a hneď zrušiť – overí oprávnenia a pravidlá bez obchodu
        cena_usd = poz["currentPrice"] if poz else None
        if not cena_usd:
            sys.exit("Test potrebuje akciu, ktorú držíš (kvôli aktuálnej cene).")
        limit = round(cena_usd * 0.1, 2)
        pocet = round(max(1.5 / (limit or 1), 0.01), 6)
        vypis_nahlad(ucet, "TEST – limitný nákup za 10 % ceny, hneď zrušiť", ins, poz, pocet, limit, None, mena_uctu)
        if not args.potvrdit:
            print("\n  (náhľad – pridaj --potvrdit)")
            return
        r = odosli(a, ucet, "TEST-NÁKUP", ins, pocet, limit, None)
        if r and r.get("id"):
            time.sleep(2)
            a._volaj("DELETE", cesta=f"/api/v0/equity/orders/{r['id']}")
            zapis_dennik(cas=datetime.now().isoformat(timespec="seconds"), ucet=ucet, akcia="ZRUŠENIE", ticker=ins["ticker"], id=r["id"], vysledok="POŽIADANÉ")
            print(f"  ✓ Testovací príkaz {r['id']} zrušený.")
        return

    # kup / predaj
    if args.akcia == "predaj":
        if args.vsetko:
            if not poz:
                sys.exit("Túto akciu nedržíš.")
            pocet = poz.get("quantityAvailableForTrading") or 0
            if pocet <= 0:
                sys.exit("Žiadne voľne obchodovateľné kusy (všetko je v pies).")
        elif args.ks:
            pocet = args.ks
        elif args.eur and cena:
            pocet = math.floor(args.eur / cena * 1e6) / 1e6
        else:
            sys.exit("Zadaj --ks, --eur alebo --vsetko.")
        pocet = -abs(pocet)
    else:
        if args.ks:
            pocet = args.ks
        elif args.eur:
            if not cena:
                sys.exit("Pri akcii, ktorú nedržíš, neviem cenu – zadaj počet kusov cez --ks (API nevie kupovať za sumu).")
            # T212 pri nákupe pustí najviac 4 desatinné miesta (overené na TGT) a minimum ~1 EUR -> zaokrúhliť nahor
            pocet = math.ceil(args.eur / cena * 1.002 * 1e4) / 1e4
        else:
            sys.exit("Zadaj --ks alebo --eur.")
    odhad = abs(pocet) * cena if cena else None
    vypis_nahlad(ucet, "NÁKUP" if pocet > 0 else "PREDAJ", ins, poz, pocet, args.limit, odhad, mena_uctu)
    if odhad and odhad > args.max_eur:
        sys.exit(f"\n  Poistka: príkaz ~{odhad:.2f} EUR je nad limitom {args.max_eur:.0f} EUR. Ak to myslíš vážne, pridaj --max-eur.")
    if not args.potvrdit:
        print("\n  (len náhľad – nič sa neodoslalo; na odoslanie pridaj --potvrdit)")
        return
    odosli(a, ucet, "NÁKUP" if pocet > 0 else "PREDAJ", ins, pocet, args.limit, odhad)


if __name__ == "__main__":
    main()
