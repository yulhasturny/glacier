"""Baut den Ordner publish/ aus index.html (für statisches Hosting, z. B. Netlify Drop).

Was passiert:
- index.html wird nach publish/index.html kopiert.
- Die Google-Fonts-Zeilen werden durch die lokale Schrift (publish/fonts/) ersetzt.
- Sonst bleibt alles gleich: Aussehen und Verhalten ändern sich nicht.

Aufruf (im Ordner glacier):  python3 publish-bauen.py
"""
from pathlib import Path

ROOT = Path(__file__).parent
SRC = ROOT / "index.html"
OUT = ROOT / "publish" / "index.html"

GOOGLE = (
    '<link rel="preconnect" href="https://fonts.googleapis.com">\n'
    '<link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>\n'
    '<link href="https://fonts.googleapis.com/css2?family=Inter+Tight:wght@300;400;500;600;700&display=swap" rel="stylesheet">\n'
)

LOCAL = """<style>
/* Inter Tight (SIL Open Font License, see fonts/ofl.txt), local copy of the Google Fonts files */
@font-face{font-family:'Inter Tight';font-style:normal;font-weight:300 700;font-display:swap;
  src:url('./fonts/inter-tight-latin-ext.woff2') format('woff2');
  unicode-range:U+0100-02BA,U+02BD-02C5,U+02C7-02CC,U+02CE-02D7,U+02DD-02FF,U+0304,U+0308,U+0329,U+1D00-1DBF,U+1E00-1E9F,U+1EF2-1EFF,U+2020,U+20A0-20AB,U+20AD-20C4,U+2113,U+2C60-2C7F,U+A720-A7FF}
@font-face{font-family:'Inter Tight';font-style:normal;font-weight:300 700;font-display:swap;
  src:url('./fonts/inter-tight-latin.woff2') format('woff2');
  unicode-range:U+0000-00FF,U+0131,U+0152-0153,U+02BB-02BC,U+02C6,U+02DA,U+02DC,U+0304,U+0308,U+0329,U+2000-206F,U+20AC,U+2122,U+2191,U+2193,U+2212,U+2215,U+FEFF,U+FFFD}
</style>
"""

html = SRC.read_text(encoding="utf-8")
if GOOGLE not in html:
    raise SystemExit("Google-Fonts-Zeilen in index.html nicht gefunden – bitte Claude fragen.")
html = html.replace(GOOGLE, LOCAL)

# Sicherheitscheck: nichts mehr von aussen laden
for bad in ("fonts.googleapis.com", "fonts.gstatic.com", "127.0.0.1", "localhost", "/Users/"):
    if bad in html:
        raise SystemExit(f"Achtung: '{bad}' steht noch in der Seite.")

OUT.parent.mkdir(exist_ok=True)
OUT.write_text(html, encoding="utf-8")
print("Fertig:", OUT.relative_to(ROOT))
