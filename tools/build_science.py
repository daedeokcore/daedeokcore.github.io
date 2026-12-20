#!/usr/bin/env python3
"""오늘의 과학: data/hub/*.json 과 art/ 로 기사별 페이지, 모아보기, 사이트맵, RSS를 만든다.
사용: 저장소 맨 위에서  python3 tools/build_science.py
기사 글은 바꾸지 않는다. 만드는 곳: science/ og/ sitemap.xml rss.xml robots.txt"""
import json, os, re, sys, glob, html, datetime
from email.utils import format_datetime
SITE = 'https://www.daedeokcore.com'
F = [('원자력','nuclear','#58b6ff'),('인공지능','ai','#3fe6f0'),('반도체','semiconductor','#ffb52e'),('로봇','robot','#d65cff'),
     ('우주','space','#8f90ff'),('넥스트','next','#e9eef5'),('바다','ocean','#3fc0ff'),('도시','city','#2fe080'),('바이오헬스','bio','#ff8fbf')]
FD = {'넥스트':'양자·입자물리·신소재·기초과학','도시':'전력망·배터리·스마트시티','바다':'조선·해양과학','우주':'우주·위성·드론'}
IDX = {f[0]: i for i, f in enumerate(F)}
STAT_FIX = {'2026-11-13': [('679개','기존 대표 집게만큼, 또는 더 잘 붙잡을 것으로 예측된 후보'),('1% 미만','5,000개 넘는 조합 중 실제로 시험한 비율'),('20µm','칩을 잇는 연결 돌기 사이 최소 간격'),('6배','혈관 모형에서 약만 쓸 때보다 혈전이 빨리 녹은 정도'),('250만 km','우주 중력파 관측소 LISA의 세 우주선이 이루는 삼각형 한 변'),('잎맥 구조','굵기와 길이가 다른 뼈대를 서로 이은 격자'),('142곳','플로리다 드라이토르투가스에서 살핀 바닷속 조사 지점'),('7시간 → 10분','쓰던 배터리 건강검진에 걸리는 시간 (회사 발표)'),('7,500가지','연구진이 만들어 시험한 베타-2 수용체 단백질 변형')]}
try:
    from PIL import Image
except ImportError:
    sys.exit('중단: Pillow가 필요해요 (pip install Pillow --break-system-packages)')
if not os.path.exists('data/hub/index.json'): sys.exit('중단: 저장소 맨 위에서 실행하세요')
KST = datetime.timezone(datetime.timedelta(hours=9))
e = lambda s: html.escape(str(s or ''), quote=True)
def kd(d, y=False):
    a = d.split('-'); return (f'{a[0]}년 ' if y else '') + f'{int(a[1])}월 {int(a[2])}일'
def cut(s, n):
    s = re.sub(r'\s+', ' ', str(s or '')).strip(); return s if len(s) <= n else s[:n-1].rstrip() + '…'
def put(p, t):
    d = os.path.dirname(p)
    if d: os.makedirs(d, exist_ok=True)
    if os.path.exists(p) and open(p, encoding='utf8').read() == t: return
    open(p, 'w', encoding='utf8').write(t)
def og(src, dst):
    if os.path.exists(dst) and os.path.getmtime(dst) >= os.path.getmtime(src): return
    os.makedirs(os.path.dirname(dst), exist_ok=True)
    im = Image.open(src).convert('RGB'); w, h = im.size; nh = min(h, round(w*630/1200)); t = (h-nh)//2
    im.crop((0, t, w, t+nh)).resize((1200, 630), Image.LANCZOS).save(dst, quality=80, optimize=True, progressive=True)

# 자료 읽기
A = []
for p in sorted(glob.glob('data/hub/????-??-??.json')):
    d = json.load(open(p, encoding='utf8')); day = os.path.basename(p)[:-5]
    for k, x in enumerate(d.get('items') or []):
        if not x.get('headline') or x.get('field') not in IDX: continue
        i = IDX[x['field']]; x = dict(x); st = x.get('stat') or {}
        if not st.get('value') and day in STAT_FIX and k < 9: st = dict(zip(('value','label'), STAT_FIX[day][k]))
        art = f'art/{day}/{i}.webp'; own = os.path.exists(art)
        try: t = datetime.datetime.fromisoformat(str(d.get('updatedAt')).replace('Z', '+00:00')).astimezone(KST)
        except ValueError: t = datetime.datetime.fromisoformat(day + 'T06:00:00+09:00')
        pub = datetime.datetime.fromisoformat(day + 'T06:00:00+09:00')
        if abs((t - pub).total_seconds()) < 86400*2: pub = min(t, pub + datetime.timedelta(hours=18))
        A.append(dict(x, day=day, i=i, stat=st, id=f"{day.replace('-','')}-{i+1:02d}", img=art if own else f'assets/field/{i}.webp', own=own, pub=pub))
if not A: sys.exit('중단: 기사가 없어요')
A.sort(key=lambda a: (a['day'], -a['i']), reverse=True)
days = sorted({a['day'] for a in A}, reverse=True)
for i in range(9): og(f'assets/field/{i}.webp', f'og/field-{i}.jpg')
for a in A:
    a['og'] = f"og/{a['id']}.jpg" if a['own'] else f"og/field-{a['i']}.jpg"
    if a['own']: og(a['img'], a['og'])
    a['url'] = f"/science/{a['id']}/"

def page(path, title, desc, img, body, ld=None, kind='website', extra=''):
    u = SITE + path
    j = ''.join('<script type="application/ld+json">' + json.dumps(o, ensure_ascii=False, separators=(',', ':')).replace('</', '<\\/') + '</script>\n' for o in (ld or []))
    put(path.lstrip('/') + 'index.html', f'''<!DOCTYPE html>
<html lang="ko">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>{e(title)}</title>
<meta name="description" content="{e(desc)}">
<link rel="canonical" href="{u}">
<meta name="robots" content="index,follow,max-image-preview:large">
<meta property="og:type" content="{kind}">
<meta property="og:site_name" content="대덕코어 · 오늘의 과학">
<meta property="og:locale" content="ko_KR">
<meta property="og:title" content="{e(title.split(' | ')[0])}">
<meta property="og:description" content="{e(desc)}">
<meta property="og:url" content="{u}">
<meta property="og:image" content="{SITE}/{img}">
<meta property="og:image:width" content="1200"><meta property="og:image:height" content="630">
<meta name="twitter:card" content="summary_large_image">
<meta name="theme-color" content="#070b18">
{extra}<link rel="alternate" type="application/rss+xml" title="대덕코어 오늘의 과학" href="/rss.xml">
<link rel="preconnect" href="https://fonts.googleapis.com"><link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
<link rel="stylesheet" href="https://fonts.googleapis.com/css2?family=Noto+Sans+KR:wght@400;500;700;900&family=Space+Grotesk:wght@500;700&display=swap">
<link rel="stylesheet" href="/assets/science.css">
{j}</head>
<body>
<header class="top"><div class="w"><a class="logo" href="/"><i></i>DAEDEOK CORE</a><a class="all" href="/science/">오늘의 과학</a></div></header>
<main class="w">
{body}
</main>
<footer><div class="w"><p><b>대덕코어</b> · 어려운 과학을 손에 쥘 수 있는 이야기로</p><p><a href="/about/">대덕코어 소개</a> · <a href="/science/">오늘의 과학 모아보기</a> · <a href="https://www.instagram.com/daedeockcore/" target="_blank" rel="noopener">인스타그램</a> · <a href="/rss.xml">RSS</a></p><p>© 2026 대덕코어 주식회사. 무단 복제와 상업적 이용을 금합니다.</p></div></footer>
<script src="/assets/science.js" defer></script>
</body>
</html>
''')
def card(a, date=True, h='h3'):
    st = f'<b class="num">{e(a["stat"]["value"])}</b>' if a['stat'].get('value') else ''
    return (f'<a class="card" href="{a["url"]}" style="--c:{F[a["i"]][2]}"><img src="/{a["img"]}" alt="" width="960" height="720" loading="lazy"><span class="cb"><small>{e(a["field"])}'
            + (f' · {kd(a["day"])}' if date else '') + f'</small><{h}>{e(a["headline"])}</{h}>{st}</span></a>')
chips = lambda on='': '<nav class="chips" aria-label="분야별로 보기">' + ''.join(f'<a href="/science/{s}/"{" aria-current=page" if n==on else ""} style="--c:{c}"><i></i>{n}</a>' for n, s, c in F) + '</nav>'
def share(t): return f'<div class="share"><button type="button" data-share data-title="{e(t)}">공유하기</button><button type="button" data-copy>주소 복사</button></div>'
ORG = {'@type':'Organization','name':'대덕코어','url':SITE+'/','sameAs':['https://www.instagram.com/daedeockcore/']}
def crumb(*x): return {'@context':'https://schema.org','@type':'BreadcrumbList','itemListElement':[{'@type':'ListItem','position':n+1,'name':a,'item':SITE+b} for n,(a,b) in enumerate(x)]}

# 기사
for a in A:
    n, slug, c = F[a['i']]; s = a.get('source') or {}; o = s.get('origin') or {}
    su = s.get('url') if re.match(r'https?://', str(s.get('url') or '')) else ''
    same = [b for b in A if b['day'] == a['day'] and b['id'] != a['id']]
    rel = [b for b in A if b['i'] == a['i'] and b['id'] != a['id']]
    rel = ([b for b in rel if b['day'] < a['day']] + [b for b in rel if b['day'] > a['day']][::-1])[:3]
    sec = ''.join(f'<h2>{t}</h2><p>{e(a.get(k))}</p>' for t, k in (('무슨 일이 있었나요?','what'),('쉽게 말하면','analogy'),('왜 중요할까요?','why'),('앞으로의 연구와 남은 확인','future'),('엉뚱하고 재미있는 한 줄','fun')) if a.get(k))
    stat = f'<p class="stat"><b>{e(a["stat"]["value"])}</b><span>{e(a["stat"].get("label"))}</span></p>' if a['stat'].get('value') else ''
    org = f'<span>{e(o.get("flag"))} {e(o.get("country"))}{" · " if o.get("org") else ""}{e(o.get("org"))}</span>' if o.get('country') else ''
    srcs = f'<a href="{e(su)}" target="_blank" rel="noopener">{e(s.get("name") or su)}</a>' if su else e(s.get('name'))
    body = f'''<article style="--c:{c}">
<p class="crumb"><a href="/science/">오늘의 과학</a> › <a href="/science/{slug}/">{n}</a></p>
<h1>{e(a["headline"])}</h1>
<p class="meta"><a href="/science/{a["day"]}/"><time datetime="{a["pub"].isoformat()}">{kd(a["day"], True)}</time></a>{org}</p>
<figure><img src="/{a["img"]}" alt="{e(a["headline"])} — 개념 일러스트" width="960" height="720" fetchpriority="high"><figcaption>이해를 돕기 위한 개념 일러스트예요. 실제 사진이 아니에요.</figcaption></figure>
<p class="lead">{e(a.get("metaphor"))}</p>
{stat}{sec}
<p class="src">원문 출처: {srcs}{" · " + e(a.get("eventDate")) if a.get("eventDate") else ""}<br>기사 ID {a["id"]}</p>
{share(a["headline"])}
</article>
<section><h2 class="sec">{n} 이야기 더 보기</h2><div class="grid">{"".join(card(b) for b in rel)}</div></section>
<section><h2 class="sec">{kd(a["day"])}의 다른 과학 이야기</h2><div class="grid">{"".join(card(b, False) for b in same)}</div></section>
{chips(n)}''' 
    page(a['url'], f'{a["headline"]} | 오늘의 과학 · 대덕코어', cut(f'{a.get("metaphor") or ""} {a.get("what") or ""}', 150), a['og'], body,
         [{'@context':'https://schema.org','@type':'Article','headline':cut(a['headline'],110),'description':cut(a.get('metaphor'),200),'image':[f'{SITE}/{a["og"]}'],'datePublished':a['pub'].isoformat(),'inLanguage':'ko','articleSection':n,'mainEntityOfPage':SITE+a['url'],'author':ORG,'publisher':ORG, **({'citation':su} if su else {})},
          crumb(('오늘의 과학','/science/'),(n,f'/science/{slug}/'),(a['headline'],a['url']))], 'article', f'<meta property="article:published_time" content="{a["pub"].isoformat()}">\n')
# 날짜별
for k, d in enumerate(days):
    L = sorted((a for a in A if a['day'] == d), key=lambda a: a['i'])
    nav = '<p class="pn">' + (f'<a href="/science/{days[k+1]}/">‹ {kd(days[k+1])}</a>' if k+1 < len(days) else '<span></span>') + (f'<a href="/science/{days[k-1]}/">{kd(days[k-1])} ›</a>' if k else '') + '</p>'
    t = f'{kd(d, True)} 오늘의 과학, 이야기 {len(L)}개'
    page(f'/science/{d}/', t + ' | 대덕코어', cut(' · '.join(a['headline'] for a in L), 150), L[0]['og'], f'<p class="crumb"><a href="/science/">오늘의 과학</a></p><h1>{t}</h1>{share(t)}<div class="grid">{"".join(card(a, False, "h2") for a in L)}</div>{nav}{chips()}', [crumb(('오늘의 과학','/science/'),(kd(d, True),f'/science/{d}/'))])
# 분야별
for i, (n, slug, c) in enumerate(F):
    L = [a for a in A if a['i'] == i]
    if not L: continue
    t = f'{n} 과학 이야기'
    page(f'/science/{slug}/', f'{t} 모아보기 | 오늘의 과학 · 대덕코어', cut(f'{n}{"("+FD[n]+")" if n in FD else ""} 분야의 세계 과학 소식을 쉬운 이야기로 풀었어요. ' + ' · '.join(a['headline'] for a in L[:3]), 150), L[0]['og'], f'<p class="crumb"><a href="/science/">오늘의 과학</a></p><h1>{t}</h1><p class="sub">{e(FD.get(n, ""))}{" 소식을 " if n in FD else ""}원문 출처와 함께 쉬운 이야기로 풀었어요. 지금까지 {len(L)}개예요.</p>{chips(n)}<div class="grid">{"".join(card(a, True, "h2") for a in L)}</div>', [crumb(('오늘의 과학','/science/'),(n,f'/science/{slug}/'))])
# 특별편 (data/special/*.json): 영상이 있는 특별 기사. 없으면 아무것도 바뀌지 않는다.
SP = []
for p in sorted(glob.glob('data/special/*.json')):
    x = json.load(open(p, encoding='utf8'))
    if not x.get('headline') or not x.get('id'): continue
    x['pub'] = datetime.datetime.fromisoformat(x['published']); x['url'] = f"/science/{x['id']}/"
    x['c'] = F[IDX[x['field']]][2] if x.get('field') in IDX else '#ffd27a'
    SP.append(x)
SP.sort(key=lambda x: x['pub'], reverse=True)
def spcard(x):
    st = f'<b class="num">{e(x["stat"]["value"])}</b>' if (x.get('stat') or {}).get('value') else ''
    return (f'<a class="card" href="{x["url"]}" style="--c:{x["c"]}"><img src="/{x["card"]}" alt="" width="960" height="720" loading="lazy"><span class="cb"><small>특별편 · 영상 · {kd(x["pub"].date().isoformat())}</small><h3>{e(x["headline"])}</h3>{st}</span></a>')
for x in SP:
    sec = ''.join(f'<h2>{e(h)}</h2><p>{e(t)}</p>' for h, t in x.get('sections') or [])
    st = f'<p class="stat"><b>{e(x["stat"]["value"])}</b><span>{e(x["stat"].get("label"))}</span></p>' if (x.get('stat') or {}).get('value') else ''
    srcs = ' · '.join(f'<a href="{e(u)}" target="_blank" rel="noopener">{e(n)}</a>' for n, u in x.get('sources') or [] if re.match(r'https?://', u))
    vid = f'<figure><video src="/{x["video"]}" poster="/{x["poster"]}" controls playsinline preload="metadata" style="width:100%;max-width:420px;display:block;margin:0 auto;aspect-ratio:9/16;border-radius:20px;background:#0c1330"></video><figcaption>대덕코어가 만든 25초 영상이에요. 그림은 이해를 돕기 위한 일러스트예요.</figcaption></figure>' if x.get('video') else ''
    body = f'''<article style="--c:{x["c"]}">
<p class="crumb"><a href="/science/">오늘의 과학</a> › 특별편</p>
<h1>{e(x["headline"])}</h1>
<p class="meta"><time datetime="{x["pub"].isoformat()}">{kd(x["pub"].date().isoformat(), True)}</time><span>특별편 · 영상</span></p>
{vid}
<p class="lead">{e(x.get("metaphor"))}</p>
{st}{sec}
<p class="src">자료: {srcs}<br>{e(x.get("note"))}</p>
{share(x["headline"])}
</article>
{chips()}'''
    page(x['url'], f'{x["headline"]} | 오늘의 과학 · 대덕코어', cut(x.get('metaphor'), 150), x['og'], body,
         [{'@context':'https://schema.org','@type':'Article','headline':cut(x['headline'],110),'description':cut(x.get('metaphor'),200),'image':[f'{SITE}/{x["og"]}'],'datePublished':x['pub'].isoformat(),'inLanguage':'ko','mainEntityOfPage':SITE+x['url'],'author':ORG,'publisher':ORG},
          crumb(('오늘의 과학','/science/'),(x['headline'],x['url']))], 'article', f'<meta property="article:published_time" content="{x["pub"].isoformat()}">\n')
# 모아보기
L = sorted((a for a in A if a['day'] == days[0]), key=lambda a: a['i'])
old = ''.join(f'<li><a href="/science/{d}/">{kd(d, True)}</a></li>' for d in days)
page('/science/', '오늘의 과학 | 매일 아침, 쉽게 읽는 세계 과학 소식 · 대덕코어', '원자력, 인공지능, 반도체, 로봇, 우주, 바다, 바이오까지. 세계 연구기관의 과학 소식 9개를 매일 아침 쉬운 이야기와 그림으로 만나요. 원문 출처도 함께 실어요.', L[0]['og'],
     f'<h1>오늘의 과학</h1><p class="sub">세계 연구기관의 소식 9개를 매일 아침 쉬운 이야기로 풀어요.</p>{chips()}{('<h2 class="sec">특별편</h2><div class="grid">' + ''.join(spcard(x) for x in SP[:3]) + '</div>') if SP else ''}<h2 class="sec">{kd(days[0])}의 이야기</h2><div class="grid">{"".join(card(a, False) for a in L)}</div><h2 class="sec">최근 이야기</h2><div class="grid">{"".join(card(a) for a in [x for x in A if x["day"] != days[0]][:12])}</div><h2 class="sec">날짜로 찾기</h2><ul class="dates">{old}</ul>')
# 대덕코어 소개(묻고 답하기) · AI용 안내 (내용이 매일 바뀌지 않음)
QA = [('대덕코어는 어떤 회사인가요?','대덕코어(DAEDEOK CORE)는 대덕특구의 과학기술을 기반한 디자인 굿즈 IP 기업이에요. 어려운 과학을 손에 쥘 수 있는 이야기와 물건으로 옮겨요. 정식 상호는 대덕코어 주식회사예요.'),
 ('코어봇(COREBOT)은 무엇인가요?','대덕코어의 로봇 캐릭터예요. 가슴에 원자로의 노심을 본뜬 빛나는 코어가 있고, 원자력, 인공지능, 반도체, 로봇, 우주, 넥스트, 바다, 도시, 바이오헬스, 전력망까지 산업마다 노심 색이 달라요. 한국저작권위원회에 저작권이 등록되어 있어요(제C-2026-049802호).'),
 ('오늘의 과학은 무엇인가요?','세계 연구기관과 기업의 과학 소식 9개를 매일 아침 쉬운 비유와 그림으로 풀어 쓰는 무료 읽을거리예요. 원자력, 인공지능, 반도체, 로봇, 우주, 넥스트, 바다, 도시, 바이오헬스를 다뤄요.'),
 ('기사 내용은 무엇을 근거로 하나요?','기사마다 원문 출처를 링크로 실어요. 확인된 사실, 기관이나 회사의 주장, 아직 검증되지 않은 가설을 구분해서 쓰고, 더 확인이 필요한 점도 함께 적어요.'),
 ('기사에 나오는 그림은 실제 사진인가요?','아니에요. 이해를 돕기 위한 개념 일러스트예요.'),
 ('협업은 어떻게 문의하나요?','인스타그램 @daedeockcore로 연락해 주세요. 연구기관, 기업, 교육기관과 과학 콘텐츠, 캐릭터 IP, 브랜드 굿즈를 함께 만들어요.')]
page('/about/', '대덕코어는 어떤 회사인가요? | 대덕코어 DAEDEOK CORE', QA[0][1], 'og/home.jpg', '<article><h1>대덕코어를 소개해요</h1>' + ''.join(f'<h2>{e(q)}</h2><p>{e(t)}</p>' for q, t in QA) + '<p class="src"><a href="/science/">오늘의 과학 읽으러 가기</a></p></article>',
     [dict({'@context':'https://schema.org'}, **ORG, alternateName=['DAEDEOK CORE','대덕코어 주식회사'], description=QA[0][1]), {'@context':'https://schema.org','@type':'FAQPage','mainEntity':[{'@type':'Question','name':q,'acceptedAnswer':{'@type':'Answer','text':t}} for q, t in QA]}])
put('llms.txt', '# 대덕코어 (DAEDEOK CORE)\n\n> ' + QA[0][1] + '\n\n' + '\n\n'.join(f'## {q}\n{t}' for q, t in QA[1:]) + f'\n\n## 주요 페이지\n- [대덕코어 첫 화면]({SITE}/)\n- [회사 소개와 묻고 답하기]({SITE}/about/)\n- [오늘의 과학: 최신 기사]({SITE}/science/)\n- [RSS: 최근 기사 목록]({SITE}/rss.xml)\n- [전체 기사 주소]({SITE}/sitemap.xml)\n\n## 분야별 기사\n' + ''.join(f'- [{n}]({SITE}/science/{g}/)\n' for n, g, _ in F))
# 사이트맵 · RSS · robots
U = [('/', days[0]), ('/science/', days[0]), ('/about/', '2026-12-16')] + [(f'/science/{f[1]}/', next(a['day'] for a in A if a['i'] == i)) for i, f in enumerate(F) if any(a['i'] == i for a in A)] + [(f'/science/{d}/', d) for d in days] + [(a['url'], a['day']) for a in A] + [(x['url'], x['pub'].date().isoformat()) for x in SP]
put('sitemap.xml', '<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n' + ''.join(f'<url><loc>{SITE}{u}</loc><lastmod>{d}</lastmod></url>\n' for u, d in U) + '</urlset>\n')
put('rss.xml', f'<?xml version="1.0" encoding="UTF-8"?>\n<rss version="2.0" xmlns:atom="http://www.w3.org/2005/Atom"><channel>\n<title>대덕코어 · 오늘의 과학</title>\n<link>{SITE}/science/</link>\n<atom:link href="{SITE}/rss.xml" rel="self" type="application/rss+xml"/>\n<description>매일 아침, 쉽게 읽는 세계 과학 소식</description>\n<language>ko</language>\n<lastBuildDate>{format_datetime(max(a["pub"] for a in A))}</lastBuildDate>\n' + ''.join(f'<item><title>{e(a["headline"])}</title><link>{SITE}{a["url"]}</link><guid>{SITE}{a["url"]}</guid><category>{e(a["field"])}</category><pubDate>{format_datetime(a["pub"])}</pubDate><description>{e(cut((a.get("metaphor") or "")+" "+(a.get("what") or ""), 300))}</description></item>\n' for a in A[:45]) + '</channel></rss>\n')
put('robots.txt', f'User-agent: *\nAllow: /\n\nSitemap: {SITE}/sitemap.xml\n')
print(f'완료: 기사 {len(A)}개, 날짜 {len(days)}일, 사이트맵 주소 {len(U)}개, 최신 {days[0]}')
