from .content import (SITE, PROJECTS, CATS, COUNT, SERVICES, TEAM, CLIENTS, STATS, MILESTONES,
                      dataline, c, esc, t, LANGS, PHONE_HREF, WA_HREF, EMAIL_HREF)
from .ui import head, nav, footer, icon, url, section_head, SECTOR_ICON, SERVICE_ICON


def hero(lang):
    stats = "".join(
        f'<div class="statsband__cell"><b class="mono" dir="ltr">{s["value"]}{esc(s["suffix"].get(lang, ""))}</b>'
        f'<span>{esc(s["label"].get(lang, ""))}</span></div>'
        for s in STATS
    )
    img = SITE["hero"]
    dl = (f'<a class="btn btn--outline-light" href="{SITE["pdf"]}" target="_blank" rel="noopener">'
          f'{esc(c("hero.downloadProfile", lang, "Company profile"))}{icon("download", "ico", light=True)}</a>'
          if SITE["pdf"] else "")
    return f"""<section class="hero" id="top">
  <div class="hero__media"><img src="{img}" alt="" fetchpriority="high" decoding="async"></div>
  <div class="hero__inner wrap">
    <p class="eyebrow hero__eyebrow">{esc(c('hero.title1', lang, ''))} &nbsp;·&nbsp; {esc(c('hero.title2', lang, ''))} &nbsp;·&nbsp; {esc(SITE['city'][lang])}</p>
    <h1 class="hero__title">{esc(c('hero.tagline', lang, ''))}</h1>
    <p class="hero__tagline">{esc(c('hero.caption', lang, ''))}</p>
    <div class="hero__actions">
      <a class="btn btn--light" href="{url(lang, '/work/')}">{esc(c('hero.ourProjects', lang, 'Projects'))}{icon('arrow-right', 'ico')}</a>
      {dl}
      <a class="hero__scroll" href="#about">{esc(c('hero.scroll', lang, 'Scroll'))}{icon('arrow-down', 'ico', light=True)}</a>
    </div>
  </div>
</section>
<section class="statsband"><div class="wrap">{stats}</div></section>"""


def statement(lang):
    jumps = [
        ("#sectors", c("categories.label", lang, "Sectors")),
        ("#projects", c("nav.projects", lang, "Projects")),
        ("#services", c("nav.services", lang, "Services")),
        ("#clients", c("clients.label", lang, "Clients")),
    ]
    jump_html = "".join(
        f'<li><a href="{href}">{esc(label)}{icon("arrow-up-right", "ico")}</a></li>' for href, label in jumps
    )
    return f"""<section class="statement-block wrap" id="about">
  <div class="statement-grid">
    <div class="statement" data-reveal>
      <p class="eyebrow">{esc(c('about.label', lang, 'About'))}</p>
      <p class="statement__text">{esc(c('pages.about.storyHeading', lang, ''))}</p>
      <p class="statement__body">{esc(c('about.body', lang, ''))}</p>
      <div class="statement__actions">
        <a class="btn btn--outline-light" href="{url(lang, '/studio/')}">{esc(c('common.readMore', lang, 'Read more'))}{icon('arrow-right', 'ico', light=True)}</a>
      </div>
    </div>
    <div class="jump" data-reveal>
      <ul>{jump_html}</ul>
    </div>
  </div>
</section>"""


def sectors(lang):
    rows = []
    for i, cat in enumerate(CATS, start=1):
        rows.append(f"""<a class="row" href="{url(lang, '/work/')}?sector={cat['slug']}" data-peek="{cat['image']}">
      <span class="row__num mono">{i:02d}</span>
      <span class="row__name">{esc(cat['title'].get(lang, ''))}</span>
      <span class="row__cap">{esc(cat['caption'].get(lang, ''))}</span>
      <span class="row__count mono">{COUNT.get(cat['slug'], 0):02d}</span>
      <span class="row__arrow">{icon('arrow-up-right', 'ico row__ico')}</span>
    </a>""")
    return f"""<section class="section wrap" id="sectors">
  {section_head(lang, c('categories.label', lang, 'Sectors'), c('categories.heading', lang, 'Our Projects'), c('categories.text', lang, ''), url(lang, '/work/'), c('categories.viewProjects', lang, 'View projects'))}
  <div class="rows" data-reveal>{''.join(rows)}</div>
</section>"""


def featured(lang):
    picks = [p for p in PROJECTS if p["featured"]]
    # Dallah Al Nakheel Medical Complex only has images with Dallah Hospital signage
    # burned into the render, so the card uses a clean Hawtat Sudair exterior instead.
    picks = [p for p in picks if p["slug"] != "dallah-al-nakheel-medical-complex"]
    picks.append(next(p for p in PROJECTS if p["slug"] == "hawtat-sudair-hospital-main-building-expansion"))
    if len(picks) < 3:
        rest = sorted([p for p in PROJECTS if p not in picks], key=lambda p: -len(p["images"]))
        picks += rest[: 6 - len(picks)]
    picks = picks[:6]
    cards = []
    for i, p in enumerate(picks, start=1):
        data = " &middot; ".join(esc(x) for x in dataline(p, lang, True))
        wide = " card--wide" if i == 1 else ""
        cards.append(f"""<a class="card{wide}" href="{url(lang, '/work/' + p['slug'] + '/')}" data-sector="{p['cat']}">
      <div class="card__frame"><img src="{p['thumb']}" alt="{esc(p['title'].get(lang, ''))}" loading="lazy" decoding="async"></div>
      <div class="card__body">
        <span class="card__num mono">{i:02d}</span>
        <span>
          <span class="card__title">{esc(p['title'].get(lang, ''))}</span>
          <span class="card__data" style="display:block"><bdi>{data}</bdi></span>
        </span>
        <span class="card__arrow">{icon('arrow-up-right', 'ico')}</span>
      </div>
    </a>""")
    return f"""<section class="section wrap" id="projects">
  {section_head(lang, c('projects.label', lang, 'Projects'), c('projects.heading', lang, 'Selected Projects'), c('projects.text', lang, ''), url(lang, '/work/'), c('projects.browseAll', lang, 'Browse projects'))}
  <div class="cards" data-reveal>{''.join(cards)}</div>
</section>"""


def services(lang):
    cells = []
    for s in SERVICES:
        cells.append(f"""<a class="svc__item" href="{url(lang, '/services/')}">
      {icon(SERVICE_ICON.get(s['item'], 'layers'), 'ico svc__ico')}
      <span class="svc__num mono">{esc(s['num'])}</span>
      <span class="svc__title">{esc(s['title'].get(lang, ''))}</span>
      <span class="svc__desc">{esc(s['desc'].get(lang, ''))}</span>
    </a>""")
    return f"""<section class="section wrap" id="services">
  {section_head(lang, c('services.label', lang, 'Services'), c('services.heading', lang, 'Services'), c('services.text', lang, ''), url(lang, '/services/'), c('services.exploreAll', lang, 'All services'))}
  <div class="svc" data-reveal>{''.join(cells)}</div>
</section>"""


def people(lang):
    rows = "".join(
        f'<div class="person"><span class="person__name">{esc(m["name"])}</span>'
        f'<span class="person__role">{esc(m["role"])}</span></div>'
        for m in TEAM
    )
    founder = TEAM[0] if TEAM else None
    quote = ""
    if founder and founder["bio"]:
        quote = (f'<p class="quote">&ldquo;{esc(founder["bio"][0])}&rdquo;</p>'
                 f'<p class="muted" style="margin-block-start:14px">{esc(founder["name"])} &middot; {esc(founder["role"])}</p>')
    return f"""<section class="section wrap">
  <div class="split split--wide">
    <div data-reveal>
      <p class="eyebrow">{esc(c('about.label', lang, 'About us'))}</p>
      <h2 class="h2" style="margin-block:12px 24px">{esc(c('stats.title', lang, 'In numbers'))}</h2>
      {quote}
      <div class="timeline" style="margin-block-start:34px">
        {''.join(f'<div class="tl"><span class="tl__year mono">{esc(m["year"])}</span><span><span class="tl__title">{esc(m["title"].get(lang, ""))}</span><span class="muted">{esc(m["text"].get(lang, ""))}</span></span></div>' for m in MILESTONES)}
      </div>
    </div>
    <div data-reveal>
      <p class="eyebrow" style="margin-block-end:16px">{len(TEAM)} &nbsp;{esc('people' if lang == 'en' else 'فريق')}</p>
      <div class="people" style="grid-template-columns:1fr">{rows}</div>
    </div>
  </div>
</section>"""


def clients(lang):
    cells = "".join(f'<div class="logos__cell"><img src="{cl["logo"]}" alt="" loading="lazy" decoding="async"></div>'
                    for cl in CLIENTS)
    return f"""<section class="section wrap" id="clients">
  {section_head(lang, '', c('clients.title', lang, 'Our Clients'), c('clients.text', lang, ''))}
  <div class="logos" data-reveal>{cells}</div>
</section>"""


def cta(lang):
    img = SITE["cta_image"] or (SITE["hero_alt"])
    return f"""<section class="cta">
  <div class="cta__media"><img src="{img}" alt="" loading="lazy" decoding="async"></div>
  <div class="cta__inner wrap">
    <p class="eyebrow" style="color:rgba(242,239,232,.7)">{esc(c('cta.label', lang, ''))}</p>
    <h2 class="cta__title">{esc(c('cta.heading', lang, ''))}</h2>
    <a class="btn btn--light" href="{url(lang, '/contact/')}">{esc(c('cta.button', lang, 'Get a quote'))}{icon('arrow-right', 'ico')}</a>
  </div>
</section>"""


def page(lang):
    body = (hero(lang) + statement(lang) + sectors(lang) + featured(lang) + services(lang)
            + people(lang) + clients(lang) + cta(lang))
    peek = '<div class="peek" data-peek-host><img alt=""></div>'
    title = f"{c('hero.title1', lang, 'KFO')} — {c('hero.title2', lang, '')}"
    desc = c("meta.home.description", lang, c("hero.tagline", lang, ""))
    return head(lang, title, desc, "/") + nav(lang, "home") + f'<main id="main">{body}</main>' + peek + footer(lang)
