#!/usr/bin/env python3
"""Sync en/index.html and sc/index.html from index.html.

- Patches the language switcher in index.html (idempotent):
  EN -> /en/ , 简体 -> /sc/ , 繁體 -> / .
- Generates en/index.html (forces yincan-lang=en, canonical /en/)
  and sc/index.html (forces yincan-lang=zh-Hans, canonical /sc/).
Footer links are absolute (/about.html etc.) so they work from subdirs.
Run after every index.html update: python3 sync-en.py
"""
import pathlib, sys

ROOT = pathlib.Path(__file__).parent
INDEX = ROOT / "index.html"

OLD_CLICKS = [
    'b.addEventListener("click",function(){setLang(pair[0]);});',
    'b.addEventListener("click",function(){var l=pair[0];var inEn=location.pathname.indexOf("/en/")===0||location.pathname==="/en";try{localStorage.setItem("yincan-lang",l);}catch(e){}if(l==="en"&&!inEn){location.href="/en/";return;}if(l!=="en"&&inEn){location.href="/";return;}setLang(l);});',
]
NEW_CLICK = (
    'b.addEventListener("click",function(){var l=pair[0];'
    'var target=l==="en"?"/en/":(l==="zh-Hans"?"/sc/":"/");'
    'try{localStorage.setItem("yincan-lang",l);}catch(e){}'
    'var p=location.pathname;'
    'var here=(p.indexOf("/en/")===0||p==="/en")?"/en/":((p.indexOf("/sc/")===0||p==="/sc")?"/sc/":"/");'
    'if(target!==here){location.href=target;return;}'
    'setLang(l);});'
)

VARIANTS = [
    # dir, lang, html lang, title, canonical
    ("en", "en", "en", "Yincan BaZi｜Explore your birth code", "https://yincanbazi.com/en/"),
    ("sc", "zh-Hans", "zh-Hans", "银灿八字｜探索你的出生密码", "https://yincanbazi.com/sc/"),
]

def main():
    html = INDEX.read_text(encoding="utf-8")
    patched = False
    for old in OLD_CLICKS:
        if old in html:
            html = html.replace(old, NEW_CLICK, 1)
            patched = True
            break
    if patched:
        INDEX.write_text(html, encoding="utf-8")
        print("patched switcher in index.html")
    elif NEW_CLICK not in html:
        sys.exit("switcher click handler not found; check index.html")

    for dirname, lang, html_lang, title, canonical in VARIANTS:
        page = html
        page = page.replace('<html lang="zh-Hant">', f'<html lang="{html_lang}">', 1)
        page = page.replace(
            "<title>銀燦八字｜探索你的出生密碼</title>",
            f"<title>{title}</title>", 1)
        inject = (
            f'<script>try{{localStorage.setItem("yincan-lang","{lang}");}}catch(e){{}}</script>'
            f'<link rel="canonical" href="{canonical}" />'
            '<link rel="alternate" hreflang="zh-Hant" href="https://yincanbazi.com/" />'
            '<link rel="alternate" hreflang="zh-Hans" href="https://yincanbazi.com/sc/" />'
            '<link rel="alternate" hreflang="en" href="https://yincanbazi.com/en/" />'
        )
        marker = '<meta name="viewport"'
        if marker not in page:
            sys.exit("viewport meta not found")
        page = page.replace(marker, inject + "\n" + marker, 1)
        for name in ("about.html", "privacy.html", "contact.html"):
            page = page.replace(f'href="{name}"', f'href="../{name}"')
        out_dir = ROOT / dirname
        out_dir.mkdir(exist_ok=True)
        out = out_dir / "index.html"
        out.write_text(page, encoding="utf-8")
        print(f"wrote {out} ({len(page)} chars)")

if __name__ == "__main__":
    main()
