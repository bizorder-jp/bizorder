#!/usr/bin/env python3
"""検索向けの仕上げ。gen_pages.py の最後に毎日動く。何度実行しても同じ結果。
1. /fw/・/kw/・/yougo/t/・/ind/ に構造化データ(パンくず・用語)を入れる
2. /fw/ に、最近のニュースの実例を最大3つ入れる(news.json のオーダーノート=当サイトの文章)。題を「例・使い方」を探す人向けにする"""
import json,re,os,html
os.chdir(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
E=html.escape;U=html.unescape;B='https://bizorder.jp'
A=json.load(open('news.json',encoding='utf8'))['items'];L=json.load(open('learn.json',encoding='utf8'))
M0,M1='<!--LD-->','<!--/LD-->';N0,N1='<!--NEWS-->','<!--/NEWS-->'
def g(r,s):
    m=re.search(r,s,re.S);return U(re.sub('<[^>]+>','',m.group(1))).strip() if m else ''
def put(s,ld):
    s=re.sub(re.escape(M0)+'.*?'+re.escape(M1),'',s,flags=re.S)
    b=M0+'<script type="application/ld+json">'+json.dumps({'@context':'https://schema.org','@graph':ld},ensure_ascii=False,separators=(',',':')).replace('</','<\\/')+'</script>'+M1
    return s.replace('</head>',b+'</head>',1)
def bc(*x): return {'@type':'BreadcrumbList','itemListElement':[{'@type':'ListItem','position':i+1,'name':n,'item':B+u} for i,(n,u) in enumerate(x)]}
ex={}
for a in sorted(A,key=lambda a:a[5],reverse=True):
    o=a[9] if len(a)>9 and isinstance(a[9],dict) else {}
    if o.get('f') and o.get('a'):
        v=ex.setdefault(o['f'],[])
        if len(v)<3 and all(a[6]!=y[6] for y in v): v.append(a)
n=0
def save(p,s0,s):
    global n
    if s!=s0: open(p,'w',encoding='utf8').write(s);n+=1
for i,f in enumerate(L['fw']):
    p=f'fw/{i}.html';s0=s=open(p,encoding='utf8').read();h=g('<h1>(.*?)</h1>',s);t=f'{h}の例と使い方|手順と業界別の活用例 | BizOrder'
    s=re.sub('<title>.*?</title>',lambda m:f'<title>{E(t)}</title>',s,count=1);s=re.sub('<meta property="og:title" content="[^"]*">',lambda m:f'<meta property="og:title" content="{E(t)}">',s,count=1)
    s=re.sub(re.escape(N0)+'.*?'+re.escape(N1)+'\n?','',s,flags=re.S);v=ex.get(f['n'],[])
    if v:
        k='<h2>最近のニュースで見る実例</h2>'+''.join(f'<div class="ex"><b>{E(a[9]["a"])}</b><a href="{E(a[6])}" target="_blank" rel="noopener">{E(a[3])}</a><br><small>{E(a[4])} ・ {E(a[5])}</small></div>' for a in v)+'<p class="small" style="margin-top:0">当てはめは、記事をもとにした当サイトの見立てです。</p>'
        m='<h2>よくある失敗と注意点</h2>' if '<h2>よくある失敗と注意点</h2>' in s else '<h2>あわせて学びたい'
        assert s.count(m)==1,p
        s=s.replace(m,N0+k+N1+'\n'+m,1)
    save(p,s0,put(s,[bc(('BizOrder','/'),('ビジネスフレームワーク一覧','/fw/'),(h,'/'+p))]))
for j,k in enumerate(L['kw']):
    p=f'kw/{j}.html';s0=open(p,encoding='utf8').read()
    save(p,s0,put(s0,[bc(('BizOrder','/'),('ニュース用語一覧','/kw/'),(k['n'],'/'+p)),{'@type':'DefinedTerm','name':k['n'],'description':k['m'],'url':B+'/'+p,'inDefinedTermSet':{'@type':'DefinedTermSet','name':'ニュース用語の解説','url':B+'/kw/'}}]))
for t in json.load(open('yougo/terms.json',encoding='utf8')):
    p=f"yougo/t/{t['id']}.html"
    if not os.path.exists(p):continue
    s0=open(p,encoding='utf8').read();d=g('<meta name="description" content="([^"]*)"',s0)
    if 'application/ld+json' in s0 and M0 not in s0:continue
    save(p,s0,put(s0,[bc(('BizOrder','/'),('BizOrder用語図解','/yougo/'),(t['name'],'/'+p)),{'@type':'DefinedTerm','name':t['name'],'description':d,'url':B+'/'+p,'inDefinedTermSet':{'@type':'DefinedTermSet','name':'BizOrder用語図解','url':B+'/yougo/'}}]))
for x in os.listdir('ind'):
    if x=='index.html' or not x.endswith('.html'):continue
    p='ind/'+x;s0=open(p,encoding='utf8').read();save(p,s0,put(s0,[bc(('BizOrder','/'),('業界別まとめ','/ind/'),(g('<h1>(.*?)</h1>',s0),'/'+p))]))
# ---- 3. トップ・業界一覧に最新の見出し、一覧ページに正規URLと構造化データ、短い説明文の補足(2026-12-28 運営決定)
_ex={};exec(re.search(r"^IND=\[.*?\]$",open('tools/gen_pages.py',encoding='utf8').read(),re.M).group(0),_ex);IND=_ex['IND']
def nt(a): return a[9] if len(a)>9 and isinstance(a[9],dict) else {}
def first(t,m=80):
    t=(t or '').strip();c=t.split('。')[0]+'。' if '。' in t else t
    return c if len(c)<=m else c[:m-1]+'…'
def swap(s,k,b):
    a,z=f'<!--{k}-->',f'<!--/{k}-->';assert s.count(a)==1 and s.count(z)==1,k
    return s[:s.index(a)+len(a)]+b+s[s.index(z):]
used=set();TOPN={}
for k,nm in IND:
    v=sorted([a for a in A if a[0]==k],key=lambda a:(a[5],sum(a[8] or [])),reverse=True);r=[]
    for a in v:
        if a[6] in used: continue
        used.add(a[6]);r.append(a)
        if len(r)==2: break
    TOPN[k]=r
LAST=max(a[5] for a in A);ORD=sorted([x for x in IND if TOPN[x[0]]],key=lambda x:TOPN[x[0]][0][5],reverse=True)
def item(a): return f'<a href="{E(a[6])}" target="_blank" rel="noopener">{E(a[3])}</a><small>{E(a[4])} ・ {E(a[5])}</small><span>{E(first(a[7]))}</span>'+(f'<span><b>業界への影響</b> {E(nt(a)["i"])}</span>' if nt(a).get('i') else '')
s0=open('index.html',encoding='utf8').read()
b=f'<h2>19業界の最新ニュース</h2><p>各業界の新しい記事から1本ずつ({E(LAST)}更新)。要約と「業界への影響」は当サイトの文章です。</p><ol class="hl">'+''.join(f'<li><a class="hk" href="/ind/{k}.html">{E(nm)}</a>{item(TOPN[k][0])}</li>' for k,nm in ORD)+'</ol>'
save('index.html',s0,swap(s0,'HL',b))
s0=s=open('ind/index.html',encoding='utf8').read()
ICSS2='.il{margin:0 0 6px}.il a{font-weight:700}.il small,.il span{display:block;font-size:14px;color:#4a5670}.il span b{color:#24365e}'
if ICSS2 not in s: s=s.replace('</style>',ICSS2+'</style>',1)
IDS='自動車・小売・食品・外食・銀行・IT・医薬など19業界の最新ニュースを、業界ごとに2本ずつまとめました。要約と業界への影響つきで毎日更新。各業界のしくみ・指標・用語のページにも進めます。'
IDT='業界別ニュース一覧|19業界の最新の動きを毎日まとめ | BizOrder'
s=re.sub('<title>.*?</title>',lambda m:f'<title>{E(IDT)}</title>',s,count=1);s=re.sub('(<meta property="og:title" content=")[^"]*',lambda m:m[1]+E(IDT),s,count=1)
s=re.sub('(<meta (?:property="og:description"|name="description") content=")[^"]*',lambda m:m[1]+E(IDS),s)
s=s.replace('<h1>業界別まとめ</h1><p class="lead">19業界の今週のニュースと基本。</p>',f'<h1>業界別ニュース一覧(19業界)</h1><p class="lead">{E(LAST)}更新。業界ごとに、新しい記事を2本ずつ。</p>',1)
s=re.sub('<!--IL-->.*?<!--/IL-->\n?','',s,flags=re.S)
bl=''.join(f'<h2><a href="{k}.html">{E(nm)}業界のニュース</a></h2>'+''.join(f'<div class="box il">{item(a)}</div>' for a in TOPN[k]) for k,nm in IND)
s=s.replace('<p class="small">','<!--IL-->'+bl+'<!--/IL-->\n<p class="small">',1)
def lst(u,nm,it): return {'@type':'CollectionPage','name':nm,'url':B+u,'inLanguage':'ja','isPartOf':{'@type':'WebSite','name':'BizOrder','url':B+'/'},'mainEntity':{'@type':'ItemList','itemListElement':[{'@type':'ListItem','position':i+1,'name':n,'url':B+x} for i,(n,x) in enumerate(it)]}}
save('ind/index.html',s0,put(s,[bc(('BizOrder','/'),('業界別ニュース一覧','/ind/')),lst('/ind/','業界別ニュース一覧',[(nm+'業界のニュース',f'/ind/{k}.html') for k,nm in IND])]))
def listpage(p,u,nm,ds,it):
    s0=s=open(p,encoding='utf8').read()
    if 'rel="canonical"' not in s: s=s.replace('</title>',f'</title><link rel="canonical" href="{B}{u}">',1)
    s=re.sub('(<meta (?:property="og:description"|name="description") content=")[^"]*',lambda m:m[1]+E(ds),s)
    save(p,s0,put(s,[bc(('BizOrder','/'),(nm,u)),lst(u,nm,it)]))
listpage('fw/index.html','/fw/','ビジネスフレームワーク一覧','3C分析・SWOT分析・PDCAなど、ビジネスフレームワーク100個の一覧。戦略・マーケティング・会計・組織・思考・現場の分野別に、使い方の手順、業界別の活用例、よくある失敗を1ページずつ解説します。',[(f['n'],f'/fw/{i}.html') for i,f in enumerate(L['fw'])])
listpage('kw/index.html','/kw/','ニュース用語一覧',f'実質GDP・政策金利・為替・インフレなど、新聞やニュースに出る経済・ビジネス用語{len(L["kw"])}語の一覧。意味、図解、身近な例、業界別の影響、確認クイズを1語1ページでまとめています。',[(k['n'],f'/kw/{j}.html') for j,k in enumerate(L['kw'])])
# 説明文が60字未満のページだけ、本文にある内容で補う(用語=仕事への影響の1文/フレームワーク=ページの内容)
def desc_add(p,add):
    s0=s=open(p,encoding='utf8').read();d=g('<meta name="description" content="([^"]*)"',s)
    if not d or len(d)>=60 or add in d: return
    d2=d+add;s=re.sub('(<meta (?:property="og:description"|name="description") content=")[^"]*',lambda m:m[1]+E(d2),s);save(p,s0,s)
for j,k in enumerate(L['kw']): desc_add(f'kw/{j}.html',k['i'].rstrip('。')+'。')
for i,f in enumerate(L['fw']): desc_add(f'fw/{i}.html','手順から注意点まで1ページで確認できます。')
print('seo_post 書きかえ',n,'fw実例',sum(1 for f in L['fw'] if ex.get(f['n'])))
