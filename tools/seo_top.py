# tools/seo_post.py から呼ばれる(同じ変数を使う)。単独では動かさない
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
listpage('kw/index.html','/kw/','ニュース用語一覧',f'実質GDP・政策金利・為替・インフレなど、新聞やニュースに出る経済・ビジネス用語{len(L["kw"])}語の一覧。意味、身近な例、業界別の影響、確認クイズを1語1ページで(多くは図解つき)まとめています。',[(k['n'],f'/kw/{j}.html') for j,k in enumerate(L['kw'])])
# 説明文が60字未満のページだけ、本文にある内容で補う(用語=仕事への影響の1文)
def desc_add(p,add):
    s0=s=open(p,encoding='utf8').read();d=g('<meta name="description" content="([^"]*)"',s)
    if not d or len(d)>=60 or add in d or '。' not in d: return
    x,y=d.split('。',1);d2=x+'。'+add+y;s=re.sub('(<meta (?:property="og:description"|name="description") content=")[^"]*',lambda m:m[1]+E(d2),s);save(p,s0,s)
for j,k in enumerate(L['kw']): desc_add(f'kw/{j}.html',k['i'].rstrip('。')+'。')
