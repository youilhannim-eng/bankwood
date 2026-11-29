# -*- coding: utf-8 -*-
# 전 페이지 자동 점검: 깨진 링크·이미지, 제목/설명/대표주소, 구조화 데이터, 사이트맵·RSS·llms 일치, 금지 문구
# build.py 가 끝에 자동 실행합니다. 단독 실행: python3 tools/check.py -v
import os, re, json, sys, glob
from html.parser import HTMLParser
ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), '..'))
SITE = 'https://bankwood.co.kr'
pages = []
for d, _, fs in os.walk(ROOT):
    if '/tools' in d or '/content' in d or '/.git' in d: continue
    for f in fs:
        if f.endswith('.html'): pages.append(os.path.join(d, f))
pages.sort()
def exists(url_path):
    p = url_path.split('#')[0].split('?')[0]
    if p == '': return True
    fp = os.path.join(ROOT, p.lstrip('/'))
    if os.path.isdir(fp): return os.path.exists(os.path.join(fp, 'index.html'))
    return os.path.exists(fp)
class P(HTMLParser):
    def __init__(s):
        super().__init__(); s.links=[]; s.imgs=[]; s.meta={}; s.h1=0; s.title=''; s._t=False; s.ld=[]; s._ld=False; s.canon=None; s.ids=set(); s.lang=None; s.heads=[]
    def handle_starttag(s, t, a):
        a = dict(a)
        if 'id' in a: s.ids.add(a['id'])
        if t=='html': s.lang=a.get('lang')
        if t=='a' and 'href' in a: s.links.append(a['href'])
        if t in('img','source'):
            s.imgs.append((t,a))
        if t=='link':
            if a.get('rel')=='canonical': s.canon=a.get('href')
            if a.get('href') and a.get('rel') in ('stylesheet','icon','apple-touch-icon','manifest','preload','alternate'): s.links.append(a['href'])
        if t=='script' and a.get('src'): s.links.append(a['src'])
        if t=='meta':
            k = a.get('name') or a.get('property')
            if k: s.meta[k]=a.get('content','')
        if t=='h1': s.h1+=1
        if t in('h1','h2','h3','h4'): s.heads.append(t)
        if t=='title': s._t=True
        if t=='script' and a.get('type')=='application/ld+json': s._ld=True; s.ld.append('')
    def handle_endtag(s,t):
        if t=='title': s._t=False
        if t=='script': s._ld=False
    def handle_data(s,d):
        if s._t: s.title+=d
        if s._ld: s.ld[-1]+=d
issues=[]; info=[]
titles={}; descs={}
allcanon=set()
parsed={}
for fp in pages:
    rel = '/'+os.path.relpath(fp, ROOT)
    src = open(fp, encoding='utf-8').read()
    p = P(); p.feed(src); parsed[rel]=p
    skip_seo = any(x in rel for x in ['backup','google','naver','404'])
    if skip_seo:
        info.append(f'{rel}: robots={p.meta.get("robots")} canon={p.canon}')
        continue
    t=p.title.strip(); d=p.meta.get('description','')
    if not t: issues.append(f'{rel}: title 없음')
    if len(t)>60: info.append(f'{rel}: title {len(t)}자')
    if not d: issues.append(f'{rel}: description 없음')
    elif len(d)<50 or len(d)>160: info.append(f'{rel}: description {len(d)}자')
    titles.setdefault(t,[]).append(rel); descs.setdefault(d,[]).append(rel)
    if p.h1!=1: issues.append(f'{rel}: h1 {p.h1}개')
    if not p.canon: issues.append(f'{rel}: canonical 없음')
    else:
        allcanon.add(p.canon)
        exp = SITE + (rel[:-10] if rel.endswith('index.html') else rel)
        if p.canon.rstrip('/') != exp.rstrip('/'): issues.append(f'{rel}: canonical 불일치 {p.canon}')
    if p.lang!='ko': issues.append(f'{rel}: lang={p.lang}')
    if 'viewport' not in p.meta: issues.append(f'{rel}: viewport 없음')
    for k in ['og:title','og:description','og:image','og:url','og:type','twitter:card']:
        if k not in p.meta: issues.append(f'{rel}: {k} 없음')
    for i,l in enumerate(p.ld):
        try: json.loads(l)
        except Exception as e: issues.append(f'{rel}: JSON-LD {i} 오류 {e}')
    if not p.ld: issues.append(f'{rel}: JSON-LD 없음')
    for t_,a in p.imgs:
        if t_=='img':
            if 'alt' not in a: issues.append(f'{rel}: img alt 없음 {a.get("src")}')
            if not a.get('width') or not a.get('height'): info.append(f'{rel}: img 크기 미지정 {a.get("src")}')
        srcs=[]
        if a.get('src'): srcs.append(a['src'])
        if a.get('srcset'): srcs+= [x.strip().split(' ')[0] for x in a['srcset'].split(',')]
        for s in srcs:
            if s.startswith('http') or s.startswith('data:'): continue
            if not exists(s if s.startswith('/') else os.path.join(os.path.dirname(rel), s)): issues.append(f'{rel}: 이미지 없음 {s}')
    # heading order
    prev=1
    for h in p.heads:
        n=int(h[1])
        if n>prev+1: info.append(f'{rel}: 제목 단계 건너뜀 h{prev}->h{n}'); break
        prev=n
for rel,p in parsed.items():
    for l in p.links:
        if l.startswith(('http','mailto:','tel:','sms:','data:','javascript:')):
            if l.startswith(SITE):
                l = l[len(SITE):] or '/'
            else: continue
        if l.startswith('#'):
            if len(l)>1 and l[1:] not in p.ids: issues.append(f'{rel}: 앵커 없음 {l}')
            continue
        path = l if l.startswith('/') else os.path.normpath(os.path.join(os.path.dirname(rel), l))
        if not exists(path): issues.append(f'{rel}: 깨진 링크 {l}')
        elif '#' in l:
            tgt = path.split('#')[0]; frag=l.split('#')[1]
            tr = tgt if tgt.endswith('.html') else tgt.rstrip('/')+'/index.html'
            if tr in parsed and frag and frag not in parsed[tr].ids: issues.append(f'{rel}: 앵커 없음 {l}')
for k,v in titles.items():
    if len(v)>1: issues.append(f'title 중복: {v}')
for k,v in descs.items():
    if len(v)>1: issues.append(f'description 중복: {v}')
sm = open(ROOT+'/sitemap.xml').read()
locs = set(re.findall(r'<loc>(.*?)</loc>', sm))
for c in allcanon - locs: issues.append(f'sitemap 누락: {c}')
for c in locs - allcanon: issues.append(f'sitemap에만 있음: {c}')
# 공개되면 안 되는 백업 파일
for fp in pages:
    if 'backup' in os.path.basename(fp): issues.append(f'백업 파일이 공개 폴더에 있음: {os.path.basename(fp)}')
# 피드 개수
posts = glob.glob(os.path.join(ROOT, 'content/insight/*.json'))
rss = open(ROOT+'/rss.xml', encoding='utf-8').read()
if rss.count('<item>') != min(30, len(posts)): issues.append('rss.xml 글 수 불일치')
ll = open(ROOT+'/llms.txt', encoding='utf-8').read()
if ll.count(SITE+'/insight/') < len(posts): issues.append('llms.txt 에 빠진 글 있음')
for need in ['Sitemap: '+SITE+'/sitemap.xml', 'GPTBot', 'ClaudeBot', 'Yeti', 'Daumoa']:
    if need not in open(ROOT+'/robots.txt').read(): issues.append(f'robots.txt 에 {need} 없음')
home = open(ROOT+'/index.html', encoding='utf-8').read()
for need in ['naver-site-verification', '010-2109-7717', 'application/ld+json', 'INSIGHT_START']:
    if need not in home: issues.append(f'홈에 {need} 없음')
for bad in ['연출 이미지', '은행나무실버케어', 'lorem', '여기에 내용']:
    for rel, p_ in parsed.items():
        if bad in open(ROOT+rel, encoding='utf-8').read(): issues.append(f'{rel}: 금지 문구 "{bad}"')
if issues:
    print('CHECK 문제', len(issues), '건'); print('\n'.join(issues)); sys.exit(1)
print('CHECK OK', len(pages), '쪽 · 사이트맵', len(locs), '개' + (' · 참고 %d건' % len(info) if '-v' in sys.argv else ''))
if '-v' in sys.argv: print('\n'.join(info))
