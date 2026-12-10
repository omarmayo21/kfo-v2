from .common import (T, L, esc, url_for, img_tag, dline, PROJECTS, CATS, CAT_TITLE, COUNT, shell, write)


def work_index(lang):
    title = T(lang, "pages.projects.heading", "Projects")
    label = T(lang, "pages.projects.label", "Our projects")
    text = T(lang, "pages.projects.text", "")
    chips = [f'<button class="chip is-on" data-filter="all" aria-pressed="true">{esc(T(lang,"projects.filterAll","All"))}<sup>{len(PROJECTS)}</sup></button>']
    for c in CATS:
        n = COUNT.get(c["slug"], 0)
        if not n:
            continue
        chips.append(f'<button class="chip" data-filter="{c["slug"]}" aria-pressed="false">{esc(L(c["title"],lang))}<sup>{n}</sup></button>')

    cards = []
    for i, p in enumerate(PROJECTS):
        wide = " card--wide" if i == 0 else ""
        meta = " &middot; ".join(x for x in [L(CAT_TITLE.get(p["sector"], {}), lang), dline(p, lang, 3)] if x)
        cards.append(f"""<a class="card{wide}" href="{url_for(lang,'project',p['slug'])}" data-sector="{p['sector']}">
      <div class="card__frame">{img_tag(p['img'][0], esc(L(p['title'],lang)), '(min-width:860px) 50vw, 100vw')}</div>
      <div class="card__cap">
        <span class="card__num mono">{p['n']:02d}</span>
        <h2 class="card__title">{esc(L(p['title'],lang))}</h2>
        <span></span>
        <span class="card__meta"><bdi>{meta}</bdi></span>
      </div>
    </a>""")

    body = f"""<section class="phead wrap">
  <div class="phead__top">
    <div style="display:grid;gap:14px">
      <p class="eyebrow">{esc(label)}</p>
      <h1 class="display d1">{esc(title)}</h1>
    </div>
    <p class="phead__count">{len(PROJECTS)} {esc('projects' if lang=='en' else 'مشروعاً')}</p>
  </div>
  <p class="lede" style="max-width:56ch;margin-block-start:clamp(16px,2vw,24px)">{esc(text)}</p>
  <div class="filters" style="margin-block-start:clamp(24px,3.4vw,44px)" role="group" aria-label="{esc(T(lang,'projects.filterLabel','Filter projects by category'))}">{''.join(chips)}</div>
</section>
<section class="wrap" style="padding-block-end:clamp(56px,8vw,120px)">
  <div class="grid-work">{''.join(cards)}</div>
  <p class="empty" hidden>{esc(T(lang,'projects.noProjects',''))}</p>
</section>"""
    path = "work/index.html" if lang == "en" else "ar/work/index.html"
    write(lang, "work", path, shell(lang, "work", T(lang, "meta.projects.title", "Projects") + " | KFO",
                                    T(lang, "meta.projects.description", ""), body))


def b(u):
    return u.split("?")[0]


def spec_rows(lang, p):
    idx = 2 if lang == "ar" else 0
    rows = []
    for pair in p["pairs"]:
        label = pair[idx] or pair[0]
        value = pair[idx + 1] or pair[1]
        if value:
            rows.append((label, value))
    return rows


def project(lang, p):
    sector = L(CAT_TITLE.get(p["sector"], {}), lang)
    city = dline(p, lang, 1).replace(" &middot; ", "") or L(p["location"], lang)
    rows = spec_rows(lang, p)
    spech = "".join(f"<div><dt>{esc(k)}</dt><dd><bdi>{esc(v)}</bdi></dd></div>" for k, v in rows)
    from .common import norm
    over = " &middot; ".join(x for x in [sector, norm(L(p["location"], lang))] if x)

    imgs = p["img"]
    lead = imgs[0]
    rest = imgs[1:]
    plates = []
    i = 0
    chunk = 0
    while i < len(rest):
        if chunk % 3 == 0:
            plates.append(f'<figure><img src="{b(rest[i])}?w=1800&q=82&auto=format" alt="{esc(L(p["title"],lang))}" loading="lazy" decoding="async"><figcaption><span>{esc(L(p["title"],lang))} &middot; {esc(city)}</span><span class="mono">{i+2:02d}</span></figcaption></figure>')
            i += 1
        else:
            pair = rest[i:i + 2]
            inner = "".join(f'<figure><img src="{b(u)}?w=1100&q=80&auto=format" alt="{esc(L(p["title"],lang))}" loading="lazy" decoding="async"><figcaption><span>{esc(L(p["title"],lang))} &middot; {esc(city)}</span><span class="mono">{i+j+2:02d}</span></figcaption></figure>' for j, u in enumerate(pair))
            plates.append(f'<div class="plates--pair">{inner}</div>')
            i += len(pair)
        chunk += 1

    idx = [q["slug"] for q in PROJECTS].index(p["slug"])
    prev_p = PROJECTS[idx - 1] if idx > 0 else PROJECTS[-1]
    next_p = PROJECTS[idx + 1] if idx + 1 < len(PROJECTS) else PROJECTS[0]

    body = f"""<section class="pj-head wrap">
  <a class="pj-back" href="{url_for(lang,'work')}">&larr; {esc(T(lang,'projects.backToProjects','Back to projects'))}</a>
  <div style="display:grid;gap:16px">
    <p class="eyebrow">{over}</p>
    <h1 class="display d1" style="max-width:26ch">{esc(L(p['title'],lang))}</h1>
  </div>
  {"" if rows else f'<p class="lede">{esc(L(p["excerpt"],lang) or "")}</p>'}
  <dl class="spec">{spech}</dl>
</section>
<section class="wrap" style="padding-block-end:clamp(20px,3vw,32px)">
  <figure class="lead-plate"><img src="{b(lead)}?w=1900&q=84&auto=format" alt="{esc(L(p['title'],lang))}" fetchpriority="high" decoding="async">
    <figcaption><span>{esc(L(p['title'],lang))} &middot; {esc(city)}</span><span class="mono">01</span></figcaption>
  </figure>
</section>
<section class="wrap section--tight">
  <div class="plates">{''.join(plates)}</div>
  <p class="archive-note">{esc('Project images from the KFO archive.' if lang=='en' else 'صور المشروع من أرشيف مكتب خالد الفقيه.')}</p>
</section>
<section class="wrap" style="padding-block-end:clamp(56px,8vw,110px)">
  <nav class="pj-nav" aria-label="Project navigation">
    <a href="{url_for(lang,'project',prev_p['slug'])}"><span>&larr; {esc(T(lang,'projects.prevProject','Previous project'))}</span><b>{esc(L(prev_p['title'],lang))}</b></a>
    <a href="{url_for(lang,'project',next_p['slug'])}"><span>{esc(T(lang,'projects.nextProject','Next project'))} &rarr;</span><b>{esc(L(next_p['title'],lang))}</b></a>
  </nav>
</section>"""
    path = f"work/{p['slug']}/index.html" if lang == "en" else f"ar/work/{p['slug']}/index.html"
    title = f"{L(p['title'], lang)} | KFO"
    desc = L(p["excerpt"], lang) or L(p["title"], lang)
    write(lang, "work", path, shell(lang, "work", title, desc, body, slug=p["slug"], og=b(imgs[0]) + "?w=1200&q=80&auto=format"))


def build(lang):
    work_index(lang)
    for p in PROJECTS:
        project(lang, p)
