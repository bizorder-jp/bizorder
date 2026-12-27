'use strict';
// リンクだけの店を、その店のチラシのページへつなぐ。app.js より先に読む(official・nz・cityOf・LNK・near は app.js のものを使う)
// data/shops.json は 2026-12-27 に各社の公式サイトの店舗一覧から作った。閉店・新店は店名が合わず、チェーンの一覧ページへ飛ぶ
let SHP = {}; const loadShops = () => fetch('data/shops.json').then(r => r.ok ? r.json() : {}).then(o => { SHP = o; }).catch(() => {});
// ---------- 店ごとのチラシのページ(data/shops.json:チェーン→[前,後,[[番号,店名]...]]) ----------
const SBR = /^(いなげや|ina21|bloomingbloomy|東急ストア|トウキュウストア|フードステーション|スーパー三和|アメリア三和|三和|sanwa|ベルク|フォルテ|ベスタ|とりせん|オリンピック|olympic|おりーぶ|ハイパーマーケット|ハイパーストア|肉ノハナマサ(?:plus)?|スーパーアルプス|alps|fuji|フジ|スーパーマーケット|富士シティオ|オオゼキ|京急ストア|文化堂|aコープ|エーコープ|jaファーマーズ|megaドン・?キホーテ|ドン・?キホーテ|uny|ザ・?ビッグ|マルト|マルマンストア|ビッグヨーサン|フードスクエア|food ?off|food ?square|フードオフ|ストッカー|blλnde|blande|ブランデ|カスミ|kasumi|ヨークベニマル|ライフ(?!ガーデン|ケーデン)|イトーヨーカドー|相鉄ローゼン|そうてつローゼン|エコス|たいらや|tairaya|タイラヤ|フレッシュパワー|マミーマート|マミープラス|生鮮市場top!?|ワイズマート|スーパーオザム|オザムバリュー|オザム|スーパーあまいけ|あまいけ|osc|ミスターマックス|mrmax|スーパーセンタートライアル|メガセンタートライアル|ディスカウントストアトライアル|ネバフッドマーケットトライアル|トライアルマート|トライアル|西友|trialsmart|trialgo|trial|smart|go|サミットストア|サミット|マルエツ|ベイシア|beisia|town|foodspark|フードセンター|ヨークマート|ヨークフーズ|ヨークプライス|[\s・;:,.\-])/;
const skey = n => { let s = nz(n).toLowerCase().replace(/\(.*?\)/g, '').replace(/sc/g, ''), t; while ((t = s.replace(SBR, '')) !== s && t) s = t; return s.replace(/店$/, ''); };
const sidx = {};
const flyerAt = (n, la, lo) => {
  const l = official(n); if (!l) return null; const T = SHP[l[0]]; if (!T) return { u: l[2], own: false, page: !/^(オーケー|サンユー)/.test(l[0]) }; // page=チェーンのリンク先がチラシのページそのもの
  const X = sidx[l[0]] || (sidx[l[0]] = (() => { const m = new Map(); for (const [i, s] of T[2]) { const k = skey(s); m.set(k, m.has(k) ? null : i); } return m; })());
  const k = skey(n), c = cityOf(la, lo), w = nz(c[1]).toLowerCase(), ar = [...new Set([w, ...w.split(/(?<=[市郡])/)].flatMap(x => [x, x.replace(/[市区町村]$/, '')]))].filter(x => x.length > 1);
  let i = k ? X.get(k) : null; if (i === undefined) for (const a of ar) { i = X.get(a + k); if (i !== undefined) break; if (k.startsWith(a) && k.length > a.length) { i = X.get(k.slice(a.length)); if (i !== undefined) break; } }
  return i ? { u: T[0] + i + T[1], own: true } : { u: l[2], own: false };
};
const flyerOf = q => q.fl || (q.fl = flyerAt(q.n, q.la, q.lo));
const flink = q => { const f = flyerOf(q); return `<a class="fl" href="${E(f.u)}" target="_blank" rel="noopener" aria-label="${E(q.n)}の${f.own || f.page ? 'チラシを開く' : '公式ページを開く'}">${f.own || f.page ? 'チラシ' : '公式へ'}</a>`; };
// 公式チラシのリンク一覧。近所にその会社の店があれば、いちばん近い店のチラシへ
function drawOfl() {
  const by = {}; if (S.home && S.mode === 'area') for (const q of [...near].sort((a, b) => a.d - b.d)) if (q.f && !by[q.f[0]] && flyerOf(q).own) by[q.f[0]] = q;
  $('ofl').innerHTML = LNK.map(l => { const y = D.chains.some(c => c.name === l[0]), q = !y && by[l[0]]; return `<a href="${E(q ? flyerOf(q).u : l[2])}" target="_blank" rel="noopener"><b>${E(l[0])}</b><span>${E(q ? q.n + 'のチラシへ' : l[3] || '公式チラシへ')}</span><em class="${y ? 'y' : ''}">${y ? '価格も比べられる' : 'リンクだけ'}</em></a>`; }).join('');
}
