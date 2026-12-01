#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""bankwood.co.kr 정적 사이트 생성기 (표준 라이브러리만 사용)
 python3 tools/build.py  → guide/, insight/, sitemap.xml, rss.xml, llms.txt, llms-full.txt, index.html 의 최신 인사이트 블록 갱신
"""
import os, sys, json, glob, re, html
from datetime import datetime
sys.path.insert(0, os.path.dirname(__file__))
from common import *
from guides import PAGES
ROOT=os.path.abspath(os.path.join(os.path.dirname(__file__),".."))
ORG={"@type":["NursingHome","LocalBusiness"],"@id":SITE+"/#org","name":"은행나무요양원","url":SITE+"/","telephone":"+82-10-2109-7717",
 "image":SITE+"/assets/og-image-v2.jpg","logo":{"@type":"ImageObject","url":SITE+"/assets/og-image-v2.jpg"},
 "address":{"@type":"PostalAddress","streetAddress":"화도읍 가곡로 97-22 (가곡리 256-9)","addressLocality":"남양주시","addressRegion":"경기도","postalCode":"12032","addressCountry":"KR"},
 "areaServed":["남양주시","구리시","하남시","서울특별시"]}

def W(path,txt):
    p=os.path.join(ROOT,path); os.makedirs(os.path.dirname(p),exist_ok=True)
    open(p,"w",encoding="utf-8").write(txt)
def esc(s): return html.escape(s,quote=True)
def strip(h): return re.sub(r"\s+"," ",html.unescape(re.sub(r"<[^>]+>"," ",h))).strip()
def gtitle(slug): return next(t for s,t,_ in GUIDES if s==slug)
def gsub(slug): return next(d for s,_,d in GUIDES if s==slug)

SIDECTA=f'''<div class="sidecta"><small>사전 입소상담 접수 중</small><h3>원장 박민경</h3><a class="tel" href="tel:{TEL1}">{TEL1}</a><p>2027년 1월 준공 예정 · 정원 49명<br>등급 신청이 처음이어도 괜찮습니다.</p></div>'''

def crumbs(items):
    out=[]; 
    for i,(n,u) in enumerate(items):
        out.append(f'<a href="{u}">{n}</a>' if i<len(items)-1 else f'<b>{n}</b>')
    return '<nav class="crumbs wrap" aria-label="현재 위치">'+'<span>›</span>'.join(out)+'</nav>'
def bc_ld(items):
    return {"@type":"BreadcrumbList","itemListElement":[{"@type":"ListItem","position":i+1,"name":n,"item":SITE+u} for i,(n,u) in enumerate(items)]}
def faq_ld(faqs):
    return {"@type":"FAQPage","mainEntity":[{"@type":"Question","name":q,"acceptedAnswer":{"@type":"Answer","text":a}} for q,a in faqs]}
def art_ld(title,desc,path,date,mod,section=None,keywords=None,words=None,cites=None):
    d={"@type":"Article","headline":title,"description":desc,"datePublished":date,"dateModified":mod,"inLanguage":"ko-KR",
     "author":{"@id":SITE+"/#org"},"publisher":ORG,"about":{"@id":SITE+"/#org"},
     "mainEntityOfPage":SITE+path,"image":SITE+"/assets/og-image-v2.jpg"}
    if section: d["articleSection"]=section
    if keywords: d["keywords"]=", ".join(keywords)
    if words: d["wordCount"]=words
    d["isPartOf"]={"@id":SITE+"/#site"}
    d["speakable"]={"@type":"SpeakableSpecification","cssSelector":["h1",".tldr"]}
    if cites: d["citation"]=[{"@type":"CreativeWork","name":t,"url":u} for t,u in cites]
    return d
def faq_html(faqs):
    return '<h2 id="faq">자주 묻는 질문</h2><div class="faq" style="padding:0">'+"".join(f'<details><summary>{esc(q)}</summary><p>{esc(a)}</p></details>' for q,a in faqs)+'</div>'
def toc(secs,has_faq=True):
    li="".join(f'<li><a href="#{i}">{t}</a></li>' for i,t,_ in secs)+('<li><a href="#faq">자주 묻는 질문</a></li>' if has_faq else "")
    return f'<div class="toc"><b>이 글의 차례</b><ol>{li}</ol></div>'
def related_html(items,title="함께 보면 좋은 글"):
    return f'<section class="related"><div class="wrap"><h2>{title}</h2><div class="rel-grid">'+"".join(f'<a href="{u}"><b>{esc(t)}</b><span>{esc(d)}</span></a>' for t,d,u in items)+'</div></div></section>'

def page(headhtml,body):
    return headhtml+header()+'\n<main id="main">\n'+body+'\n</main>\n'+footer()+'\n<script defer src="/assets/fx.js" data-theme="ginkgo" data-tel="010-2109-7717" data-brand="은행나무요양원"></script>\n</body>\n</html>\n'

# ── 안내 페이지
def render_guide(slug,p):
    path=f"/guide/{slug}/"; bc=[("홈","/"),("이용 가이드","/guide/"),(p["h1"].split(",")[0][:30],path)]
    bc[-1]=(gtitle(slug),path)
    srcs=""
    if p.get("srcs"):
        srcs='<div class="srcs"><b>출처</b><ul>'+"".join(f'<li><a href="{u}" target="_blank" rel="noopener">{esc(t)}</a></li>' for t,u in p["srcs"])+'</ul>'+(f'<p>{esc(p["note"])}</p>' if p.get("note") else "")+'</div>'
    elif p.get("note"): srcs=f'<div class="srcs"><p>{esc(p["note"])}</p></div>'
    secs="".join(f'<h2 id="{i}">{t}</h2>{b}' for i,t,b in p["secs"])
    ld=[art_ld(p["h1"],p["desc"],path,"2026-11-13",TODAY,cites=p.get("srcs")),bc_ld(bc),faq_ld(p["faqs"])]
    h=head(p["title"],esc(p["desc"]),path,extra_ld=ld,kw=p["kw"])
    rel=[(gtitle(s),gsub(s),f"/guide/{s}/") for s in p["rel"]]
    mine=[d for d in POSTS if d.get("guide")==slug][:6]
    ins=related_html([(d["title"],d["date"],f"/insight/{d['slug']}/") for d in mine],"이 주제의 인사이트") if mine else ""
    body=f'''{crumbs(bc)}
<section class="page-hero" style="padding-top:0"><div class="wrap"><h1>{esc(p["h1"])}</h1><p class="lead">{esc(p["lead"])}</p><p class="meta">은행나무요양원 · 최종 확인 {TODAY}</p></div></section>
<div class="page-body"><div class="wrap page-grid"><article class="prose">{secs}{faq_html(p["faqs"])}{srcs}</article><aside class="side">{toc(p["secs"])}{SIDECTA}</aside></div></div>
{ins}{related_html(rel)}'''
    W(f"guide{path[6:]}index.html",page(h,body))

def render_build():
    data=json.load(open(os.path.join(ROOT,"content","build.json"),encoding="utf-8"))
    path="/build/"; bc=[("홈","/"),("건축 일지",path)]
    title="요양원 건축 일지 | 부지부터 준공·개원까지 - 토르건축 · 은행나무요양원"
    desc="은행나무요양원을 짓는 과정을 부지 검토, 설계, 착공, 골조, 마감, 준공, 개원 순서로 기록합니다. 요양원 개원·건축·브랜딩 상담은 토르건축이 맡습니다."
    n=sum(len(s["photos"]) for s in data["stages"])
    items=""
    for i,s in enumerate(data["stages"],1):
        ph="".join(f'<figure><img src="{esc(p["src"])}" alt="{esc(p.get("alt",s["title"]))}" loading="lazy" decoding="async"><figcaption>{esc(p.get("date",""))} {esc(p.get("alt",""))}</figcaption></figure>' for p in s["photos"])
        ph=f'<div class="bl-photos">{ph}</div>' if ph else '<p class="bl-wait">사진을 준비하고 있습니다.</p>'
        st=f'<span class="bl-st">{esc(s["status"])}</span>' if s.get("status") else ""
        items+=f'<li id="{s["id"]}"><div class="bl-n">{i:02d}</div><div><h2>{esc(s["title"])}{st}</h2><p>{esc(s["what"])}</p>{ph}</div></li>'
    ld=[art_ld("요양원 건축 일지",desc,path,"2026-11-22",TODAY),bc_ld(bc)]
    h=head(title,esc(desc),path,extra_ld=ld,kw="요양원 건축, 요양원 신축, 요양원 개원, 요양원 브랜딩, 요양원 창업, 토르건축")
    body=f'''{crumbs(bc)}
<section class="page-hero" style="padding-top:0"><div class="wrap"><span class="eyebrow">토르건축 · 은행나무요양원</span><h1>요양원 한 채가 지어지기까지</h1><p class="lead">남양주 화도읍에 짓고 있는 은행나무요양원의 건축 과정을 단계별로 기록합니다. 사진은 공사가 진행되는 대로 올립니다.</p><p class="meta">정원 49명 · 2027년 1월 준공 예정 · 최종 확인 {TODAY}</p></div></section>
<div class="page-body"><div class="wrap"><ol class="bl">{items}</ol>
<div class="bl-cta"><div><h2>요양원 개원을 준비하고 계신가요</h2><p>부지 검토부터 설계·시공, 설치신고와 지정 준비, 이름과 브랜드까지 토르건축이 상담합니다.</p></div><div class="btns"><a class="btn p" href="tel:010-2225-6775">토르건축 상담 010-2225-6775</a><a class="btn s" href="/guide/open-nursing-home/">개원 절차 보기</a><a class="btn s" href="https://thorthor.co.kr/general-construction" target="_blank" rel="noopener">토르건축 홈페이지 ↗</a></div></div>
</div></div>'''
    W("build/index.html",page(h,body))

def render_hub():
    path="/guide/"; bc=[("홈","/"),("이용 가이드",path)]
    cards="".join(f'<a class="guide-card" href="/guide/{s}/"><b>{t}</b><span>{d}</span><em>자세히 보기 →</em></a>' for s,t,d in GUIDES)
    ld=[{"@type":"CollectionPage","name":"요양원 이용 가이드","url":SITE+path,"inLanguage":"ko-KR","publisher":ORG,"about":{"@id":SITE+"/#org"}},bc_ld(bc)]
    h=head("요양원 이용 가이드 | 비용·등급 신청·입소 절차·고르는 법 - 은행나무요양원","요양원 비용과 본인부담금, 장기요양등급 신청, 입소 절차와 준비물, 요양원 고르는 법, 요양원·요양병원 차이를 쉽게 정리한 이용 가이드.",path,extra_ld=ld,kw="요양원 가이드, 요양원 비용, 장기요양등급 신청, 요양원 입소 절차, 서울근교 요양원")
    body=f'''{crumbs(bc)}
<section class="page-hero" style="padding-top:0"><div class="wrap"><h1>요양원 이용 가이드</h1><p class="lead">처음 요양원을 알아보는 가족을 위해 비용, 등급 신청, 입소 준비, 고르는 법을 순서대로 정리했습니다.</p></div></section>
<div class="page-body"><div class="wrap"><div class="grid-guides">{cards}</div>
<p style="margin-top:2.618rem"><a class="btn p" href="/#calculator">본인부담금 계산해 보기</a> <a class="btn s" href="/insight/">인사이트 글 보기</a></p></div></div>'''
    W("guide/index.html",page(h,body))

# ── 인사이트
CATS=["요양원 선택","비용·제도","등급·입소 절차","치매·돌봄","지역·생활","요양원 개원·운영"]
ALLOWED=set("h2 h3 p ul ol li strong em a br table thead tbody tr th td blockquote figure img figcaption".split())
def load_posts():
    posts=[]
    for f in sorted(glob.glob(os.path.join(ROOT,"content/insight/*.json"))):
        d=json.load(open(f,encoding="utf-8")); d["_file"]=f; posts.append(d)
    posts.sort(key=lambda d:(d["date"],d.get("time","00:00"),d["slug"]),reverse=True)  # 항상 가장 새 글이 맨 앞
    return posts
def validate(posts):
    errs=[]; slugs=set(); titles=set()
    for d in posts:
        n=os.path.basename(d["_file"])
        for k in ("slug","title","description","date","category","summary","body","faq"):
            if k not in d: errs.append(f"{n}: '{k}' 없음")
        if errs and errs[-1].startswith(n): continue
        if not re.fullmatch(r"[a-z0-9-]+",d["slug"]): errs.append(f"{n}: slug는 영문 소문자·숫자·하이픈만")
        if d["slug"] in slugs: errs.append(f"{n}: slug 중복")
        if d["title"] in titles: errs.append(f"{n}: 제목 중복")
        slugs.add(d["slug"]); titles.add(d["title"])
        nchar=len(re.sub(r"\s","",strip(d["body"])))
        if nchar<1500: errs.append(f"{n}: 본문 1,500자(공백 제외) 미만")
        if d["date"]>="2026-11-29":
            if nchar<1700: errs.append(f"{n}: 새 글은 본문 1,700자(공백 제외) 이상 (지금 {nchar}자)")
            if not d.get("sources"): errs.append(f"{n}: 새 글은 출처(sources) 1개 이상")
            if len(re.findall(r"<h2",d["body"]))<6: errs.append(f"{n}: 새 글은 소제목(h2) 6개 이상")
            if not re.search(r'href="/(guide|insight)/',d["body"]): errs.append(f"{n}: 본문에 사이트 안 링크 1개 이상")
            if d["category"] not in CATS: errs.append(f"{n}: category는 {CATS} 중 하나")
            if d.get("guide") and d["guide"] not in [g for g,_,_ in GUIDES]: errs.append(f"{n}: guide 값이 이용 가이드 목록에 없음")
        if len(d["summary"])!=3: errs.append(f"{n}: summary는 3줄")
        if not 3<=len(d["faq"])<=5: errs.append(f"{n}: FAQ 3~5개")
        tags=set(re.findall(r"</?([a-z0-9]+)",d["body"]))
        if tags-ALLOWED: errs.append(f"{n}: 허용되지 않은 태그 {tags-ALLOWED}")
        for src in re.findall(r'<img[^>]*\ssrc="([^"]*)"',d["body"]):
            if not src.startswith("/assets/img/") or not os.path.exists(os.path.join(ROOT,src.lstrip("/"))): errs.append(f"{n}: 사진은 /assets/img/ 안의 실제 파일만 ({src})")
        for im in re.findall(r"<img[^>]*>",d["body"]):
            if 'alt="' not in im: errs.append(f"{n}: 사진 alt 필요")
        if not (60<=len(d["description"])<=160): errs.append(f"{n}: description 60~160자 ({len(d['description'])})")
    return errs
def wrap_tables(b): return re.sub(r"(<table.*?</table>)",r'<div class="tbl">\1</div>',b,flags=re.S)

def render_post(d,posts):
    path=f"/insight/{d['slug']}/"; bc=[("홈","/"),("인사이트","/insight/"),(d["title"],path)]
    summ="".join(f"<li>{esc(x)}</li>" for x in d["summary"])
    srcs=""
    if d.get("sources"):
        srcs='<div class="srcs"><b>출처</b><ul>'+"".join(f'<li><a href="{s["url"]}" target="_blank" rel="noopener">{esc(s["title"])}</a></li>' for s in d["sources"])+'</ul></div>'
    heads=re.findall(r'<h2[^>]*>(.*?)</h2>',d["body"])
    body_h=d["body"]; secs=[]
    for i,t in enumerate(heads,1):
        body_h=body_h.replace(f"<h2>{t}</h2>",f'<h2 id="s{i}">{t}</h2>',1); secs.append((f"s{i}",strip(t),""))
    kw=set(d.get("keywords",[]))
    def near(o):
        return (4 if o.get("guide") and o.get("guide")==d.get("guide") else 0)+(3 if o["category"]==d["category"] else 0)+2*len(kw&set(o.get("keywords",[])))
    cand=sorted([p for p in posts if p["slug"]!=d["slug"]],key=lambda o:(near(o),o["date"]),reverse=True)
    gslugs=[s for s,_,_ in GUIDES]
    has_g=d.get("guide") in gslugs
    rel=[(o["title"],o["description"],f"/insight/{o['slug']}/") for o in cand[:2 if has_g else 3]]
    if has_g: rel.append((gtitle(d["guide"]),"이용 가이드 · "+gsub(d["guide"]),f"/guide/{d['guide']}/"))
    rel+= [(gtitle(s),gsub(s),f"/guide/{s}/") for s in ("cost","grade","choose")][:max(0,3-len(rel))]
    faqs=[(f["q"],f["a"]) for f in d["faq"]]
    ld=[art_ld(d["title"],d["description"],path,d["date"],d.get("modified",d["date"]),d["category"],d.get("keywords"),len(re.sub(r"\s","",strip(d["body"]))),[(x["title"],x["url"]) for x in d.get("sources",[])]),bc_ld(bc),faq_ld(faqs)]
    h=head(f'{d["title"]} - 은행나무요양원 인사이트',esc(d["description"]),path,extra_ld=ld,kw=", ".join(d.get("keywords",[d["category"]])),extra_meta=f'<meta property="article:published_time" content="{d["date"]}T{d.get("time","07:00")[:5]}:00+09:00">\n<meta property="article:modified_time" content="{d.get("modified",d["date"])}T{d.get("time","07:00")[:5]}:00+09:00">\n<meta property="article:section" content="{esc(d["category"])}">')
    cta=f'<div class="callout"><p>요양원 입소와 등급 신청이 궁금하시면 편하게 문의하세요. 원장 박민경 <a href="tel:{TEL1}" style="white-space:nowrap">{TEL1}</a> · 은행나무요양원은 2027년 1월 준공 예정이며 사전 입소상담을 받고 있습니다.</p></div>'
    body=f'''{crumbs(bc)}
<section class="page-hero" style="padding-top:0"><div class="wrap"><span class="eyebrow">{esc(d["category"])}</span><h1>{esc(d["title"])}</h1><p class="meta">{d["date"]} · 은행나무요양원 인사이트</p></div></section>
<div class="page-body"><div class="wrap page-grid"><article class="prose"><div class="callout tldr"><b>핵심 요약</b><ul style="margin:.382rem 0 0 1.272rem">{summ}</ul></div>{wrap_tables(body_h)}{faq_html(faqs)}{srcs}{cta}</article><aside class="side">{toc(secs)}{SIDECTA}</aside></div></div>
{related_html(rel)}'''
    W(f"insight/{d['slug']}/index.html",page(h,body))

def render_insight_index(posts):
    path="/insight/"; bc=[("홈","/"),("인사이트",path)]
    def card(d,cat=True):
        top=(esc(d["category"])+" · " if cat else "")+d["date"]
        return f'<a class="guide-card" href="/insight/{d["slug"]}/"><small style="font-weight:700;color:var(--green2)">{top}</small><b>{esc(d["title"])}</b><span>{esc(d["description"])}</span></a>'
    ORDER=CATS
    cats=[c for c in ORDER if any(d["category"]==c for d in posts)]+sorted({d["category"] for d in posts}-set(ORDER))
    by={c:[d for d in posts if d["category"]==c] for c in cats}
    chips='<nav class="cat-nav" aria-label="주제별 보기"><a href="#latest">최신 글</a>'+"".join(f'<a href="#cat-{n}">{esc(c)} <i>{len(by[c])}</i></a>' for n,c in enumerate(cats,1))+'</nav>'
    cards=chips+f'<section class="cat-sec" id="latest"><h2>최신 글</h2><div class="grid-guides">{"".join(card(d) for d in posts[:3])}</div></section>'
    cards+="".join(f'<section class="cat-sec" id="cat-{n}"><h2>{esc(c)} <i>{len(by[c])}편</i></h2><div class="grid-guides">{"".join(card(d,False) for d in by[c])}</div></section>' for n,c in enumerate(cats,1))
    if not posts: cards="<p>곧 첫 글이 올라옵니다.</p>"
    ld=[{"@type":"Blog","name":"은행나무요양원 인사이트","url":SITE+path,"inLanguage":"ko-KR","publisher":ORG,
         "blogPost":[{"@type":"BlogPosting","headline":d["title"],"url":SITE+f"/insight/{d['slug']}/","datePublished":d["date"]} for d in posts[:20]]},bc_ld(bc)]
    h=head("인사이트 | 요양원 선택·비용·등급·돌봄 정보 매일 업데이트 - 은행나무요양원","요양원 선택, 비용과 제도, 장기요양등급, 치매 돌봄 정보를 하루 한 편씩 정리하는 은행나무요양원 인사이트.",path,extra_ld=ld,kw="요양원 정보, 요양원 비용, 장기요양등급, 치매 돌봄, 서울근교 요양원")
    body=f'''{crumbs(bc)}
<section class="page-hero" style="padding-top:0"><div class="wrap"><h1>인사이트</h1><p class="lead">요양원을 알아보는 가족에게 도움이 되는 정보를 하루 한 편씩 정리합니다. 제도와 금액은 공식 자료를 확인해 적습니다.</p><p class="meta"><a href="/rss.xml" style="text-decoration:underline">RSS 구독</a></p></div></section>
<div class="page-body"><div class="wrap">{cards}</div></div>'''
    W("insight/index.html",page(h,body))

def inject_home(posts):
    p=os.path.join(ROOT,"index.html")
    if not os.path.exists(p): return
    s=open(p,encoding="utf-8").read()
    cards="".join(f'<a class="guide-card" href="/insight/{d["slug"]}/"><small style="font-weight:700;color:var(--green2)">{esc(d["category"])} · {d["date"]}</small><b>{esc(d["title"])}</b><span>{esc(d["description"])}</span></a>' for d in posts[:3]) or ""
    il=json.dumps({"@context":"https://schema.org","@type":"ItemList","name":"은행나무요양원 이용 가이드","itemListElement":[{"@type":"ListItem","position":i,"name":t,"url":f"{SITE}/guide/{g}/"} for i,(g,t,_) in enumerate(GUIDES,1)]},ensure_ascii=False,separators=(",",":"))
    s=re.sub(r'<script type="application/ld\+json">\{"@context":"https://schema.org","@type":"ItemList".*?</script>',lambda m:'<script type="application/ld+json">'+il+'</script>',s,flags=re.S)
    blk=f'<!--INSIGHT_START-->{cards}<!--INSIGHT_END-->'
    s2=re.sub(r"<!--INSIGHT_START-->.*?<!--INSIGHT_END-->",lambda m:blk,s,flags=re.S)
    open(p,"w",encoding="utf-8").write(s2)

def real_lastmod(urls):
    import hashlib
    from datetime import timezone,timedelta
    today=datetime.now(timezone(timedelta(hours=9))).strftime("%Y-%m-%d")
    fp=os.path.join(ROOT,"tools/lastmod.json")
    db=json.load(open(fp,encoding="utf-8")) if os.path.exists(fp) else {}
    out=[]
    for u,m,pr in urls:
        f=os.path.join(ROOT,u.lstrip("/"),"index.html")
        src=re.sub(r"\?v=[0-9a-f]{8}","",open(f,encoding="utf-8").read()) if os.path.exists(f) else u
        # 바닥글·관련 글·홈의 최신 글 묶음만 바뀐 것은 '수정'으로 치지 않음 (가짜 최신 표시 방지)
        for pat in (r"<footer>.*?</footer>",r'<section class="related">.*?</section>',r"<!--INSIGHT_START-->.*?<!--INSIGHT_END-->"):
            src=re.sub(pat,"",src,flags=re.S)
        h=hashlib.md5(src.encode()).hexdigest()[:12]
        old=db.get(u)
        if not old: db[u]={"h":h,"d":m}
        elif old["h"]!=h: db[u]={"h":h,"d":max(today,m)}
        out.append((u,db[u]["d"],pr))
    json.dump(db,open(fp,"w",encoding="utf-8"),ensure_ascii=False,indent=0,sort_keys=True)
    return out
def write_feeds(posts):
    urls=[("/",TODAY,"1.0"),("/build/",TODAY,"0.8"),("/guide/",TODAY,"0.8"),("/insight/",posts[0]["date"] if posts else TODAY,"0.8")]
    urls+=[(f"/guide/{s}/",TODAY,"0.8") for s,_,_ in GUIDES]
    urls+=[(f"/insight/{d['slug']}/",d.get("modified",d["date"]),"0.6") for d in posts]
    urls=real_lastmod(urls)
    x='<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n'+"".join(f"<url><loc>{SITE}{u}</loc><lastmod>{m}</lastmod><priority>{pr}</priority></url>\n" for u,m,pr in urls)+"</urlset>\n"
    W("sitemap.xml",x)
    items="".join(f'<item><title>{esc(d["title"])}</title><link>{SITE}/insight/{d["slug"]}/</link><guid>{SITE}/insight/{d["slug"]}/</guid><pubDate>{datetime.strptime(d["date"]+" "+d.get("time","07:00")[:5],"%Y-%m-%d %H:%M").strftime("%a, %d %b %Y %H:%M:00 +0900")}</pubDate><category>{esc(d["category"])}</category><description>{esc(d["description"])}</description></item>\n' for d in posts[:30])
    W("rss.xml",f'<?xml version="1.0" encoding="UTF-8"?>\n<rss version="2.0"><channel><title>은행나무요양원 인사이트</title><link>{SITE}/insight/</link><description>요양원 선택·비용·등급·돌봄 정보</description><language>ko-KR</language><lastBuildDate>{datetime.strptime(posts[0]["date"]+" "+posts[0].get("time","07:00")[:5],"%Y-%m-%d %H:%M").strftime("%a, %d %b %Y %H:%M:00 +0900") if posts else ""}</lastBuildDate>\n{items}</channel></rss>\n')
    head_p=os.path.join(ROOT,"tools/llms_head.txt")
    base=open(head_p,encoding="utf-8").read() if os.path.exists(head_p) else "# 은행나무요양원\n"
    ll=base.rstrip()+"\n\n## 이용 가이드\n"+"".join(f"- [{t}]({SITE}/guide/{s}/): {d}\n" for s,t,d in GUIDES)
    if posts: ll+="\n## 인사이트 (최신순)\n"+"".join(f"- [{d['title']}]({SITE}/insight/{d['slug']}/): {d['description']}\n" for d in posts)
    W("llms.txt",ll)
    full=ll+"\n\n---\n# 전문\n"
    for s,p in PAGES.items():
        full+=f"\n\n## {p['h1']}\n{SITE}/guide/{s}/\n"+"\n".join(strip(b) for _,_,b in p["secs"])+"\n"+"\n".join(f"Q. {q}\nA. {a}" for q,a in p["faqs"])
    for d in posts[:60]:
        full+=f"\n\n## {d['title']}\n{SITE}/insight/{d['slug']}/\n{strip(d['body'])}\n"+"\n".join(f"Q. {f['q']}\nA. {f['a']}" for f in d["faq"])
    W("llms-full.txt",full)

POSTS=[]
def main():
    posts=load_posts(); errs=validate(posts)
    if errs:
        print("검증 실패:"); [print(" -",e) for e in errs]; sys.exit(1)
    global POSTS; POSTS=posts
    for s,p in PAGES.items(): render_guide(s,p)
    render_build()
    render_hub(); [render_post(d,posts) for d in posts]; render_insight_index(posts)
    inject_home(posts); write_feeds(posts)
    stamp_assets(ROOT)
    import subprocess
    r=subprocess.run([sys.executable,os.path.join(ROOT,"tools/check.py")],capture_output=True,text=True)
    if r.returncode!=0:
        print(r.stdout[-3000:]); print("점검 실패: 위 문제를 고친 뒤 다시 빌드하세요 (배포 금지)"); sys.exit(1)
    print(f"OK 안내 {len(PAGES)}쪽 · 인사이트 {len(posts)}편 · 점검 통과")

# ── 자산 주소에 내용 해시를 붙여, 파일이 바뀌면 방문자 브라우저가 새 파일을 받게 함
def stamp_assets(root):
    import hashlib,re,os
    h={}
    for n in ("style.css","fx.css","fx.js","scroll.js"):
        p=os.path.join(root,"assets",n)
        if os.path.exists(p): h[n]=hashlib.md5(open(p,"rb").read()).hexdigest()[:8]
    pat=re.compile(r'/assets/(style\.css|fx\.css|fx\.js|scroll\.js)(\?v=[0-9a-f]+)?')
    for d,_,fs in os.walk(root):
        if "/tools" in d or "/.git" in d or "/content" in d: continue
        for f in fs:
            if f.endswith(".html"):
                p=os.path.join(d,f); s=open(p,encoding="utf-8").read()
                t=pat.sub(lambda m:"/assets/"+m.group(1)+("?v="+h[m.group(1)] if m.group(1) in h else ""),s)
                if t!=s: open(p,"w",encoding="utf-8").write(t)

if __name__=="__main__": main()
