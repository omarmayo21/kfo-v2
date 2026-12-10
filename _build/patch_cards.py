"""Rebuild every project card data line from the project pages own spec tables,
so both languages carry the same fields, the same figures and matching labels.
Run from the repo root after build.py:  python3 _build/patch_cards.py
The archive stores a separate spec table per language and they drifted: the Arabic
line used land area where English used built area, and Arabic capacity units were
wrong on a few projects, so capacity here is rebuilt from the English record.
"""
import re, html, os, sys, json

ROOT = os.environ.get('KFO_ROOT', os.getcwd())
AR2LAT = str.maketrans('٠١٢٣٤٥٦٧٨٩', '0123456789')
EN_K = {'cap': 'Projects Capacity', 'land': 'Land Area', 'built': 'Total Built Area'}
AR_K = {'cap': 'سعة المشروع', 'land': 'مساحة الأرض', 'built': 'إجمالي مساحة البناء'}

def specs(path):
    if not os.path.exists(path):
        return {}
    s = open(path, encoding='utf-8').read()
    m = re.search(r'<dl class="spec">(.*?)</dl>', s, re.S)
    if not m:
        return {}
    d = {}
    for dt, dd in re.findall(r'<dt>(.*?)</dt>\s*<dd>(.*?)</dd>', m.group(1), re.S):
        d[html.unescape(re.sub('<[^>]+>', '', dt)).strip()] = html.unescape(re.sub('<[^>]+>', '', dd)).strip()
    return d

def city(t, seps):
    if not t:
        return ''
    parts = re.split(seps, t)
    return parts[0].strip()

def build(slug):
    e = specs(f'{ROOT}/work/{slug}/index.html')
    a = specs(f'{ROOT}/ar/work/{slug}/index.html')
    if not e:
        return None
    out = {}
    out['city_en'] = city(e.get(EN_K['land']) and e.get('Location', '') or e.get('Location', ''), r'\s*[-–,]\s*')
    out['city_ar'] = city(a.get('الموقع', ''), r'\s*[-–،,]\s*')
    cap_en = e.get(EN_K['cap'], '').strip()
    # Arabic capacity is rebuilt from the English record so both languages carry the
    # same figure and the same unit (the archive's Arabic capacity field drifts on a few)
    UNITS = {'Beds': 'سرير', 'Bed': 'سرير', 'Units': 'وحدة', 'Unit': 'وحدة',
             'Clinics': 'عيادة', 'Clinic': 'عيادة', 'Palettes': 'لوحة', 'Students': 'طالب'}
    pairs = re.findall(r'([\d][\d,.]*)\s*([A-Za-z]+)', cap_en)
    cap_ar = ''
    if pairs and all(u in UNITS for _, u in pairs):
        cap_ar = ' و'.join(f'{n} {UNITS[u]}' for n, u in pairs)
    if not pairs or len(cap_en) > 42 or len(cap_ar) > 42:
        cap_en = cap_ar = ''
    out['cap_en'], out['cap_ar'] = cap_en, cap_ar
    sc_en = e.get('Scope Of Work', '').strip()
    sc_ar = a.get('نطاق العمل', '').strip()
    if len(sc_en) > 48 or len(sc_ar) > 48:
        sc_en = sc_ar = ''
    out['scope_en'], out['scope_ar'] = sc_en, sc_ar
    for lang, src, label in (('en', e, 'Built'), ('ar', a, 'المبنية')):
        v = src.get(EN_K['built'] if lang == 'en' else AR_K['built'], '').strip().translate(AR2LAT)
        if not v:
            v = src.get(EN_K['land'] if lang == 'en' else AR_K['land'], '').strip().translate(AR2LAT)
            label = 'Land' if lang == 'en' else 'الأرض'
        out[f'area_{lang}'] = f'{label} {v}' if v else ''
    return out

CACHE = {}

def meta_for(slug, lang, sector):
    d = CACHE.get(slug)
    if d is None:
        d = build(slug) or {}
        CACHE[slug] = d
    parts = [sector]
    for k in ('city', 'cap', 'area'):
        v = d.get(f'{k}_{lang}') or ''
        if v:
            parts.append(v)
    if not d.get(f'cap_{lang}') and not d.get(f'area_{lang}'):
        v = d.get(f'scope_{lang}') or ''
        if v:
            parts.append(v)
    return ' &middot; '.join(html.escape(p, quote=False) for p in parts)

def patch_file(path, lang):
    s = open(path, encoding='utf-8').read()
    n = [0]
    def fix(m):
        block = m.group(0)
        href = m.group(1)
        mm = re.search(r'/work/([^/"]+)/', href)
        if not mm:
            return block
        slug = mm.group(1)
        bm = re.search(r'(<span class="card__meta"><bdi>)(.*?)(</bdi></span>)', block, re.S)
        if not bm:
            return block
        old = html.unescape(bm.group(2))
        first = re.split(r'\s*[\u00b7]\s*|\s*&middot;\s*', old)[0].strip()
        new = meta_for(slug, lang, first)
        if new == bm.group(2):
            return block
        n[0] += 1
        return block[:bm.start(2)] + new + block[bm.end(2):]
    out = re.sub(r'<a class="card[^"]*" href="([^"]+)".*?</a>', fix, s, flags=re.S)
    open(path, 'w', encoding='utf-8').write(out)
    print(f'{path}: {n[0]} card lines rewritten')

patch_file(f'{ROOT}/work/index.html', 'en')
patch_file(f'{ROOT}/ar/work/index.html', 'ar')
patch_file(f'{ROOT}/index.html', 'en')
patch_file(f'{ROOT}/ar/index.html', 'ar')
