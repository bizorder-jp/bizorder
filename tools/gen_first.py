#!/usr/bin/env python3
"""ファーストジャーナル(/first/)を、紙面のデータから作る。
使い方: python3 tools/gen_first.py   (何度動かしても同じ結果)
公開した first/data/日付.json は消さない・見出し h を変えない(読者が保存した古い記事の本文を、ここから戻すため)
        --short を付けると、本数が足りない面があっても作る(手をつくしても集まらない日だけ)
入力: first/data/YYYY-MM-DD.json(1日1つ。いちばん新しい日付が今日の紙面)
出力: first/index.html=今日の紙面 / first/d/YYYY-MM-DD.html=前の日までの紙面 / first/d/index.html=紙面の一覧 / sitemap.xml の /first/ の行
検索向けの決まり:
- 記事の文は、プログラムを動かさなくても読めるように、最初から HTML に入れる
- 記事1本ごとのページは作らない(1本が短く、中身の薄いページが増えるため)。1日分を1ページにまとめる
- 今日の紙面と同じ中身のページは作らない(前の日の分だけ first/d/ に置く)
データの形:
{date, lead:1面の前文, hero:{js:"nikkei6"}か{pc:"art/…svg",sp:"art/…svg"}, toku_art:{src,alt},
 quiz:{q,c:[3つ],a:正解の番号,x:説明},
 articles:[{sec,h,e,w:背景,f:今後の予想,k,s:[媒体名,URL],n,p:点数}],  # 面ごとの1本目が先頭の記事。[ ]で囲んだ言葉に説明が付く。意見の面は w の代わりに w2
 terms:{言葉:[意味,たとえ,用語ページの番号(なくてもよい)]}}
文体(運営の決定 2027-01-02。混ざると止まる):
- 新聞と同じ「である調」で書く。対象=前文 lead・本文 e・背景 w・w2・今後 f・n の説明・用語の説明 terms・今日の1問の答え x。「です・ます」を使わない(例:上がりました→上がった/見込みです→見込みだ/可能性があります→可能性がある)
- やさしい言葉づかいは変えない。「〜なのである」のような、かたい言い回しにはしない。「だ」が続くときは、体言止めや言いかえで変化をつける
- 例外=話せるひとこと k(人に話す言葉なので「です・ます」でよい)と、「」の中の発言
説明を付ける言葉(terms)の線引き(運営の決定。いちばん優先):
- 付ける=①社会で習う用語(地理・歴史・政治・経済) ②理科で習う用語(化学・生物・物理・地学) ③ビジネス・法律・金融・技術などの専門用語
- 付けない=国語で習うような、ふつうの言葉(補助・人手不足・倒産など)、流行語、人名・チーム名・商品名などの固有名詞
- 補足(2つ目の文)に、たとえは無理に使わない。使ってよいのは、たとえのほうが元の言葉より明らかにわかりやすく、「それは何のこと?」と聞き返されないときだけ(悪い例:安全保障関連3文書を「会社でいえば、経営方針、事業の戦略、買う物の計画の3点セット」)。ほかは、中身・具体的な数字・反対の言葉をそのまま書く(運営の決定 2027-01-01)
- 毎回、1語ずつ①②③のどれかを言えるか確かめる。言えない言葉は外す
絵と数字の見せ方(運営の決定 2027-01-01。いちばん優先):
- 数字だけ見ればわかる物を、目盛り・タイル・棒・粒の数などに置きかえない。数字のまま大きく書く(悪い例:1.1%と1.0%を「1枚=0.1%」のタイル21枚で見せる)
- 面のトップの左側(n)に出す数字がない日や、数字を出しても意味がうすい日は、短い言葉を大きく出す:<p class="word">10字前後</p><p class="s">説明1行</p>。小さな字だけで済ませない
- 意見の面の n は <div class="five"><p><b>前向きな意見</b> 10字前後</p><p><b>慎重な意見</b> 10字前後</p></div>。2つの立場は見出しの大きさで出るので、見出し h は問いだけにする(例:「三が日はお店も休むべき?」。「前向きな意見と、慎重な意見」を付けない)
- 図にしてよいのは、数字の文だけでは伝わらない事(長い間の動き・大きな差・全体の中の割合)が、説明なしでひと目でわかるときだけ
- 「1枚=〇〇」「光っているのは〇本」のような、図の読み方の説明が要る図は使わない。同じ事を2回書かない
トップ(面の1本目)の決め方(運営の決定 2026-12-31。合わないと止まる):
- 意見と特集のほかは、全部の記事に点数 p:[影響,近さ,新しさ,話題] を各1〜3点で付ける。先に点を付けてから並べる。トップにしたい記事に合わせて点を変えない
  影響=3 全国の多くの人やお金に関わる/2 1つの業界や、一部の人に大きく関わる/1 1つの会社や、せまい範囲
  近さ=3 若手の給料・税金・買い物・働き方に直接関わる/2 仕事の話として関わる/1 ふだんの暮らしからは遠い
  新しさ=3 紙面の日か前の日の出来事/2 3日以内/1 それより前(記事が出た日ではなく、出来事や発表の日で見る)
  話題=3 職場や商談でだれとでも話せる/2 関心のある人となら話せる/1 話題になりにくい
- 面のトップ=その面でいちばん点の高い記事。同じ点なら、影響の点が高いほう
- 1面のトップ=紙面全体でいちばん点の高い記事(同じ点は可)。k と n はトップの記事に付ける
- 大災害・首相の交代・戦争の始まりのような大ニュースだけは、点に関係なくトップにしてよい。その記事に big:"理由" を書く"""
import json,re,os,html,sys,glob,datetime
os.chdir(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
E=lambda x:html.escape(str(x));B='https://bizorder.jp'
ID={"1面":"hero","政治":"politics","経済・政策":"economy","意見":"opinion","金融・市場":"market","特集":"feature","国際":"world","ビジネス":"business","テック":"tech","くらし":"life","文化・スポーツ":"culture"}
SK=list(ID);WD=[["月","お金のリアル"],["火","働き方のホンネ"],["水","AIと仕事"],["木","トレンドの裏側"],["金","推し活と経済"],["土","キャリア"],["日","1週間まとめ"]]
NAME='ファーストジャーナル';SUB='社会人1年目から読める、経済ニュース'
TITLE='社会人1年目からわかりやすい経済ニュース|ファーストジャーナル'
DESC='社会人1年目から読める、経済ニュース。新聞が難しいと感じる新社会人や若手の社会人へ、政治・経済・国際・ビジネスの大事なニュースを毎朝、無料で。難しい用語はその場で解説します。'
FAQ=[("ファーストジャーナルは無料で読めますか?","はい。すべての記事を無料で、登録なしで読めます。"),
("経済ニュースの言葉がわからなくても読めますか?","はい。下線の言葉を押すと、その場で意味の説明が開きます。ページを移動したり、検索したりする必要はありません。"),
("社会人1年目は、新聞やニュースを毎日どれくらい読めばいいですか?","最初の5つの面の、先頭の記事だけで十分です。5分ほどで、その日の大事なニュースがわかります。"),
("新社会人は、新聞とニュースサイトのどちらから始めるといいですか?","続けやすいほうで大丈夫です。新社会人のうちは、まず無料のニュースサイトでよく出る言葉に慣れ、くわしく知りたくなったら新聞に広げる方法があります。"),
("社会人が新聞やニュースを毎日続けるコツはありますか?","読む時間と量を先に決めることです。通勤中に1面だけ、のように小さく始めます。ここでは、読んだ面の記録が残り、休んでも段位は下がりません。"),
("日経新聞が難しくて続きません。どうすればいいですか?","難しく感じる理由の1つは、知らない言葉が続けて出てくることです。先にやさしい言葉で出来事をつかんでおくと、新聞を開いたときに読める所が増えます。"),
("日経新聞は無料で読めますか?","日経電子版は有料ですが、はじめての人には1か月の無料体験があります(2026年12月に確認。条件は公式サイトで確かめてください)。図書館で紙の新聞を読む方法もあります。ファーストジャーナルは日経新聞とは別のサイトで、日経新聞の記事は読めません。"),
("新聞の代わりになりますか?","くわしさでは、新聞にかないません。まずはここで土台をつくり、気になった話を元の記事や新聞で読む、という使い方が向いています。")]
GA="""<script>(function(){var GA_ID='G-ECQHBXRWXS';window.dataLayer=window.dataLayer||[];window.gtag=function(){dataLayer.push(arguments)};var s=document.createElement('script');s.async=1;s.src='https://www.googletagmanager.com/gtag/js?id='+GA_ID;document.head.appendChild(s);gtag('js',new Date());gtag('config',GA_ID)})();</script>"""
SIS='<p class="ln"><b>姉妹サイト</b> <a href="/">BizOrder(19業界のビジネスニュース)</a><a href="/fresh/">BizFresh(小売・外食・食品のニュース)</a><a href="/kotoba/">ニュース用語図解</a><a href="/yougo/">ビジネス用語の図解</a><a href="/kyoyo/">教養図解</a><a href="/mba/">社会人MBA比較</a><br><a href="/about.html">運営者情報・プライバシーポリシー・お問い合わせ</a></p>'

def jd(d):
    y,m,x=map(int,d.split('-'));w=datetime.date(y,m,x).weekday();return y,m,x,w
def long(d): y,m,x,w=jd(d);return f'{y}年{m}月{x}日'
def ld(*g): return '<script type="application/ld+json">'+json.dumps({'@context':'https://schema.org','@graph':list(g)},ensure_ascii=False,separators=(',',':')).replace('</','<\\/')+'</script>'
def bc(*x): return {'@type':'BreadcrumbList','itemListElement':[{'@type':'ListItem','position':i+1,'name':n,'item':B+u} for i,(n,u) in enumerate(x)]}
ORG={'@type':'Organization','name':'ファーストジャーナル編集部','url':B+'/first/','logo':B+'/first/icons/icon-512.png'}

# 説明を付けない言葉(だれでも意味がわかるもの)。見つけたら足す
NG=set('補助 人手不足 受注 発注 倒産 初任給 不正アクセス 値上げ 値下げ 売上 利益 赤字 黒字 給料 残業 予算 在庫 注文 輸出 輸入 参議院 衆議院 首相 国会 選挙 タイパ コスパ 円高 株価 節約 調査 発表'.split())
def check(d):
    """まちがったデータで公開しないための確認。だめなら止める(前の紙面がそのまま残る)"""
    e=[];A=d['articles'];secs=[a['sec'] for a in A]
    e+=[f'{s}の面に記事がない' for s in SK if s not in secs]+[f'知らない面 {s}' for s in set(secs)-set(SK)]
    # トップのほかに最低2本(運営の決定)。意見と特集は1本だけの面なので数えない
    few=[f'{s}の面が{secs.count(s)}本。トップのほかに最低2本いる' for s in SK if s not in('意見','特集') and secs.count(s)<3]
    if '--short' in sys.argv: print('本数が足りないまま作る:',few)
    else: e+=few
    # トップは点数で決める(決め方は最初の説明)
    key=lambda a:(sum(a['p']),a['p'][0]);R=[a for a in A if a['sec'] not in('意見','特集')];no=[a['h'] for a in R if not(isinstance(a.get('p'),list) and len(a['p'])==4 and all(v in(1,2,3) for v in a['p']))]
    e+=[h+':点数 p がない(4つの数字。各1〜3)' for h in no]
    if not no:
        for s in SK:
            g=[a for a in R if a['sec']==s]
            if g and not g[0].get('big'):
                t=max(g,key=key)
                if key(t)>key(g[0]): e.append(f'{s}のトップは、点がいちばん高い「{t["h"]}」{t["p"]} にする(今は{g[0]["p"]})')
                if s=='1面' and max(sum(a['p']) for a in R)>sum(g[0]['p']): e.append('1面のトップより点の高い記事がある:'+max(R,key=key)['h'])
    hs=[a['h'] for a in A];e+=[f'見出しの重なり {h}' for h in set(hs) if hs.count(h)>1]
    for a in A:
        for k in ('h','e','f'):
            if not a.get(k): e.append(f'{a["h"]}:{k} がない')
        if not a.get('w') and not a.get('w2'): e.append(a['h']+':背景(w)がない')
        if a['sec']!='意見' and not(a.get('s') and re.match(r'https?://',a['s'][1])): e.append(a['h']+':元の記事がない')
        for w in re.findall(r'\[(.+?)\]',a['e']+a.get('w','')):
            if w not in d['terms']: e.append(f'{a["h"]}:「{w}」の説明がない')
        for w in NG&set(re.findall(r'\[(.+?)\]',a['e']+a.get('w',''))): e.append(f'{a["h"]}:「{w}」はだれでも知っている言葉なので、説明を付けない')
        if re.search(r'<(?!/?(p|small|div|b)\b)',a.get('n','')): e.append(a['h']+':n に使えないタグ')
    # 文体は「である調」(運営の決定)。「」の中の発言と、話せるひとこと k は見ない
    tx=[('前文',d['lead']),('今日の1問の答え',d['quiz']['x'])]+[(a['h'],a.get(k,'')) for a in A for k in('e','w','w2','f','n')]+[('用語 '+k,x) for k,v in d['terms'].items() for x in v[:2]]
    for h,x in tx:
        m=re.search(r'.{0,8}(です|でした|ません|でしょう|ましょう|ください|(?<![励冷済覚澄すだ])(ます|ました))(?=[。、がのか<]|$)',re.sub(r'「[^」]*」','',x))
        if m: e.append(f'{h}:「です・ます」を「である調」に直す(…{m[0]})')
    for p in [x for x in (d['hero'].get('pc'),d['hero'].get('sp'),d['toku_art']['src']) if x]:
        if not os.path.isfile('first/'+p): e.append('絵がない '+p)
    if not(d['hero'].get('js') or d['hero'].get('pc')): e.append('1面の絵がない')
    if not(len(d['quiz']['c'])==3 and 0<=d['quiz']['a']<3): e.append('今日の1問の形')
    if e: sys.exit('止めました '+d['date']+'\n- '+'\n- '.join(e))

# ---- 今日の紙面(画面の形は first/app.js の body() と同じにする)
def mark(s): return re.sub(r'\[(.+?)\]',lambda m:f'<button class="t" data-t="{E(m[1])}" aria-expanded="false">{E(m[1])}</button>',E(s))
def why(a,f): return f(a['w'])+('だ' if re.search('(から|ため)$',a['w']) else '')+'。'
def nid(t):
    """記事の印(見出しから作る)。first/app.js の nid と同じ計算"""
    h,g=5381,52711;u=t.encode('utf-16-le')
    for i in range(0,len(u),2):
        c=u[i]|u[i+1]<<8;h=(h*33^c)&0xffffffff;g=(g*31^c)&0xffffffff
    def b(n):
        r=''
        while True:
            n,m=divmod(n,36);r='0123456789abcdefghijklmnopqrstuvwxyz'[m]+r
            if not n: return r
    return b(h)+b(g)
def body(a,past=False):
    src=f'<p class="s"><a href="{E(a["s"][1])}" target="_blank" rel="noopener">元の記事 {E(a["s"][0])}</a></p>' if a.get('s') else ''
    r=E(a['w2']) if a.get('w2') else '<b>背景</b> '+why(a,mark)
    if past: return f'<div class="tx" id="n-{nid(a["h"])}"><p>{mark(a["e"])}</p><p>{r}</p><p><b>今後</b> {E(a["f"])}。</p>{src}</div>'
    return f'<div class="tx" id="n-{nid(a["h"])}"><p>{mark(a["e"])}</p><p>{r}</p><p><b>今後</b> {E(a["f"])}。</p><div class="ac">{src}<span class="ag"><button class="so" aria-expanded="false"><svg class="ic g" viewBox="0 0 17 17" aria-hidden="true"><path d="M8.5 11V1.5M5 4.8l3.5-3.3L12 4.8M4.5 7.5H2.5v8h12v-8h-2"/></svg>共有</button><button class="sb" data-s="{E(a["h"])}"><svg class="ic" viewBox="0 0 14 17" aria-hidden="true"><path d="M1.5 1.5h11v14L7 11.4 1.5 15.5z"/></svg><span>保存する</span></button></span></div></div><div class="share" data-sh="{E(a["h"])}" hidden></div>'
def talk(a): return f'<div class="tk"><p>話せるひとこと</p><p>{E(a["k"])}</p></div>' if a.get('k') else ''
def rb(s): return f'<button class="rd" data-r="{s}" aria-pressed="false"><svg class="ck" viewBox="0 0 20 20" aria-hidden="true"><circle cx="10" cy="10" r="8.6"/><path d="M6 10.4l2.8 2.8L14.2 7.6"/></svg><span>{s if s in ("1面","特集") else s+"の面"}を読んだ</span></button>'
def story(d,s,past=False):
    """面1つ分。past=前の日の紙面(形は今日と同じ。読んだボタン・保存・共有だけ出さない)"""
    L=[a for a in d['articles'] if a['sec']==s];a=L[0];toku=s=='特集';top=s=='1面';w=jd(d['date'])[3]
    nm=f'<p class="sec">{"今日の特集" if toku and not past else s}</p>';h='' if top and not past else f'<h2>{E(a["h"])}</h2>'
    if toku:
        n='<p class="s" style="margin-top:6px">特集は、曜日ごとにテーマが変わります。</p><ul class="wd">'+''.join(f'<li{" class=on" if i==w else ""}><span>{x}</span>{y}</li>' for i,(x,y) in enumerate(WD))+'</ul>'
        im=d['toku_art'];pic=f'<figure class="pic"><img src="{"../" if past else ""}{E(av(im["src"]))}" alt="{E(im["alt"])}" width="560" height="420" loading="lazy"></figure>'
        return f'<section class="st toku" id="feature"><p class="brk">ここで、ひと休み。</p><div class="w"><div class="l">{pic}{n}</div><div class="r">{nm}{h}{body(a,past)}{talk(a)}</div>{"" if past else rb(s)+'<nav class="nx" id="nx" aria-label="このあとの面"></nav>'}</div></section>'
    num=a.get('n','')
    if past: num=re.sub(r'<p class="look">.*?</p>','',num)  # 1面の絵の説明。前の日の紙面には絵がない
    r=L[1:];mo=f'<div class="mo"><p class="mt">{s}の記事を、あと{len(r)}本読む</p>'+''.join(f'<details class="ar"><summary><h3>{E(x["h"])}</h3></summary>{body(x,past)}</details>' for x in r)+'</div>' if r else ''
    return f'<section class="st " id="{"top2" if top else ID[s]}"><div class="w"><div class="l">{nm}{num}</div><div class="r">{h}{body(a,past)}</div>{talk(a)}{mo}{"" if past else rb(s)}</div></section>'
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
<link rel="stylesheet" href="{rel}style.css?v={ver('first/style.css')}">
<script src="/top-edge.js" defer></script>
{GA}
</head>'''
def back(past): return '' if not past else '<p class="ln"><b>これまでの紙面</b> '+''.join(f'<a href="d/{x["date"]}.html">{jd(x["date"])[1]}月{jd(x["date"])[2]}日</a>' for x in past[:7])+'<a href="d/">すべて見る</a></p>'
def index(d,past):
    y,m,x,w=jd(d['date']);led={s:next(a for a in d['articles'] if a['sec']==s) for s in SK};k=SK.index('特集')
    items={'@type':'ItemList','name':f'{long(d["date"])}の紙面','itemListElement':[{'@type':'ListItem','position':i+1,'name':led[s]['h'],'url':f'{B}/first/#{"top2" if s=="1面" else ID[s]}'} for i,s in enumerate(SK)]}
    g=ld({'@type':'WebSite','name':NAME,'alternateName':['Fジャーナル','ファーストジャーナル by BizOrder'],'url':B+'/first/','description':DESC,'inLanguage':'ja','publisher':ORG},bc(('BizOrder','/'),(NAME,'/first/')),items,{'@type':'FAQPage','mainEntity':[{'@type':'Question','name':q,'acceptedAnswer':{'@type':'Answer','text':a}} for q,a in FAQ]})
    H=d['hero'];art='<svg id="mt" aria-hidden="true"></svg>' if H.get('js') else f'<picture id="mt"><source media="(max-width:760px)" srcset="{E(av(H.get("sp") or H["pc"]))}"><img src="{E(av(H["pc"]))}" alt="" fetchpriority="high"></picture>'
    ed={'date':d['date'],'label':f'{m}月{x}日','hero':H.get('js',''),'id':ID,'quiz':{'c':d['quiz']['c'],'a':d['quiz']['a'],'x':d['quiz']['x']},'terms':d['terms'],'a':[{q:v for q,v in a.items() if q in('sec','h','e','w','w2','f','s')} for a in d['articles']]}
    ej=json.dumps(ed,ensure_ascii=False,separators=(',',':')).replace('</','<\\/')
    Q=d['quiz'];qz=f'<h2>今日の1問</h2><div><p class="qq">{E(Q["q"])}</p>'+''.join(f'<button data-c="{i}">{E(c)}</button>' for i,c in enumerate(Q['c']))+'<p id="ans" aria-live="polite"></p></div>'
    return head(TITLE,DESC,'/first/',g)+f'''<body>
<div id="pg" aria-hidden="true"><i></i></div>
<p class="ph" data-edge>難しいニュースを、難しいままにしない。</p>
<header id="hero">{art}<div class="w"><div class="hb"><div class="nm"><div class="nt1"><h1>{NAME}<small>{SUB}</small></h1></div></div><div class="ut"><button data-d="sv"><svg class="ic" viewBox="0 0 14 17" aria-hidden="true"><path d="M1.5 1.5h11v14L7 11.4 1.5 15.5z"/></svg><span>保存した記事<span id="ct"></span></span></button><button data-d="cf"><svg class="ic g" viewBox="0 0 17 17" aria-hidden="true"><path d="M1 5h7M12 5h4M1 12h3M8 12h8"/><circle cx="10" cy="5" r="2"/><circle cx="6" cy="12" r="2"/></svg>設定</button><button data-d="ac"><svg class="ic g" viewBox="0 0 17 17" aria-hidden="true"><circle cx="8.5" cy="5" r="3.4"/><path d="M1.8 16c.5-3.7 3.2-5.6 6.7-5.6s6.2 1.9 6.7 5.6"/></svg><span id="an">ログイン</span></button></div></div><div class="ht"><p class="dt"><time datetime="{d["date"]}">{y}年{m}月{x}日 {WD[w][0]}曜日</time></p><h2 id="hh">{E(led["1面"]["h"])}</h2><p id="hl">{E(d["lead"])}</p></div></div></header>
<nav class="men" aria-labelledby="menh"><p class="w" id="menh">読みたい面を押すと、そこへ移動します</p><div class="w" id="men">{"".join(f'<a href="#{"top2" if s=="1面" else ID[s]}">{s}</a>' for s in SK)}</div></nav>

<main>
<div id="five">{"".join(story(d,s) for s in SK[:k])}</div>
<div id="toku">{story(d,"特集")}</div>
<div id="more">{"".join(story(d,s) for s in SK[k+1:])}</div>
<section class="qz"><div class="w" id="quiz">{qz}</div></section>

<section class="tr" aria-labelledby="trh"><div class="w"><div class="trt"><div><h2 id="trh">今日の記録</h2><p id="trp"></p></div><p id="trn" aria-hidden="true"></p></div><nav id="trail" aria-label="今日の面と、読んだかどうか"></nav><div id="dan"></div></div></section>
<section class="end"><div class="w"><div id="day"></div><div id="shi"></div></div></section>
<section class="sh" id="hm" aria-labelledby="hmh"><div class="w"><h2 id="hmh">毎朝読むなら、ホーム画面に</h2><div class="hmb"><p><b>iPhone</b> Safariの共有ボタン(四角と上向きの矢印)を押し、「ホーム画面に追加」を選びます。共有ボタンが見えないときは、「…」の中にあります。</p><p><b>Android</b> Chromeの右上の「︙」を押し、「ホーム画面に追加」を選びます。「アプリをインストール」と出る端末もあります。</p></div></div></section>

</main>
<footer><div class="w"><div class="fg2"><div><h3>難しいニュースを、難しいままにしない。</h3><p>{SUB}。ニュースを選んで要点を紹介する、無料のサイトです。くわしい内容は、元の記事でお読みください。</p><div class="tell"><button class="so" aria-expanded="false"><svg class="ic g" viewBox="0 0 17 17" aria-hidden="true"><path d="M8.5 11V1.5M5 4.8l3.5-3.3L12 4.8M4.5 7.5H2.5v8h12v-8h-2"/></svg>このサイトを知り合いに教える</button><div class="share" id="shr" hidden></div></div></div><div><h3>編集方針</h3><ul><li>すべてのニュースに、元の記事へのリンクをつけます</li><li>事実と、編集部の見方を分けて書きます。「今後」は編集部の予想で、外れることもあります</li><li>意見が分かれる話は、両方の言い分を並べます</li><li>まちがいがあれば直し、直したことを記事に書きます</li><li>文章はAIを使って作り、元の記事と照らし合わせます</li></ul></div></div><section class="qa" aria-labelledby="qah"><h3 id="qah">よくある質問</h3><div>{"".join(f"<div><h4>{E(q)}</h4><p>{E(a)}</p></div>" for q,a in FAQ)}</div></section>{back(past)}{SIS}<p style="margin-top:20px" class="s">設定は、この端末のブラウザーの中だけに残ります。読んだ記録と保存した記事も、ログインしないときは同じです。株や為替の売買をすすめるものではありません。</p></div></footer>

<dialog id="sv" aria-labelledby="svh"><div class="dh"><h2 id="svh" tabindex="-1" autofocus>保存した記事</h2><button data-x>閉じる</button></div><div class="db" id="svl"></div></dialog>
<dialog id="cf" aria-labelledby="cfh"><div class="dh"><h2 id="cfh" tabindex="-1" autofocus>設定</h2><button data-x>閉じる</button></div><form class="db" id="cff"></form></dialog>
<dialog id="ac" aria-labelledby="ach"><div class="dh"><h2 id="ach" tabindex="-1" autofocus>ログイン</h2><button data-x>閉じる</button></div><div class="db" id="acb"></div></dialog>
<div id="ts" role="status" hidden></div>
<script type="application/json" id="ed">{ej}</script>
<script src="app.js?v={ver('first/app.js')}"></script>
</body></html>
'''
# 絵にも版の番号を付ける。付けないと、絵だけ直したときに、読者の端末に前の絵が残る(2027-01-01に起きた)
def av(p): return p+'?v='+ver('first/'+p)
def ver(p):
    import hashlib;return hashlib.sha256(open(p,'rb').read()).hexdigest()[:8]
# ---- 前の日までの紙面(形は今日の紙面と同じ。下に、言葉の意味も全部文で載せる)
OLDJS="""document.addEventListener('click',e=>{const b=e.target.closest('.t');if(!b)return;const p=b.closest('p'),x=p.parentElement,was=b.getAttribute('aria-expanded')==='true';x.querySelectorAll('.tip').forEach(t=>t.remove());x.querySelectorAll('.t').forEach(t=>t.setAttribute('aria-expanded','false'));if(was)return;const w=[...document.querySelectorAll('#wd dt')].find(t=>t.textContent===b.dataset.t);if(!w)return;b.setAttribute('aria-expanded','true');const d=document.createElement('div');d.className='tip';d.setAttribute('role','status');d.innerHTML=w.nextElementSibling.innerHTML;p.after(d)});
{const go=()=>{const d=/^#n-/.test(location.hash)&&document.getElementById(location.hash.slice(1));if(!d)return;const b=d.closest('.ar');if(b)b.open=true;(b||d.closest('.st')).scrollIntoView()};addEventListener('hashchange',go);go();addEventListener('load',()=>{const y=scrollY;(document.fonts?document.fonts.ready:Promise.resolve()).then(()=>{if(Math.abs(scrollY-y)<200)go()})})}"""
# 公開時刻のめやす。2027-01-03から、3時までに公開(それより前の紙面は6時のまま)
PT=lambda x:'T03:00:00+09:00' if x>='2027-01-03' else 'T06:00:00+09:00'
def dayp(d,prv,nxt):
    """前の日の紙面。今日の紙面と同じ形=面のトップは全文、残りは押すと開く(運営の決定 1/1)"""
    y,m,x,w=jd(d['date']);A=d['articles'];p=f'/first/d/{d["date"]}.html';top=A[0]['h']
    t=f'{long(d["date"])}の経済ニュースをわかりやすく|{NAME}';desc=f'{long(d["date"])}の大事なニュース{len(A)}本を、社会人1年目にもわかる言葉で。{top}。ほか、政治・国際・ビジネス・くらしのニュースと、用語の意味をまとめました。'
    g=ld(bc(('BizOrder','/'),(NAME,'/first/'),('これまでの紙面','/first/d/'),(long(d['date']),p)),{'@type':'NewsArticle','headline':f'{long(d["date"])}の経済ニュースをわかりやすく','description':desc,'datePublished':d['date']+PT(d['date']),'dateModified':d['date']+PT(d['date']),'inLanguage':'ja','image':[B+'/first/icons/ogp.png'],'author':ORG,'publisher':ORG,'mainEntityOfPage':B+p,'isAccessibleForFree':True})
    k=SK.index('特集');men=''.join(f'<a href="#{"top2" if s=="1面" else ID[s]}">{s}</a>' for s in SK)
    T=''.join(f'<dt>{E(k)}</dt><dd>{E(v[0])}。{E(v[1])}。'+(f' <a href="/kw/{v[2]}.html">{E(k)}をくわしく</a>' if len(v)>2 else '')+'</dd>' for k,v in d['terms'].items())
    nav=' '.join(f'<a href="{z["date"]}.html">{lab} {jd(z["date"])[1]}月{jd(z["date"])[2]}日</a>' for lab,z in(('前の日',prv),('次の日',nxt)) if z)
    return head(t,desc,p,g,'article',rel='../')+f'''<body><p class="ph" data-edge>難しいニュースを、難しいままにしない。</p>
<main class="old"><div class="w pg"><p class="bc"><a href="/">BizOrder</a> › <a href="/first/">{NAME}</a> › <a href="./">これまでの紙面</a></p>
<h1>{long(d["date"])}({WD[w][0]})の経済ニュースをわかりやすく</h1><p>{E(d["lead"])}</p></div>
<nav class="men" aria-labelledby="menh"><p class="w" id="menh">読みたい面を押すと、そこへ移動します</p><div class="w" id="men">{men}</div></nav>
<div id="five">{"".join(story(d,s,True) for s in SK[:k])}</div>
<div id="toku">{story(d,"特集",True)}</div>
<div id="more">{"".join(story(d,s,True) for s in SK[k+1:])}</div>
<div class="w pg wds"><h2>この日の言葉</h2><dl id="wd">{T}</dl>
<p class="ln">{nav} <a href="/first/">今日の紙面を読む</a></p></div></main>
<footer><div class="w pg">{SIS}<p class="s">文章はAIを使って作り、元の記事と照らし合わせています。株や為替の売買をすすめるものではありません。</p></div></footer><script>{OLDJS}</script></body></html>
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
