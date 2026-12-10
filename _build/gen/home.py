from .common import (T, L, esc, url_for, img_tag, dline, PROJECTS, CATS, CAT_TITLE, COUNT, STATS, TEAM,
                     CLIENTS, SERVICES, FEATURED, HERO, SITE, PDF, WA_HREF, PHONE_HREF, EMAIL, shell, write)


def hero(lang):
    eyebrow = T(lang, "hero.eyebrow", "Engineering Consultancy")
    tag = T(lang, "hero.tagline", "")
    badge = T(lang, "hero.yearsBadge", "")
    stats = "".join(
        f'<div class="hero__stat"><b class="mono" dir="ltr">{s["value"]}{esc(L(s["suffix"], lang))}</b>'
        f'<span>{esc(L(s["label"], lang))}</span></div>'
        for s in STATS[1:4]
    )
    if lang == "en":
        title = '<span class="line1">Khaled Alfagih</span><span class="line2">Engineering<br>Consultancy</span>'
    else:
        title = '<span class="line1">خالد الفقيه</span><span class="line2">للاستشارات<br>الهندسية</span>'
    return f"""<section class="hero">
  <div class="hero__media">{img_tag(HERO, T(lang,'hero.slideAlt',''), '100vw', '', 'eager')}</div>
  <div class="hero__scrim"></div>
  <div class="wrap hero__inner">
    <div class="hero__top">
      <p class="eyebrow">{esc(eyebrow)}</p>
      <div class="hero__aside">
        <p class="eyebrow">Riyadh &middot; KSA</p>
        <p class="eyebrow">Since 2004</p>
      </div>
    </div>
    <h1 class="display d1 hero__title">{title}</h1>
    <div style="display:grid;gap:clamp(22px,3.4vw,40px)">
      <p class="hero__tag">{esc(tag)}</p>
      <p class="hero__cap">Majesty Hospital &middot; Riyadh, KSA</p>
      <div class="hero__bar">
        {stats}
        <a class="hero__cue" href="#practice"><i></i>{esc(T(lang,'hero.scroll','Scroll'))}</a>
      </div>
    </div>
  </div>
</section>"""


def statement(lang):
    label = T(lang, "about.label", "About us")
    heading = T(lang, "about.heading", "")
    body = T(lang, "about.body", "")
    meta = [
        (T(lang, "projects.meta.client", "Client") if False else ("Discipline" if lang == "en" else "التخصص"),
         "Healthcare planning & design" if lang == "en" else "تخطيط وتصميم المرافق الصحية"),
        ("Base" if lang == "en" else "المقر", L(SITE["city"], lang)),
        ("Founded" if lang == "en" else "التأسيس", "2004"),
        ("Classification" if lang == "en" else "التصنيف",
         "Balady, 1st" if lang == "en" else "بلدي، الأولى"),
    ]
    metah = "".join(f"<div><dt>{esc(k)}</dt><dd>{esc(v)}</dd></div>" for k, v in meta)
    return f"""<section class="section wrap" id="practice">
  <div class="statement">
    <div class="statement__head" data-reveal>
      <p class="eyebrow">{esc(label)}</p>
      <h2 class="display d2">{esc(heading)}</h2>
    </div>
    <div class="statement__body" data-reveal>
      <p>{esc(body)}</p>
      <dl class="statement__meta">{metah}</dl>
      <a class="btn btn--ink" href="{url_for(lang,'studio')}">{esc(T(lang,'about.continueReading','Continue reading'))}</a>
    </div>
  </div>
</section>"""


def numbers(lang):
    cells = "".join(
        f'<div class="numbers__cell"><b class="mono" dir="ltr">{s["value"]}{esc(L(s["suffix"], lang))}</b>'
        f'<span>{esc(L(s["label"], lang))}</span></div>'
        for s in STATS
    )
    return f"""<section class="numbers">
  <div class="wrap numbers__grid">{cells}</div>
</section>"""


def sectors(lang):
    rows = []
    for i, c in enumerate(CATS, start=1):
        cap = L(c["caption"], lang)
        rows.append(f"""<a class="index-row" href="{url_for(lang,'work')}?sector={c['slug']}" data-peek="{esc(c['img'] or '')}">
      <span class="index-row__num mono">{i:02d}</span>
      <span class="index-row__name">{esc(L(c['title'], lang))}</span>
      <span class="index-row__cap">{esc(cap)}</span>
      <span class="index-row__count mono">{COUNT.get(c['slug'],0):02d}</span>
      <span class="index-row__arrow" aria-hidden="true">&rarr;</span>
    </a>""")
    return f"""<section class="section wrap" id="sectors">
  <div class="section-head" data-reveal>
    <div style="display:grid;gap:14px">
      <p class="eyebrow">{esc(T(lang,'categories.label','Sectors'))}</p>
      <h2 class="display d2">{esc(T(lang,'categories.heading','Our Projects'))}</h2>
    </div>
    <p class="lede" style="max-width:34ch">{esc(T(lang,'categories.text',''))}</p>
  </div>
  <div class="index-list">{''.join(rows)}</div>
</section>
<div class="hover-peek" aria-hidden="true"><img alt=""></div>"""


def featured(lang):
    cards = []
    for idx, p in enumerate(FEATURED):
        wide = " card--wide" if idx in (0, len(FEATURED) - 1) else ""
        meta = " &middot; ".join(x for x in [L(CAT_TITLE.get(p["sector"], {}), lang), dline(p, lang, 3)] if x)
        cards.append(f"""<a class="card{wide}" href="{url_for(lang,'project',p['slug'])}" data-reveal>
      <div class="card__frame">{img_tag(p['img'][0], L(p['title'],lang), '(min-width:860px) 50vw, 100vw')}</div>
      <div class="card__cap">
        <span class="card__num mono">{p['n']:02d}</span>
        <h3 class="card__title">{esc(L(p['title'],lang))}</h3>
        <span></span>
        <span class="card__meta"><bdi>{meta}</bdi></span>
      </div>
    </a>""")
    return f"""<section class="section wrap" id="work">
  <div class="section-head" data-reveal>
    <div style="display:grid;gap:14px">
      <p class="eyebrow">{esc(T(lang,'projects.label','Our Projects'))}</p>
      <h2 class="display d2">{esc(T(lang,'projects.heading','Selected Projects'))}</h2>
    </div>
    <a class="btn btn--ink" href="{url_for(lang,'work')}">{esc(T(lang,'projects.browseAll','Browse our Projects'))}</a>
  </div>
  <div class="grid-work">{''.join(cards)}</div>
</section>"""


def services_teaser(lang):
    rows = "".join(f"""<div class="svc">
      <span class="svc__num mono">{esc(s['number'])}</span>
      <h3 class="svc__title">{esc(L(s['title'],lang))}</h3>
      <p class="svc__text">{esc(L(s['description'],lang))}</p>
    </div>""" for s in SERVICES)
    return f"""<section class="section wrap" id="services">
  <div class="section-head" data-reveal>
    <div style="display:grid;gap:14px">
      <p class="eyebrow">{esc(T(lang,'pages.services.label','Our services'))}</p>
      <h2 class="display d2">{esc(T(lang,'pages.services.heading','Engineering consultancy, end to end'))}</h2>
    </div>
    <a class="btn btn--ink" href="{url_for(lang,'services')}">{esc(T(lang,'services.exploreAll','Explore all services'))}</a>
  </div>
  <div class="svc-list">{rows}</div>
</section>"""


def people(lang):
    V = lambda k, f: T(lang, f"pages.about.values.{k}.{f}", "")
    values = "".join(
        f'<div class="principle"><h3>{esc(V(k, "title"))}</h3><p>{esc(V(k, "text"))}</p></div>'
        for k in ("teamwork", "client", "knowledge")
    )
    team = "".join(
        f'<div class="team__row"><span class="mono">{i:02d}</span><span>{esc(t["name"])}</span><span>{esc(t["role"])}</span></div>'
        for i, t in enumerate(TEAM, start=1)
    )
    return f"""<section class="section wrap" id="practice-people">
  <div class="section-head" data-reveal>
    <div style="display:grid;gap:14px">
      <p class="eyebrow">{esc(T(lang,'pages.about.valuesLabel','Our values'))}</p>
      <h2 class="display d2">{esc(T(lang,'pages.about.valuesHeading','What we stand for'))}</h2>
    </div>
    <a class="btn btn--ink" href="{url_for(lang,'studio')}">{esc(T(lang,'about.continueReading','Continue reading'))}</a>
  </div>
  <div class="statement">
    <div class="principles" style="grid-template-columns:1fr">{values}</div>
    <div class="team">{team}</div>
  </div>
</section>"""


def clients(lang):
    logos = "".join(
        f'<a href="{url_for(lang,"studio")}#clients" aria-label="{esc(T(lang,"clients.logoAlt","Client logo").replace("{n}", str(i)))}">'
        f'<img src="{esc(c["img"])}" alt="" loading="lazy" width="264" height="134"></a>'
        for i, c in enumerate(CLIENTS[:24], start=1)
    )
    return f"""<section class="section--tight wrap" id="clients">
  <div class="section-head" data-reveal>
    <div style="display:grid;gap:14px">
      <p class="eyebrow">{esc(T(lang,'clients.label','Our Clients'))}</p>
      <h2 class="display d2">{esc(T(lang,'clients.title','Our Clients … Our Partners'))}</h2>
    </div>
    <p class="lede" style="max-width:38ch">{esc(T(lang,'clients.text',''))}</p>
  </div>
  <div class="logos">{logos}</div>
</section>"""


def cta(lang):
    return f"""<section class="cta">
  <div class="cta__bg"><img src="/assets/cta.jpg" alt="" loading="lazy" decoding="async"></div>
  <div class="wrap cta__inner" data-reveal>
    <p class="eyebrow" style="color:rgba(236,231,221,.6)">{esc(T(lang,'cta.label',''))}</p>
    <h2 class="display d2">{esc(T(lang,'cta.heading',''))}</h2>
    <a class="btn" href="{url_for(lang,'contact')}">{esc(T(lang,'cta.button','Get a free quote'))}</a>
  </div>
</section>"""


def build(lang):
    title = T(lang, "meta.home.title", "") or L(SITE["name"], lang)
    desc = T(lang, "meta.home.description", "")
    body = hero(lang) + statement(lang) + numbers(lang) + sectors(lang) + featured(lang) + services_teaser(lang) + people(lang) + clients(lang) + cta(lang)
    path = "index.html" if lang == "en" else "ar/index.html"
    write(lang, "home", path, shell(lang, "home", title, desc, body, on_hero=True))
