#!/usr/bin/env python3
"""更新したページをIndexNow(Bingなどの検索エンジンが使う無料の仕組み)に知らせる。sitemap.xml の更新日がいちばん新しい日と、その前の日のページだけ送る。鍵は公開してよい文字列(サイトの持ち主の確認用)"""
import json,re,urllib.request,datetime
K='6b449f629814c8948b14fbf3031330ec'
s=open('sitemap.xml',encoding='utf8').read();r=re.findall(r'<loc>(.*?)</loc><lastmod>(.*?)</lastmod>',s);m=max(d for _,d in r);k=str(datetime.date.fromisoformat(m)-datetime.timedelta(1));u=[x for x,d in r if d>=k][:1000]  # サイトによって更新日が1日ずれるので、前の日の分も送る
q=urllib.request.Request('https://api.indexnow.org/indexnow',data=json.dumps({'host':'bizorder.jp','key':K,'keyLocation':f'https://bizorder.jp/{K}.txt','urlList':u}).encode(),headers={'Content-Type':'application/json; charset=utf-8'})
print(m,len(u),urllib.request.urlopen(q,timeout=30).status)
