#!/usr/bin/env python3
"""Write sitemap.xml at the repo root from every published page that is not noindex.

Usage: python3 tools/sitemap.py
Each page is listed under its own canonical URL; lastmod is the date of the page's last commit.
Runs on its own and at the end of tools/detours/build.py, so new Detours posts are always listed."""
import pathlib, re, subprocess, datetime
from xml.sax.saxutils import escape

REPO = pathlib.Path(__file__).resolve().parent.parent
SITE = "https://tonyabdelmalak.com"
SKIP = {"docs", "tools", "knowledge", "workers", "node_modules", ".git", ".github", "_detours"}


def lastmod(p):
    out = subprocess.run(["git", "log", "-1", "--format=%cs", "--", str(p)], cwd=REPO,
                         capture_output=True, text=True).stdout.strip()
    return out or datetime.date.today().isoformat()


def pages():
    found = {}
    for p in sorted(REPO.rglob("*.html")):
        rel = p.relative_to(REPO)
        if any(part in SKIP for part in rel.parts) or ("chat-widget" in rel.parts):
            continue
        head = p.read_text(errors="ignore")[:8000]
        if re.search(r'<meta[^>]+name="robots"[^>]+noindex', head, re.I) or 'http-equiv="refresh"' in head.lower():
            continue
        m = re.search(r'<link[^>]+rel="canonical"[^>]+href="([^"]+)"', head)
        url = m.group(1) if m else SITE + "/" + str(rel).replace("index.html", "")
        if not url.startswith(SITE):
            continue
        found[url] = lastmod(rel)
    return found


def main():
    urls = pages()
    body = "".join(f"  <url><loc>{escape(u)}</loc><lastmod>{d}</lastmod></url>\n" for u, d in sorted(urls.items()))
    xml = f'<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n{body}</urlset>\n'
    (REPO / "sitemap.xml").write_text(xml)
    print(f"sitemap.xml: {len(urls)} pages")


if __name__ == "__main__":
    main()
