"""
Panel portfólia – miestny server, aby tlačidlo „Obnoviť dáta“ v prehľade naozaj stiahlo nové dáta.

  py program/panel.py              # aktualizuje dáta, spustí panel na http://127.0.0.1:8212 a otvorí ho
  py program/panel.py --bez-obnovy # spustí panel bez úvodnej aktualizácie

BEZPEČNOSŤ
  * Počúva len na 127.0.0.1 (z iného počítača sa nedá pripojiť).
  * Kontroluje hlavičku Host (ochrana pred DNS rebinding).
  * Obnovenie (POST) vyžaduje náhodný token, ktorý pozná len stránka z tohto panelu (ochrana pred inými webmi).
  * Sprístupní len vystup/ a analyzy/ – nikdy nie vstupy/ (API kľúč) ani program/.
"""
from __future__ import annotations

import argparse
import json
import mimetypes
import os
import secrets
import subprocess
import sys
import threading
import time
import urllib.request
import webbrowser
from datetime import datetime
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from urllib.parse import unquote, urlparse

PROGRAM = Path(__file__).resolve().parent
ROOT = PROGRAM.parent
POVOLENE = ("vystup", "analyzy")
PORT_ZACIATOK = 8212   # „T212“; ak je obsadený, skúsi ďalšie
TOKEN = secrets.token_urlsafe(24)

stav = {"bezi": False, "zaciatok": None, "koniec": None, "log": [], "chyba": None}
zamok = threading.Lock()


def obnov():
    """Spustí portfolio.py (stiahne nové dáta a prepočíta) – v pozadí, jedno naraz."""
    with zamok:
        if stav["bezi"]:
            return False
        stav.update(bezi=True, zaciatok=datetime.now().isoformat(timespec="seconds"), koniec=None, log=[], chyba=None)

    def beh():
        try:
            env = dict(os.environ, PYTHONIOENCODING="utf-8", PORTFOLIO_BEZ_OTVORENIA="1")
            p = subprocess.Popen([sys.executable, str(PROGRAM / "portfolio.py"), "--bez-otvorenia"], cwd=ROOT,
                                 stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True, encoding="utf-8",
                                 errors="replace", env=env)
            for riadok in p.stdout:
                riadok = riadok.rstrip()
                print(riadok)
                stav["log"] = (stav["log"] + [riadok])[-40:]
            if p.wait() != 0:
                stav["chyba"] = "Aktualizácia skončila s chybou – pozri výpis."
        except Exception as e:  # noqa: BLE001
            stav["chyba"] = str(e)
        finally:
            stav.update(bezi=False, koniec=datetime.now().isoformat(timespec="seconds"))

    threading.Thread(target=beh, daemon=True).start()
    return True


class Server(ThreadingHTTPServer):
    allow_reuse_address = False   # na Windows by SO_REUSEADDR dovolil „ukradnúť“ obsadený port
    daemon_threads = True


class Handler(BaseHTTPRequestHandler):
    server_version = "PanelPortfolia"

    def log_message(self, *a):
        pass

    def _host_ok(self) -> bool:
        host = (self.headers.get("Host") or "").lower()
        port = self.server.server_address[1]
        return host in (f"127.0.0.1:{port}", f"localhost:{port}")

    def _posli(self, code: int, telo: bytes, typ: str = "text/plain; charset=utf-8", extra: dict | None = None):
        self.send_response(code)
        self.send_header("Content-Type", typ)
        self.send_header("Content-Length", str(len(telo)))
        self.send_header("Cache-Control", "no-store")
        self.send_header("X-Content-Type-Options", "nosniff")
        for k, v in (extra or {}).items():
            self.send_header(k, v)
        self.end_headers()
        self.wfile.write(telo)

    def _json(self, code: int, obj):
        self._posli(code, json.dumps(obj, ensure_ascii=False).encode("utf-8"), "application/json; charset=utf-8")

    def do_GET(self):
        if not self._host_ok():
            return self._posli(403, b"Forbidden")
        cesta = unquote(urlparse(self.path).path)
        if cesta in ("/", "/index.html"):
            return self._posli(302, b"", extra={"Location": "/vystup/prehlad.html"})
        if cesta == "/api/stav":
            f = ROOT / "vystup" / "prehlad.html"
            return self._json(200, {**stav, "verzia": int(f.stat().st_mtime) if f.exists() else 0})
        if cesta == "/api/ping":
            return self._json(200, {"ok": True, "app": "portfolio-panel"})
        casti = [c for c in cesta.split("/") if c]
        if not casti or casti[0] not in POVOLENE or any(c in ("..", ".") or c.startswith(".") for c in casti):
            return self._posli(404, b"Not found")
        subor = (ROOT.joinpath(*casti)).resolve()
        if not any(str(subor).startswith(str((ROOT / d).resolve()) + os.sep) for d in POVOLENE) or not subor.is_file():
            return self._posli(404, b"Not found")
        telo = subor.read_bytes()
        typ = mimetypes.guess_type(subor.name)[0] or "application/octet-stream"
        if subor.name == "prehlad.html":
            f = subor.stat().st_mtime
            info = json.dumps({"token": TOKEN, "verzia": int(f)})
            telo = telo.replace(b"/*__PANEL__*/null", info.encode("utf-8"), 1)
        if typ.startswith("text/"):
            typ += "; charset=utf-8"
        self._posli(200, telo, typ)

    def do_POST(self):
        if not self._host_ok():
            return self._posli(403, b"Forbidden")
        if urlparse(self.path).path != "/api/obnov":
            return self._posli(404, b"Not found")
        if not secrets.compare_digest(self.headers.get("X-Panel-Token", ""), TOKEN):
            return self._json(403, {"ok": False, "chyba": "Neplatný token – otvor panel znova cez AKTUALIZUJ.bat."})
        spustene = obnov()
        self._json(200, {"ok": True, "spustene": spustene, "bezi": stav["bezi"]})


def bezi_uz(port: int) -> bool:
    try:
        with urllib.request.urlopen(f"http://127.0.0.1:{port}/api/ping", timeout=1) as r:
            return r.status == 200 and json.loads(r.read().decode("utf-8")).get("app") == "portfolio-panel"
    except Exception:  # noqa: BLE001
        return False


def main():
    sys.stdout.reconfigure(encoding="utf-8", errors="replace", line_buffering=True)
    ap = argparse.ArgumentParser(description="Panel portfólia (miestny server)")
    ap.add_argument("--bez-obnovy", action="store_true", help="nespúšťať úvodnú aktualizáciu")
    ap.add_argument("--port", type=int, default=PORT_ZACIATOK)
    args = ap.parse_args()

    if bezi_uz(args.port):
        print(f"Panel už beží – otváram http://127.0.0.1:{args.port}/ (dáta obnovíš tlačidlom v prehľade).")
        webbrowser.open(f"http://127.0.0.1:{args.port}/")
        return

    if not args.bez_obnovy:
        print("Aktualizujem dáta…")
        obnov()
        while stav["bezi"]:
            time.sleep(0.5)

    srv = None
    for port in range(args.port, args.port + 20):
        try:
            srv = Server(("127.0.0.1", port), Handler)
            break
        except OSError:
            continue
    if not srv:
        sys.exit("Nenašiel som voľný port pre panel.")
    url = f"http://127.0.0.1:{srv.server_address[1]}/"
    print("=" * 74)
    print(f" PANEL BEŽÍ: {url}")
    print(" Nechaj toto okno otvorené, kým panel používaš. Zavretím okna (alebo Ctrl+C) ho vypneš.")
    print("=" * 74)
    if not os.environ.get("PORTFOLIO_BEZ_OTVORENIA"):
        webbrowser.open(url)
    try:
        srv.serve_forever()
    except KeyboardInterrupt:
        print("Panel vypnutý.")


if __name__ == "__main__":
    main()
