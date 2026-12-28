/* iPhoneのホーム画面から開いたとき、画面の上がぼやけるのを消す(2026-12-28)。
   iOS 26から、上の時計の帯の下に自動でぼかしがかかる。画面の一番上に「固定・横いっぱい・高さ11px以上・色つき」の部品があると、
   ぼかしの代わりにその色で帯が塗られる。この部品は透明(background-clip:text)で、さわっても反応しない。中身の位置は動かさない。
   注意:apple-mobile-web-app-status-bar-style の black-translucent は使わない(使うとぼかしが消えない)。
   帯の色=data-edge を付けた部品の背景色。なければページの背景色 */
(function(){
  if(window.navigator.standalone!==true||window.__topEdge)return;window.__topEdge=1;
  var d=document,e=d.createElement('div');e.id='top-edge';e.setAttribute('aria-hidden','true');
  e.style.cssText='position:fixed;top:0;left:0;right:0;height:12px;margin:0;padding:0;border:0;z-index:2147483647;pointer-events:none;-webkit-background-clip:text;background-clip:text';
  function bg(x){var c=x&&getComputedStyle(x).backgroundColor;return c&&c!=='transparent'&&!/,\s*0\)$/.test(c)?c:''}
  function paint(){e.style.backgroundColor=bg(d.querySelector('[data-edge]'))||bg(d.body)||bg(d.documentElement)||'#fff'}
  function add(){d.body.appendChild(e);paint();
    var m=window.matchMedia('(prefers-color-scheme:dark)');if(m.addEventListener)m.addEventListener('change',paint);
    var o=new MutationObserver(paint);o.observe(d.documentElement,{attributes:true});o.observe(d.body,{attributes:true});
    window.addEventListener('pageshow',paint)}
  if(d.body)add();else d.addEventListener('DOMContentLoaded',add);
})();
