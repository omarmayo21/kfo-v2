"""Page shell: head, navigation, footer, intro curtain, icon helper.

Every icon on the site is an <img> pointing at a real downloaded SVG file in /assets/icons.
Nothing here draws an icon with inline SVG paths or with CSS shapes.
"""
import os
from .content import SITE, c, esc, t, LANGS, PHONE_HREF, WA_HREF, EMAIL_HREF, CATS

ICON_DIR = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "assets", "icons")


def has_icon(name):
    return os.path.exists(os.path.join(ICON_DIR, name + ".svg"))


def icon(name, cls="ico", light=False, alt="", size=None):
    """An icon file from the downloaded set. Never inline-drawn."""
    f = name + ("-light" if light and has_icon(name + "-light") else "")
    if not has_icon(name):
        raise SystemExit(f"missing icon file: {name}.svg")
    style = f' style="width:{size}px;height:{size}px"' if size else ""
    a = f'alt="{esc(alt)}"' if alt else 'alt="" aria-hidden="true"'
    return f'<img class="{cls}" src="/assets/icons/{f}.svg" {a} width="24" height="24"{style} decoding="async">'


SECTOR_ICON = {
    "healthcare": "heart-pulse",
    "interior": "layers",
    "education": "graduation-cap",
    "industrial": "factory",
    "residential": "house",
    "hospitality": "bed-double",
    "offices-building": "briefcase",
    "transportation": "route",
}
SERVICE_ICON = {
    "engineering-consultancy": "drafting-compass",
    "construction-supervision": "clipboard-check",
    "design-services": "ruler",
    "project-management": "calendar-check",
    "architectural-design": "building-2",
    "medical-planning": "heart-pulse",
    "interior-design": "layers",
    "repurposing-renovation": "hard-hat",
    "planning": "file-text",
    "expert-engineers": "users",
    "renovation": "hard-hat",
    "designing-supervision": "drafting-compass",
}
PROCESS_ICON = ["file-text", "ruler", "clipboard-check", "check"]
SOCIAL_ICON = {"youtube": "brand-youtube", "twitter": "brand-x", "x": "brand-x",
               "linkedin": "brand-linkedin", "instagram": "brand-instagram",
               "pinterest": "brand-pinterest", "whatsapp": "brand-whatsapp"}

NAV = [
    ("work", "/work/", "nav.projects", "Projects"),
    ("services", "/services/", "nav.services", "Services"),
    ("studio", "/studio/", "nav.about", "Studio"),
    ("contact", "/contact/", "nav.contact", "Contact"),
]


def url(lang, path):
    return ("" if lang == "en" else "/ar") + path


def other_lang(lang):
    return "ar" if lang == "en" else "en"


def page_url(lang, path):
    """path is the language-neutral path, e.g. /work/ or /work/<slug>/"""
    return url(lang, path)


CSS_V = "2"
JS_V = "2"


def head(lang, title, desc, path="/", extra_class=""):
    alt = other_lang(lang)
    canonical = "https://kfoco.com" + url(lang, path)
    hreflang_alt = "https://kfoco.com" + url(alt, path)
    dir_attr = "rtl" if lang == "ar" else "ltr"
    return f"""<!doctype html>
<html lang="{lang}" dir="{dir_attr}">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{esc(title)}</title>
<meta name="description" content="{esc(desc)}">
<link rel="canonical" href="{canonical}">
<link rel="alternate" hreflang="{lang}" href="{canonical}">
<link rel="alternate" hreflang="{alt}" href="{hreflang_alt}">
<meta property="og:type" content="website">
<meta property="og:title" content="{esc(title)}">
<meta property="og:description" content="{esc(desc)}">
<meta property="og:image" content="{SITE['heroes'][0] if SITE['heroes'] else ''}">
<link rel="icon" href="/assets/favicon.svg" type="image/svg+xml">
<link rel="preconnect" href="https://fonts.googleapis.com">
<link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
<link rel="preconnect" href="https://cdn.sanity.io">
<link href="https://fonts.googleapis.com/css2?family=Archivo:wght@200;300;400;500;600&family=Newsreader:ital,opsz,wght@0,6..72,300;0,6..72,400;1,6..72,300&family=IBM+Plex+Sans+Arabic:wght@200;300;400;500;600&display=swap" rel="stylesheet">
<link rel="stylesheet" href="/assets/site.css?v={CSS_V}">
</head>
<body class="lang-{lang} {extra_class}">
<a class="skip" href="#main">{esc(c('a11y.title', lang, 'Skip to content'))}</a>
{intro(lang)}
"""


def intro(lang):
    """First-load curtain: the real logo file animates, then the site is revealed."""
    return f"""<div class="intro" id="intro" aria-hidden="true">
  <div class="intro__inner">
    <img class="intro__mark" src="/assets/logo-mark-light.png" alt="" width="112" height="112">
    <span class="intro__bar"><i></i></span>
    <span class="intro__word">{esc(c('hero.title1', lang, 'KFO'))}</span>
  </div>
  <button class="intro__skip" type="button" data-intro-skip>{esc(c('common.close', lang, 'Skip'))}</button>
</div>"""


def nav(lang, active=""):
    items = ""
    for key, path, ck, dflt in NAV:
        cls = "nav__link is-active" if key == active else "nav__link"
        cur = ' aria-current="page"' if key == active else ""
        items += (f'<li><a class="{cls}" href="{url(lang, path)}"{cur}>'
                  f'{esc(c(ck, lang, dflt))}</a></li>')
    alt = other_lang(lang)
    lang_label = "العربية" if lang == "en" else "English"
    return f"""<header class="nav" id="nav">
  <div class="nav__bar">
    <a class="nav__logo" href="{url(lang, '/')}" aria-label="{esc(c('nav.home', lang, 'Home'))}">
      <img class="nav__mark nav__mark--light" src="/assets/logo-mark-light.png" alt="KFO" width="76" height="35">
      <img class="nav__mark nav__mark--ink" src="/assets/logo-mark.png" alt="KFO" width="76" height="35">
    </a>
    <nav class="nav__menu" aria-label="{esc(c('nav.menu', lang, 'Menu'))}">
      <ul>{items}</ul>
    </nav>
    <div class="nav__end">
      <a class="nav__lang" href="{url(alt, '/' if not active else {'work': '/work/', 'services': '/services/', 'studio': '/studio/', 'contact': '/contact/'}.get(active, '/'))}">{esc(lang_label)}</a>
      <a class="btn btn--outline nav__cta" href="{url(lang, '/contact/')}">{esc(c('nav.getQuote', lang, 'Get a quote'))}</a>
      <button class="nav__burger" type="button" aria-expanded="false" aria-controls="mobilemenu" data-menu>
        {icon('menu', 'ico nav__burger-ico', light=True, alt=c('nav.menu', lang, 'Menu'))}
      </button>
    </div>
  </div>
  <div class="nav__mobile" id="mobilemenu" hidden>
    <ul>{items}</ul>
    <div class="nav__mobile-end">
      <a class="btn btn--solid" href="{url(lang, '/contact/')}">{esc(c('nav.getQuote', lang, 'Get a quote'))}</a>
      <a class="nav__lang" href="{url(alt, '/')}">{esc(lang_label)}</a>
    </div>
  </div>
</header>"""


def footer(lang):
    socials = "".join(
        f'<a class="foot__social" href="{esc(s.get("href", ""))}" target="_blank" rel="noopener"'
        f' aria-label="{esc(s.get("label", ""))}">{icon(SOCIAL_ICON.get(s.get("id", ""), "globe"), "ico", light=True)}</a>'
        for s in SITE["socials"] if s.get("href")
    )
    navlinks = "".join(f'<li><a href="{url(lang, p)}">{esc(c(k, lang, d))}</a></li>' for _, p, k, d in NAV)
    year = 2026
    return f"""<footer class="foot">
  <div class="wrap foot__grid">
    <div class="foot__brand">
      <img src="/assets/logo-mark-light.png" alt="KFO" width="56" height="56">
      <p>{esc(c('footer.about', lang, ''))}</p>
      <div class="foot__socials">{socials}</div>
    </div>
    <div class="foot__col">
      <h3>{esc(c('footer.getInTouch', lang, 'Get in touch'))}</h3>
      <ul class="foot__list">
        <li><a href="{PHONE_HREF}" dir="ltr">{esc(SITE['phone'])}</a></li>
        <li><a href="{EMAIL_HREF}">{esc(SITE['email'])}</a></li>
        <li><a href="{WA_HREF}" target="_blank" rel="noopener" dir="ltr">{esc(SITE['whatsapp'])}</a></li>
        <li class="foot__addr">{esc(SITE['address'][lang])}</li>
      </ul>
    </div>
    <div class="foot__col">
      <h3>{esc(c('nav.menu', lang, 'Menu'))}</h3>
      <ul class="foot__list">{navlinks}</ul>
    </div>
    <div class="foot__col foot__col--cta">
      <h3>{esc(c('cta.label', lang, ''))}</h3>
      <p>{esc(c('cta.heading', lang, ''))}</p>
      <a class="btn btn--outline-light" href="{url(lang, '/contact/')}">{esc(c('cta.button', lang, 'Contact us'))}{icon('arrow-up-right', 'ico', light=True)}</a>
    </div>
  </div>
  <div class="wrap foot__base">
    <span>&copy; {year} {esc(c('jsonLd.organizationName', lang, 'Khaled Alfagih Engineering Consultancy'))}</span>
    <a class="foot__top" href="#top">{esc(c('common.backToTop', lang, 'Back to top'))}{icon('arrow-up', 'ico', light=True)}</a>
  </div>
</footer>
<script src="/assets/site.js?v={JS_V}" defer></script>
</body>
</html>
"""


def section_head(lang, label, heading, text="", link=None, link_text=""):
    lk = ""
    if link:
        lk = (f'<a class="shead__link" href="{link}">{esc(link_text)}'
              f'{icon("arrow-right", "ico")}</a>')
    tx = f'<p class="shead__text">{esc(text)}</p>' if text else ""
    return f"""<div class="shead" data-reveal>
  <div class="shead__main">
    {f'<p class="eyebrow">{esc(label)}</p>' if label else ''}
    <h2 class="h2">{esc(heading)}</h2>
    {tx}
  </div>
  {lk}
</div>"""
