import json,urllib.request,urllib.parse,re
B='https://mrjotrl0.api.sanity.io/v2024-10-01/data/query/production'
def q(s):
    return json.load(urllib.request.urlopen(B+'?query='+urllib.parse.quote(s),timeout=90))['result']
Q='''{
 "projects": *[_type=="project"]|order(order asc){title,slug,category->{slug,title},location,client,area,services,status,year,excerpt,body,images,clientLogo,featured,order},
 "categories": *[_type=="category"]|order(order asc){slug,title,caption,image,tileTitle,emphasis},
 "clients": *[_type=="client"]{name,logo,order,website},
 "site": *[_type=="siteSettings"][0],
 "services": *[_type=="service"]|order(order asc){number,title,description},
 "stats": *[_type=="stat"]|order(order asc){value,suffix,label,isOrdinal},
 "milestones": *[_type=="milestone"]|order(year asc){year,title,text},
 "team": *[_type=="teamMember"]{name,role,photo,order},
 "process": *[_type=="processStep"]|order(order asc){number,title,description},
 "text": *[_type=="uiTextGroup"]{group,items},
 "articles": *[_type=="article"]{title,slug,excerpt,date,cover},
 "events": *[_type=="event"]{title,slug,date,location,excerpt}
}'''
d=q(Q)
def url(ref,w=1600):
    m=re.match(r'image-([a-f0-9]+)-(\d+x\d+)-(\w+)',ref or '')
    if not m: return None
    return f"https://cdn.sanity.io/images/mrjotrl0/production/{m.group(1)}-{m.group(2)}.{m.group(3)}?w={w}&q=80&auto=format"
for p in d['projects']:
    p['img']=[{'ref':i['asset']['_ref'],'u':url(i['asset']['_ref'],1600),'small':url(i['asset']['_ref'],900)} for i in (p.get('images') or []) if i.get('asset')]
    cl=p.get('clientLogo') or {}
    p['logo']=url((cl.get('asset') or {}).get('_ref'),300) if cl.get('asset') else None
for c in d['categories']:
    ci=c.get('image')
    c['img']=url((ci.get('asset') or {}).get('_ref'),1400) if isinstance(ci,dict) and ci.get('asset') else (ci if isinstance(ci,str) else None)
for c in d['clients']:
    l=c.get('logo') or {}
    c['img']=url((l.get('asset') or {}).get('_ref'),300) if l.get('asset') else None
for t in d['team']:
    ph=t.get('photo') or {}
    t['img']=url((ph.get('asset') or {}).get('_ref'),800) if ph.get('asset') else None
json.dump(d,open('/tmp/build/content.json','w'),ensure_ascii=False,indent=1)
print("projects",len(d['projects']),"cats",len(d['categories']),"clients",len(d['clients']),"team",len(d['team']),"stats",len(d['stats']),"ms",len(d['milestones']))
print("SITE:",json.dumps(d['site'],ensure_ascii=False)[:900])
print("\nno-image projects:",[p['slug']['current'] for p in d['projects'] if not p['img']])
print("\nimg counts:",sorted([len(p['img']) for p in d['projects']]))
print("\nfeatured:",[(p['slug']['current'],len(p['img'])) for p in d['projects'] if p.get('featured')])
