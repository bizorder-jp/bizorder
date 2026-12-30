#!/usr/bin/env python3
"""かごくらべ(/chirashi/)の広告と、検索から来る人向けのページを作る(2026-12-27 ジョン)
- 動かし方:python3 tools/gen_chirashi.py(gen_pages.py のサイトマップの前からも呼ぶ。何度動かしても同じ結果)
- 作るページ:部門別・県別・今日の特売・おせちの材料。もとは chirashi/data/offers.json。期限が過ぎた価格は出さない
- 広告:index.html とチェーン別ページと shun.html にも入れる(<!--ad1-->などの印の間だけを入れ替える)。広告を足す・消すときは ADS と PLACE だけを直す
- 県別に名前を出すのは links.json にあるチェーンだけ(掲載を断っている会社は出さない)"""
import json,re,os,html,datetime,collections
R='chirashi/';B='https://bizorder.jp/chirashi/'
E=lambda s:html.escape(str(s),quote=True)
J=lambda f:json.load(open(f,encoding='utf8'))
TD=(datetime.datetime.now(datetime.timezone.utc)+datetime.timedelta(hours=9)).date();T=TD.isoformat()
def day(s):
    d=datetime.date.fromisoformat(s);return f'{d.month}/{d.day}({"月火水木金土日"[d.weekday()]})'
span=lambda o:day(o[1])+'限り' if o[1]==o[2] else f'{day(o[1])}〜{day(o[2])}'
D=J(R+'data/offers.json');CH={c['id']:c for c in D['chains']};CAT=dict(D['cats'])
PT={c['id'] for c in D['chains'] if 'チラシの価格ではありません' in c['area']}  # チラシでなく、公式の「おすすめ商品」だけのチェーン
OF=[o for o in D['offers'] if o[2]>=T and o[0] in CH]
PAGE={}  # チェーン別ページのファイル名(index.html のリンクから読む)
S0=open(R+'index.html',encoding='utf8').read()
for f,n in re.findall(r'<a href="([a-z0-9-]+\.html)">([^<]+)の(?:チラシ|おすすめ商品)</a>',re.sub(r'<!--seo-->.*?<!--/seo-->','',S0,flags=re.S)): PAGE[n]=f

# ---------- 広告(A8.net・掲載サイト=かごくらべ) ----------
# 2026-12-27 運営決定:利用者が増えるまで広告は出さない。False の間は、全ページから広告と広告の表記を外す。戻すのは運営OKのあとだけ
ADS_ON=False
ADS={
'yoshikei':('ヨシケイ','月〜金の5日間、レシピと食材が届くミールキットのお試し。定期購入ではありません。届かない地域があります','4BJ0PK+DUXCSY+1QM6+I6KTE','www13','ヨシケイのお試しを見る ›'),
'oisix':('Oisix(オイシックス)','食材宅配のおためしセット。はじめての人だけ、1世帯1回まで買えます','4BJ0PK+E68LAQ+3RK+2TBJQA','www14','Oisixのおためしセットを見る ›'),
'yasai-motto':('野菜をMOTTO','カップのまま電子レンジで温める、国産野菜のスープ。常温で置いておけます','4BJ0PK+EDZ85U+3UY8+BYDTU','www10','野菜をMotto!!国産厳選野菜スープ'),
'kani':('かに本舗','かにの通販。年内に届くかどうかは、注文の前に店のページで確かめてください','4BJ0PK+EXMJ4I+1ZWM+5YJRM','www15','かにや海産物の厳選特産品専門店'),
'fukusaya':('福さ屋','福岡・博多の辛子明太子の通販。ご飯のおともや、年末年始の贈り物に','4BJ0PK+FEW3O2+4FVA+5YJRM','www13','辛さがピシャっとついとー 辛子めんたい 福さ屋'),
'ohsho':('大阪王将 公式通販','焼くだけの冷凍餃子や、電子レンジで作れる炒飯。冷凍庫に置いておけます','4BJ0PK+EY7YQA+598S+5YJRM','www15','大阪王将'),
'kenko':('健康直球便','電子レンジで温める、冷凍のお弁当の宅配。定期購入ではないので、いる時だけ頼めます','4BJ0PK+EYTEC2+5E7E+5ZEMQ','www14','【健康直球便】'),
'firstspoon':('ファーストスプーン','国産の食材を使った、離乳食・幼児食の宅配。電子レンジで解凍できます','4BJ0PK+EZETXU+4Z42+5YJRM','www14','ファーストスプーン')}
PLACE={'top1':('買い物に行けない日の、食材とごはんの宅配',['yoshikei','oisix','kenko']),
'top2':('冷凍庫と食卓に、あると助かるもの',['yasai-motto','ohsho','kani','fukusaya','firstspoon']),
'veg':('野菜を届けてもらう',['oisix','yasai-motto','yoshikei']),'meat':('献立に迷う日に',['yoshikei','ohsho','oisix']),
'fish':('海の幸のお取り寄せ',['kani','fukusaya']),'meal':('作れない日のごはん',['kenko','ohsho','yoshikei']),
'daily':('買い物に行けない日の食材の宅配',['oisix','yoshikei','yasai-motto']),'baby':('子育て中の買い物に',['firstspoon','oisix','yoshikei'])}
CSS='<style>.adb{margin:30px 0 0;border:1px solid #e0e7e0;border-radius:12px;padding:16px 18px;background:#fff}.adb h2{font-size:18px;margin:0 0 4px}.adb .prt{display:inline-block;font-size:12px;font-weight:700;line-height:1.5;color:#5d675f;border:1px solid #5d675f;border-radius:4px;padding:0 6px;margin-right:8px;vertical-align:2px}.adb .sub{font-size:14px;color:#5d675f}.adb .adl{display:grid;grid-template-columns:repeat(auto-fit,minmax(min(100%,250px),1fr));gap:14px 24px;margin-top:12px}.adb .adl>div{position:relative}.adb .adl b{display:block;font-size:16px}.adb .adl p{font-size:14px;line-height:1.6}.adb a{display:inline-flex;align-items:center;min-height:44px;font-weight:700;text-underline-offset:3px}.adn{font-size:13px;color:#5d675f;margin:0 0 10px}</style>'
def ad(place,mark):
    if not ADS_ON: return ''
    t,ks=PLACE[place];x=''
    for k in ks:
        n,p,m,h,l=ADS[k]
        x+=(f'<div><b>{E(n)}</b><p>{E(p)}</p><a href="https://px.a8.net/svt/ejp?a8mat={m}" rel="nofollow sponsored noopener" target="_blank" data-ad="{k}">{E(l)}</a>'
            f'<img border="0" width="1" height="1" src="https://{h}.a8.net/0.gif?a8mat={m}" alt="" style="position:absolute"></div>')
    return f'<!--{mark}-->{CSS}<aside class="adb" aria-label="広告"><h2><span class="prt">PR</span>{E(t)}</h2><p class="sub">チラシの価格とは別の、広告です</p><div class="adl">{x}</div></aside><!--/{mark}-->'
ADN_T='<p class="adn">このページには広告(PR)があります</p>';ADN=ADN_T if ADS_ON else ''
NOTE_AD='広告の有無で、価格の並び順は変えません。' if ADS_ON else ''
GA="<script>if(/(^|\\.)bizorder\\.jp$/.test(location.hostname)){window.dataLayer=window.dataLayer||[];window.gtag=function(){dataLayer.push(arguments)};var s=document.createElement('script');s.async=1;s.src='https://www.googletagmanager.com/gtag/js?id=G-ECQHBXRWXS';document.head.appendChild(s);gtag('js',new Date());gtag('config','G-ECQHBXRWXS');document.addEventListener('click',function(e){var a=e.target.closest&&e.target.closest('a[target=_blank]');if(!a)return;if(/(^| )sponsored( |$)/.test(a.rel))gtag('event','ad_click',{ad_name:a.dataset.ad||'',ad_place:'chirashi',transport_type:'beacon'});else gtag('event','flyer_click',{link_domain:a.hostname,transport_type:'beacon'})},true)}</script>"
EDGE='<script src="/top-edge.js" defer></script>' # iPhoneのホーム画面で上がぼやけるのを消す(/top-edge.js。2026-12-28)

# ---------- 価格 ----------
n0=lambda x:f'{round(x):,}'
def tax(o):
    v=o[9]*(110 if o[10]=='酒' else 108)/100
    if CH[o[0]].get('tax')=='exact': return f'{v:,.2f}'.rstrip('0').rstrip('.')
    if CH[o[0]].get('tax')=='floor': return f'{int(v+1e-9):,}'
    return f'{int(-(-(v-1e-9)//1)):,}'
def unit(o):
    if o[8] in('g','ml'): return '100'+o[8],o[9]/o[7]*100
    if o[8] in('袋','パック','束'): return None,o[9]
    return '1'+o[8],o[9]/o[7]
def group(L):
    m=collections.OrderedDict()
    for o in L: m.setdefault((o[3],o[4]),[]).append(o)
    return m
def win(g):
    """2チェーン以上・同じ単位でそろう物だけ、いちばん安い1件と、ほかのチェーンの最安を返す(画面の「割安」と同じ決まり)"""
    u=[unit(o) for o in g]
    if len({o[0] for o in g})<2 or any(not x[0] or x[0]!=u[0][0] for x in u): return None
    p=sorted(zip([x[1] for x in u],range(len(g))));a=g[p[0][1]]
    r=[(v,g[i]) for v,i in p if g[i][0]!=a[0]][0]
    return None if r[0]-p[0][0]<1e-9 else (a,p[0][0],r[1],r[0],u[0][0])
yen=lambda v:f'{v:.1f}'.rstrip('0').rstrip('.') if v<100 and abs(v-round(v))>.05 else n0(v)
def row(o):
    c=CH[o[0]];u=unit(o);per=f'・{u[0]}あたり{yen(u[1])}円' if u[0] and o[7]!=1 and not(o[8]=='g' and o[7]==100) else ''
    nm=f'<a href="{PAGE[c["name"]]}"><b>{E(c["name"])}</b></a>' if c['name'] in PAGE else f'<b>{E(c["name"])}</b>'
    nt=f'・{E(o[10])}' if o[10] and o[10]!='酒' else ''
    return f'<tr><td>{nm} {E(o[5])}<small>{E(o[6])}{per}・{span(o)}{nt}{"・公式のおすすめ商品" if o[0] in PT else ""}</small></td><td class="p">{f'<a href="{E(c["page"])}" target="_blank" rel="noopener">' if c["page"] else ''}<b>{n0(o[9])}</b>円{'</a>' if c["page"] else ''}<small>税込{tax(o)}円</small></td></tr>'
def key(o):
    u=unit(o);return (u[0] is None,u[0] or '',u[1])
def table(g): return '<table>'+''.join(row(o) for o in sorted(g,key=key))+'</table>'
def wins(G,n=8):
    w=[(1-x[1]/x[3],k,x) for k,g in G.items() for x in [win(g)] if x];w.sort(key=lambda z:-z[0])
    return ''.join(f'<li><b>{E(k[1])}</b> … {E(CH[x[0][0]]["name"])}が{x[4]}あたり{yen(x[1])}円(次は{E(CH[x[2][0]]["name"])}の{yen(x[3])}円)</li>' for _,k,x in w[:n]),len(w)

# ---------- 県ごとの店の数 ----------
def prefs():
    c=[x for x in J('shoken/data/city.json')['city'] if 8<=int(x[0][:2])<=14 or int(x[0][:2]) in(7,15,19,20,22)]
    L=[(n,re.compile(r),u,note) for n,r,u,note in J(R+'data/links.json')];out={p:collections.defaultdict(collections.Counter) for p in range(8,15)}
    for f in sorted(os.listdir('shoken/data/s')):
        if not re.fullmatch(r'\d{4}\.json',f) or not(51<=int(f[:2])<=56 and 37<=int(f[2:4])<=41): continue
        for x in J('shoken/data/s/'+f):
            if x[0]>=2 or not x[1]: continue
            la,lo=x[2]/1e5,x[3]/1e5;h=next((l for l in L if l[1].search(x[1])),None)
            if not h: continue
            m=min(c,key=lambda q:(q[2]-la)**2+((q[3]-lo)*.81)**2);p=int(m[0][:2])
            if p in out: out[p][h[0]][m[1]]+=1
    return out,{n:u for n,_,u,_ in L},{n:t for n,_,_,t in L}

# ---------- ページの型 ----------
DEPT=[('yasai','v','野菜・果物','野菜','veg'),('niku','m','肉','肉','meat'),('sakana','f','魚','魚','fish'),('souzai','dz','惣菜・冷凍食品','惣菜','meal'),('kakouhin','g','加工食品・調味料','調味料','daily'),('wanichihai','j','豆腐・練り物・漬物','和日配','daily'),('gyunyu-tamago','yb','卵・牛乳・ハム・パン','卵や牛乳','baby'),('kome-osake','r','米・飲料・お酒','米やお酒','daily')]
PREF={8:('ibaraki','茨城'),9:('tochigi','栃木'),10:('gunma','群馬'),11:('saitama','埼玉'),12:('chiba','千葉'),13:('tokyo','東京'),14:('kanagawa','神奈川')}
OSE=TD.month==12 or (TD.month==1 and TD.day<=3)  # おせちの材料のページへ、ほかのページからリンクする時期(12/1〜1/3)
NAV=[('kyou.html','今日の特売品')]+[(f'{k}.html',f'{n}の特売') for k,_,n,_,_ in DEPT]+([('osechi.html','おせちの材料')] if OSE else [])+[('shun.html','旬の食材')]
NAVP=[(f'{k}.html',f'{n}のスーパーのチラシ') for k,n in PREF.values()]
def nav(me=''):
    f=lambda L:' / '.join(f'<a href="{u}">{E(t)}</a>' for u,t in L if u!=me and (u in MADE or os.path.exists(R+u)))
    return f'<nav class="faq"><h2>部門ごとの特売を比べる</h2><p>{f(NAV)}</p><h2>県ごとのスーパーのチラシ</h2><p>{f(NAVP)}</p>{f"<h2>チェーンごとのチラシ</h2><p>{f([(u,n) for n,u in PAGE.items()])}</p>" if me else ""}</nav>'
MADE={u for u,_ in NAV+NAVP}
STY='<style>*{box-sizing:border-box;margin:0}body{font:500 16px/1.7 "M PLUS Rounded 1c","Hiragino Maru Gothic ProN","Yu Gothic UI",sans-serif;color:#26312b;background:#fff}main,header div{max-width:880px;margin:0 auto;padding:0 16px}header{background:#f3f7f2;border-bottom:1px solid #d3e0d4;padding:14px 0}a{color:#1f5a41}h1{font-size:26px;line-height:1.4;margin:24px 0 10px}h2{font-size:20px;margin:30px 0 8px}h3{font-size:17px;margin:20px 0 4px}table{width:100%;border-collapse:collapse;font-variant-numeric:tabular-nums}td,th{padding:9px 6px;border-bottom:1px solid #e0e7e0;text-align:left;vertical-align:top}td.p{text-align:right;white-space:nowrap}td.p b{font-size:20px;color:#c23a22}small{color:#5d675f;font-size:13px;display:block}.b{display:inline-block;background:#1f5a41;color:#fff;text-decoration:none;border-radius:8px;padding:10px 18px;margin:12px 8px 0 0;font-weight:700}ul{padding-left:1.2em}.bc{font-size:13px;color:#5d675f;margin-top:12px}.toc a{display:inline-block;padding:6px 10px 6px 0}footer{margin:36px 0;font-size:14px;color:#5d675f}</style>'
def page(f,title,h1,desc,body,idx=True):
    ld={'@context':'https://schema.org','@type':'BreadcrumbList','itemListElement':[{'@type':'ListItem','position':i+1,'name':n,'item':u} for i,(n,u) in enumerate([('BizOrder','https://bizorder.jp/'),('かごくらべ',B),(h1,B+f)])]}
    s=f'''<!DOCTYPE html><html lang="ja"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>{E(title)}</title><meta name="description" content="{E(desc)}">{'' if idx else '<meta name="robots" content="noindex,follow">'}<link rel="canonical" href="{B}{f}"><meta property="og:title" content="{E(title)}"><meta property="og:description" content="{E(desc)}"><meta property="og:type" content="article"><meta property="og:site_name" content="かごくらべ"><meta property="og:url" content="{B}{f}"><meta property="og:image" content="{B}icon-512.png"><link rel="icon" href="icon-192.png"><link rel="stylesheet" href="https://fonts.googleapis.com/css2?family=M+PLUS+Rounded+1c:wght@500;700;800&display=swap"><script type="application/ld+json">{json.dumps(ld,ensure_ascii=False)}</script>{STY}{GA}{EDGE}</head><body><header><div><a href="./"><b>かごくらべ</b></a> 関東のスーパーのチラシ比較</div></header><main><p class="bc"><a href="https://bizorder.jp/">BizOrder</a> › <a href="./">スーパーのチラシ比較</a> › {E(h1)}</p><h1>{E(h1)}</h1>{ADN}{body}{nav(f)}<footer><p>価格は、各社が公式サイトで公開しているチラシから、商品名・量・価格だけを書き出したものです(税別・税込を並べて表示)。店によって対象が違うことがあります。買い物の前に公式のチラシで確かめてください。</p><p>価格を載せているスーパー各社とは提携していません。このサイトは各社の公式サイトではありません。{NOTE_AD}</p><p><a href="./">かごくらべ</a> / <a href="https://bizorder.jp/">BizOrder</a> / <a href="https://bizorder.jp/first/">ファーストジャーナル</a> / <a href="https://bizorder.jp/about.html">運営者・お問い合わせ</a></p></footer></main></body></html>'''
    open(R+f,'w',encoding='utf8').write(s)
GO='<a class="b" href="./">郵便番号を入れて、近くの店で比べる</a>'
UP=f'{TD.month}/{TD.day}'
names=lambda ids:'・'.join(CH[i]['name'] for i in ids)
def by_n(L): return [i for i,_ in collections.Counter(o[0] for o in L).most_common()]
def toc(G): return '<p class="toc">'+' '.join(f'<a href="#p{i}">{E(k[1])}</a>' for i,k in enumerate(G))+'</p>'
def order(G): return collections.OrderedDict(sorted(G.items(),key=lambda z:(-len({o[0] for o in z[1]}),-len(z[1]))))

def dept():
    for k,cs,name,short,pl in DEPT:
        L=[o for o in OF if o[3] in cs];G=order(group(L));w,n=wins(G);ids=by_n(L);top='・'.join(x[1] for x in list(G)[:4])
        multi=collections.OrderedDict((a,g) for a,g in G.items() if len({o[0] for o in g})>1);one=[o for a,g in G.items() if a not in multi for o in g]
        b=f'<p>{E(names(ids[:4]))}など{len(ids)}チェーンのチラシから、{E(name)}の特売{len(L)}件を集めました。同じ商品を100gや1個あたりにそろえて比べると、どの店が安いかがわかります。{day(T)}の時点で期間が残っている価格だけを出しています。</p>{GO}'
        if w: b+=f'<h2>{E(short)}が安いのはどの店?</h2><ul>{w}</ul>'
        b+=ad(pl,'ad1')
        if multi: b+=f'<h2>商品ごとの価格くらべ</h2>{toc(multi)}'+''.join(f'<h3 id="p{i}">{E(a[1])}</h3>{table(g)}' for i,(a,g) in enumerate(multi.items()))
        if one:
            b+='<h2>1つのチェーンだけで見つかった特売</h2>'
            for i in by_n(one): b+=f'<h3>{E(CH[i]["name"])}</h3>{table([o for o in one if o[0]==i])}'
        page(k+'.html',f'{name}の特売・安いスーパー比較({UP}更新)|関東のチラシ かごくらべ',f'{name}が安いスーパーはどこ? 今日のチラシの特売を比較',f'{top}など、{name}の特売を関東{len(ids)}チェーンのチラシから比較。100g・1個あたりで、どのスーパーが安いかがわかります。{UP}更新・登録なし・無料。',b,len(L)>=5)

def today():
    L=[o for o in OF if o[1]<=T];G=order(group(L));w,n=wins(G,15);lim=[o for o in L if o[2]==T];ids=by_n(L)
    b=f'<p>{day(T)}に使えるチラシの特売を、関東の{len(ids)}チェーン・{len(L)}件から選びました。今日で終わる物と、ほかの店より安い物を先に出しています。</p>{GO}'
    if w: b+=f'<h2>今日、のせている店の中で安い物</h2><ul>{w}</ul><p><small>銘柄・量・品質の違いは考えていません。</small></p>'
    b+=ad('top1','ad1')
    if lim:
        b+=f'<h2>今日({day(T)})で終わる特売</h2>'
        for i in by_n(lim): b+=f'<h3>{E(CH[i]["name"])}</h3>{table([o for o in lim if o[0]==i][:15])}'
    nx=[o for o in OF if o[1]==(TD+datetime.timedelta(1)).isoformat()]
    if nx:
        b+='<h2>明日から始まる特売</h2>'
        for i in by_n(nx): b+=f'<h3>{E(CH[i]["name"])}</h3>{table([o for o in nx if o[0]==i][:12])}'
    b+=ad('top2','ad2')
    page('kyou.html',f'スーパーの今日の特売品 {day(T)}|関東のチラシを比較 かごくらべ','スーパーの今日の特売品を、チラシから比較',f'{day(T)}のスーパーの特売品を、関東{len(ids)}チェーンのチラシから比較。今日で終わる特売、明日からの特売、ほかの店より安い物がわかります。登録なし・無料。',b,len(L)>=20)

OS=['かまぼこ','伊達巻','栗きんとん','黒豆','数の子','田作り','昆布巻','いくら','えび','かに','たこ','ぶり','酢だこ','里芋','れんこん','ごぼう','にんじん','たけのこ水煮','しいたけ','さつまいも','やつ頭','ロースハム(かたまり)','焼豚','切り餅','みつば']
def osechi():
    A=group([o for o in OF if o[4] in OS]);G=collections.OrderedDict((('',n),[o for o in OF if o[4]==n]) for n in OS if any(k[1]==n for k in A));L=[o for g in G.values() for o in g];w,n=wins(G,12);ids=by_n(L)
    b='' if OSE else '<p><b>お正月のおせちの特売は、12月に入るとまたチラシに載りはじめます。</b></p>'
    b+=f'<p>かまぼこ・伊達巻・栗きんとん・黒豆・数の子など、お正月のおせちに使う食材の特売を、関東の{len(ids)}チェーンのチラシから集めました。いま{len(L)}件あります。</p>{GO}'
    if w: b+=f'<h2>おせちの材料が安いのはどの店?</h2><ul>{w}</ul>'
    b+=ad('fish','ad1')+f'<h2>食材ごとの価格くらべ</h2>{toc(G)}'+''.join(f'<h3 id="p{i}">{E(k[1])}</h3>{table(g)}' for i,(k,g) in enumerate(G.items()))
    b+='<h2>買う日の決め方</h2><p>表の日付が、その価格で買える日です。日もちする黒豆・栗きんとん・切り餅は先に、野菜や魚は使う日の近くの特売で買うと、むだが出にくくなります。日もちは、商品の表示で確かめてください。</p>'
    page('osechi.html','おせちの材料が安いスーパー|かまぼこ・伊達巻・栗きんとん・数の子の特売比較','おせちの材料が安いスーパーはどこ? チラシの特売を比較',f'おせちの材料(かまぼこ・伊達巻・栗きんとん・黒豆・数の子・かに)の特売を、関東{len(ids)}チェーンのチラシから比較。どのスーパーが安いか、いつまでの価格かがわかります。',b,len(L)>=15)

def shun():  # 旬の食材(2026-12-28 スミス)。月が変わると題名も中身も変わる。期限が過ぎた価格は出さない
    SE=J(R+'data/season.json')[str(TD.month)];m=TD.month;G=collections.OrderedDict((('',n),g) for n in SE for g in [[o for o in OF if o[4]==n]] if g);L=[o for g in G.values() for o in g];w,_=wins(G,8);no=[n for n in SE if ('',n) not in G]
    b=f'<p>{m}月に旬をむかえる野菜・果物・魚と、関東のスーパーのチラシに載っている価格です。{day(T)}の時点で期間が残っている価格だけを出しています。</p>{GO}'
    if w: b+=f'<h2>旬の食材が安いのはどの店?</h2><ul>{w}</ul>'
    if G: b+=f'<h2>食材ごとの価格くらべ</h2>{toc(G)}'+''.join(f'<h3 id="p{i}">{E(k[1])}</h3>{table(g)}' for i,(k,g) in enumerate(G.items()))
    if no: b+=f'<p><small>いまのチラシに載っていない旬の食材:{E("、".join(no))}</small></p>'
    t=f'{m}月が旬の野菜・果物・魚とスーパーの特売価格'
    page('shun.html',t+'|かごくらべ',t,f'{m}月が旬の野菜・果物・魚を、関東のスーパーのチラシ価格と一緒に一覧で。{"・".join(SE[:6])}などが、どの店でいくらかがわかります。',b)

def shops_list():  # 「店で見る」の店名検索が読む一覧。店の正本(shoken/data/s)から毎日作り、変わったときだけ書く。古いコピーのままにしない(2026-12-28 スミス)
    f=R+'shoken/stores_food.json';o=J(f);n={k:[x for x in J(f'shoken/data/s/{k}.json') if x[0]<2] for k in o}
    a,b=(sum(len(v) for v in z.values()) for z in (o,n))
    if b<a*.95: print('店名検索の一覧:店数が5%をこえて減ったので、作り直さない',a,b);return
    if n!=o: json.dump(n,open(f,'w',encoding='utf8'),ensure_ascii=False,separators=(',',':'));print('店名検索の一覧',a,'→',b)

def pref():
    P,URL,NOTE=prefs()
    for p,(k,n) in PREF.items():
        c=P[p];L=[o for o in OF if p in CH[o[0]]['pref']];ids=by_n(L);G=order(group(L));w,_=wins(G,8);pn=n+('都' if p==13 else '県')
        idn=[i for i in ids if i not in PT];cs=sorted(c.items(),key=lambda z:-sum(z[1].values()));tot=sum(sum(v.values()) for v in c.values());ct=collections.Counter()
        for v in c.values(): ct.update(v)
        b=f'<p>{pn}にあるスーパーのうち、公式のチラシを見られる{len(cs)}チェーン・約{tot}店をまとめました。{E(names(idn[:5]))}は、特売の価格もこのサイトで比べられます。</p>{GO}'
        if w: b+=f'<h2>{n}で買えるチェーンの、今週安い物</h2><ul>{w}</ul>'
        if ids:
            b+=f'<h2>特売価格を比べられるチェーン</h2><ul>'
            for i in ids:
                x=CH[i];m=sum(o[0]==i for o in L);u=PAGE.get(x['name']);t=f'<a href="{u}"><b>{E(x["name"])}の{"おすすめ商品" if i in PT else "チラシ"}</b></a>' if u else f'<b>{E(x["name"])}</b>'
                b+=f'<li>{t} … いま{m}件{"" if i in PT else "の特売"}。{E(x["area"])}</li>'
            b+='</ul>'
        b+=ad('top1','ad1')+f'<h2>{pn}のスーパーの公式チラシ</h2><table>'
        for a,v in cs:
            q='、'.join(f'{x}{y}' for x,y in v.most_common(4));nt=f'({E(NOTE[a])})' if NOTE.get(a) else ''
            b+=f'<tr><td><a href="{E(URL[a])}" target="_blank" rel="noopener"><b>{E(a)}</b></a>{nt}<small>店が多い所:{E(q)}</small></td><td class="p">{sum(v.values())}店</td></tr>'
        b+=f'</table><p><small>店の数はOpenStreetMapの登録から数えた目安です。© OpenStreetMap の協力者(ODbL)</small></p><h2>スーパーが多い市区町村</h2><p>'+'、'.join(f'{E(x)}(約{y}店)' for x,y in ct.most_common(12))+'</p>'+ad('top2','ad2')
        tn='・'.join(x for x,_ in cs[:4])
        page(k+'.html',f'{pn}のスーパーのチラシ・特売情報|{len(cs)}チェーン・約{tot}店 かごくらべ',f'{pn}のスーパーのチラシ・今日の特売情報',f'{pn}のスーパーのチラシを{len(cs)}チェーン分まとめました。{tn}などの公式チラシへのリンクと、{names(idn[:3])}などの特売価格の比較。登録なし・無料。',b)

# ---------- いまあるページに広告とリンクを入れる ----------
def put(s,mark,block,anchor,after=False):
    s=re.sub(rf'(<style>\.adb[^\n]*?</style>\n)?<!--{mark}-->.*?<!--/{mark}-->\n?','',s,flags=re.S)
    if s.count(anchor)<1: print('印なし',mark,anchor[:40]);return s
    if not block: return s
    i=s.index(anchor)+(len(anchor) if after else 0);return s[:i]+block+'\n'+s[i:]
# ---------- トップの、最初から読める文章(検索エンジンと、画面が組み上がる前の人のため。2026-12-28 クロ) ----------
# 狙う言葉=「スーパー チラシ」。題名と紹介文を変えるときは、下の2行だけを直す
TITLE='スーパーのチラシ・今日の特売を比較|関東{n}チェーン かごくらべ'
DESC='関東{n}チェーンのスーパーのチラシを、公式ページへのリンクでまとめました。{a}などの今日の特売を100g・1個あたりで比べ、近くのどの店が安いかがわかります。郵便番号を入れるだけ。登録なし・無料。'
def today_box():
    L=[o for o in OF if o[1]<=T and o[0] not in PT];G=group(L);w,_=wins(G,8);h=f'<h2>今日のスーパーのチラシ {day(T)}</h2>'
    if len(L)<20: return ''
    h+=f'<p>{day(T)}に使えるチラシの特売を、{len(by_n(L))}チェーン・{len(L)}件のせています。チェーン名を押すと、特売の一覧が見られます。</p><ul>'
    for i in by_n(L):
        x=[o for o in L if o[0]==i];n=CH[i]['name'];u=PAGE.get(n);k='・'.join(list(dict.fromkeys([o[4] for c in 'vmf' for o in [q for q in x if q[3]==c][:2]]+[o[4] for o in x]))[:5])
        t=f'<a href="{u}">{E(n)}のチラシ</a>' if u else f'{E(n)}のチラシ'
        h+=f'<li>{t} … 今日の特売{len(x)}件({E(k)}など)</li>'
    h+='</ul>'
    if w: h+=f'<h2>今日、のせている店の中で安い物</h2><ul>{w}</ul><p><small>銘柄・量・品質の違いは考えていません。</small></p><p><a href="kyou.html">今日の特売品をもっと見る</a></p>'
    return h
def head_text(s):
    n=len(J(R+'data/links.json'));L=[o for o in OF if o[1]<=T and o[0] not in PT]
    t=E(TITLE.format(n=n));d=E(DESC.format(n=n,a='・'.join(CH[i]['name'] for i in sorted(by_n(L),key=lambda i:next((k for k,m in enumerate(['コモディイイダ','食品館あおば','相鉄ローゼン']) if CH[i]['name']==m),9))[:3])))
    s=re.sub(r'<title>.*?</title>',lambda m:f'<title>{t}</title>',s,count=1)
    for a,v in (('property="og:title"',t),('name="description"',d),('property="og:description"',d)): s=re.sub(rf'(<meta {a} content=")[^"]*',lambda m:m[1]+v,s,count=1)
    return s.replace('<small>関東のスーパーのチラシ比較 by BizOrder</small>','<small>関東のスーパーのチラシ・今日の特売 by BizOrder</small>')
def old_page(s,n):
    """チラシの期間が全部すぎたチェーンは、題名と見出しの「今週の特売価格」をやめ、次のチラシ待ちと書く。新しい価格が入れば元の題名で作り直される"""
    if any(CH[o[0]]['name']==n for o in OF): return s
    s=re.sub(r'(のチラシ)・今週の特売価格(?:\([^|<"]*?\)\))?(?=[|<"])',r'\1・特売価格',s)
    return s if 'class="oldn"' in s else s.replace('</h1>','</h1><p class="oldn"><b>のせているチラシの期間は終わりました。</b>次のチラシの価格は、火曜と土曜の更新で入ります。</p>',1)
AD_LI='<li>広告には「PR」と付けています。広告の有無で、価格の並び順や「割安」の印は変えません</li>'
def patch():
    s=S0
    s=put(s,'ad1',ad('top1','ad1'),'<h2 id="th2">部門別のセール品</h2>')
    s=put(s,'ad2',ad('top2','ad2'),'<!--/ofl--></div>\n',True)
    s=put(s,'today','<!--today--><style>.tdy ul{padding-left:1.3em}.tdy li{margin:6px 0}</style><section class="faq tdy">'+today_box()+'</section><!--/today-->' if today_box() else '','<!--seo-->')
    s=head_text(s)
    of=''.join(f'<a href="{E(u)}" target="_blank" rel="noopener"><b>{E(n)}</b><span>公式ページへ</span></a>' for n,_,u,_ in J(R+'data/links.json'))
    s=re.sub(r'(<div class="of-l" id="ofl">).*?</div>\n',lambda m:m[1]+'<!--ofl-->'+of+'<!--/ofl--></div>\n',s,count=1,flags=re.S)
    s=re.sub(r'<span id="prn">[^<]*</span>',f'<span id="prn">{len(CH)}</span>',s)
    s=put(s,'seo','<!--seo-->'+nav()+'<!--/seo-->','<!--pages-->')
    if not ADS_ON: s=s.replace(ADN_T,'').replace(AD_LI,'')
    elif ADN not in s: s=s.replace('<a class="jump" href="#official">',ADN+'<a class="jump" href="#official">',1)
    if "'ad_click'" not in s: s=s.replace("if(a)gtag('event','flyer_click'","if(a&&/(^| )sponsored( |$)/.test(a.rel))gtag('event','ad_click',{ad_name:a.dataset.ad||'',ad_place:'chirashi',transport_type:'beacon'});else if(a)gtag('event','flyer_click'",1)
    if 'top-edge.js' not in s: s=s.replace('</head>',EDGE+'</head>',1)
    if s!=S0: open(R+'index.html','w',encoding='utf8').write(s)
    for f in PAGE.values():
        if not os.path.exists(R+f): continue
        a=s=open(R+f,encoding='utf8').read();s=re.sub(r'<!--(ad1|ad2|seo)-->.*?<!--/\1-->\n?','',s,flags=re.S).replace(ADN_T,'')
        h=[m.start() for m in re.finditer('<h2',s)];ft=s.rfind('<footer')
        if ft<0: print('footerなし',f);continue
        s=s[:ft]+(ad('top2','ad2')+'\n' if ADS_ON else '')+'<!--seo-->'+nav(f)+'<!--/seo-->\n'+s[ft:]
        i=h[1] if len(h)>1 else ft
        if ADS_ON: s=s[:i]+ad('top1','ad1')+'\n'+s[i:]
        s=s.replace('</h1>','</h1>'+ADN,1)
        if 'googletagmanager' not in s: s=s.replace('</head>',GA+'</head>',1)
        if 'top-edge.js' not in s: s=s.replace('</head>',EDGE+'</head>',1)
        for n in [n for n,u in PAGE.items() if u==f]: s=old_page(s,n)
        s=s.replace('ですです。','です。')
        if s!=a: open(R+f,'w',encoding='utf8').write(s)
dept();today();osechi();shun();pref();patch();shops_list()
print('かごくらべ',T,len(OF),'件')
