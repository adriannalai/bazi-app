#!/usr/bin/env python3
"""Sync en/index.html from index.html.

- Patches the language switcher in index.html (idempotent):
  EN -> /en/ , 繁體 -> / (from /en/), 简体 -> stays on / (from /en/ goes to /).
- Generates en/index.html: same page, forces yincan-lang=en before i18n runs,
  html lang=en, English title, canonical https://yincanbazi.com/en/ .
Footer links are absolute (/about.html etc.) so they work from /en/ unchanged.
Run after every index.html update: python3 sync-en.py
"""
import pathlib, sys

ROOT = pathlib.Path(__file__).parent
INDEX = ROOT / "index.html"
EN_DIR = ROOT / "en"
EN_INDEX = EN_DIR / "index.html"

OLD_CLICK = 'b.addEventListener("click",function(){setLang(pair[0]);});'
NEW_CLICK = (
    'b.addEventListener("click",function(){var l=pair[0];'
    'var inEn=location.pathname.indexOf("/en/")===0||location.pathname==="/en";'
    'try{localStorage.setItem("yincan-lang",l);}catch(e){}'
    'if(l==="en"&&!inEn){location.href="/en/";return;}'
    'if(l!=="en"&&inEn){location.href="/";return;}'
    'setLang(l);});'
)

def main():
    html = INDEX.read_text(encoding="utf-8")
    if OLD_CLICK in html:
        html = html.replace(OLD_CLICK, NEW_CLICK, 1)
        INDEX.write_text(html, encoding="utf-8")
        print("patched switcher in index.html")
    elif NEW_CLICK not in html:
        sys.exit("switcher click handler not found; check index.html")

    en = html
    en = en.replace('<html lang="zh-Hant">', '<html lang="en">', 1)
    en = en.replace(
        "<title>銀燦八字｜探索你的出生密碼</title>",
        "<title>Yincan BaZi｜Explore your birth code</title>", 1)
    inject = (
        '<script>try{localStorage.setItem("yincan-lang","en");}catch(e){}</script>'
        '<link rel="canonical" href="https://yincanbazi.com/en/" />'
        '<link rel="alternate" hreflang="zh-Hant" href="https://yincanbazi.com/" />'
        '<link rel="alternate" hreflang="en" href="https://yincanbazi.com/en/" />'
    )
    marker = '<meta name="viewport"'
    if marker not in en:
        sys.exit("viewport meta not found")
    en = en.replace(marker, inject + "\n" + marker, 1)
    # relative footer/page links -> parent dir (absolute ones already fine)
    for page in ("about.html", "privacy.html", "contact.html"):
        en = en.replace(f'href="{page}"', f'href="../{page}"')
    EN_DIR.mkdir(exist_ok=True)
    EN_INDEX.write_text(en, encoding="utf-8")
    print(f"wrote {EN_INDEX} ({len(en)} chars)")

if __name__ == "__main__":
    main()
