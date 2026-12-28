#!/usr/bin/env python3
"""広告・本の紹介リンクの点検。使い方(リポジトリ直下): python3 tools/check_ads.py [--open]
1. 使えない広告会社のリンク(STOPPED)が残っていたら失敗(終了コード1)
2. 台帳(OK_A8)にない A8 の広告コードがあれば失敗。提携の承認を確かめてから台帳に足す
3. --open のとき、楽天の本・商品のリンクを実際に開き、404・410 なら失敗。混雑や接続拒否は「確認できず」と出すだけ
A8 のリンクは開かない(機械で押すと、広告のクリック数に数えられてしまうため)。提携の状態は A8 の管理画面とメールで見る。"""
import os,re,sys,html,time,urllib.request,urllib.error,urllib.parse,collections
R=os.path.dirname(os.path.dirname(os.path.abspath(__file__)));os.chdir(R)
# 使えない広告会社。もう一度使えるようになったら、リンクが開くことを確かめてから外す
STOPPED={'moshimo.com':'もしも(今は使っていない)'}
OK_A8=set('''4BIK89+42GNLE+4PCE+5YJRM 4BIK89+4J4SJ6+4PCE+NTJWY 4BIK89+4MPE5U+3CJQ+5YJRM 4BIK89+4MPE5U+3CJQ+64RJ6 4BIK89+4UG10Y+408S+60OXE 4BIK89+555TWY+5J4W+5YZ76 4BIMKT+DW44XE+2QEI+691UQ 4BIMKT+DWPKJ6+3AQG+TVJ4Y 4BIPQ5+79YQYA+1WP2+15QHIA 4BIV7W+5B45YQ+13X8+5ZU2A 4BIV7W+5B45YQ+13X8+609HU 4BIV7W+5CWGS2+5ZNW+5YJRM 4BIZX9+6KD696+5TB0+5YJRM '''.split())
# 楽天アフィリエイトの番号(楽天ブックス・楽天市場の検索)。リンクは楽天の画面で作った物だけを使う
OK_RAKUTEN=('5b9b1bd2.50a70629.5b9b1bd3.1ebcd223', '0ab5a7ab.83f95256.0ab5a7ac.fac02080')
bad=[];link=collections.defaultdict(set)
for r,ds,fs in os.walk('.'):
    ds[:]=[d for d in ds if d not in('.git','.github','feeds')]
    for f in fs:
        p=os.path.join(r,f)[2:]
        if not f.endswith(('.html','.json','.js','.py')) or p=='tools/check_ads.py':continue
        s=html.unescape(open(p,encoding='utf8',errors='ignore').read())
        for h,why in STOPPED.items():
            if re.search(r'https?://[\w.\-]*'+re.escape(h),s):bad.append(f'{p}: 使えない広告リンク {why}')
        for c in re.findall(r'px\.a8\.net/svt/ejp\?a8mat=([\w+]+)',s):
            if c not in OK_A8:bad.append(f'{p}: 台帳にないA8の広告 {c}')
        for u in re.findall(r'https://(?:books|search)\.rakuten\.co\.jp/search[^"\'<>\s\\]+',s):
            if not u.endswith('='):link[u].add(p)
        # 提携リンクは押さず、行き先のページだけを取り出して開く
        for a,u in re.findall(r'https://hb\.afl\.rakuten\.co\.jp/hgc/([\w.]+)/\?pc=([^&"<>\s\\]+)',s):
            if a not in OK_RAKUTEN:bad.append(f'{p}: 台帳にない楽天の番号 {a}')
            link[urllib.parse.unquote(u)].add(p)
if '--open' in sys.argv:
    for u,ps in sorted(link.items()):
        try:
            q=urllib.request.Request(u,headers={'User-Agent':'Mozilla/5.0 (link check; bizorder.jp)'})
            with urllib.request.urlopen(q,timeout=20) as x:x.read(1)
        except urllib.error.HTTPError as e:
            if e.code in(404,410):bad.append(f'{sorted(ps)[0]} ほか{len(ps)-1}件: 開けない({e.code}) {u}')
            else:print('確認できず',e.code,u)
        except Exception as e:print('確認できず',type(e).__name__,u)
        time.sleep(1)
print(f'楽天のリンク {len(link)}種類 / 問題 {len(bad)}件')
for b in bad[:50]:print('NG',b)
sys.exit(1 if bad else 0)
