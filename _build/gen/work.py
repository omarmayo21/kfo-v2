from .content import (PROJECTS, CATS, COUNT, dataline, c, esc, t, SITE, LANGS)
from .ui import head, nav, footer, icon, url, section_head, SECTOR_ICON


def _hero_image(p):
    return p["images"][0] if p["images"] else ""


def index_page(lang):
    chips = [f'<button class="chip is-on" type="button" data-filter="all" aria-pressed="true">'
             f'{esc(c("projects.filterAll", lang, "All projects"))}<sup>{len(PROJECTS)}</sup></button>']
    for cat in CATS:
        n = COUNT.get(cat["slug"], 0)
        if not n:
            continue
        chips.append(f'<button class="chip" type="button" data-filter="{cat["slug"]}" aria-pressed="false">'
                     f'{esc(cat["title"].get(lang, ""))}<sup>{n}</sup></button>')

    rows = []
    for i, p in enumerate(PROJECTS, start=1):
        data = "".join(f'<span>{esc(x)}</span>' for x in dataline(p, lang)[1:])
        rows.append(f"""<a class="prow" href="{url(lang, '/work/' + p['slug'] + '/')}" data-sector="{p['cat']}" data-peek="{p['thumb']}">
      <span class="prow__num mono">{i:02d}</span>
      <span>
        <span class="prow__title">{esc(p['title'].get(lang, ''))}</span>
        <span class="prow__data"><bdi>{data}</bdi></span>
      </span>
      <span class="prow__cat">{esc(p['cat_title'].get(lang, ''))}</span>
      <span class="prow__arrow">{icon('arrow-up-right', 'ico')}</span>
    </a>""")

    hero = ""
    for p in PROJECTS:
        if p["cat"] == "healthcare" and len(p["images"]) >= 4:
            hero = p["images"][0]
            break
    hero = hero or _hero_image(PROJECTS[0])

    body = f"""<section class="phead">
  <div class="phead__media"><img src="{hero}" alt="" fetchpriority="high" decoding="async"></div>
  <div class="phead__inner wrap">
    <p class="eyebrow">{esc(c('pages.projects.label', lang, 'Our projects'))}</p>
    <h1 class="phead__title">{esc(c('pages.projects.heading', lang, 'Projects'))}</h1>
    <p class="phead__lede">{esc(c('pages.projects.text', lang, ''))}</p>
    <div class="phead__meta"><span>{len(PROJECTS)} {esc('projects' if lang == 'en' else 'مشروعاً')}</span><span>{len(CATS)} {esc('sectors' if lang == 'en' else 'قطاعات')}</span></div>
  </div>
</section>
<section class="section wrap" style="padding-block-start:clamp(28px,4vw,48px)">
  <div class="chips" data-filter-bar style="margin-block-end:clamp(20px,3vw,34px)">{''.join(chips)}</div>
  <div class="rows" style="border-top:0">{''.join(rows)}</div>
</section>"""
    title = f"{c('pages.projects.heading', lang, 'Projects')} — {c('hero.title1', lang, 'KFO')}"
    desc = c("meta.projects.description", lang, c("pages.projects.text", lang, ""))
    peek = '<div class="peek" data-peek-host><img alt=""></div>'
    return head(lang, title, desc, "/work/") + nav(lang, "work") + f'<main id="main">{body}</main>' + peek + footer(lang)


def project_page(lang, p, prev_p, next_p):
    plates = []
    imgs = p["images"]
    cap = f"{p['title'].get(lang, '')} &middot; {p['city'].get(lang, '')}"
    rest = len(imgs) - 1
    for i, src in enumerate(imgs, start=1):
        if i == 1:
            cls = "plate--lead"
        elif rest % 2 == 0 or i < len(imgs):
            cls = "plate--half"
        else:
            cls = "plate--lead"   # a lone last plate gets the full width
        plates.append(f"""<figure class="plate {cls}">
      <img src="{src}" alt="{esc(p['title'].get(lang, ''))}" loading="lazy" decoding="async">
      <figcaption><span>{esc(p['title'].get(lang, ''))} &middot; {esc(p['city'].get(lang, ''))}</span><span class="mono">{i:02d}</span></figcaption>
    </figure>""")

    specs = []
    for label_key, value in (
        ("projects.meta.client", p["client"].get(lang, "")),
        ("projects.meta.status", p["cap"].get(lang, "")),
        ("projects.meta.area", p["area"].get(lang, "")),
        ("projects.meta.services", p["scope"].get(lang, "")),
        ("projects.meta.location", p["city"].get(lang, "")),
        ("projects.meta.year", p["year"]),
    ):
        if value:
            specs.append(f'<div><dt>{esc(c(label_key, lang))}</dt><dd><bdi>{esc(value)}</bdi></dd></div>')

    meta = [p["cat_title"].get(lang, "")] + dataline(p, lang)[1:]
    meta_html = "".join(f"<span>{esc(x)}</span>" for x in meta if x)

    pager = ""
    if prev_p or next_p:
        left = (f'<a href="{url(lang, "/work/" + prev_p["slug"] + "/")}"><span>{esc(c("common.previous", lang, "Previous"))}</span>'
                f'<b>{esc(prev_p["title"].get(lang, ""))}</b></a>' if prev_p else "<a></a>")
        right = (f'<a href="{url(lang, "/work/" + next_p["slug"] + "/")}"><span>{esc(c("common.next", lang, "Next"))}</span>'
                 f'<b>{esc(next_p["title"].get(lang, ""))}</b></a>' if next_p else "<a></a>")
        pager = f'<div class="pager" style="margin-block-start:clamp(32px,5vw,64px)">{left}{right}</div>'

    body = f"""<section class="phead">
  <div class="phead__media"><img src="{imgs[0] if imgs else ''}" alt="" fetchpriority="high" decoding="async"></div>
  <div class="phead__inner wrap">
    <p class="eyebrow">{esc(p['cat_title'].get(lang, ''))}</p>
    <h1 class="phead__title">{esc(p['title'].get(lang, ''))}</h1>
    <div class="phead__meta"><bdi>{meta_html}</bdi></div>
  </div>
</section>
<section class="section wrap" style="padding-block-start:clamp(28px,4vw,48px)">
  <div class="split split--wide">
    <dl class="spec">{''.join(specs)}</dl>
    <div class="prose">
      <p>{esc(p['scope'].get(lang, ''))}</p>
      <p class="muted" style="font-size:13px;letter-spacing:.04em">{esc('Project images from the KFO archive.' if lang == 'en' else 'صور المشروع من أرشيف المكتب.')}</p>
      <a class="btn btn--outline" style="justify-self:start" href="{url(lang, '/work/')}">{esc(c('common.viewAll', lang, 'All projects'))}{icon('arrow-left' if lang == 'ar' else 'arrow-right', 'ico')}</a>
    </div>
  </div>
</section>
<section class="wrap" style="padding-block-end:clamp(40px,6vw,90px)">
  <div class="plates">{''.join(plates)}</div>
  {pager}
</section>"""
    title = f"{p['title'].get(lang, '')} — {c('hero.title1', lang, 'KFO')}"
    desc = f"{p['title'].get(lang, '')} · {p['cat_title'].get(lang, '')} · {p['city'].get(lang, '')}"
    return head(lang, title, desc, f"/work/{p['slug']}/") + nav(lang, "work") + f'<main id="main">{body}</main>' + footer(lang)


def all_project_pages(lang):
    out = {}
    for i, p in enumerate(PROJECTS):
        prev_p = PROJECTS[i - 1] if i > 0 else None
        next_p = PROJECTS[i + 1] if i + 1 < len(PROJECTS) else None
        out[f"work/{p['slug']}/index.html"] = project_page(lang, p, prev_p, next_p)
    return out
