'use strict';
// リンクだけの店を、その店のチラシのページへつなぐ。app.js より先に読む(official・nz・cityOf・LNK・near は app.js のものを使う)
// data/shops.json は 2026-12-27 に各社の公式サイトの店舗一覧から作った。閉店・新店は店名が合わず、チェーンの一覧ページへ飛ぶ
let SHP = {}; const loadShops = () => fetch('data/shops.json?v=7').then(r => r.ok ? r.json() : {}).then(o => { SHP = o; }).catch(() => {});
// ---------- 店ごとのチラシのページ(data/shops.json:チェーン→[前,後,[[番号,店名,緯度,経度]...]]) ----------
const SBR = /^(いばらきコープ|とちぎコープ|コープぐんま|ミニコープ|ユーコープ|コープ|成城石井|ジョイフーズ|アバンセ|スーパーベルクス|ベルクス|マックスバリュ|エクスプレス|三徳|santoku|ダイレックス|大丸ピーコック|ピーコックストア|スーパーせんどう|せんどう|ランドローム|フードマーケット|セイミヤ|ジャパンミート|生鮮館|スーパーオータニ|オータニ|たまや|ラコマート|ダイユー|フードウェイ|マルフジ|アタック|明治屋|セイブ|業務スーパー|サンユーストアー?|サンユー|赤札堂|スーパーバリュー|ロピア|ビッグ・?エー|big-?a|コモディ・?イイダ|東武ストア|食品館あおば|タイヨー|ビッグハウス|リブレ京成|ロ[ヂジ]ャースマート|ロ[ヂジ]ャース|ナリタヤ食彩館|ナリタヤ|京王ストア|キッチンコート|イオンフードスタイル|フードスタイル|foodium|food ?style|ダイエー|グルメシティ|ツルヤ|イオンスタイル|イオン(?!モール|タウン)|style|いなげや|ina21|bloomingbloomy|東急ストア|トウキュウストア|フードステーション|スーパー三和|アメリア三和|三和|sanwa|ベルク|フォルテ|ベスタ|とりせん|オリンピック|olympic|おりーぶ|ハイパーマーケット|ハイパーストア|肉ノハナマサ(?:plus)?|スーパーアルプス|alps|fuji|フジ|スーパーマーケット|富士シティオ|オオゼキ|京急ストア|文化堂|aコープ|エーコープ|jaファーマーズ|megaドン・?キホーテ|ドン・?キホーテ|uny|ザ・?ビッグ|マルト|マルマンストア|ビッグヨーサン|フードスクエア|food ?off|food ?square|フードオフ|ストッカー|blλnde|blande|ブランデ|カスミ|kasumi|ヨークベニマル|ライフ(?!ガーデン|ケーデン)|イトーヨーカドー|相鉄ローゼン|そうてつローゼン|エコス|たいらや|tairaya|タイラヤ|フレッシュパワー|マミーマート|マミープラス|生鮮市場top!?|ワイズマート|スーパーオザム|オザムバリュー|オザム|スーパーあまいけ|あまいけ|osc|ミスターマックス|mrmax|スーパーセンタートライアル|メガセンタートライアル|ディスカウントストアトライアル|ネバフッドマーケットトライアル|トライアルマート|トライアル|西友|trialsmart|trialgo|trial|smart|go|サミットストア|サミット|マルエツ|ベイシア|beisia|town|foodspark|フードセンター|ヨークマート|ヨークフーズ|ヨークプライス|[\s・;:,.\-])/;
const skey = n => { let s = nz(n).toLowerCase().replace(/\(.*?\)/g, '').replace(/sc/g, ''), t; while ((t = s.replace(SBR, '')) !== s && t) s = t; return s.replace(/店$/, ''); };
const sidx = {};
// 会社のリンク先がチラシのページそのもの(店を選ばなくてよい)の会社。業務スーパーの月間特売は南関東(埼玉・千葉・東京・神奈川)だけ
// チラシを出していない会社・地域は、その店の公式ページへ(業務スーパーの茨城・栃木・群馬とサンユー)
const isInfo = n => /^(業務スーパー|サンユー)/.test(n);
const isPage = (n, la, lo) => /^(業務スーパー)/.test(n) ? +cityOf(la, lo)[0].slice(0, 2) > 10 : /^(西友|フレッセイ|ヤオハン|Odakyu|ジェーソン|パレッテ)/.test(n);
// 店名で決まらない店は、同じ会社のいちばん近い店のチラシへ(会社の店舗一覧へは飛ばさない。12/27 運営指示)。sure=その店自身とみてよい近さ
const byPos = (T, la, lo, lim) => { let a = null, b = null; for (const s of T[2]) { if (!s[2]) continue; const d = Math.hypot((s[2] / 1e4 - la) * 110950, (s[3] / 1e4 - lo) * 90500); if (!a || d < a[0]) { b = a; a = [d, s]; } else if (!b || d < b[0]) b = [d, s]; } return a && { s: a[1], sure: (a[0] < lim || lim > 1000 && a[0] < 2500 && (!b || b[0] > a[0] * 4)) && (!b || b[0] > Math.max(a[0] * 2, 500)) }; };
const flyerAt = (n, la, lo) => {
  const l = official(n); if (!l) return null; const T = SHP[l[0]], u = l[2], no = { u, own: false, page: isPage(l[0], la, lo) }; if (!T || no.page && isInfo(l[0])) return no;
  const X = sidx[l[0]] || (sidx[l[0]] = (() => { const m = new Map(); for (const s of T[2]) { const k = skey(s[1]); m.set(k, m.has(k) ? null : s); } return m; })());
  const k = skey(n), c = cityOf(la, lo), w = nz(c[1]).toLowerCase(), ar = [...new Set([w, ...w.split(/(?<=[市郡])/)].flatMap(x => [x, x.replace(/[市区町村]$/, '')]))].filter(x => x.length > 1);
  let i = k ? X.get(k) : null; if (i === undefined) for (const a of ar) { i = X.get(a + k); if (i !== undefined) break; if (k.startsWith(a) && k.length > a.length) { i = X.get(k.slice(a.length)); if (i !== undefined) break; } }
  const g = i ? null : byPos(T, la, lo, /店/.test(n) ? 500 : 1200); if (g) i = g.s;
  return i ? { u: T[0] + i[0] + T[1], own: true, s: g ? i[1] : '', near: !!g && !g.sure, info: isInfo(l[0]) } : no; // s=近さで決めた店の名前(画面に出す)。near=その店とは言いきれず、近くの同じ会社の店のチラシ
};
const flyerOf = q => q.fl || (q.fl = flyerAt(q.n, q.la, q.lo));
const bname = (c, s) => s.startsWith(c.slice(0, 3)) || c === 'コープ' ? s : c.split('・')[0].replace(/\(.*/, '').replace(/^(ビッグ|ザ|ドン)$/, () => c.split('(')[0]) + ' ' + s;
const sname = q => { const s = flyerOf(q).s; return s ? bname((q.f || official(q.n))[0], s) : q.n; };
const flink = q => { const f = flyerOf(q); return `<a class="fl" href="${E(f.u)}" target="_blank" rel="noopener" aria-label="${E(sname(q))}の${f.info ? 'ページを開く' : f.own || f.page ? 'チラシを開く' : '公式ページを開く'}">${f.info ? '店のページ' : f.own || f.page ? 'チラシ' : '公式へ'}</a>`; };
// 価格はあるがリンクを置けない会社(ヤオコー)は、サイトの中の価格ページへ
const INP = { 'ヤオコー': 'yaoko.html' }, INL = () => D.chains.filter(c => !c.my && !c.page && INP[c.name]);
// リンクのない会社は名前だけ出す(事前の許可が要る会社と、公式のチラシが見つからない会社。12/27 運営OK)
const NOL = () => CHN.map(c => c[0]).filter((n, i, a) => !official(n) && !LNK.some(l => l[0] === n) && n !== 'スーパーオオゼキ' && a.indexOf(n) === i);
// 全チェーンの一覧。価格のある会社が先。近所にその会社の店があれば、いちばん近い店のチラシへ
function drawOfl() {
  const by = {}; if (S.home && S.mode === 'area') for (const q of [...near].sort((a, b) => a.d - b.d)) if (q.f && !by[q.f[0]] && flyerOf(q).own) by[q.f[0]] = q;
  $('ofl').innerHTML = INL().map(c => `<a href="${INP[c.name]}"><b>${E(c.name)}</b><span>特売価格の一覧へ</span><em class="y">価格を比べられる</em></a>`).join('') + [...LNK].sort((a, b) => D.chains.some(c => c.name === b[0]) - D.chains.some(c => c.name === a[0])).map(l => { const y = D.chains.some(c => c.name === l[0]), q = by[l[0]], T = !q && !(isInfo(l[0]) && isPage(l[0], S.lat, S.lon)) && SHP[l[0]], g = T && byPos(T, ...(S.home && S.mode === 'area' ? [S.lat, S.lon] : [35.6813, 139.7668]), 0); // 近所に店がない会社は、いちばん近い店(場所がないときは東京駅から)
    return `<a href="${E(q ? flyerOf(q).u : g ? T[0] + g.s[0] + T[1] : l[2])}" target="_blank" rel="noopener"><b>${E(l[0])}</b><span>${E(q ? sname(q) + (flyerOf(q).info ? 'のページへ' : 'のチラシへ') : g ? bname(l[0], g.s[1]) + (isInfo(l[0]) ? 'のページへ' : 'のチラシへ') : l[3] || (isPage(l[0], S.lat, S.lon) ? '公式チラシへ' : '公式ページへ'))}</span><em class="${y ? 'y' : ''}">${y ? part(D.chains.find(c => c.name === l[0])) ? 'おすすめ商品の価格だけ' : '価格も比べられる' : '価格は公式チラシで'}</em></a>`; }).join('') + NOL().filter(n => !INL().some(c => c.name === n)).map(n => `<div class="nol"><b>${E(n)}</b><em>価格・リンクはまだありません</em></div>`).join('');
}
