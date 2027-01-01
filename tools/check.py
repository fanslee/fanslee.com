# -*- coding: utf-8 -*-
"""Static checks for the built site: broken local links, missing images, CJK leakage.

Run: python tools/check.py
"""
from pathlib import Path
import re
import sys

ROOT = Path(__file__).resolve().parent.parent
CJK = re.compile(r"[\u3000-\u9fff\uff00-\uffef]")
LINK = re.compile(r'(?:href|src)="([^"]+)"')
problems = []

html_files = sorted(p for p in ROOT.rglob("*.html") if "old" not in p.parts)
for page in html_files:
    text = page.read_text(encoding="utf-8")
    for target in LINK.findall(text):
        if target.startswith(("http://", "https://", "mailto:", "#", "data:")):
            continue
        clean = target.split("#")[0].split("?")[0]
        if clean and not (page.parent / clean).resolve().exists():
            problems.append(f"{page.relative_to(ROOT)}: missing target {target}")
    body = re.sub(r"<script.*?</script>|<style.*?</style>", "", text, flags=re.S)
    body = re.sub(r"<[^>]+>", " ", body)
    if CJK.search(body):
        problems.append(f"{page.name}: CJK characters in body text")
    if '<ins class="adsbygoogle"' in text and 'data-ad-client="ca-pub-6287873141294419"' not in text:
        problems.append(f"{page.name}: ad unit without publisher id")
    if '<ins class="adsbygoogle"' in text and 'data-ad-slot="' not in text:
        problems.append(f"{page.name}: ad unit without slot")

for extra in ("ads.txt", "robots.txt", "sitemap.xml", "assets/css/site.css", "assets/favicon.svg"):
    if not (ROOT / extra).exists():
        problems.append(f"missing file {extra}")

words = sum(len(re.sub(r"<[^>]+>", " ", p.read_text(encoding='utf-8')).split()) for p in html_files)
print(f"pages: {len(html_files)}  approximate words: {words}")
if problems:
    print("PROBLEMS:")
    for p in problems:
        print(" -", p)
    sys.exit(1)
print("all checks passed")
