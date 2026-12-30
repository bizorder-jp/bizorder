#!/usr/bin/env python3
"""ファーストジャーナル(/first/)を、紙面のデータから作る。
使い方: python3 tools/gen_first.py   (何度動かしても同じ結果)
入力: first/data/YYYY-MM-DD.json(1日1つ。いちばん新しい日付が今日の紙面)
出力: first/index.html=今日の紙面 / first/d/YYYY-MM-DD.html=前の日までの紙面 / first/d/index.html=紙面の一覧 / sitemap.xml の /first/ の行
検索向けの決まり:
- 記事の文は、プログラムを動かさなくても読めるように、最初から HTML に入れる
- 記事1本ごとのページは作らない(1本が短く、中身の薄いページが増えるため)。1日分を1ページにまとめる
- 今日の紙面と同じ中身のページは作らない(前の日の分だけ first/d/ に置く)
データの形:
{date, lead:1面の前文, hero:{js:"nikkei6"}か{pc:"art/…svg",sp:"art/…svg"}, toku_art:{src,alt},
 quiz:{q,c:[3つ],a:正解の番号,x:説明},
 articles:[{sec,h,e,w,m,k,s:[媒体名,URL],n}],  # 面ごとの1本目が先頭の記事。[ ]で囲んだ言葉に説明が付く。意見の面は w の代わりに w2
 terms:{言葉:[意味,たとえ,用語ページの番号(なくてもよい)]}}"""
import json,re,os,html,sys,glob,datetime
os.chdir(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
E=lambda x:html.escape(str(x));B='https://bizorder.jp'
ID={"1面":"hero","政治":"politics","経済・政策":"economy","意見":"opinion","金融・市場":"market","特集":"feature","国際":"world","ビジネス":"business","テック":"tech","くらし":"life","文化・スポーツ":"culture"}
SK=list(ID);WD=[["月","お金のリアル"],["火","働き方のホンネ"],["水","AIと仕事"],["木","トレンドの裏側"],["金","推し活と経済"],["土","キャリア"],["日","1週間まとめ"]]
NAME='ファーストジャーナル';SUB='社会人1年目から読める、経済ニュース'
TITLE='社会人1年目からわかりやすい経済ニュース|ファーストジャーナル'
DESC='社会人1年目から読める、経済ニュース。新聞が難しいと感じる新社会人や若手の社会人へ、政治・経済・国際・ビジネスの大事なニュースを毎朝、無料で。難しい用語はその場で解説します。'
FAQ=[("ファーストジャーナルは無料で読めますか?","はい。すべての記事を無料で、登録なしで読めます。"),
("経済ニュースの言葉がわからなくても読めますか?","はい。下線の言葉を押すと、その場で意味と身近なたとえが開きます。ページを移動したり、検索したりする必要はありません。"),
("社会人1年目は、新聞やニュースを毎日どれくらい読めばいいですか?","最初の5つの面の、先頭の記事だけで十分です。5分ほどで、その日の大事なニュースがわかります。"),
("新社会人は、新聞とニュースサイトのどちらから始めるといいですか?","続けやすいほうで大丈夫です。新社会人のうちは、まず無料のニュースサイトでよく出る言葉に慣れ、くわしく知りたくなったら新聞に広げる方法があります。"),
("社会人が新聞やニュースを毎日続けるコツはありますか?","読む時間と量を先に決めることです。通勤中に1面だけ、のように小さく始めます。ここでは、読んだ面の記録が残り、休んでも段位は下がりません。"),
("日経新聞が難しくて続きません。どうすればいいですか?","難しく感じる理由の1つは、知らない言葉が続けて出てくることです。先にやさしい言葉で出来事をつかんでおくと、新聞を開いたときに読める所が増えます。"),
("日経新聞は無料で読めますか?","日経電子版は有料ですが、はじめての人には1か月の無料体験があります(2026年12月に確認。条件は公式サイトで確かめてください)。図書館で紙の新聞を読む方法もあります。ファーストジャーナルは日経新聞とは別のサイトで、日経新聞の記事は読めません。"),
("新聞の代わりになりますか?","くわしさでは、新聞にかないません。まずはここで土台をつくり、気になった話を元の記事や新聞で読む、という使い方が向いています。")]
GA="""<script>(function(){var GA_ID='G-ECQHBXRWXS';window.dataLayer=window.dataLayer||[];window.gtag=function(){dataLayer.push(arguments)};var s=document.createElement('script');s.async=1;s.src='https://www.googletagmanager.com/gtag/js?id='+GA_ID;document.head.appendChild(s);gtag('js',new Date());gtag('config',GA_ID);document.addEventListener('click',function(e){var a=e.target.closest&&e.target.closest('a[rel~="sponsored"]');if(a)gtag('event','ad_click',{ad_name:a.dataset.ad||'',ad_place:'first',transport_type:'beacon'})},true)})();</script>"""
SIS='<p class="ln"><b>姉妹サイト</b> <a href="/">BizOrder(19業界のビジネスニュース)</a><a href="/fresh/">BizFresh(小売・外食・食品のニュース)</a><a href="/kotoba/">ニュース用語図解</a><a href="/yougo/">ビジネス用語の図解</a><a href="/kyoyo/">教養図解</a><a href="/mba/">社会人MBA比較</a><br><a href="/about.html">運営者情報・プライバシーポリシー・お問い合わせ</a></p>'

# ---- 広告(A8・PR表示)。ニュースの面には出さず、「今日の1問」の下に1か所だけ。リンクと文は BizOrder の index.html(ADS)に載せている物と同じ
# 新しい広告は、提携の承認を確かめて tools/check_ads.py の台帳に足してから、ここに足す
ADS={'sikaku':('オンスク.JP(資格の学び放題)','スマホとパソコンで、いろいろな資格の講座を月額で。','4BIK89+4UG10Y+408S+60OXE','www18'),
'mimi':('audiobook.jp(オーディオブック)','ビジネス書などを、耳で聴いて読めるサービス。','4BIK89+4MPE5U+3CJQ+64RJ6',''),
'kaiwa':('Bizmates(ビジネス英会話)','ビジネスに特化したオンライン英会話。無料体験レッスンあり。','4BIMKT+DW44XE+2QEI+691UQ',''),
'eigo':('スタディサプリEnglish ビジネス英語コース','スマホで学べるビジネス英語の講座。','4BIMKT+DWPKJ6+3AQG+TVJ4Y',''),
'ai':('PLAUD NOTE(AIボイスレコーダー)','会議や商談を録音して、文字起こしと要約まで自動で。','4BIK89+555TWY+5J4W+5YZ76','www15')}
# 特集の曜日テーマ(月〜日)に合わせて3つ
ADW=[('sikaku','mimi','eigo'),('ai','sikaku','kaiwa'),('ai','eigo','mimi'),('mimi','kaiwa','sikaku'),('mimi','eigo','ai'),('sikaku','kaiwa','mimi'),('mimi','sikaku','eigo')]
def ads(d):
    li=''
    for k in ADW[jd(d['date'])[3]]:
        t,x,c,g=ADS[k];li+=f'<li><a href="https://px.a8.net/svt/ejp?a8mat={c}" target="_blank" rel="nofollow sponsored noopener" data-ad="{E(t)}"><b>{E(t)}</b><span>{E(x)}</span></a>'+(f'<img src="https://{g}.a8.net/0.gif?a8mat={c}" width="1" height="1" alt="">' if g else '')+'</li>'
    return f'<aside class="ads" aria-label="広告"><div class="w"><p><b>PR</b> 仕事と学びに役立つサービス</p><ul>{li}</ul><p class="s">この欄は広告です。広告の有無で、記事の中身は変えません。</p></div></aside>\n'
def jd(d):
    y,m,x=map(int,d.split('-'));w=datetime.date(y,m,x).weekday();return y,m,x,w
def long(d): y,m,x,w=jd(d);return f'{y}年{m}月{x}日'
def ld(*g): return '<script type="application/ld+json">'+json.dumps({'@context':'https://schema.org','@graph':list(g)},ensure_ascii=False,separators=(',',':')).replace('</','<\\/')+'</script>'
def bc(*x): return {'@type':'BreadcrumbList','itemListElement':[{'@type':'ListItem','position':i+1,'name':n,'item':B+u} for i,(n,u) in enumerate(x)]}
ORG={'@type':'Organization','name':'ファーストジャーナル編集部','url':B+'/first/','logo':B+'/first/icons/icon-512.png'}

def check(d):
    """まちがったデータで公開しないための確認。だめなら止める(前の紙面がそのまま残る)"""
    e=[];A=d['articles'];secs=[a['sec'] for a in A]
    e+=[f'{s}の面に記事がない' for s in SK if s not in secs]+[f'知らない面 {s}' for s in set(secs)-set(SK)]
    hs=[a['h'] for a in A];e+=[f'見出しの重なり {h}' for h in set(hs) if hs.count(h)>1]
    for a in A:
        for k in ('h','e','m'):
            if not a.get(k): e.append(f'{a["h"]}:{k} がない')
        if not a.get('w') and not a.get('w2'): e.append(a['h']+':理由(w)がない')
        if a['sec']!='意見' and not(a.get('s') and re.match(r'https?://',a['s'][1])): e.append(a['h']+':元の記事がない')
        for w in re.findall(r'\[(.+?)\]',a['e']+a.get('w','')):
            if w not in d['terms']: e.append(f'{a["h"]}:「{w}」の説明がない')
        if re.search(r'<(?!/?(p|small|div|b)\b)',a.get('n','')): e.append(a['h']+':n に使えないタグ')
    for p in [x for x in (d['hero'].get('pc'),d['hero'].get('sp'),d['toku_art']['src']) if x]:
        if not os.path.isfile('first/'+p): e.append('絵がない '+p)
    if not(d['hero'].get('js') or d['hero'].get('pc')): e.append('1面の絵がない')
    if not(len(d['quiz']['c'])==3 and 0<=d['quiz']['a']<3): e.append('今日の1問の形')
    if e: sys.exit('止めました '+d['date']+'\n- '+'\n- '.join(e))

# ---- 今日の紙面(画面の形は first/app.js の body() と同じにする)
def mark(s): return re.sub(r'\[(.+?)\]',lambda m:f'<button class="t" data-t="{E(m[1])}" aria-expanded="false">{E(m[1])}</button>',E(s))
def why(a,f): return f(a['w'])+('です' if re.search('(から|ため)$',a['w']) else '')+'。'
def body(a):
    src=f'<p class="s"><a href="{E(a["s"][1])}" target="_blank" rel="noopener">元の記事 {E(a["s"][0])}</a></p>' if a.get('s') else ''
    r=E(a['w2']) if a.get('w2') else '<b>なぜ?</b> '+why(a,mark)
    return f'<div class="tx"><p>{mark(a["e"])}</p><p>{r}</p><p><b>仕事では</b> {E(a["m"])}。</p><div class="ac">{src}<button class="sb" data-s="{E(a["h"])}"><svg class="ic" viewBox="0 0 14 17" aria-hidden="true"><path d="M1.5 1.5h11v14L7 11.4 1.5 15.5z"/></svg><span>保存する</span></button></div></div>'
def talk(a): return f'<div class="tk"><p>話せるひとこと</p><p>{E(a["k"])}</p></div>' if a.get('k') else ''
def rb(s): return f'<button class="rd" data-r="{s}" aria-pressed="false"><svg class="ck" viewBox="0 0 20 20" aria-hidden="true"><circle cx="10" cy="10" r="8.6"/><path d="M6 10.4l2.8 2.8L14.2 7.6"/></svg><span>{s if s in ("1面","特集") else s+"の面"}を読んだ</span></button>'
def story(d,s):
    L=[a for a in d['articles'] if a['sec']==s];a=L[0];toku=s=='特集';top=s=='1面';w=jd(d['date'])[3]
    nm=f'<p class="sec">{"今日の特集" if toku else s}</p>';h='' if top else f'<h2>{E(a["h"])}</h2>'
    if toku:
        n='<p class="s" style="margin-top:6px">特集は、曜日ごとにテーマが変わります。</p><ul class="wd">'+''.join(f'<li{" class=on" if i==w else ""}><span>{x}</span>{y}</li>' for i,(x,y) in enumerate(WD))+'</ul>'
        im=d['toku_art'];pic=f'<figure class="pic"><img src="{E(im["src"])}" alt="{E(im["alt"])}" width="560" height="420" loading="lazy"></figure>'
        return f'<section class="st toku" id="feature"><p class="brk">ここで、ひと休み。</p><div class="w"><div class="l">{pic}{n}</div><div class="r">{nm}{h}{body(a)}{talk(a)}</div>{rb(s)}<nav class="nx" id="nx" aria-label="このあとの面"></nav></div></section>'
    r=L[1:];mo=f'<div class="mo"><p class="mt">{s}の記事を、あと{len(r)}本読む</p>'+''.join(f'<details class="ar"><summary><h3>{E(x["h"])}</h3></summary>{body(x)}</details>' for x in r)+'</div>' if r else ''
    return f'<section class="st " id="{"top2" if top else ID[s]}"><div class="w"><div class="l">{nm}{a.get("n","")}</div><div class="r">{h}{body(a)}</div>{talk(a)}{mo}{rb(s)}</div></section>'
def head(t,desc,path,extra='',typ='website',robots='',rel=''):
    return f'''<!DOCTYPE html>
<html lang="ja"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>{E(t)}</title>
<meta name="description" content="{E(desc)}">{robots}
<link rel="canonical" href="{B}{path}">
<meta property="og:title" content="{E(t)}"><meta property="og:description" content="{E(desc)}"><meta property="og:type" content="{typ}"><meta property="og:url" content="{B}{path}"><meta property="og:site_name" content="{NAME}"><meta property="og:locale" content="ja_JP"><meta property="og:image" content="{B}/first/icons/ogp.png"><meta property="og:image:width" content="1200"><meta property="og:image:height" content="630"><meta name="twitter:card" content="summary_large_image">
<meta name="theme-color" content="#2d5a4e"><link rel="icon" href="{rel}icons/icon.svg" type="image/svg+xml"><link rel="icon" href="{rel}icons/favicon-48.png" sizes="48x48" type="image/png"><link rel="apple-touch-icon" href="{rel}icons/apple-touch-icon.png"><link rel="manifest" href="{rel}manifest.json"><meta name="mobile-web-app-capable" content="yes"><meta name="apple-mobile-web-app-capable" content="yes"><meta name="apple-mobile-web-app-title" content="Fジャーナル"><meta name="apple-mobile-web-app-status-bar-style" content="default">
{extra}
<link rel="preconnect" href="https://fonts.googleapis.com"><link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
<link rel="stylesheet" href="https://fonts.googleapis.com/css2?family=Shippori+Mincho:wght@500;600&family=Zen+Kaku+Gothic+New:wght@400;500;700&display=swap">
<link rel="stylesheet" href="{rel}style.css">
<script src="/top-edge.js" defer></script>
{GA}
</head>'''
def back(past): return '' if not past else '<p class="ln"><b>これまでの紙面</b> '+''.join(f'<a href="d/{x["date"]}.html">{jd(x["date"])[1]}月{jd(x["date"])[2]}日</a>' for x in past[:7])+'<a href="d/">すべて見る</a></p>'
def index(d,past):
    y,m,x,w=jd(d['date']);led={s:next(a for a in d['articles'] if a['sec']==s) for s in SK};k=SK.index('特集')
    items={'@type':'ItemList','name':f'{long(d["date"])}の紙面','itemListElement':[{'@type':'ListItem','position':i+1,'name':led[s]['h'],'url':f'{B}/first/#{"top2" if s=="1面" else ID[s]}'} for i,s in enumerate(SK)]}
    g=ld({'@type':'WebSite','name':NAME,'alternateName':['Fジャーナル','ファーストジャーナル by BizOrder'],'url':B+'/first/','description':DESC,'inLanguage':'ja','publisher':ORG},bc(('BizOrder','/'),(NAME,'/first/')),items,{'@type':'FAQPage','mainEntity':[{'@type':'Question','name':q,'acceptedAnswer':{'@type':'Answer','text':a}} for q,a in FAQ]})
    H=d['hero'];art='<svg id="mt" aria-hidden="true"></svg>' if H.get('js') else f'<picture id="mt"><source media="(max-width:760px)" srcset="{E(H.get("sp") or H["pc"])}"><img src="{E(H["pc"])}" alt="" fetchpriority="high"></picture>'
    ed={'date':d['date'],'label':f'{m}月{x}日','hero':H.get('js',''),'id':ID,'quiz':{'c':d['quiz']['c'],'a':d['quiz']['a'],'x':d['quiz']['x']},'terms':d['terms'],'a':[{q:v for q,v in a.items() if q in('sec','h','e','w','w2','m','s')} for a in d['articles']]}
    ej=json.dumps(ed,ensure_ascii=False,separators=(',',':')).replace('</','<\\/')
    Q=d['quiz'];qz=f'<h2>今日の1問</h2><div><p class="qq">{E(Q["q"])}</p>'+''.join(f'<button data-c="{i}">{E(c)}</button>' for i,c in enumerate(Q['c']))+'<p id="ans" aria-live="polite"></p></div>'
    return head(TITLE,DESC,'/first/',g)+f'''<body>
<div id="pg" aria-hidden="true"><i></i></div>
<p class="ph" data-edge>難しいニュースを、難しいままにしない。</p>
<header id="hero">{art}<div class="w"><div class="hb"><div class="nm"><div class="nt1"><h1>{NAME}<small>{SUB}</small></h1></div></div><div class="ut"><button data-d="sv"><svg class="ic" viewBox="0 0 14 17" aria-hidden="true"><path d="M1.5 1.5h11v14L7 11.4 1.5 15.5z"/></svg><span>保存した記事<span id="ct"></span></span></button><button data-d="cf"><svg class="ic g" viewBox="0 0 17 17" aria-hidden="true"><path d="M1 5h7M12 5h4M1 12h3M8 12h8"/><circle cx="10" cy="5" r="2"/><circle cx="6" cy="12" r="2"/></svg>設定</button><button data-d="ac"><svg class="ic g" viewBox="0 0 17 17" aria-hidden="true"><circle cx="8.5" cy="5" r="3.4"/><path d="M1.8 16c.5-3.7 3.2-5.6 6.7-5.6s6.2 1.9 6.7 5.6"/></svg><span id="an">ログイン</span></button></div></div><div class="ht"><p class="dt"><time datetime="{d["date"]}">{y}年{m}月{x}日 {WD[w][0]}曜日</time></p><h2 id="hh">{E(led["1面"]["h"])}</h2><p id="hl">{E(d["lead"])}</p></div></div></header>
<nav class="men" aria-label="面の一覧"><div class="w" id="men">{"".join(f'<a href="#{ID[s]}">{s}</a>' for s in SK)}</div></nav>

<main>
<div id="five">{"".join(story(d,s) for s in SK[:k])}</div>
<div id="toku">{story(d,"特集")}</div>
<div id="more">{"".join(story(d,s) for s in SK[k+1:])}</div>
<section class="qz"><div class="w" id="quiz">{qz}</div></section>
{ads(d)}
<section class="tr" aria-labelledby="trh"><div class="w"><div class="trt"><div><h2 id="trh">今日の記録</h2><p id="trp"></p></div><p id="trn" aria-hidden="true"></p></div><nav id="trail" aria-label="今日の面と、読んだかどうか"></nav></div></section>
<section class="end"><div class="w"><div id="day"></div><div id="shi"></div></div></section>

</main>
<footer><div class="w"><div class="fg2"><div><h3>難しいニュースを、難しいままにしない。</h3><p>{SUB}。ニュースを選んで要点を紹介する、無料のサイトです。くわしい内容は、元の記事でお読みください。</p></div><div><h3>編集方針</h3><ul><li>すべてのニュースに、元の記事へのリンクをつけます</li><li>事実と、編集部の見方を分けて書きます。「仕事では」は編集部の見方です</li><li>意見が分かれる話は、両方の言い分を並べます</li><li>まちがいがあれば直し、直したことを記事に書きます</li><li>文章はAIを使って作り、元の記事と照らし合わせます</li></ul></div></div><section class="qa" aria-labelledby="qah"><h3 id="qah">よくある質問</h3><div>{"".join(f"<div><h4>{E(q)}</h4><p>{E(a)}</p></div>" for q,a in FAQ)}</div></section>{back(past)}{SIS}<p style="margin-top:20px" class="s">設定は、この端末のブラウザーの中だけに残ります。読んだ記録と保存した記事も、ログインしないときは同じです。株や為替の売買をすすめるものではありません。</p></div></footer>

<dialog id="sv" aria-labelledby="svh"><div class="dh"><h2 id="svh">保存した記事</h2><button data-x>閉じる</button></div><div class="db" id="svl"></div></dialog>
<dialog id="cf" aria-labelledby="cfh"><div class="dh"><h2 id="cfh">設定</h2><button data-x>閉じる</button></div><form class="db" id="cff"></form></dialog>
<dialog id="ac" aria-labelledby="ach"><div class="dh"><h2 id="ach">ログイン</h2><button data-x>閉じる</button></div><div class="db" id="acb"></div></dialog>
<div id="ts" role="status" hidden></div>
<script type="application/json" id="ed">{ej}</script>
<script src="app.js?v={ver('first/app.js')}"></script>
</body></html>
'''
def ver(p):
    import hashlib;return hashlib.sha256(open(p,'rb').read()).hexdigest()[:8]
# ---- 前の日までの紙面(読むだけの静かなページ。言葉の意味も全部文で載せる)
def plain(s): return E(re.sub(r'\[(.+?)\]',r'\1',s))
def dayp(d,prv,nxt):
    y,m,x,w=jd(d['date']);A=d['articles'];p=f'/first/d/{d["date"]}.html';top=A[0]['h']
    t=f'{long(d["date"])}の経済ニュースをわかりやすく|{NAME}';desc=f'{long(d["date"])}の大事なニュース{len(A)}本を、社会人1年目にもわかる言葉で。{top}。ほか、政治・国際・ビジネス・くらしのニュースと、用語の意味をまとめました。'
    g=ld(bc(('BizOrder','/'),(NAME,'/first/'),('これまでの紙面','/first/d/'),(long(d['date']),p)),{'@type':'NewsArticle','headline':f'{long(d["date"])}の経済ニュースをわかりやすく','description':desc,'datePublished':d['date']+'T06:00:00+09:00','dateModified':d['date']+'T06:00:00+09:00','inLanguage':'ja','image':[B+'/first/icons/ogp.png'],'author':ORG,'publisher':ORG,'mainEntityOfPage':B+p,'isAccessibleForFree':True})
    out=''
    for s in SK:
        out+=f'<h2 id="s-{ID[s]}">{s}</h2>'
        for a in [a for a in A if a['sec']==s]:
            r=E(a['w2']) if a.get('w2') else '<b>なぜ?</b> '+why(a,plain)
            src=f'<p class="s"><a href="{E(a["s"][1])}" target="_blank" rel="noopener">元の記事 {E(a["s"][0])}</a></p>' if a.get('s') else ''
            out+=f'<article><h3>{E(a["h"])}</h3><p>{plain(a["e"])}</p><p>{r}</p><p><b>仕事では</b> {E(a["m"])}。</p>{src}</article>'
    T=''.join(f'<dt>{E(k)}</dt><dd>{E(v[0])}。{E(v[1])}。'+(f' <a href="/kw/{v[2]}.html">{E(k)}をくわしく</a>' if len(v)>2 else '')+'</dd>' for k,v in d['terms'].items())
    nav=' '.join(f'<a href="{z["date"]}.html">{lab} {jd(z["date"])[1]}月{jd(z["date"])[2]}日</a>' for lab,z in(('前の日',prv),('次の日',nxt)) if z)
    return head(t,desc,p,g,'article',rel='../')+f'''<body><p class="ph" data-edge>難しいニュースを、難しいままにしない。</p>
<div class="w pg"><main><p class="bc"><a href="/">BizOrder</a> › <a href="/first/">{NAME}</a> › <a href="./">これまでの紙面</a></p>
<h1>{long(d["date"])}({WD[w][0]})の経済ニュースをわかりやすく</h1><p>{E(d["lead"])}</p>
{out}
<h2>この日の言葉</h2><dl>{T}</dl>
<p class="ln">{nav} <a href="/first/">今日の紙面を読む</a></p></main></div>
<footer><div class="w pg">{SIS}<p class="s">文章はAIを使って作り、元の記事と照らし合わせています。株や為替の売買をすすめるものではありません。</p></div></footer></body></html>
'''
def lst(past):
    t='これまでの紙面|日付ごとの経済ニュース ファーストジャーナル';desc='ファーストジャーナルの、これまでの紙面の一覧です。社会人1年目にもわかる言葉で書いた経済ニュースを、日付ごとに読み返せます。その日の1面の見出しから選べます。'
    rob='\n<meta name="robots" content="noindex,follow">' if len(past)<7 else ''
    li=''.join(f'<h2 style="font-size:20px"><a href="{d["date"]}.html">{long(d["date"])}</a></h2><p>{E(d["articles"][0]["h"])}</p><p class="s">'+' / '.join(E(next(a["h"] for a in d["articles"] if a["sec"]==s)) for s in ("政治","経済・政策","ビジネス"))+'</p>' for d in past)
    return head(t,desc,'/first/d/',ld(bc(('BizOrder','/'),(NAME,'/first/'),('これまでの紙面','/first/d/'))),robots=rob,rel='../')+f'<body><p class="ph" data-edge>難しいニュースを、難しいままにしない。</p><div class="w pg"><main><p class="bc"><a href="/">BizOrder</a> › <a href="/first/">{NAME}</a></p><h1>これまでの紙面</h1>{li}</main></div><footer><div class="w pg">{SIS}</div></footer></body></html>\n'

def sitemap_rows():
    """sitemap に入れる行。tools/gen_pages.py からも使う(毎日の作り直しで消えないように)"""
    ds=sorted((os.path.basename(f)[:-5] for f in glob.glob('first/data/20*.json')),reverse=True)
    if not ds or not os.path.isfile('first/index.html'): return []
    r=[('/first/',ds[0])]
    if os.path.isfile('first/d/index.html') and 'content="noindex' not in open('first/d/index.html',encoding='utf8').read(3000): r.append(('/first/d/',ds[1]))
    return r+[(f'/first/d/{x}.html',x) for x in ds[1:] if os.path.isfile(f'first/d/{x}.html')]
def main():
    D=[json.load(open(f,encoding='utf8')) for f in sorted(glob.glob('first/data/20*.json'),reverse=True)]
    if not D: sys.exit('紙面のデータがない')
    check(D[0]);past=D[1:]
    open('first/index.html','w',encoding='utf8').write(index(D[0],past))
    if past:
        os.makedirs('first/d',exist_ok=True)
        for i,d in enumerate(past): open(f'first/d/{d["date"]}.html','w',encoding='utf8').write(dayp(d,past[i+1] if i+1<len(past) else None,past[i-1] if i else None))
        open('first/d/index.html','w',encoding='utf8').write(lst(past))
    s=re.sub(r'<url><loc>https://bizorder\.jp/first/.*?</url>\n','',open('sitemap.xml',encoding='utf8').read())
    s=s.replace('</urlset>',''.join(f'<url><loc>{B}{p}</loc><lastmod>{d}</lastmod></url>\n' for p,d in sitemap_rows())+'</urlset>')
    open('sitemap.xml','w',encoding='utf8').write(s)
    print('first',D[0]['date'],'記事',len(D[0]['articles']),'前の紙面',len(past),'sitemap',len(sitemap_rows()))
if __name__=='__main__': main()
