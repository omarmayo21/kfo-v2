import os, shutil, sys
from PIL import Image

sys.path.insert(0, "/tmp/build")
from gen import common, home, work, pages

ROOT = "/tmp/build"
DIST = f"{ROOT}/dist"

if os.path.isdir(DIST):
    shutil.rmtree(DIST)
os.makedirs(f"{DIST}/assets", exist_ok=True)

# static assets
shutil.copy(f"{ROOT}/src/site.css", f"{DIST}/assets/site.css")
shutil.copy(f"{ROOT}/src/site.js", f"{DIST}/assets/site.js")
for a in ("hero.jpg", "cta.jpg", "logo-mark.png", "logo-mark-light.png"):
    shutil.copy(f"{ROOT}/assets/{a}", f"{DIST}/assets/{a}")

# inverted logo for dark backgrounds
src = Image.open(f"{ROOT}/logo.png").convert("RGBA")
px = src.load()
w, h = src.size
for y in range(h):
    for x in range(w):
        r, g, b, a = px[x, y]
        if a < 8:
            continue
        if b > r + 20 and g > r:      # navy
            px[x, y] = (242, 237, 227, a)
        else:                          # grey
            px[x, y] = (150, 143, 129, a)
src.save(f"{DIST}/assets/logo-light.png")

# favicon
open(f"{DIST}/assets/favicon.svg", "w").write(
    '<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 64 64">'
    '<rect width="64" height="64" fill="#12120f"/>'
    '<text x="32" y="43" font-family="Georgia,serif" font-size="27" fill="#ece7dd" text-anchor="middle">KFO</text>'
    "</svg>"
)

for lang in common.LANGS:
    home.build(lang)
    work.build(lang)
    pages.build(lang)

pages.build_404()

# robots + sitemap
urls = []
for lang in common.LANGS:
    urls.append(common.url_for(lang, "home"))
    urls.append(common.url_for(lang, "work"))
    urls.append(common.url_for(lang, "studio"))
    urls.append(common.url_for(lang, "services"))
    urls.append(common.url_for(lang, "contact"))
    for p in common.PROJECTS:
        urls.append(common.url_for(lang, "project", p["slug"]))
base = os.environ.get("KFO_BASE", "https://kfo-v2.vercel.app")
open(f"{DIST}/sitemap.xml", "w").write(
    '<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n'
    + "".join(f"  <url><loc>{base}{u}</loc></url>\n" for u in urls)
    + "</urlset>\n"
)
open(f"{DIST}/robots.txt", "w").write(f"User-agent: *\nAllow: /\nSitemap: {base}/sitemap.xml\n")

n = sum(len(files) for _, _, files in os.walk(DIST))
print("pages/files:", n, "projects:", len(common.PROJECTS), "featured:", len(common.FEATURED))
