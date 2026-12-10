import os, shutil, sys, json

ROOT = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, ROOT)
DIST = os.path.join(ROOT, "dist")

from gen import home, work, pages
from gen.content import PROJECTS, LANGS, SITE

if os.path.isdir(DIST):
    shutil.rmtree(DIST)
os.makedirs(os.path.join(DIST, "assets"), exist_ok=True)

# static assets
shutil.copy(os.path.join(ROOT, "src/site.css"), os.path.join(DIST, "assets/site.css"))
shutil.copy(os.path.join(ROOT, "src/site.js"), os.path.join(DIST, "assets/site.js"))
for f in ("logo-mark.png", "logo-mark-light.png", "logo-light.png"):
    shutil.copy(os.path.join(ROOT, "assets", f), os.path.join(DIST, "assets", f))
shutil.copytree(os.path.join(ROOT, "assets/icons"), os.path.join(DIST, "assets/icons"), dirs_exist_ok=True)

open(os.path.join(DIST, "assets/favicon.svg"), "w").write(
    '<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 64 64">'
    '<rect width="64" height="64" fill="#0d1a2b"/>'
    '<text x="32" y="43" font-family="Georgia,serif" font-size="26" fill="#f2efe8" text-anchor="middle">KFO</text>'
    "</svg>")


def write(path, html):
    full = os.path.join(DIST, path)
    os.makedirs(os.path.dirname(full), exist_ok=True)
    with open(full, "w", encoding="utf-8") as f:
        f.write(html)


pages_out = []
for lang in LANGS:
    prefix = "" if lang == "en" else "ar/"
    write(f"{prefix}index.html", home.page(lang)); pages_out.append(f"/{prefix}")
    write(f"{prefix}work/index.html", work.index_page(lang)); pages_out.append(f"/{prefix}work/")
    write(f"{prefix}studio/index.html", pages.studio_page(lang)); pages_out.append(f"/{prefix}studio/")
    write(f"{prefix}services/index.html", pages.services_page(lang)); pages_out.append(f"/{prefix}services/")
    write(f"{prefix}contact/index.html", pages.contact_page(lang)); pages_out.append(f"/{prefix}contact/")
    write(f"{prefix}404.html", pages.not_found_page(lang))
    for path, html in work.all_project_pages(lang).items():
        write(f"{prefix}{path}", html)
        pages_out.append(f"/{prefix}{path.replace('index.html', '')}")

# 404 at the root, plus one per language folder so Vercel picks the nearest
write("404.html", pages.not_found_page("en"))

write("robots.txt", "User-agent: *\nAllow: /\nSitemap: https://kfoco.com/sitemap.xml\n")

urls = []
for p in sorted(set(pages_out)):
    urls.append(f'<url><loc>https://kfoco.com{p}</loc><changefreq>monthly</changefreq></url>')
write("sitemap.xml", '<?xml version="1.0" encoding="UTF-8"?>\n'
      '<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">' + "".join(urls) + "</urlset>")

count = sum(len(files) for _, _, files in os.walk(DIST))
print(f"built {count} files into {DIST}")
print(f"pages: {len(set(pages_out))}")
