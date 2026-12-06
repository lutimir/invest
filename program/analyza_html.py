"""
Prevedie analýzu z Markdownu na pekné samostatné HTML a obnoví prehľad analyzy/index.html.

  py program/analyza_html.py analyzy/podklady/2026-11-14-rozbor.md     # -> analyzy/reporty/2026-11-14-rozbor.html
  py program/analyza_html.py --index                                  # len obnoví index

Prvý riadok „# Nadpis“ = názov reportu. Voliteľne riadok „<!-- popis: ... -->“ = popis v indexe.
Podporuje: nadpisy, odseky, **tučné**, *kurzíva*, `kód`, [odkazy](url), tabuľky, zoznamy, citácie (>), ``` bloky, ---.
"""
from __future__ import annotations

import html
import re
import sys
from datetime import datetime
from pathlib import Path

PROGRAM = Path(__file__).resolve().parent
ROOT = PROGRAM.parent
ANALYZY = ROOT / "analyzy"
REPORTY = ANALYZY / "reporty"

CSS = """
:root{color-scheme:light;--bg:#f9f9f7;--card:#fff;--text:#0b0b0b;--text2:#52514e;--muted:#898781;--grid:#e1e0d9;
--border:rgba(11,11,11,.10);--chip:#efeee9;--accent:#2a78d6;--good:#006300;--bad:#b42f2f;--warn:#8a5a00;--quote:#f3f1ea}
@media (prefers-color-scheme:dark){:root:not([data-theme="light"]){color-scheme:dark;--bg:#0d0d0d;--card:#1a1a19;--text:#f0efec;
--text2:#c3c2b7;--muted:#898781;--grid:#2c2c2a;--border:rgba(255,255,255,.10);--chip:#262624;--accent:#3987e5;--good:#0ca30c;
--bad:#e66767;--warn:#fab219;--quote:#222220}}
:root[data-theme="dark"]{color-scheme:dark;--bg:#0d0d0d;--card:#1a1a19;--text:#f0efec;--text2:#c3c2b7;--muted:#898781;
--grid:#2c2c2a;--border:rgba(255,255,255,.10);--chip:#262624;--accent:#3987e5;--good:#0ca30c;--bad:#e66767;--warn:#fab219;--quote:#222220}
*{box-sizing:border-box}html,body{margin:0}
body{background:var(--bg);color:var(--text);font:15px/1.6 system-ui,-apple-system,"Segoe UI",Roboto,sans-serif}
.page{max-width:1060px;margin:0 auto;padding:24px 16px 64px}
.top{display:flex;justify-content:space-between;align-items:center;gap:12px;margin-bottom:8px;font-size:13px;color:var(--text2)}
.top a{color:var(--accent);text-decoration:none}
h1{font-size:26px;line-height:1.25;margin:8px 0 16px;letter-spacing:-.01em}
h2{font-size:19px;margin:34px 0 10px;padding-top:14px;border-top:1px solid var(--grid)}
h3{font-size:16px;margin:24px 0 8px}h4{font-size:14px;margin:18px 0 6px}
p{margin:8px 0}a{color:var(--accent)}
ul,ol{padding-left:22px;margin:8px 0}li{margin:3px 0}
blockquote{margin:12px 0;padding:10px 14px;background:var(--quote);border-left:3px solid var(--accent);border-radius:6px;color:var(--text2)}
blockquote p{margin:4px 0}
code{background:var(--chip);border-radius:4px;padding:1px 5px;font-size:13px}
pre{background:var(--card);border:1px solid var(--border);border-radius:8px;padding:12px 14px;overflow-x:auto;font-size:13px;line-height:1.5}
pre code{background:none;padding:0}
.tw{overflow-x:auto;margin:10px 0 14px;border:1px solid var(--border);border-radius:10px;background:var(--card)}
table{border-collapse:collapse;width:100%;font-size:13.5px}
th,td{padding:7px 10px;border-bottom:1px solid var(--grid);text-align:left;vertical-align:top}
th{color:var(--text2);font-weight:600;font-size:12.5px;white-space:nowrap}
td.n,th.n{text-align:right;font-variant-numeric:tabular-nums;white-space:nowrap}
tr:last-child td{border-bottom:0}
hr{border:0;border-top:1px solid var(--grid);margin:28px 0}
.pos{color:var(--good)}.neg{color:var(--bad)}.flag{color:var(--warn);font-weight:600}
.btn{background:var(--card);border:1px solid var(--border);border-radius:8px;padding:5px 11px;cursor:pointer;font:inherit;color:inherit}
.cards{display:grid;gap:12px;grid-template-columns:repeat(auto-fill,minmax(280px,1fr));margin-top:16px}
.card{display:block;background:var(--card);border:1px solid var(--border);border-radius:12px;padding:14px 16px;color:inherit;text-decoration:none}
.card:hover{border-color:var(--accent)}.card .d{color:var(--muted);font-size:12.5px}.card .t{font-weight:620;margin:2px 0 4px}
.card .p{color:var(--text2);font-size:13.5px}
@media print{.top{display:none}body{background:#fff}}
"""

JS = """<script>
document.getElementById('theme').onclick=()=>{const r=document.documentElement;const d=r.dataset.theme?r.dataset.theme==='dark':matchMedia('(prefers-color-scheme: dark)').matches;r.dataset.theme=d?'light':'dark';try{localStorage.setItem('analyza-theme',r.dataset.theme)}catch(e){}};
try{const t=localStorage.getItem('analyza-theme');if(t)document.documentElement.dataset.theme=t}catch(e){}
</script>"""


def inline(t: str) -> str:
    t = html.escape(t, quote=False)
    t = re.sub(r"`([^`]+)`", lambda m: f"<code>{m[1]}</code>", t)
    t = re.sub(r"\*\*(.+?)\*\*", r"<strong>\1</strong>", t)
    t = re.sub(r"(?<![\w*])\*(?!\s)(.+?)(?<!\s)\*(?![\w*])", r"<em>\1</em>", t)
    t = re.sub(r"\[([^\]]+)\]\(([^)\s]+)\)",
               lambda m: f'<a href="{html.escape(m[2])}"' + (' target="_blank" rel="noopener"' if m[2].startswith("http") else "") + f">{m[1]}</a>", t)
    t = re.sub(r"\[(\+|-|!|\?)\]", lambda m: {"+": '<span class="pos">[+]</span>', "-": '<span class="neg">[-]</span>',
                                             "!": '<span class="flag">[!]</span>', "?": '<span class="flag">[?]</span>'}[m[1]], t)
    return t


CISLO = re.compile(r"^[−\-+~≈]?\s?[\d\s.,]+\s?(%|×|€|EUR|USD|CHF|d|r\.)?$")


def tabulka(riadky: list[str]) -> str:
    def bunky(r):
        r = r.strip().strip("|")
        return [c.strip() for c in r.split("|")]
    hlava = bunky(riadky[0])
    zarovnanie = [("n" if c.strip().endswith(":") else "") for c in bunky(riadky[1])] if len(riadky) > 1 else []
    out = ['<div class="tw"><table><thead><tr>']
    for i, h in enumerate(hlava):
        cls = zarovnanie[i] if i < len(zarovnanie) else ""
        out.append(f'<th class="{cls}">{inline(h)}</th>')
    out.append("</tr></thead><tbody>")
    for r in riadky[2:]:
        out.append("<tr>")
        for i, c in enumerate(bunky(r)):
            cls = zarovnanie[i] if i < len(zarovnanie) else ""
            if not cls and CISLO.match(c.replace("**", "")) and c.strip():
                cls = "n"
            obsah = inline(c)
            if re.match(r"^\*{0,2}[+]\d", c):
                obsah = f'<span class="pos">{obsah}</span>'
            elif re.match(r"^\*{0,2}[−-]\d", c):
                obsah = f'<span class="neg">{obsah}</span>'
            out.append(f'<td class="{cls}">{obsah}</td>')
        out.append("</tr>")
    out.append("</tbody></table></div>")
    return "".join(out)


def md_na_html(md: str) -> tuple[str, str, str]:
    riadky = md.replace("\r\n", "\n").split("\n")
    nazov, popis, out, i = "Analýza", "", [], 0
    m = re.search(r"<!--\s*popis:\s*(.+?)\s*-->", md)
    if m:
        popis = m[1]
    while i < len(riadky):
        r = riadky[i]
        s = r.strip()
        if s.startswith("<!--"):
            while i < len(riadky) and "-->" not in riadky[i]:
                i += 1
            i += 1
            continue
        if s.startswith("```"):
            blok = []
            i += 1
            while i < len(riadky) and not riadky[i].strip().startswith("```"):
                blok.append(riadky[i])
                i += 1
            out.append(f"<pre><code>{html.escape(chr(10).join(blok))}</code></pre>")
            i += 1
            continue
        mh = re.match(r"^(#{1,4})\s+(.*)$", s)
        if mh:
            lvl, txt = len(mh[1]), mh[2]
            if lvl == 1 and nazov == "Analýza":
                nazov = re.sub(r"[*`]", "", txt)
            out.append(f"<h{lvl}>{inline(txt)}</h{lvl}>")
            i += 1
            continue
        if s.startswith("|"):
            blok = []
            while i < len(riadky) and riadky[i].strip().startswith("|"):
                blok.append(riadky[i])
                i += 1
            out.append(tabulka(blok))
            continue
        if s.startswith(">"):
            blok = []
            while i < len(riadky) and riadky[i].strip().startswith(">"):
                blok.append(riadky[i].strip()[1:].strip())
                i += 1
            odseky, akt = [], []
            for b in blok + [""]:
                if b:
                    akt.append(b)
                elif akt:
                    odseky.append(" ".join(akt))
                    akt = []
            out.append("<blockquote>" + "".join(f"<p>{inline(o)}</p>" for o in odseky) + "</blockquote>")
            continue
        if re.match(r"^(-|\*|\d+\.)\s+", s):
            ol = bool(re.match(r"^\d+\.", s))
            polozky = []
            while i < len(riadky) and (re.match(r"^\s*(-|\*|\d+\.)\s+", riadky[i]) or (riadky[i].startswith("   ") and riadky[i].strip() and polozky)):
                t = riadky[i]
                if re.match(r"^\s*(-|\*|\d+\.)\s+", t):
                    polozky.append(re.sub(r"^\s*(-|\*|\d+\.)\s+", "", t))
                else:
                    polozky[-1] += " " + t.strip()
                i += 1
            tag = "ol" if ol else "ul"
            out.append(f"<{tag}>" + "".join(f"<li>{inline(p)}</li>" for p in polozky) + f"</{tag}>")
            continue
        if re.match(r"^-{3,}$", s):
            out.append("<hr>")
            i += 1
            continue
        if not s:
            i += 1
            continue
        odsek = [s]
        i += 1
        while i < len(riadky) and riadky[i].strip() and not re.match(r"^(#|\||>|```|-\s|\*\s|\d+\.\s|-{3,}$)", riadky[i].strip()):
            odsek.append(riadky[i].strip())
            i += 1
        out.append(f"<p>{inline(' '.join(odsek))}</p>")
    return nazov, popis, "\n".join(out)


def obal(nazov: str, telo: str, spat: str | None) -> str:
    hore = f'<a href="{spat}">← Všetky analýzy</a>' if spat else "<span></span>"
    return (f'<!doctype html><html lang="sk"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1">'
            f"<title>{html.escape(nazov)}</title><style>{CSS}</style></head><body><div class=\"page\">"
            f'<div class="top">{hore}<button class="btn" id="theme" type="button">◐ Režim</button></div>{telo}</div>{JS}</body></html>')


def obnov_index():
    REPORTY.mkdir(parents=True, exist_ok=True)
    karty = []
    for f in sorted(REPORTY.glob("*.html"), reverse=True):
        t = f.read_text(encoding="utf-8")
        nazov = re.search(r"<title>(.*?)</title>", t, re.S)
        popis = re.search(r'<meta name="popis" content="(.*?)">', t)
        datum = f.name[:10] if re.match(r"\d{4}-\d{2}-\d{2}", f.name) else ""
        d = f"{int(datum[8:10])}. {int(datum[5:7])}. {datum[:4]}" if datum else ""
        karty.append(f'<a class="card" href="reporty/{html.escape(f.name)}"><div class="d">{d}</div>'
                     f'<div class="t">{nazov[1] if nazov else html.escape(f.stem)}</div>'
                     f'<div class="p">{popis[1] if popis else ""}</div></a>')
    telo = ("<h1>Moje analýzy</h1><p style=\"color:var(--text2)\">Všetky investičné analýzy, najnovšie hore. "
            "Novú spravíš v Claude príkazom <code>/analyza</code>, <code>/padle-anjely</code> alebo <code>/rakety</code>.</p>"
            f'<div class="cards">{"".join(karty) or "<p>Zatiaľ žiadne analýzy.</p>"}</div>')
    (ANALYZY / "index.html").write_text(obal("Moje analýzy", telo, None), encoding="utf-8")


def preved(md_subor: Path) -> Path:
    nazov, popis, telo = md_na_html(md_subor.read_text(encoding="utf-8"))
    REPORTY.mkdir(parents=True, exist_ok=True)
    ciel = REPORTY / (md_subor.stem + ".html")
    stranka = obal(nazov, telo, "../index.html").replace(
        "</title>", f'</title><meta name="popis" content="{html.escape(popis)}">', 1)
    ciel.write_text(stranka, encoding="utf-8")
    obnov_index()
    return ciel


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")
    if len(sys.argv) < 2 or sys.argv[1] == "--index":
        obnov_index()
        print(f"Index: {ANALYZY / 'index.html'}")
    else:
        c = preved(Path(sys.argv[1]))
        print(f"Report: {c}")
        print(f"Index:  {ANALYZY / 'index.html'}  ({datetime.now():%d. %m. %Y %H:%M})")
