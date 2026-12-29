#!/usr/bin/env python3
"""スーパー激戦区の駅ランキング(/shoken/gekisen.html)の計算。1都3県・駅から1kmの世帯数÷大手チェーンの店の数。結果=tools/shoken_gekisen.json
使い方:python3 tools/calc_gekisen.py → python3 tools/gen_shoken_guides.py。毎日の更新では動かない"""
import os,statistics as T
os.chdir(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import json,glob,re,math,unicodedata,collections as C
nf=lambda s:re.sub(r'\s+',' ',unicodedata.normalize('NFKC',s or '')).strip()
# (表の名前, 店名の見分け方)
B=[('まいばすけっと','まいばすけっと|My ?Basket'),('業務スーパー','業務(用)?スーパー'),('ビッグ・エー',r'ビッグ[・\-]?(エー|A)|Big-?A'),('アコレ','アコレ|acolle'),('マルエツ','マルエツ|maruetsu|リンコス'),('ヤオコー','ヤオコー'),('カスミ',r'^(フードスクエア)?カスミ|フードスクエア'),('オーケー',r'オーケー|^OK'),('西友','西友|SEIYU|LIVIN|リヴィン'),('成城石井','成城石井'),('ベルクス','ベルクス|BeLX'),('ベルク','ベルク|クルベ'),('ドン・キホーテ',r'ドン[・.]?キホーテ|ドンキ|MEGAドン'),('ライフ',r'^(セントラルスクエア)?\s*ライフ|ビオラル'),('いなげや',r'いなげや|^ina21'),('サミット','サミット'),('コープ',r'^(ミニ|ユー)?コープ|^CO-?OP|コープみらい|ユーコープ'),('ジェーソン','ジェーソン'),('イオン',r'^イオン(?!バイク|シネマ|銀行|ペット|リカー)|^AEON'),('ザ・ビッグ','ザ・?ビッグ(?!エ)'),('ベイシア','ベイシア'),('コモディイイダ','コモディ|イイダ'),('オリンピック',r'オリンピック|Olympic|おりーぶ'),('東急ストア','東急ストア|プレッセ|フードステーション'),('イトーヨーカドー','イトーヨーカドー'),('ヨーク',r'^ヨーク|ヨークマート|ヨークフーズ|ヨークプライス'),('ロピア','ロピア'),('トライアル','トライアル|TRIAL'),('マミーマート',r'マミーマート|生鮮市場TOP|マミープラス'),('東武ストア','東武ストア'),('肉のハナマサ','ハナマサ'),('エコス・たいらや','エコス|たいらや|TAIRAYA|タイラヤ|マスダ'),('相鉄ローゼン','ローゼン'),('ワイズマート','ワイズマート'),('ダイエー','ダイエー|グルメシティ|foodium|フーディアム'),('オオゼキ','オオゼキ'),('食品館あおば','あおば'),('京急ストア','京急ストア|もとまちユニオン|ユニオン'),('京王ストア','京王ストア|キッチンコート'),('Odakyu OX',r'Odakyu ?OX|小田急OX'),('ピーコックストア','ピーコック'),('三徳','三徳|^santoku'),('スーパー三和','三和|フードワン|^sanwa'),('富士シティオ',r'シティオ|^FUJI\b|^Fuji\b|^フジ( |$)|^スーパーフジ|フジスーパー'),('オザム','オザム|バリュー青梅|Super OZAM'),('スーパーアルプス','アルプス|^ALPS'),('スーパーバリュー','スーパーバリュー'),('マックスバリュ','マックスバリュ'),('文化堂','文化堂'),('リブレ京成','リブレ'),('ロヂャース','ロヂャース|ロジャース'),('Aコープ',r'^Aコープ|^A-?COOP'),('せんどう','せんどう'),('クイーンズ伊勢丹','クイーンズ伊勢丹'),('紀ノ国屋','紀ノ国屋|KINOKUNIYA'),('ミスターマックス','ミスターマックス|MrMax'),('ダイレックス','ダイレックス'),('フードウェイ','フードウェイ'),('あまいけ','あまいけ'),('アタック','アタック'),('ランドローム','ランドローム'),('ナリタヤ','ナリタヤ'),('ジョイフーズ','ジョイフーズ|アバンセ'),('サンユーストアー','サンユー'),('マルマンストア','マルマン'),('ジャパンミート','ジャパンミート|卸売市場|パワーマート'),('たまや','^たまや'),('ビッグヨーサン','ヨーサン'),('赤札堂','赤札堂'),('コストコ','コストコ'),('そうてつ','そうてつ'),('リコス','^リコス'),('エイビイ','エイビイ'),('みらべる','みらべる'),('よしや','^よしや'),('おっ母さん','おっ母さん'),('おどや','おどや'),('とりせん','とりせん'),('フレッセイ','フレッセイ'),('タイヨー','^タイヨー|ビッグハウス'),('セイミヤ','セイミヤ'),('ヤマイチ','^ヤマイチ'),('マルフジ','マルフジ'),('ラコマート','ラコマート'),('タカヨシ','タカヨシ')]
P=[(n,re.compile(p,re.I)) for n,p in B]
def brand(s):
    s=nf(s)
    for n,p in P:
        if p.search(s):return n
import base64
PF=('東京都','神奈川県','埼玉県','千葉県')
box=lambda la,lo:34.85<la<36.32 and 138.7<lo<140.92
S=[]
for f in glob.glob('shoken/data/s/[0-9]*.json'):S+=[(brand(x[1]),nf(x[1]),x[2]/1e5,x[3]/1e5) for x in json.load(open(f)) if x[0]<2 and box(x[2]/1e5,x[3]/1e5)]
S=[x for x in S if x[0]]
def dist(a,b,c,d):return math.hypot((a-c)*110950,(b-d)*111320*math.cos(math.radians(a)))
G=C.defaultdict(list)
for x in S:G[x[0]].append(x)
MP={'スーパー三和・フードワン':'スーパー三和','フジ(富士シティオ)':'富士シティオ','ヨークマート・ヨークフーズ':'ヨーク','エコス・たいらや':'エコス・たいらや','マミーマート・生鮮市場TOP':'マミーマート','タイヨー・ビッグハウス':'タイヨー','ダイエー・グルメシティ':'ダイエー','イオン・イオンスタイル':'イオン','ジョイフーズ・アバンセ':'ジョイフーズ','スーパーベルクス':'ベルクス','ヨークベニマル':None,'マルト':None}
O=C.defaultdict(list)
for k,v in json.load(open('chirashi/data/shops.json')).items():
    b=MP.get(k,k)
    if not b:continue
    for r in v[2]:
        if len(r)>=4 and box(r[2]/1e4,r[3]/1e4):O[b].append((b,b+' '+r[1],r[2]/1e4,r[3]/1e4))
for k,v in json.load(open('tools/shoken_official.json')).items():
    b=brand(k)
    if b:O[b]+= [(b,nf(r[0]),r[2],r[3]) for r in v['s'] if box(r[2],r[3])]
# 店:地図側だけ。同じチェーンの重なりを除く
def dd(b):
    keep=[]
    for x in sorted(G[b],key=lambda x:-len(x[1])):
        if not any(dist(x[2],x[3],y[2],y[3])<(60 if b=='まいばすけっと' else 150) for y in keep):keep.append(x)
    return keep
grid=C.defaultdict(list)
def near(la,lo,r):
    a,b=int(la*100),int(lo*100);o=[]
    for i in range(a-2,a+3):
        for j in range(b-2,b+3):
            for x in grid[(i,j)]:
                d=dist(la,lo,x[2],x[3])
                if d<=r:o.append((round(d),x[1],x[0]))
    return sorted(o)
NF=13;ch={}
def load(m):
    if m in ch:return ch[m]
    try:d=json.load(open(f'shoken/data/m/{m}.json'))
    except FileNotFoundError:ch[m]={};return {}
    b=base64.b64decode(d['c']);p=0;k=-1;R={}
    def rd():
        nonlocal p
        v=s=0
        while 1:
            c=b[p];p+=1;v|=(c&127)<<s;s+=7
            if c<128:return v
    for i in range(d['n']):
        k+=rd();R[k]=[rd() for f in range(NF)]
    ch[m]=R;return R
def summ(la,lo,r):
    ky=110950;kx=111320*math.cos(math.radians(la));h=ky/480;w=kx/320;hd=math.hypot(h,w)/2;out=[0]*NF
    i0=math.floor((la-r/ky)*480);i1=math.floor((la+r/ky)*480);j0=math.floor((lo-100-r/kx)*320);j1=math.floor((lo-100+r/kx)*320)
    for I in range(i0,i1+1):
        for J in range(j0,j1+1):
            m='%02d%02d'%(I//320,J//320);v=load(m).get((I%320)*320+J%320)
            if not v:continue
            y=((I+.5)/480-la)*ky;x=((J+.5)/320+100-lo)*kx;d=math.hypot(x,y)
            if d>r+hd:continue
            f=1 if d<=r-hd else sum(math.hypot(x+((b+.5)/8-.5)*w,y+((a+.5)/8-.5)*h)<=r for a in range(8) for b in range(8))/64
            for q in range(NF):out[q]+=v[q]*f
    return out
ST=[s for s in json.load(open('tools/shoken_station_1km.json')) if s[1] in PF]
import bisect
# 公式の一覧がそろうチェーンは、公式の店と1対1で組にする。組にならず、店名もない(チェーン名だけの)登録は数えない
drop=[];SH=[];CN={}
for b in G:
    k=dd(b);o=O.get(b) or []
    if len(o)>=.7*len(k):
        P=sorted((dist(x[2],x[3],y[2],y[3]),i,j) for i,x in enumerate(k) for j,y in enumerate(o) if abs(x[2]-y[2])<.02 and abs(x[3]-y[3])<.02)
        ui={};uj=set()
        for d,i,j in P:
            if d<=1300 and i not in ui and j not in uj:ui[i]=o[j][1];uj.add(j)
        k2=[]
        for i,x in enumerate(k):
            bare=len(re.sub(r'\W','',x[1]))<=len(re.sub(r'\W','',b))+3 and not x[1].endswith('店')
            if i in ui:
                k2.append((x[0],ui[i] if bare else x[1],x[2],x[3]))
            elif bare:drop.append(x)
            else:k2.append(x)
        k=k2
    CN[b]=len(k)
    if len(k)>=10:SH+=k
# ウェブで確かめて数えないと決めた登録(チェーン・緯度経度の近く150m)。2026-12-29
NG=[('東急ストア','京急蒲田',160,'東急ストアの蒲田の店は蒲田駅側の1店だけ'),('オリンピック','瑞江',200,'公式の一覧にない')]
for b,st,m,_ in NG:
    s=next(s for s in ST if s[0]==st);SH=[x for x in SH if not(x[0]==b and dist(s[3],s[4],x[2],x[3])<m)]
grid.clear()
for x in SH:grid[(int(x[2]*100),int(x[3]*100))].append(x)
print('数えない登録',len(drop),C.Counter(x[0] for x in drop).most_common(12));print('店',len(SH),'チェーン',sum(v>=10 for v in CN.values()))
A=[]
for s in ST:
    if s[7]<10000:continue
    A.append((s,near(s[3],s[4],1000)))
F=[a for a in A if a[0][6]<=1.5*a[0][5]]
v8=[]
for s,n in F:
    n8=near(s[3],s[4],800);v8.append(sum(summ(s[3],s[4],800)[-4:])/max(1,len(n8)))
B8=sorted(v8);med=T.median(s[7]/max(1,len(n)) for s,n in F)
rows=[(s[7]/max(1,len(n)),s,n,bisect.bisect_left(B8,v)+1) for (s,n),v in zip(F,v8)]
rows.sort(key=lambda r:r[0])
def pick(L,k,g=1500,pref=None):
    o=[]
    for r in L:
        if pref and r[1][1]!=pref:continue
        if r[3]>len(F)*.1:continue
        if any(dist(r[1][3],r[1][4],q[1][3],q[1][4])<g for q in o):continue
        o.append(r)
        if len(o)==k:break
    return o
top=pick(rows,20)
print('駅',len(A),len(F),'中央',round(med),'店数中央',T.median(len(n) for s,n in F))
def ser(r):return {'s':r[1][:8],'n':len(r[2]),'m':sum(x[2]=='まいばすけっと' for x in r[2]),'r8':r[3],'l':[[x[0],x[1],x[2]] for x in r[2]]}
cnt=[]
for s,n in sorted(A,key=lambda a:-len(a[1])):
    if any(dist(s[3],s[4],q[0][3],q[0][4])<1500 for q in cnt):continue
    cnt.append((s,n))
    if len(cnt)==10:break
D={'t':'2026-12-26','med':round(med),'medn':T.median(len(n) for s,n in F),'nst':len(F),'nall':len(A),'shops':len(SH),'chains':sum(v>=10 for v in CN.values()),'top':[ser(r) for r in top],'cnt':[ser((0,s,n,0)) for s,n in cnt],'pref':{p:[ser(r) for r in pick(rows,3,1500,p)] for p in PF},'chain':[k for k,v in sorted(CN.items(),key=lambda x:-x[1]) if v>=10]}
json.dump(D,open('tools/shoken_gekisen.json','w'),ensure_ascii=False,separators=(',',':'))
for i,r in enumerate(top):print(i+1,r[1][0],r[1][2],r[1][7],len(r[2]),round(r[0]),'800m',r[3],'M',ser(r)['m'],'｜',C.Counter(x[2] for x in r[2]).most_common(40))
print([(c[0][0],len(c[1]),c[0][7]) for c in cnt]);print({p:[(x['s'][0],x['n'],round(x['s'][7]/x['n'])) for x in v] for p,v in D['pref'].items()})
