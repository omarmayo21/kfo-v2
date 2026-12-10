from .content import (SITE, PROJECTS, SERVICES, PROCESS, TEAM, CLIENTS, MILESTONES, STATS,
                      c, esc, LANGS, PHONE_HREF, WA_HREF, EMAIL_HREF)
from .ui import head, nav, footer, icon, url, section_head, SERVICE_ICON, PROCESS_ICON


def _phead(lang, image, eyebrow, title, lede="", meta=""):
    return f"""<section class="phead">
  <div class="phead__media"><img src="{image}" alt="" fetchpriority="high" decoding="async"></div>
  <div class="phead__inner wrap">
    <p class="eyebrow">{esc(eyebrow)}</p>
    <h1 class="phead__title">{esc(title)}</h1>
    {f'<p class="phead__lede">{esc(lede)}</p>' if lede else ''}
    {meta}
  </div>
</section>"""


def _wrap(lang, active, path, title, desc, body, image_ok=True):
    return head(lang, title, desc, path) + nav(lang, active) + f'<main id="main">{body}</main>' + footer(lang)


# ---------------------------------------------------------------- studio
def studio_page(lang):
    img = SITE["about_image"] or (SITE["heroes"][1] if len(SITE["heroes"]) > 1 else "")
    stats = "".join(
        f'<div class="statsband__cell" style="border-color:var(--line)">'
        f'<b class="mono" dir="ltr">{s["value"]}{esc(s["suffix"].get(lang, ""))}</b>'
        f'<span style="color:var(--mute)">{esc(s["label"].get(lang, ""))}</span></div>'
        for s in STATS)
    founder = TEAM[0] if TEAM else None
    quote = ""
    if founder and founder["bio"]:
        quote = (f'<p class="quote">&ldquo;{esc(founder["bio"][0])}&rdquo;</p>'
                 f'<p class="muted" style="margin-block-start:14px">{esc(founder["name"])} &middot; {esc(founder["role"])}</p>')

    story = f"""<section class="section wrap">
  <div class="split split--wide">
    <div data-reveal>
      <p class="eyebrow">{esc(c('pages.about.storyLabel', lang, 'Our story'))}</p>
      <h2 class="h2" style="margin-block:12px 22px">{esc(c('pages.about.storyHeading', lang, ''))}</h2>
      <div class="prose">
        <p>{esc(c('about.body', lang, ''))}</p>
        <p>{esc(c('pages.about.story1', lang, ''))}</p>
        <p>{esc(c('pages.about.story2', lang, ''))}</p>
      </div>
    </div>
    <figure class="media-frame" data-reveal><img src="{img}" alt="" loading="lazy" decoding="async"></figure>
  </div>
  <div class="timeline" style="margin-block-start:clamp(36px,5vw,72px)">
    {''.join(f'<div class="tl"><span class="tl__year mono">{esc(m["year"])}</span><span><span class="tl__title">{esc(m["title"].get(lang, ""))}</span><span class="muted">{esc(m["text"].get(lang, ""))}</span></span></div>' for m in MILESTONES)}
  </div>
</section>"""

    vision = f"""<section class="section wrap">
  <div class="split">
    <div data-reveal>
      <p class="eyebrow">{esc(c('pages.about.principlesLabel', lang, 'Our approach'))}</p>
      <h2 class="h2" style="margin-block:12px 20px">{esc(c('pages.about.principlesHeading', lang, ''))}</h2>
      <div class="prose"><p>{esc(c('pages.about.principlesText', lang, ''))}</p></div>
      <div class="svc" style="grid-template-columns:1fr;border-inline-start:0;margin-block-start:26px">
        {stats}
      </div>
    </div>
    <div data-reveal>
      {quote}
      <div class="people" style="grid-template-columns:1fr;margin-block-start:32px">
        {''.join(f'<div class="person"><span class="person__name">{esc(m["name"])}</span><span class="person__role">{esc(m["role"])}</span></div>' for m in TEAM)}
      </div>
    </div>
  </div>
</section>"""

    clients = f"""<section class="section wrap">
  {section_head(lang, c('clients.label', lang, 'Clients'), c('clients.title', lang, 'Our clients'))}
  <div class="logos">{''.join(f'<div class="logos__cell"><img src="{cl["logo"]}" alt="" loading="lazy" decoding="async"></div>' for cl in CLIENTS)}</div>
</section>"""

    hero_img = SITE["hero_alt"] or img
    body = (_phead(lang, hero_img, c("pages.about.storyLabel", lang, "About us"),
                   c("hero.title1", lang, "KFO") + " " + c("hero.title2", lang, ""),
                   c("hero.tagline", lang, ""))
            + story + vision + clients)
    title = f"{c('pages.about.storyLabel', lang, 'Studio')} — {c('hero.title1', lang, 'KFO')}"
    desc = c("meta.about.description", lang, c("hero.tagline", lang, ""))
    return _wrap(lang, "studio", "/studio/", title, desc, body)


# ---------------------------------------------------------------- services
def services_page(lang):
    cells = []
    for s in SERVICES:
        cells.append(f"""<div class="svc__item">
      {icon(SERVICE_ICON.get(s['item'], 'layers'), 'ico svc__ico')}
      <span class="svc__num mono">{esc(s['num'])}</span>
      <h3 class="svc__title">{esc(s['title'].get(lang, ''))}</h3>
      <p class="svc__desc">{esc(s['desc'].get(lang, ''))}</p>
    </div>""")

    steps = []
    for i, p in enumerate(PROCESS):
        steps.append(f"""<div class="svc__item">
      {icon(PROCESS_ICON[i % len(PROCESS_ICON)], 'ico svc__ico')}
      <span class="svc__num mono">{esc(p['num'])}</span>
      <h3 class="svc__title">{esc(p['title'].get(lang, ''))}</h3>
      <p class="svc__desc">{esc(p['desc'].get(lang, ''))}</p>
    </div>""")

    body = (_phead(lang, SITE["hero_alt"],
                   c("pages.services.label", lang, "Our services"),
                   c("pages.services.heading", lang, "Services"),
                   c("pages.services.text", lang, ""))
            + f"""<section class="section wrap">
  <div class="svc">{''.join(cells)}</div>
</section>
<section class="section wrap">
  {section_head(lang, c('services.processLabel', lang, 'Our process'), c('services.processHeading', lang, 'Process'), c('services.text', lang, ''))}
  <div class="svc" style="grid-template-columns:repeat(4,minmax(0,1fr))">{''.join(steps)}</div>
</section>
<section class="cta">
  <div class="cta__media"><img src="{SITE['cta_image']}" alt="" loading="lazy" decoding="async"></div>
  <div class="cta__inner wrap">
    <h2 class="cta__title">{esc(c('services.ctaHeading', lang, ''))}</h2>
    <a class="btn btn--light" href="{url(lang, '/contact/')}">{esc(c('cta.button', lang, 'Get a quote'))}{icon('arrow-right', 'ico')}</a>
  </div>
</section>""")
    title = f"{c('pages.services.heading', lang, 'Services')} — {c('hero.title1', lang, 'KFO')}"
    desc = c("meta.services.description", lang, c("pages.services.text", lang, ""))
    return _wrap(lang, "services", "/services/", title, desc, body)


# ---------------------------------------------------------------- contact
def contact_page(lang):
    hours = c("pages.contact.hours", lang, "")
    blocks = f"""<div class="cblock">
      <span class="cblock__label">{icon('phone', 'ico')}{esc(c('footer.phoneLabel', lang, 'Phone'))}</span>
      <span class="cblock__value"><a href="{PHONE_HREF}" dir="ltr">{esc(SITE['phone'])}</a></span>
    </div>
    <div class="cblock">
      <span class="cblock__label">{icon('brand-whatsapp', 'ico')}{esc(c('footer.whatsappLabel', lang, 'WhatsApp'))}</span>
      <span class="cblock__value"><a href="{WA_HREF}" target="_blank" rel="noopener" dir="ltr">{esc(SITE['whatsapp'])}</a></span>
    </div>
    <div class="cblock">
      <span class="cblock__label">{icon('mail', 'ico')}{esc(c('footer.emailLabel', lang, 'Email'))}</span>
      <span class="cblock__value"><a href="{EMAIL_HREF}">{esc(SITE['email'])}</a></span>
    </div>
    <div class="cblock">
      <span class="cblock__label">{icon('map-pin', 'ico')}{esc(c('footer.addressLabel', lang, 'Address'))}</span>
      <span class="cblock__value">{esc(SITE['address'][lang])}</span>
    </div>"""
    if hours:
        blocks += f"""<div class="cblock">
      <span class="cblock__label">{icon('clock', 'ico')}{esc(c('pages.contact.hoursLabel', lang, 'Hours'))}</span>
      <span class="cblock__value">{esc(hours)}</span>
    </div>"""

    map_img = SITE["map_image"] or SITE["about_image"]
    body = (_phead(lang, SITE["hero"], c("pages.contact.label", lang, "Contact"),
                   c("pages.contact.heading", lang, "Contact"), c("pages.contact.text", lang, ""))
            + f"""<section class="section wrap">
  <div class="contact-grid">
    <div data-reveal>
      <h2 class="h3" style="margin-block-end:10px">{esc(c('pages.contact.detailsHeading', lang, 'Contact details'))}</h2>
      {blocks}
      <a class="btn btn--solid" style="margin-block-start:26px" href="{WA_HREF}" target="_blank" rel="noopener">
        {icon('brand-whatsapp', 'ico', light=True)}{esc(c('pages.contact.whatsappCta', lang, 'Chat on WhatsApp'))}
      </a>
    </div>
    <div data-reveal>
      <figure class="map"><img src="{map_img}" alt="" loading="lazy" decoding="async"></figure>
      <p class="muted" style="margin-block-start:16px;font-size:14px">{esc(SITE['address'][lang])} &middot; {esc(SITE['city'][lang])}</p>
      <a class="btn btn--outline" style="margin-block-start:18px" href="https://maps.google.com/?q={esc(SITE['address']['en'])}" target="_blank" rel="noopener">
        {icon('map-pin', 'ico')}{esc('Open in Maps' if lang == 'en' else 'افتح في الخرائط')}
      </a>
    </div>
  </div>
</section>""")
    title = f"{c('pages.contact.heading', lang, 'Contact')} — {c('hero.title1', lang, 'KFO')}"
    desc = c("meta.contact.description", lang, c("pages.contact.text", lang, ""))
    return _wrap(lang, "contact", "/contact/", title, desc, body)


# ---------------------------------------------------------------- 404
def not_found_page(lang):
    body = f"""<section class="section wrap" style="min-height:70svh;display:grid;align-content:center;justify-items:start;gap:18px;padding-block-start:calc(var(--nav-h) + 60px)">
  <p class="eyebrow">404</p>
  <h1 class="h1">{esc(c('notFound.title', lang, 'Page not found'))}</h1>
  <p class="lede">{esc(c('notFound.text', lang, ''))}</p>
  <a class="btn btn--solid" href="{url(lang, '/')}">{esc(c('notFound.backHome', lang, 'Back home'))}{icon('arrow-right', 'ico', light=True)}</a>
</section>"""
    return _wrap(lang, "", "/404.html", c("notFound.title", lang, "Not found"),
                 c("notFound.text", lang, ""), body)
