from .common import (T, L, esc, url_for, img_tag, PROJECTS, CATS, STATS, CLIENTS, SERVICES, PROCESS, TEAM,
                     SITE, PDF, WA_HREF, PHONE_HREF, EMAIL, D, shell, write)

FOUNDING = next(m for m in D['milestones'] if m['year'] == '2004')['text']

INTERIOR = "https://cdn.sanity.io/images/mrjotrl0/production/d7981d9115c6b11deb05495549d1ae0a804ec867-925x641.jpg"


def numbers(lang):
    cells = "".join(
        f'<div class="numbers__cell"><b class="mono" dir="ltr">{s["value"]}{esc(L(s["suffix"], lang))}</b><span>{esc(L(s["label"], lang))}</span></div>'
        for s in STATS
    )
    return f'<section class="numbers"><div class="wrap numbers__grid">{cells}</div></section>'


def studio(lang):
    A = lambda k, d="": T(lang, f"pages.about.{k}", d)
    principles = "".join(
        f'<div class="principle" data-reveal><h3>{esc(L(A(f"principles.{k}.title"), lang))}</h3><p>{esc(L(A(f"principles.{k}.text"), lang))}</p></div>'
        for k in ("humanity", "flexibility", "functionality")
    )
    values = "".join(
        f'<div class="principle" data-reveal><h3>{esc(L(A(f"values.{k}.title"), lang))}</h3><p>{esc(L(A(f"values.{k}.text"), lang))}</p></div>'
        for k in ("teamwork", "client", "knowledge")
    )
    team = "".join(
        f'<div class="team__row"><span class="mono">{i:02d}</span><span>{esc(t["name"])}</span><span>{esc(t["role"])}</span></div>'
        for i, t in enumerate(TEAM, start=1)
    )
    logos = "".join(
        f'<a href="#" aria-label="{esc(T(lang,"clients.logoAlt","Client logo").replace("{n}", str(i)))}" style="pointer-events:none">'
        f'<img src="{esc(c["img"])}" alt="" loading="lazy" width="264" height="134"></a>'
        for i, c in enumerate(CLIENTS, start=1)
    )
    body = f"""<section class="phead wrap">
  <div class="phead__split">
    <div style="display:grid;gap:16px">
      <p class="eyebrow">{esc(A('storyLabel','Our story'))}</p>
      <h1 class="display d1">{esc(A('storyHeading','A practice built on precision and trust'))}</h1>
    </div>
    <p class="lede">{esc(A('story1',''))}</p>
  </div>
</section>
<section class="wrap" style="padding-block-end:clamp(40px,6vw,80px)">
  <figure class="lead-plate" data-reveal>{img_tag(INTERIOR, L(SITE['name'],lang), '100vw', '', 'eager')}</figure>
</section>
{numbers(lang)}
<section class="section wrap">
  <div class="section-head" data-reveal>
    <div style="display:grid;gap:14px">
      <p class="eyebrow">{esc(A('principlesLabel','Our approach'))}</p>
      <h2 class="display d2">{esc(A('principlesHeading','Our design principles'))}</h2>
    </div>
    <p class="lede" style="max-width:34ch">{esc(A('principlesText',''))}</p>
  </div>
  <div class="principles">{principles}</div>
</section>
<section class="section--tight wrap">
  <div class="section-head" data-reveal>
    <div style="display:grid;gap:14px">
      <p class="eyebrow">{esc(A('valuesLabel','Our values'))}</p>
      <h2 class="display d2">{esc(A('valuesHeading','What we stand for'))}</h2>
    </div>
  </div>
  <div class="principles">{values}</div>
</section>
<section class="section wrap">
  <div class="statement">
    <div class="statement__head" data-reveal>
      <p class="eyebrow">{esc(T(lang,'pages.about.timelineLabel','Our journey'))}</p>
      <h2 class="display d2">2004</h2>
    </div>
    <div class="statement__body" data-reveal>
      <p>{esc(L(FOUNDING, lang))}</p>
      <a class="btn btn--ink" href="{PDF}" target="_blank" rel="noopener">{esc(T(lang,'hero.downloadProfile','Download Company Profile'))}</a>
    </div>
  </div>
</section>
<section class="section--tight wrap">
  <div class="section-head" data-reveal>
    <div style="display:grid;gap:14px">
      <p class="eyebrow">{esc('The team' if lang=='en' else 'الفريق')}</p>
      <h2 class="display d2">{esc('People behind the drawings' if lang=='en' else 'الفريق خلف الرسومات')}</h2>
    </div>
  </div>
  <div class="team">{team}</div>
</section>
<section class="section--tight wrap" id="clients">
  <div class="section-head" data-reveal>
    <div style="display:grid;gap:14px">
      <p class="eyebrow">{esc(T(lang,'clients.label','Our Clients'))}</p>
      <h2 class="display d2">{esc(T(lang,'clients.gridHeading','Clients & Partners'))}</h2>
    </div>
    <p class="lede" style="max-width:38ch">{esc(T(lang,'clients.text',''))}</p>
  </div>
  <div class="logos">{logos}</div>
</section>"""
    path = "studio/index.html" if lang == "en" else "ar/studio/index.html"
    write(lang, "studio", path, shell(lang, "studio", T(lang, "meta.about.title", "About") + " | KFO",
                                      T(lang, "meta.about.description", ""), body))


def services(lang):
    S = lambda k, d="": T(lang, f"pages.services.{k}", d)
    rows = "".join(f"""<div class="svc" data-reveal>
      <span class="svc__num mono">{esc(s['number'])}</span>
      <h2 class="svc__title">{esc(L(s['title'],lang))}</h2>
      <p class="svc__text">{esc(L(s['description'],lang))}</p>
    </div>""" for s in SERVICES)
    steps = "".join(f"""<div class="step" data-reveal><span class="step__num mono">{esc(p['number'])}</span>
      <h3 class="step__title">{esc(L(p['title'],lang))}</h3><p>{esc(L(p['description'],lang))}</p></div>""" for p in PROCESS)
    body = f"""<section class="phead wrap">
  <div class="phead__split">
    <div style="display:grid;gap:16px">
      <p class="eyebrow">{esc(S('label','Our services'))}</p>
      <h1 class="display d1">{esc(S('heading','Engineering consultancy, end to end'))}</h1>
    </div>
    <p class="lede">{esc(S('text',''))}</p>
  </div>
</section>
<section class="wrap section--tight"><div class="svc-list">{rows}</div></section>
<section class="section wrap">
  <div class="section-head" data-reveal>
    <div style="display:grid;gap:14px">
      <p class="eyebrow">{esc(T(lang,'services.processLabel','Our process'))}</p>
      <h2 class="display d2">{esc(T(lang,'services.processHeading','From first sketch to handover'))}</h2>
    </div>
  </div>
  <div class="steps">{steps}</div>
</section>
<section class="cta">
  <div class="wrap cta__inner" data-reveal>
    <p class="eyebrow" style="color:rgba(236,231,221,.6)">{esc(T(lang,'services.ctaHeading',''))}</p>
    <h2 class="display d2">{esc(T(lang,'cta.heading',''))}</h2>
    <a class="btn" href="{url_for(lang,'contact')}">{esc(T(lang,'cta.button','Get a free quote'))}</a>
  </div>
</section>"""
    path = "services/index.html" if lang == "en" else "ar/services/index.html"
    write(lang, "services", path, shell(lang, "services", T(lang, "meta.services.title", "Services") + " | KFO",
                                        T(lang, "meta.services.description", ""), body))


def contact(lang):
    F = lambda k, d="": T(lang, f"footer.{k}", d)
    maps = "https://www.google.com/maps/search/?api=1&query=" + L(SITE["address"], "en").replace(" ", "+")
    items = [
        (F("phoneLabel", "Phone"), f'<a href="{PHONE_HREF}" dir="ltr">{esc(SITE["phone"])}</a>'),
        (F("whatsappLabel", "WhatsApp"), f'<a href="{WA_HREF}" target="_blank" rel="noopener" dir="ltr">{esc(SITE["whatsapp"])}</a>'),
        (F("emailLabel", "Email"), f'<a href="mailto:{EMAIL}">{EMAIL}</a>'),
        (F("addressLabel", "Address"), f'<a href="{esc(maps)}" target="_blank" rel="noopener">{esc(L(SITE["address"], lang))}</a>'),
    ]
    grid = "".join(f"<div class='contact-item'><dt>{esc(k)}</dt><dd>{v}</dd></div>" for k, v in items)
    socials = "".join(f'<li><a href="{esc(s["href"])}" target="_blank" rel="noopener">{esc(s["label"])}</a></li>' for s in SITE["socials"])
    body = f"""<section class="phead wrap">
  <div class="phead__split">
    <div style="display:grid;gap:16px">
      <p class="eyebrow">{esc(T(lang,'nav.contact','Contact'))}</p>
      <h1 class="display d1">{esc('Let us design your next project' if lang=='en' else 'لنصمم مشروعك القادم')}</h1>
    </div>
    <p class="lede">{esc(T(lang,'services.ctaHeading',''))}</p>
  </div>
</section>
<section class="wrap section--tight">
  <dl class="contact-grid">{grid}</dl>
</section>
<section class="wrap section--tight">
  <div class="statement">
    <div class="statement__head" data-reveal>
      <p class="eyebrow">{esc(T(lang,'footer.followUs','Follow us'))}</p>
      <h2 class="display d3">{esc(L(SITE['name'],lang))}</h2>
    </div>
    <div class="statement__body" data-reveal>
      <ul style="list-style:none;margin:0;padding:0;display:grid;gap:10px;font-size:15px">{socials}</ul>
      <a class="btn btn--ink" href="mailto:{EMAIL}">{esc(T(lang,'cta.button','Get a free quote'))}</a>
    </div>
  </div>
</section>"""
    path = "contact/index.html" if lang == "en" else "ar/contact/index.html"
    write(lang, "contact", path, shell(lang, "contact", T(lang, "meta.contact.title", "Contact") + " | KFO",
                                       T(lang, "meta.contact.description", ""), body))


def build(lang):
    studio(lang)
    services(lang)
    contact(lang)


def build_404():
    body = """<section class="phead wrap" style="min-height:60vh;display:grid;align-content:center;gap:20px">
  <p class="eyebrow">404</p>
  <h1 class="display d1">This page is not on the drawing.</h1>
  <p class="lede">The page you asked for does not exist. The work is still here.</p>
  <a class="btn btn--ink" href="/work/">Browse the projects</a>
</section>"""
    write("en", "home", "404.html", shell("en", "home", "Page not found | KFO", "Page not found.", body))
