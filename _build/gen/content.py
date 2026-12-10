"""Content layer: everything comes from the KFO archive (Sanity dataset mrjotrl0/production).

Nothing here is authored copy. Strings that still carry the client's TODO placeholder are
dropped by t(), so a placeholder can never reach a page.
"""
import json, os, re, html

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
RAW = json.load(open(os.path.join(ROOT, "raw.json"), encoding="utf-8"))

PROJECT_ID = "mrjotrl0"
DATASET = "production"
CDN = f"https://cdn.sanity.io/images/{PROJECT_ID}/{DATASET}/"

LANGS = ("en", "ar")


def esc(s):
    return html.escape(str(s), quote=True)


def t(obj, lang):
    """localised field -> string, empty when missing or a TODO placeholder"""
    if isinstance(obj, dict):
        v = obj.get(lang) or obj.get("en") or ""
    else:
        v = obj or ""
    v = str(v).strip()
    return "" if "TODO" in v.upper() else v


def img(ref, w=1600, q=82):
    """Sanity image ref -> cdn url. Keeps the original asset path, only width/quality vary."""
    if not ref:
        return ""
    if isinstance(ref, dict):
        ref = ref.get("asset", {}).get("_ref", "")
    m = re.match(r"image-([0-9a-f]+)-(\d+x\d+)-(\w+)", ref)
    if not m:
        return ""
    h, dims, ext = m.groups()
    return f"{CDN}{h}-{dims}.{ext}?w={w}&q={q}&auto=format"


# ---------------------------------------------------------------- UI copy
UI = {}
for g in RAW["uiTextGroup"]:
    for item in g["items"]:
        UI[item["key"]] = {"en": item.get("en", ""), "ar": item.get("ar", "")}


def c(key, lang, default=""):
    """UI copy by key"""
    v = UI.get(key, {}).get(lang, "")
    if not v or "TODO" in v.upper():
        return default
    return v


# ---------------------------------------------------------------- site settings
_ss = RAW["siteSettings"][0]
SITE = {
    "phone": _ss.get("phone", ""),
    "whatsapp": _ss.get("whatsapp", ""),
    "email": _ss.get("email", ""),
    "address": {l: t(_ss.get("address"), l) for l in LANGS},
    "city": {l: t(_ss.get("city"), l) for l in LANGS},
    "heroes": [img(s["asset"]["_ref"], 2000, 80) for s in _ss.get("heroSlides", [])],
    "about_image": img(_ss.get("aboutImage", {}).get("asset", {}).get("_ref"), 1800, 80),
    "cta_image": img(_ss.get("ctaBackground", {}).get("asset", {}).get("_ref"), 1800, 80),
    "map_image": img(_ss.get("mapImage", {}).get("asset", {}).get("_ref"), 1400, 80),
    "pdf": "",
    "socials": _ss.get("socials", []) or [],
}
_pdf = _ss.get("companyProfilePdf", {}).get("asset", {}).get("_ref", "")
if _pdf.startswith("file-"):
    SITE["pdf"] = f"https://cdn.sanity.io/files/{PROJECT_ID}/{DATASET}/{_pdf.split('-')[1]}.pdf"

# The archive's first hero slide is a "Company Profile and Credentials" title card, not a
# photograph, so the hero uses the archive's hospital render instead and the title card is dropped.
_heroes = SITE["heroes"]
SITE["hero"] = _heroes[2] if len(_heroes) > 2 else (_heroes[0] if _heroes else "")
SITE["hero_alt"] = _heroes[1] if len(_heroes) > 1 else SITE["hero"]
_about_pick = next((p for p in RAW["project"]
                    if p["slug"]["current"] == "dallah-psychiatric-hospital-dirab"), None)
SITE["about_image"] = (img(_about_pick["images"][0]["asset"]["_ref"], 1600, 82)
                       if _about_pick and _about_pick.get("images") else SITE["hero"])
SITE["cta_image"] = _heroes[1] if len(_heroes) > 1 else SITE["hero"]

PHONE_HREF = "tel:" + re.sub(r"[^+0-9]", "", SITE["phone"])
WA_HREF = "https://wa.me/" + re.sub(r"[^0-9]", "", SITE["whatsapp"])
EMAIL_HREF = "mailto:" + SITE["email"]

# ---------------------------------------------------------------- categories
CATS = sorted(RAW["category"], key=lambda x: x.get("order", 99))
CATS = [{
    "slug": x["slug"]["current"],
    "title": {l: t(x.get("title"), l) for l in LANGS},
    "caption": {l: t(x.get("caption"), l) for l in LANGS},
    "image": img(x.get("image", {}).get("asset", {}).get("_ref"), 900, 80),
    "emphasis": bool(x.get("emphasis")),
} for x in CATS]
CAT_BY_SLUG = {x["slug"]: x for x in CATS}

# ---------------------------------------------------------------- projects
AR2LAT = str.maketrans("٠١٢٣٤٥٦٧٨٩", "0123456789")
UNITS_AR = {
    "Beds": "سرير", "Bed": "سرير", "Units": "وحدة", "Unit": "وحدة", "Clinics": "عيادة",
    "Clinic": "عيادة", "Palettes": "لوحة", "Students": "طالب", "Rooms": "غرفة",
    "Apartments": "شقة", "Offices": "مكتب",
}


def area_line(p):
    """One area figure per project in both languages, taken from the archive's own area field.

    The archive's Arabic area field often carries only the land figure, so both languages are
    built from the English record: built area when it exists, otherwise land, labelled.
    """
    en = t(p.get("area"), "en")
    built = re.search(r"Built\s+([≈~]?\s*[\d,\.]+\s*m²)", en)
    land = re.search(r"Land\s+([≈~]?\s*[\d,\.]+\s*m²)", en)
    if built:
        num = built.group(1).strip()
        return {"en": f"Built {num}", "ar": f"المبنية {num}"}
    if land:
        num = land.group(1).strip()
        return {"en": f"Land {num}", "ar": f"الأرض {num}"}
    return {"en": "", "ar": ""}


def capacity_line(p):
    """Capacity in both languages: figures from the English record, Arabic unit words."""
    en = t(p.get("status"), "en")
    pairs = re.findall(r"([\d][\d,\.]*)\s*([A-Za-z]+)", en)
    if not pairs or len(en) > 42 or not all(u in UNITS_AR for _, u in pairs):
        return {"en": "", "ar": ""}
    ar = " و".join(f"{n} {UNITS_AR[u]}" for n, u in pairs)
    return {"en": en, "ar": ar}


def city_line(p):
    loc_en = t(p.get("location"), "en")
    loc_ar = t(p.get("location"), "ar").translate(AR2LAT)
    en = re.split(r"\s*[-–,]\s*", loc_en)[0].strip() if loc_en else ""
    ar = re.split(r"\s*[-–،,]\s*", loc_ar)[0].strip() if loc_ar else ""
    return {"en": en, "ar": ar}


PROJECTS = []
for p in RAW["project"]:
    cat_ref = p.get("category", {}).get("_ref", "")
    slug_cat = cat_ref.replace("category-", "")
    imgs = [img(i["asset"]["_ref"], 1900, 82) for i in p.get("images", []) if i.get("asset")]
    imgs = [i for i in imgs if i]
    rec = {
        "slug": p["slug"]["current"],
        "title": {l: t(p.get("title"), l) for l in LANGS},
        "cat": slug_cat,
        "cat_title": CAT_BY_SLUG.get(slug_cat, {}).get("title", {"en": "", "ar": ""}),
        "client": {l: t(p.get("client"), l) for l in LANGS},
        "scope": {l: t(p.get("services"), l) for l in LANGS},
        "area_raw": {l: t(p.get("area"), l) for l in LANGS},
        "cap": capacity_line(p),
        "area": area_line(p),
        "city": city_line(p),
        "year": t(p.get("year"), "en"),
        "featured": bool(p.get("featured")),
        "order": p.get("order", 99),
        "images": imgs,
    }
    rec["thumb"] = imgs[0] if imgs else ""
    PROJECTS.append(rec)
PROJECTS.sort(key=lambda x: (x["order"], x["slug"]))

COUNT = {}
for p in PROJECTS:
    COUNT[p["cat"]] = COUNT.get(p["cat"], 0) + 1


def dataline(p, lang, with_cat=False):
    """the hard data line: sector · city · capacity · area (Dar Samim's card index rule)"""
    parts = []
    if with_cat:
        parts.append(p["cat_title"].get(lang, ""))
    parts.append(p["city"].get(lang, ""))
    parts.append(p["cap"].get(lang, ""))
    parts.append(p["area"].get(lang, ""))
    return [x for x in parts if x]


# ---------------------------------------------------------------- other collections
SERVICES = sorted(RAW["service"], key=lambda x: x.get("order", 99))
SERVICES = [{
    "num": x.get("number", ""),
    "item": x.get("itemId", ""),
    "title": {l: t(x.get("title"), l) for l in LANGS},
    "desc": {l: t(x.get("description"), l) for l in LANGS},
} for x in SERVICES]

HOME_SERVICES = sorted(RAW["homeService"], key=lambda x: x.get("order", 99))
HOME_SERVICES = [{
    "num": x.get("number", ""),
    "item": x.get("itemId", ""),
    "title": {l: t(x.get("title"), l) for l in LANGS},
    "desc": {l: t(x.get("description"), l) for l in LANGS},
} for x in HOME_SERVICES]

PROCESS = sorted(RAW["processStep"], key=lambda x: x.get("order", 99))
PROCESS = [{
    "num": x.get("number", ""),
    "title": {l: t(x.get("title"), l) for l in LANGS},
    "desc": {l: t(x.get("description"), l) for l in LANGS},
} for x in PROCESS]

TEAM = sorted(RAW["teamMember"], key=lambda x: x.get("order", 99))
TEAM = [{
    "name": x.get("name", ""),
    "role": x.get("role", ""),
    "email": x.get("email", ""),
    "bio": [b for b in x.get("bio", []) if b],
} for x in TEAM]

CLIENTS = sorted(RAW["client"], key=lambda x: x.get("order", 99))
CLIENTS = [{"logo": img(x.get("logo", {}).get("asset", {}).get("_ref"), 400, 80)} for x in CLIENTS]
CLIENTS = [x for x in CLIENTS if x["logo"]]

MILESTONES = sorted(RAW["milestone"], key=lambda x: x.get("order", 99))
MILESTONES = [{
    "year": x.get("year", ""),
    "title": {l: t(x.get("title"), l) for l in LANGS},
    "text": {l: t(x.get("text"), l) for l in LANGS},
} for x in MILESTONES if "TODO" not in (t(x.get("text"), "en") + t(x.get("title"), "en")).upper()]

STATS = sorted(RAW["stat"], key=lambda x: x.get("order", 99))
STATS = [{
    "value": x.get("value"),
    "ordinal": bool(x.get("isOrdinal")),
    "suffix": {l: t(x.get("suffix"), l) for l in LANGS},
    "label": {l: t(x.get("label"), l) for l in LANGS},
} for x in STATS]
# the archive's own project count is the only project number the site can stand behind
for s in STATS:
    if "project" in (s["label"].get("en", "") or "").lower():
        s["value"] = len(PROJECTS)

EVENTS = sorted(RAW["event"], key=lambda x: x.get("date", ""), reverse=True)
ARTICLES = sorted(RAW["article"], key=lambda x: x.get("date", ""), reverse=True)

YEARS = None
for m in MILESTONES:
    if m["year"].isdigit():
        YEARS = 2026 - int(m["year"])
        break
