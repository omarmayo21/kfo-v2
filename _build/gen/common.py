import json, os, re, html, shutil, hashlib

BASE = os.environ.get("KFO_BASE", "https://kfo-v2.vercel.app")


def asset_v(name):
    with open(f"/tmp/build/src/{name}", "rb") as f:
        return hashlib.sha1(f.read()).hexdigest()[:8]

ROOT = "/tmp/build"
D = json.load(open(f"{ROOT}/content.json", encoding="utf-8"))
MSG = {l: json.load(open(f"/tmp/kfo/scripts/seed/messages/{l}.json", encoding="utf-8")) for l in ("en", "ar")}

LANGS = ("en", "ar")
SITE = D["site"]
PHONE = SITE["phone"]
PHONE_HREF = "tel:" + re.sub(r"[^+0-9]", "", PHONE)
WA = SITE["whatsapp"]
WA_HREF = "https://wa.me/" + re.sub(r"[^0-9]", "", WA)
EMAIL = SITE["email"]
PDF = "https://cdn.sanity.io/files/mrjotrl0/production/" + SITE["companyProfilePdf"]["asset"]["_ref"].split("-")[1] + ".pdf"

# ---------------------------------------------------------------- copy


def T(lang, path, default=""):
    node = MSG[lang]
    for part in path.split("."):
        if not isinstance(node, dict) or part not in node:
            return default
        node = node[part]
    if not isinstance(node, str):
        return default
    return "" if "TODO" in node else node


def L(obj, lang, default=""):
    """localized field from Sanity ({en:..,ar:..})"""
    if isinstance(obj, dict):
        v = obj.get(lang) or obj.get("en") or ""
        return "" if "TODO" in v else v
    return obj or default


def esc(s):
    return html.escape(s or "", quote=True)


# ---------------------------------------------------------------- urls


def url_for(lang, page="home", slug=None):
    p = "" if lang == "en" else "/ar"
    if page == "home":
        return (p or "") + "/"
    if page == "project":
        return f"{p}/work/{slug}/"
    return f"{p}/{page}/"


def alt_url(lang, page="home", slug=None):
    return url_for("ar" if lang == "en" else "en", page, slug)


# ---------------------------------------------------------------- images

def img_tag(url, alt, sizes="100vw", cls="", loading="lazy"):
    if not url:
        return ""
    m = re.match(r"(https://cdn\.sanity\.io/images/[^?]+?)-(\d+)x(\d+)\.(\w+)", url)
    if not m:
        return f'<img src="{esc(url)}" alt="{esc(alt)}" loading="{loading}" class="{cls}">'
    base, w, h, ext = m.group(1), int(m.group(2)), int(m.group(3)), m.group(4)
    path = f"{base}-{w}x{h}.{ext}"
    widths = [x for x in (480, 760, 1100, 1500, 1900) if x <= w] or [w]
    srcset = ", ".join(f"{path}?w={x}&q=78&auto=format {x}w" for x in widths)
    src = f"{path}?w={min(1500, w)}&q=80&auto=format"
    return (f'<img src="{src}" srcset="{srcset}" sizes="{sizes}" alt="{esc(alt)}" '
            f'loading="{loading}" decoding="async" class="{cls}" width="{w}" height="{h}">')


# ---------------------------------------------------------------- content model

CATS = []
for c in D["categories"]:
    CATS.append({
        "slug": c["slug"]["current"] if isinstance(c["slug"], dict) else c["slug"],
        "title": c["title"],
        "caption": c.get("caption") or {},
        "img": c.get("img"),
        "emphasis": c.get("emphasis", False),
    })

def norm(s):
    if not s:
        return s
    return (s.replace(" - KSA", ", KSA")
             .replace(" - المملكة العربية السعودية", "، المملكة العربية السعودية"))


CAT_TITLE_RAW = {}
for _c in D["categories"]:
    CAT_TITLE_RAW[_c["slug"]["current"] if isinstance(_c["slug"], dict) else _c["slug"]] = _c["title"]

PROJECTS = []
for i, p in enumerate(D["projects"], start=1):
    cat = (p.get("category") or {}).get("slug", {})
    cat_slug = cat.get("current") if isinstance(cat, dict) else cat
    en_lines = [l for l in ((p.get("body") or {}).get("en") or []) if ":" in l]
    ar_lines = [l for l in ((p.get("body") or {}).get("ar") or []) if ":" in l]
    AR_KEY = {
        "location": ("الموقع",),
        "scope of work": ("نطاق العمل",),
        "projects capacity": ("سعة المشروع", "السعة"),
        "total built area": ("إجمالي مساحة البناء", "المساحة الإجمالية", "مساحة البناء"),
        "land area": ("مساحة الأرض",),
        "client": ("العميل",),
    }
    ar_map = {}
    for line in ar_lines:
        ak, av = line.split(":", 1)
        ar_map[ak.strip()] = av.strip()

    def ar_for(label):
        for token in AR_KEY.get(label.lower(), ()):
            for ak, av in ar_map.items():
                if token in ak:
                    return ak, av
        return "", ""

    pairs = []
    for line in en_lines:
        k, v = line.split(":", 1)
        k = k.strip()
        ak, av = ar_for(k)
        if not ak:
            ak = AR_KEY.get(k.lower(), (k,))[0]
        pairs.append((k, v.strip(), ak, av))
    spec_by = {k.lower(): (k, v, ak, av) for k, v, ak, av in pairs}

    def part(key, field=None, lang="en"):
        idx = 2 if lang == "ar" else 0
        if key in spec_by and spec_by[key][idx + 1]:
            return spec_by[key][idx + 1]
        if field:
            return L(p.get(field) or {}, lang)
        return ""

    dl = {}
    for lang in ("en", "ar"):
        loc = norm(part("location", "location", lang))
        city = re.split(r"\s*[-–,]\s*", loc)[0] if loc else ""
        scope = part("scope of work", "services", lang)
        cap = part("projects capacity", "status", lang)
        area = part("total built area", "area", lang)
        sector_title = L(CAT_TITLE_RAW.get(cat_slug, {}), lang).lower()
        if scope and sector_title and scope.strip().lower() == sector_title.strip().lower():
            scope = ""
        dl[lang] = [x for x in (city, cap, area, scope) if x]

    PROJECTS.append({
        "n": i,
        "slug": p["slug"]["current"],
        "title": p["title"],
        "sector": cat_slug,
        "location": p.get("location") or {},
        "client": p.get("client") or {},
        "excerpt": p.get("excerpt") or {},
        "pairs": pairs,
        "dl": dl,
        "img": [x["u"] for x in p["img"]],
        "img_small": [x["small"] for x in p["img"]],
        "logo": p.get("logo"),
        "featured": bool(p.get("featured")),
    })


def dline(p, lang, n=3):
    return " &middot; ".join(p["dl"][lang][:n])


CAT_TITLE = {c["slug"]: c["title"] for c in CATS}
COUNT = {}
for p in PROJECTS:
    COUNT[p["sector"]] = COUNT.get(p["sector"], 0) + 1

STATS = [s for s in D["stats"]]
# the archive's own count is the only project number the site can stand behind:
# /work/ lists every project, so the stat must match it rather than a separate claim.
for _s in STATS:
    _lab = _s.get("label")
    _en = (_lab.get("en") if isinstance(_lab, dict) else str(_lab)) or ""
    if "project" in _en.lower():
        _s["value"] = str(len(PROJECTS))
CLIENTS = [c for c in D["clients"] if c.get("img")]
SERVICES = D["services"]
PROCESS = D["process"]
TEAM = sorted(D["team"], key=lambda t: t.get("order", 99))

FEATURED = [p for p in PROJECTS if p["featured"]]
if len(FEATURED) < 6:
    FEATURED += [p for p in PROJECTS if not p["featured"] and len(p["img"]) >= 10][: 6 - len(FEATURED)]
FEATURED = FEATURED[:6]

HERO = "/assets/hero.jpg"

# ---------------------------------------------------------------- chrome


def logo(lang):
    return ("https://cdn.sanity.io/images/mrjotrl0/production/6b66caeaf7504fa8ea8a3b57e03e2236df04446f-881x566.png?w=440&q=90&auto=format")


NAV = [("work", "projects"), ("studio", "about"), ("services", "services"), ("contact", "contact")]


def nav_label(lang, key):
    return T(lang, f"nav.{key}", key)


def header(lang, page, on_hero=False):
    cls = "hdr on-hero" if on_hero else "hdr"
    links = []
    for p, key in NAV:
        cur = ' aria-current="page"' if p == page else ""
        links.append(f'<a href="{url_for(lang, p)}"{cur}>{esc(nav_label(lang, key))}</a>')
    quote = T(lang, "nav.getQuote", "Get a Quote")
    langlabel = T(lang, "nav.language", "العربية")
    mlinks = "".join(
        f'<li><a class="mnav__link" href="{url_for(lang, p)}">{esc(nav_label(lang, key))}</a></li>' for p, key in NAV
    )
    return f"""<a class="skip" href="#main">{esc(T(lang,'nav.skipToContent','Skip to main content'))}</a>
<header class="{cls}">
  <a class="hdr__logo" href="{url_for(lang)}" aria-label="{esc(L(SITE['name'], lang))}">
    <img class="logo-dark" src="/assets/logo-mark.png" alt="{esc(L(SITE['shortName'], lang) or 'KFO')}" width="880" height="392">
    <img class="logo-light" src="/assets/logo-mark-light.png" alt="" width="880" height="392" aria-hidden="true">
  </a>
  <nav class="hdr__nav" aria-label="Primary">{''.join(links)}</nav>
  <div class="hdr__side">
    <a class="lang" href="{alt_url(lang, page)}" hreflang="{'ar' if lang == 'en' else 'en'}" lang="{'ar' if lang == 'en' else 'en'}">{esc(langlabel)}</a>
    <a class="hdr__cta" href="{url_for(lang,'contact')}">{esc(quote)}</a>
    <button class="burger" aria-label="{esc(T(lang,'nav.openMenu','Open menu'))}" aria-expanded="false" aria-controls="mnav"><span></span><span></span></button>
  </div>
</header>
<div class="mnav" id="mnav">
  <div class="mnav__top">
    <img class="logo-light" src="/assets/logo-mark-light.png" alt="KFO" height="30" width="67">
    <button class="mnav__close" aria-label="{esc(T(lang,'nav.closeMenu','Close menu'))}">&times;</button>
  </div>
  <nav aria-label="Mobile"><ul>{mlinks}</ul></nav>
  <div class="mnav__foot">
    <a href="{PHONE_HREF}" dir="ltr">{esc(PHONE)}</a>
    <a href="mailto:{EMAIL}">{EMAIL}</a>
    <span>{esc(L(SITE['address'], lang))}</span>
  </div>
</div>"""


def footer(lang):
    socials = "".join(f'<li><a href="{esc(s["href"])}" target="_blank" rel="noopener">{esc(s["label"])}</a></li>' for s in SITE["socials"])
    quick = "".join(f'<li><a href="{url_for(lang, p)}">{esc(nav_label(lang, k))}</a></li>' for p, k in NAV)
    quick += f'<li><a href="{PDF}" target="_blank" rel="noopener">{esc(T(lang,"hero.downloadProfile","Download Company Profile"))}</a></li>'
    return f"""<footer class="foot">
  <div class="wrap">
    <div class="foot__grid">
      <div>
        <h4>{esc(T(lang,'footer.aboutCompany','About Company'))}</h4>
        <p>{esc(L(SITE['name'], lang))}</p>
        <p style="margin-block-start:10px">{esc(T(lang,'footer.about',''))}</p>
      </div>
      <div>
        <h4>{esc(T(lang,'footer.getInTouch','Get in Touch'))}</h4>
        <address>
          {esc(L(SITE['address'], lang))}<br>
          <span style="color:rgba(236,231,221,.5)">{esc(T(lang,'footer.phoneLabel','Phone'))}</span> <a href="{PHONE_HREF}" dir="ltr">{esc(PHONE)}</a><br>
          <span style="color:rgba(236,231,221,.5)">{esc(T(lang,'footer.whatsappLabel','WhatsApp'))}</span> <a href="{WA_HREF}" target="_blank" rel="noopener" dir="ltr">{esc(WA)}</a><br>
          <span style="color:rgba(236,231,221,.5)">{esc(T(lang,'footer.emailLabel','Email'))}</span> <a href="mailto:{EMAIL}">{EMAIL}</a>
        </address>
      </div>
      <div>
        <h4>{esc(T(lang,'footer.followUs','Follow us'))}</h4>
        <ul>{socials}</ul>
        <h4 style="margin-block-start:22px">{esc(nav_label(lang,'menu'))}</h4>
        <ul>{quick}</ul>
      </div>
    </div>
    <div class="foot__wordmark" aria-hidden="true">KFO</div>
    <div class="foot__base">
      <span>{esc(T(lang,'footer.rights',''))}</span>
      <a href="{alt_url(lang)}" hreflang="{'ar' if lang=='en' else 'en'}">{esc(T(lang,'nav.language',''))}</a>
    </div>
  </div>
</footer>"""


def shell(lang, page, title, desc, body, slug=None, on_hero=False, og=HERO):
    direction = "rtl" if lang == "ar" else "ltr"
    canonical = url_for(lang, page, slug)
    return f"""<!doctype html>
<html lang="{lang}" dir="{direction}">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{esc(title)}</title>
<meta name="description" content="{esc(desc)}">
<link rel="canonical" href="{BASE}{canonical}">
<link rel="alternate" hreflang="{lang}" href="{BASE}{canonical}">
<link rel="alternate" hreflang="{'ar' if lang=='en' else 'en'}" href="{BASE}{alt_url(lang,page,slug)}">
<meta property="og:type" content="website">
<meta property="og:title" content="{esc(title)}">
<meta property="og:description" content="{esc(desc)}">
<meta property="og:image" content="{esc(og)}">
<meta name="theme-color" content="#12120f">
<link rel="icon" href="/assets/favicon.svg" type="image/svg+xml">
<link rel="preconnect" href="https://cdn.sanity.io">
<link rel="preconnect" href="https://fonts.googleapis.com">
<link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
<link href="https://fonts.googleapis.com/css2?family=Archivo:wght@400;500;600&family=IBM+Plex+Sans+Arabic:wght@300;400;500;600;700&family=Instrument+Serif:ital@0;1&display=swap" rel="stylesheet">
<link rel="stylesheet" href="/assets/site.css?v={asset_v('site.css')}">
</head>
<body>
{header(lang, page, on_hero)}
<main id="main">
{body}
</main>
{footer(lang)}
<script src="/assets/site.js?v={asset_v('site.js')}" defer></script>
</body>
</html>"""


def write(lang, page, path, html_str):
    full = os.path.join(ROOT, "dist", path.lstrip("/"))
    os.makedirs(os.path.dirname(full), exist_ok=True)
    with open(full, "w", encoding="utf-8") as f:
        f.write(html_str)
