"""E-ticaret temalarının mağaza betiği: vitrin ızgarası, ürün listesi (filtre, sıralama, arama), ürün detayı,
sepet (kupon, ücretsiz kargo eşiği), adım adım ödeme ve favoriler. Tek sayfada hash yönlendirmesiyle çalışır:
#urunler, #urunler/<kategori>, #ara/<sözcük>, #urun/<id>, #sepet, #odeme, #favoriler.

Veri: window.__SHOP satırları [kod, ad, marka, kategori, fiyat, stok(2/1/0), resim, adres, id, eski fiyat, seçenekli]
ve window.__ESX (örnek ürün ayrıntıları, kargo ve kupon ayarı). Yayındaki sitede (window.__OKLIVE) satırlar firmanın
gerçek ürünleridir: ürün sayfası /magaza/urun/<adres>, sepet ve ödeme /magaza adımlarıdır.
Tema vitrininde sipariş gönderilmez. Mağazası kapalı yayındaki sitede örnek ürünler gösterilmez ([data-shop] gizlenir)."""

JS = r"""(function(){'use strict';
var W=window,doc=document,D=W.__SHOP||[],X=W.__ESX||{},LIVE=!!W.__OKLIVE,PH=X.p||{};
var DEMO=!LIVE&&(/^\/tema-onizleme\//.test(location.pathname)||/githack|localhost|127\.0\.0\.1/.test(location.hostname)||location.protocol==='file:'),SHOPOK=LIVE||DEMO;
function $(s,r){return(r||doc).querySelector(s)}function $$(s,r){return[].slice.call((r||doc).querySelectorAll(s))}
function esc(s){return String(s==null?'':s).replace(/[&<>"']/g,function(c){return{'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;',"'":'&#39;'}[c]})}
function tl(n){n=Math.round((+n||0)*100)/100;return n.toLocaleString('tr-TR',{minimumFractionDigits:n%1?2:0,maximumFractionDigits:2})+' TL'}
function slug(s){return String(s||'').toLocaleLowerCase('tr').replace(/ı/g,'i').replace(/ğ/g,'g').replace(/ü/g,'u').replace(/ş/g,'s').replace(/ö/g,'o').replace(/ç/g,'c').replace(/[^a-z0-9]+/g,'-').replace(/^-|-$/g,'')}
var IC={heart:'<svg viewBox="0 0 24 24"><path d="M12 20s-7-4.4-7-10a4 4 0 0 1 7-2.6A4 4 0 0 1 19 10c0 5.6-7 10-7 10z"/></svg>',
bag:'<svg viewBox="0 0 24 24"><path d="M5 8h14l-1 12H6L5 8z"/><path d="M9 8V6a3 3 0 0 1 6 0v2"/></svg>',
truck:'<svg viewBox="0 0 24 24"><path d="M3 6h11v10H3zM14 10h4l3 3v3h-7z"/><circle cx="7" cy="18" r="1.6"/><circle cx="17" cy="18" r="1.6"/></svg>',
ret:'<svg viewBox="0 0 24 24"><path d="M4 9h11a5 5 0 0 1 0 10H8"/><path d="M8 5 4 9l4 4"/></svg>',
lock:'<svg viewBox="0 0 24 24"><rect x="5" y="10" width="14" height="10" rx="2"/><path d="M8 10V7a4 4 0 0 1 8 0v3"/></svg>',
x:'<svg viewBox="0 0 24 24"><path d="M6 6l12 12M18 6 6 18"/></svg>',
trash:'<svg viewBox="0 0 24 24"><path d="M5 7h14M10 7V5h4v2M7 7l1 13h8l1-13"/></svg>',
flt:'<svg viewBox="0 0 24 24"><path d="M4 6h16M7 12h10M10 18h4"/></svg>',
ok:'<svg viewBox="0 0 24 24"><path d="m5 12 5 5 9-10"/></svg>',
tag:'<svg viewBox="0 0 24 24"><path d="M3 12V4h8l10 10-8 8z"/><circle cx="7.5" cy="8.5" r="1.4"/></svg>'};
var L=D.map(function(r,i){var x=PH[r[8]]||{};return{i:i,k:r[0]||'',n:r[1]||'',b:r[2]||'',c:r[3]||'Diğer',cs:slug(r[3]||'Diğer'),f:+r[4]||0,s:r[5]==null?2:+r[5],im:r[6]||'',sl:r[7]||'',id:String(r[8]),old:+r[9]||0,v:!!r[10]||!!(x.o&&x.o.length),x:x,et:r[11]||null}});
function byId(id){for(var i=0;i<L.length;i++)if(L[i].id===String(id))return L[i];return null}
function img(p,w){var u=p.im||'';return u.indexOf('images.pexels.com')>-1?u.replace(/([?&])w=\d+/,'$1w='+(w||600)):u}
function disc(p){return p.old>p.f?Math.round((1-p.f/p.old)*100):0}
function stars(r){var s='';for(var i=1;i<=5;i++)s+='<i class="'+(r>=i-.25?'on':(r>=i-.75?'hf':''))+'"></i>';return'<span class="sr" aria-label="5 üzerinden '+String(r).replace('.',',')+' puan">'+s+'</span>'}
function purl(p){return LIVE&&p.sl?'/magaza/urun/'+encodeURIComponent(p.sl):'#urun/'+p.id}
var ST;try{ST=W.localStorage;ST.setItem('es-t','1')}catch(e){ST=null}
var MEM={};function get(k,d){try{var v=ST?JSON.parse(ST.getItem(k)):MEM[k];return v==null?d:v}catch(e){return d}}
function put(k,v){if(ST){try{ST.setItem(k,JSON.stringify(v))}catch(e){}}else MEM[k]=v}
var KEY=X.key||'es',CK='es-cart-'+KEY,FK='es-fav-'+KEY,RK='es-rec-'+KEY,CPK='es-cp-'+KEY;
var FREE=+X.free||0,FEE=+X.fee||0,FAST=+X.fast||0,COD=+X.cod||0;
function cart(){return get(CK,[]).filter(function(x){return byId(x.id)})}
function setCart(c){put(CK,c);badge()}
function liveCart(){return get('okcart-live',[])}
function count(){return(LIVE?liveCart():cart()).reduce(function(a,x){return a+(+x.q||0)},0)}
function badge(){var n=count();$$('[data-cc]').forEach(function(e){e.textContent=n;e.classList.toggle('on',n>0)})}
function favs(){return get(FK,[])}
function isFav(id){return favs().indexOf(String(id))>-1}
function toggleFav(id){id=String(id);var f=favs(),i=f.indexOf(id);if(i>-1)f.splice(i,1);else f.push(id);put(FK,f);
 $$('[data-fav="'+id+'"]').forEach(function(b){b.classList.toggle('on',i<0);b.setAttribute('aria-pressed',String(i<0))});toast(i<0?'Favorilere eklendi':'Favorilerden çıkarıldı',i<0?['#favoriler','Favoriler']:null)}
function toast(t,link){var d=$('#es-toast');if(!d){d=doc.createElement('div');d.id='es-toast';d.setAttribute('role','status');doc.body.appendChild(d)}
 d.innerHTML='<span>'+esc(t)+'</span>'+(link?'<a href="'+link[0]+'">'+esc(link[1])+'</a>':'');d.className='on';clearTimeout(d._t);d._t=setTimeout(function(){d.className=''},3400)}
function add(p,q,vk,vl){q=q||1;
 if(LIVE){if(p.v&&p.sl){location.href='/magaza/urun/'+encodeURIComponent(p.sl);return}
  var lc=liveCart(),f=lc.filter(function(x){return x.id===p.id&&!x.v})[0];if(f)f.q=Math.min(20,f.q+q);else lc.push({id:p.id,name:p.n,price:p.f,img:p.im,q:q,v:'',vl:'',cz:{},zk:'{}'});
  put('okcart-live',lc);badge();toast('Sepete eklendi',['/magaza#sepet','Sepete git']);return}
 var c=cart(),key=p.id+'|'+(vk||''),g=c.filter(function(x){return x.key===key})[0];if(g)g.q=Math.min(20,g.q+q);else c.push({key:key,id:p.id,q:q,vl:vl||''});
 setCart(c);toast(p.n+' sepete eklendi',['#sepet','Sepete git'])}
function card(p){var d=disc(p),f=isFav(p.id),tg='';
 if(p.s===0)tg='<b class="bd bd-o">Tükendi</b>';else if(p.et&&p.et.length)tg='<span style="position:absolute;left:10px;top:10px;display:flex;flex-direction:column;gap:4px;align-items:flex-start">'+p.et.map(function(e){return '<b class="bd" style="position:static;background:'+esc(e[1])+';color:#fff">'+esc(e[0])+'</b>'}).join('')+'</span>';else if(d)tg='<b class="bd bd-s">%'+d+' indirim</b>';else if(p.x.t)tg='<b class="bd">'+esc(p.x.t)+'</b>';
 return'<article class="pc'+(p.s===0?' so':'')+'"><a class="pi" href="'+purl(p)+'" tabindex="-1" aria-hidden="true"><img src="'+esc(img(p,640))+'" alt="" loading="lazy" style="object-position:'+(p.x.pos||'50% 50%')+'">'+tg+'</a>'
 +'<button type="button" class="fv'+(f?' on':'')+'" data-fav="'+p.id+'" aria-label="'+esc(p.n)+' favorilere ekle" aria-pressed="'+f+'">'+IC.heart+'</button>'
 +'<div class="pb"><small class="pk">'+esc(p.b||p.c)+'</small><h3><a href="'+purl(p)+'">'+esc(p.n)+'</a></h3>'+(p.x.r?'<div class="prt">'+stars(p.x.r)+'<small>'+p.x.rc+'</small></div>':'')
 +'<div class="pp"><b>'+tl(p.f)+'</b>'+(p.old>p.f?'<s>'+tl(p.old)+'</s>':'')+'</div>'
 +(p.s===0?'<span class="qa qa-o">Stokta yok</span>':'<button type="button" class="qa" data-add="'+p.id+'">'+(p.v?'Seçenekleri gör':IC.bag+'<span>Sepete ekle</span>')+'</button>')+'</div></article>'}
function cats(){var m={},o=[];L.forEach(function(p){if(!m[p.cs]){m[p.cs]={s:p.cs,l:p.c,n:0,p:p};o.push(m[p.cs])}m[p.cs].n++});return o}
/* ---- ana sayfa vitrini ---- */
function homeGrid(){var g=$('#pg');if(!g)return;var tab=(($('[data-tab].on')||{}).getAttribute||function(){return'one'}).call($('[data-tab].on')||{},'data-tab')||'one',a=L.slice();
 if(tab==='yeni')a=L.filter(function(p){return/yeni/i.test(p.x.t||'')}).concat(L.slice().reverse()).filter(function(p,i,s){return s.indexOf(p)===i});
 else if(tab==='ind')a=L.filter(function(p){return disc(p)>0});
 else a=L.filter(function(p){return p.x.f}).concat(L).filter(function(p,i,s){return s.indexOf(p)===i});
 g.innerHTML=a.length?a.slice(0,+(g.getAttribute('data-n')||8)).map(card).join(''):'<p class="em">Ürünlerimiz çok yakında burada.</p>';
 var ib=$('[data-tab="ind"]');if(ib&&!L.some(function(p){return disc(p)>0}))ib.hidden=true}
/* ---- görünüm kutusu ---- */
var VIEW=null,KEEP=['Menü','Mobil menü','Alt bilgi','Mobil bar','Duyuru çubuğu'];
function box(){if(VIEW&&doc.body.contains(VIEW))return VIEW;VIEW=doc.createElement('main');VIEW.id='es-view';VIEW.className='es-view';VIEW.hidden=true;
 var ft=$('.ed[data-nm="Alt bilgi"]')||$('footer');if(ft&&ft.parentNode)ft.parentNode.insertBefore(VIEW,ft);else doc.body.appendChild(VIEW);return VIEW}
function home(on){$$('.ed').forEach(function(e){var n=e.getAttribute('data-nm')||'';if(KEEP.indexOf(n)>-1)return;e.classList.toggle('es-hid',!on)})}
function show(html,title){home(false);var v=box();v.hidden=false;v.innerHTML=html;doc.body.classList.add('es-r');doc.body.classList.remove('mo','so');W.scrollTo(0,0);
 if(title)doc.title=title+' · '+(X.brand||'');var h=v.querySelector('h1');if(h){h.setAttribute('tabindex','-1');try{h.focus({preventScroll:true})}catch(e){}}}
var T0=doc.title;
function crumb(a){return'<nav class="w cr" aria-label="Konum"><a href="'+(X.home||'#')+'">Ana sayfa</a>'+a.map(function(x){return'<span>/</span>'+(x[1]?'<a href="'+x[1]+'">'+esc(x[0])+'</a>':'<b>'+esc(x[0])+'</b>')}).join('')+'</nav>'}
/* ---- ürün listesi ---- */
var F={c:[],min:'',max:'',st:false,ind:false,so:'',q:''};
function filt(){var q=slug(F.q);return L.filter(function(p){if(F.c.length&&F.c.indexOf(p.cs)<0)return false;if(F.min!==''&&p.f<+F.min)return false;if(F.max!==''&&p.f>+F.max)return false;
 if(F.st&&p.s===0)return false;if(F.ind&&!disc(p))return false;if(q&&slug(p.n+' '+p.c+' '+p.b+' '+p.k).indexOf(q)<0)return false;return true}).sort(function(a,b){
 return F.so==='pa'?a.f-b.f:F.so==='pd'?b.f-a.f:F.so==='ind'?disc(b)-disc(a):F.so==='rt'?(b.x.r||0)-(a.x.r||0):(b.s>0)-(a.s>0)||a.i-b.i})}
function listView(cs,q){F.c=cs?[cs]:[];F.q=q||'';var C=cats(),cur=cs&&C.filter(function(c){return c.s===cs})[0],t=q?'“'+q+'” için sonuçlar':(cur?cur.l:'Tüm ürünler');
 var mx=Math.max.apply(null,L.map(function(p){return p.f}).concat([0])),steps=[],b=[.25,.5,1];b.forEach(function(k){var v=Math.ceil(mx*k/100)*100;if(steps.indexOf(v)<0)steps.push(v)});
 var h=crumb(cur||q?[['Ürünler','#urunler'],[t]]:[['Ürünler']])+'<div class="w lv"><aside class="flt" id="es-flt" aria-label="Filtreler"><div class="fh"><b>Filtrele</b><button type="button" class="ib" data-fx aria-label="Filtreleri kapat">'+IC.x+'</button></div>'
 +'<div class="fg"><h4>Kategori</h4>'+C.map(function(c){return'<label class="ck"><input type="checkbox" data-fc="'+c.s+'"'+(F.c.indexOf(c.s)>-1?' checked':'')+'><span>'+esc(c.l)+'</span><small>'+c.n+'</small></label>'}).join('')+'</div>'
 +'<div class="fg"><h4>Fiyat</h4><div class="fp"><input type="number" inputmode="numeric" min="0" placeholder="En az" data-fmin aria-label="En az fiyat" value="'+esc(F.min)+'"><span>–</span><input type="number" inputmode="numeric" min="0" placeholder="En çok" data-fmax aria-label="En çok fiyat" value="'+esc(F.max)+'"></div>'
 +'<div class="fq">'+steps.map(function(v,i){return'<button type="button" data-fr="'+(i?steps[i-1]:0)+'-'+v+'">'+(i?tl(steps[i-1]).replace(' TL','')+' – ':'')+tl(v)+(i?'':' altı')+'</button>'}).join('')+'</div></div>'
 +'<div class="fg"><h4>Durum</h4><label class="ck"><input type="checkbox" data-fst'+(F.st?' checked':'')+'><span>Yalnız stoktakiler</span></label><label class="ck"><input type="checkbox" data-find'+(F.ind?' checked':'')+'><span>İndirimdekiler</span></label></div>'
 +'<button type="button" class="btn fgo" data-fx>Sonuçları gör</button></aside><div class="lr"><div class="lt"><div><h1>'+esc(t)+'</h1><small data-lc></small></div><div class="lc">'
 +'<button type="button" class="btn-o fbtn" data-fo>'+IC.flt+'Filtrele</button><label class="so"><span>Sırala</span><select data-so><option value="">Önerilen</option><option value="pa">Fiyat: düşükten yükseğe</option><option value="pd">Fiyat: yüksekten düşüğe</option><option value="ind">En çok indirim</option><option value="rt">En çok beğenilen</option></select></label></div></div>'
 +'<div class="chp" data-chp></div><div class="pg pg-l" data-lg></div></div></div>';
 show(h,t);$('[data-so]').value=F.so;listRun()}
function listRun(){var a=filt(),g=$('[data-lg]');if(!g)return;$('[data-lc]').textContent=a.length+' ürün';
 g.innerHTML=a.length?a.map(card).join(''):'<div class="em"><b>Bu seçimle eşleşen ürün yok.</b><p>Filtreleri azaltmayı deneyin.</p><button type="button" class="btn-o" data-fclr>Filtreleri temizle</button></div>';
 var ch=[];F.c.forEach(function(s){var c=cats().filter(function(x){return x.s===s})[0];if(c)ch.push(['c:'+s,c.l])});if(F.min!==''||F.max!=='')ch.push(['p',(F.min||0)+' – '+(F.max||'∞')+' TL']);
 if(F.st)ch.push(['st','Stoktakiler']);if(F.ind)ch.push(['ind','İndirimdekiler']);if(F.q)ch.push(['q','“'+F.q+'”']);
 $('[data-chp]').innerHTML=ch.map(function(c){return'<button type="button" data-chx="'+c[0]+'">'+esc(c[1])+IC.x+'</button>'}).join('')+(ch.length>1?'<button type="button" class="cl" data-fclr>Tümünü temizle</button>':'');
 var fb=$('[data-fo]');if(fb)fb.setAttribute('data-n',ch.length||'')}
/* ---- ürün detayı ---- */
function ship(){var d=new Date(),h=d.getHours(),add=h<16?1:2,a=[],M=['Ocak','Şubat','Mart','Nisan','Mayıs','Haziran','Temmuz','Ağustos','Eylül','Ekim','Kasım','Aralık'],G=['Paz','Pzt','Sal','Çar','Per','Cum','Cmt'];
 while(a.length<2){d=new Date(d.getTime()+864e5);if(d.getDay()===0)continue;add--;if(add<=0)a.push(d)}
 return{today:h<16&&new Date().getDay()!==0,s:a.map(function(x){return G[x.getDay()]+', '+x.getDate()+' '+M[x.getMonth()]}).join(' – ')}}
function revs(p){var R=X.rv||[],n=+p.id||p.n.length,o=[];for(var i=0;i<Math.min(3,R.length);i++)o.push(R[(n*3+i*5)%R.length]);return o}
function detail(p){var x=p.x,d=disc(p),O=x.o||[],sh=ship(),G=x.g&&x.g.length?x.g:[p.im],pos=[x.pos||'50% 50%','30% 35%','70% 65%'],zm=[1,1.35,1.6],th=[];
 var rc=get(RK,[]).filter(function(i){return i!==p.id});rc.unshift(p.id);put(RK,rc.slice(0,12));
 if(G.length>1)G.forEach(function(u,i){th.push({u:u,p:i?'50% 50%':pos[0],z:1})});else th.push({u:p.im,p:pos[0],z:1});
 var sp=(x.sp||[]).concat(p.k?[['Ürün kodu',p.k]]:[]),R=revs(p);
 var h=crumb([[p.c,'#urunler/'+p.cs],[p.n]])+'<section class="w pd" data-pid="'+p.id+'"><div class="gal'+(th.length>1?'':' g1')+'"><div class="gm"><img id="es-gm" src="'+esc(img(p,1100))+'" alt="'+esc(p.n)+'" style="object-position:'+th[0].p+'">'+(d?'<b class="bd bd-s">%'+d+' indirim</b>':'')+'</div>'
 +(th.length<2?'</div>':'<div class="gt" role="list">'+th.map(function(t,i){var u=t.u.indexOf('images.pexels.com')>-1?t.u.replace(/([?&])w=\d+/,'$1w=300'):t.u;return'<button type="button" role="listitem" class="'+(i?'':'on')+'" data-gi="'+i+'" data-gu="'+esc(t.u)+'" data-gp="'+t.p+'" data-gz="'+t.z+'" aria-label="'+(i+1)+'. görsel"><img src="'+esc(u)+'" alt="" loading="lazy" style="object-position:'+t.p+';transform:scale('+t.z+')"></button>'}).join('')+'</div></div>')
 +'<div class="inf"><small class="pk">'+esc(p.b||p.c)+'</small><h1>'+esc(p.n)+'</h1>'+(x.r?'<a class="prt" href="#es-rv" data-tabgo="rv">'+stars(x.r)+'<span>'+String(x.r).replace('.',',')+'</span><small>'+x.rc+' değerlendirme</small></a>':'')
 +'<div class="pp pp-l"><b>'+tl(p.f)+'</b>'+(p.old>p.f?'<s>'+tl(p.old)+'</s><em>'+tl(p.old-p.f)+' kazancınız</em>':'')+'</div>'+(x.s?'<p class="ps">'+esc(x.s)+'</p>':'')
 +O.map(function(o,oi){var sw=o.v.length&&typeof o.v[0]==='object';return'<div class="op" data-op="'+oi+'"><div class="ol"><b>'+esc(o.n)+':</b> <span data-ov>Seçin</span>'+(/beden|numara/i.test(o.n)&&X.size?'<a href="#" class="sg" data-size>'+(/numara/i.test(o.n)?'Numara tablosu':'Beden tablosu')+'</a>':'')+'</div><div class="ov'+(sw?' sw':'')+'" role="radiogroup" aria-label="'+esc(o.n)+'">'
  +o.v.map(function(v){var t=sw?v.t:v;return'<button type="button" role="radio" aria-checked="false" data-v="'+esc(t)+'"'+(sw?' style="--c:'+v.c+'" title="'+esc(t)+'"':'')+'>'+(sw?'<i></i><span class="vh">'+esc(t)+'</span>':esc(t))+'</button>'}).join('')+'</div></div>'}).join('')
 +'<p class="stk s'+p.s+'">'+(p.s===0?'Şu an stokta yok':p.s===1?'Son birkaç ürün kaldı':'Stokta, hemen kargoya hazır')+'</p>'
 +(p.s===0?'':'<div class="buy"><div class="qt" aria-label="Adet"><button type="button" data-q="-1" aria-label="Azalt">−</button><span data-qv aria-live="polite">1</span><button type="button" data-q="1" aria-label="Artır">+</button></div><button type="button" class="btn add" data-padd>'+IC.bag+'Sepete ekle</button><button type="button" class="fv fvb'+(isFav(p.id)?' on':'')+'" data-fav="'+p.id+'" aria-label="Favorilere ekle" aria-pressed="'+isFav(p.id)+'">'+IC.heart+'</button></div><button type="button" class="btn-o now" data-pnow>Hemen al</button><p class="oe" data-oe role="alert"></p>')
 +'<ul class="dlv"><li>'+IC.truck+'<span>'+(sh.today?'Bugün 16.00’ya kadar verilen siparişler aynı gün kargoda. ':'')+'Tahmini teslim: <b>'+sh.s+'</b></span></li>'
 +(FREE?'<li>'+IC.bag+'<span>'+(p.f>=FREE?'Bu ürünle kargo <b>ücretsiz</b>':tl(FREE)+' ve üzeri siparişlerde kargo ücretsiz')+'</span></li>':'')+'<li>'+IC.ret+'<span>'+esc(X.ret||'14 gün içinde ücretsiz iade')+'</span></li>'
 +'<li>'+IC.lock+'<span>Güvenli ödeme · kapıda ödeme seçeneği</span></li></ul></div></section>'
 +'<section class="w tbs"><div class="tl" role="tablist"><button role="tab" type="button" class="on" aria-selected="true" data-tb="ac">Ürün açıklaması</button>'+(sp.length?'<button role="tab" type="button" aria-selected="false" data-tb="oz">Özellikler</button>':'')
 +'<button role="tab" type="button" aria-selected="false" data-tb="kg">Kargo ve iade</button>'+(R.length?'<button role="tab" type="button" aria-selected="false" data-tb="rv">Değerlendirmeler'+(x.rc?' ('+x.rc+')':'')+'</button>':'')+'</div>'
 +'<div class="tp on" data-tp="ac"><p>'+esc(x.d||p.n)+'</p>'+(x.u?'<ul class="ul">'+x.u.map(function(u){return'<li>'+esc(u)+'</li>'}).join('')+'</ul>':'')+'</div>'
 +(sp.length?'<div class="tp" data-tp="oz"><table class="spt">'+sp.map(function(s){return'<tr><th>'+esc(s[0])+'</th><td>'+esc(s[1])+'</td></tr>'}).join('')+'</table></div>':'')
 +'<div class="tp" data-tp="kg"><p>'+esc(X.shipText||'Siparişiniz 1–3 iş gününde kargoya teslim edilir.')+'</p><p>'+esc(X.retText||'Ürünü teslim aldıktan sonra 14 gün içinde iade edebilirsiniz.')+'</p></div>'
 +(R.length?'<div class="tp" id="es-rv" data-tp="rv"><div class="rvs"><div class="rvt"><b>'+String(x.r||4.8).replace('.',',')+'</b>'+stars(x.r||4.8)+'<small>'+(x.rc||R.length)+' değerlendirme</small></div><div class="rvl">'
  +R.map(function(r){return'<article class="rv"><div>'+stars(r[2])+'<small>'+esc(r[4])+'</small></div><p>'+esc(r[3])+'</p><b>'+esc(r[0])+'</b> <small>'+esc(r[1])+' · Doğrulanmış alışveriş</small></article>'}).join('')+'</div></div></div>':'')+'</section>'
 +rail('Bunlar da ilginizi çekebilir',L.filter(function(q){return q.cs===p.cs&&q.id!==p.id}).concat(L.filter(function(q){return q.cs!==p.cs})).slice(0,4))
 +rail('Son baktıklarınız',rc.slice(1,5).map(byId).filter(Boolean))
 +(p.s===0?'':'<div class="sbb"><div><small>'+esc(p.n)+'</small><b>'+tl(p.f)+'</b></div><button type="button" class="btn" data-padd>Sepete ekle</button></div>');
 show(h,p.n);doc.body.classList.add('es-pd');PSEL={};PQ=1}
function rail(t,a){return a.length?'<section class="w rl"><div class="sh"><h2>'+esc(t)+'</h2></div><div class="pg pg-r">'+a.map(card).join('')+'</div></section>':''}
var PSEL={},PQ=1;
function pAdd(now){var v=$('.pd');if(!v)return;var p=byId(v.getAttribute('data-pid')),O=p.x.o||[],miss=O.filter(function(o,i){return!PSEL[i]});
 if(miss.length){var e=$('[data-oe]');e.textContent='Lütfen '+miss.map(function(o){return o.n.toLocaleLowerCase('tr')}).join(' ve ')+' seçin.';$$('.op').forEach(function(op){if(!PSEL[op.getAttribute('data-op')])op.classList.add('er')});var o1=$('.op.er');if(o1)o1.scrollIntoView({block:'center',behavior:'smooth'});return}
 var vk=O.map(function(o,i){return PSEL[i]}).join('/'),vl=O.map(function(o,i){return o.n+': '+PSEL[i]}).join(', ');add(p,PQ,vk,vl);if(now)location.hash='odeme'}
/* ---- sepet ---- */
function totals(c){var sub=0,cp=get(CPK,''),pct=(X.cp||{})[cp]||0;c.forEach(function(x){var p=byId(x.id);if(p)sub+=p.f*x.q});var dc=Math.round(sub*pct)/100,af=sub-dc;
 return{sub:sub,cp:pct?cp:'',pct:pct,dc:dc,ship:!c.length?0:(FREE&&af>=FREE?0:FEE),rest:FREE?Math.max(0,FREE-af):0,af:af}}
function sumBox(t,extra){return'<div class="sum"><div><span>Ara toplam</span><b>'+tl(t.sub)+'</b></div>'+(t.dc?'<div class="dc"><span>İndirim ('+esc(t.cp)+')</span><b>−'+tl(t.dc)+'</b></div>':'')
 +'<div><span>Kargo</span><b>'+(t.ship?tl(t.ship):'Ücretsiz')+'</b></div>'+(extra||'')+'<div class="gt2"><span>Toplam</span><b>'+tl(t.af+t.ship+(t.x||0))+'</b></div><small>Fiyatlara KDV dahildir.</small></div>'}
function shipBar(t){if(!FREE)return'';var pc=Math.min(100,Math.round(t.af/FREE*100));return'<div class="fsb'+(t.rest?'':' ok')+'"><p>'+(t.rest?'<span><b>'+tl(t.rest)+'</b> daha ekleyin, kargonuz ücretsiz olsun.</span>':IC.ok+'<span>Kargonuz <b>ücretsiz</b>.</span>')+'</p><div class="bar"><i style="width:'+pc+'%"></i></div></div>'}
function cartView(){var c=cart(),t=totals(c),h;
 if(!c.length){h=crumb([['Sepetim']])+'<section class="w ce"><div class="ei">'+IC.bag+'</div><h1>Sepetiniz boş</h1><p>Beğendiğiniz ürünleri sepete ekleyin, burada sizi beklesin.</p><a class="btn" href="#urunler">Alışverişe başla</a></section>'+rail('Çok satanlar',L.filter(function(p){return p.x.f}).concat(L).filter(function(p,i,s){return s.indexOf(p)===i}).slice(0,4));show(h,'Sepetim');return}
 h=crumb([['Sepetim']])+'<section class="w cv"><div class="cl"><h1>Sepetim <small>'+count()+' ürün</small></h1>'+shipBar(t)+'<ul class="cls">'+c.map(function(x){var p=byId(x.id);return'<li class="ci"><a class="cim" href="#urun/'+p.id+'"><img src="'+esc(img(p,240))+'" alt="" style="object-position:'+(p.x.pos||'50% 50%')+'"></a><div class="cin"><a href="#urun/'+p.id+'"><b>'+esc(p.n)+'</b></a>'+(x.vl?'<small>'+esc(x.vl)+'</small>':'')+'<small>Birim: '+tl(p.f)+'</small>'
  +'<div class="cia"><div class="qt qt-s"><button type="button" data-cq="'+esc(x.key)+'" data-d="-1" aria-label="Azalt">−</button><span>'+x.q+'</span><button type="button" data-cq="'+esc(x.key)+'" data-d="1" aria-label="Artır">+</button></div><button type="button" class="lk" data-cr="'+esc(x.key)+'">'+IC.trash+'Kaldır</button></div></div><b class="ct">'+tl(p.f*x.q)+'</b></li>'}).join('')+'</ul>'
 +'<a class="lk bk" href="#urunler">← Alışverişe devam et</a></div><aside class="cs"><h2>Sipariş özeti</h2>'+sumBox(t)
 +'<form class="cpf" data-cpf><label for="es-cp">İndirim kodu</label><div><input id="es-cp" name="cp" autocomplete="off" placeholder="Kodunuzu yazın" value="'+esc(t.cp)+'"><button type="submit" class="btn-o">'+(t.cp?'Değiştir':'Uygula')+'</button></div><p data-cpm role="status">'+(t.cp?'%'+t.pct+' indirim uygulandı.':'')+'</p></form>'
 +'<a class="btn bl" href="#odeme">Ödemeye geç</a><ul class="tr2"><li>'+IC.lock+'Güvenli ödeme</li><li>'+IC.ret+esc(X.retShort||'14 gün iade')+'</li></ul></aside></section>';
 show(h,'Sepetim')}
/* ---- ödeme ---- */
var CO={st:1,d:{},kg:'std',od:'kapida'};
function coView(){var c=cart();if(!c.length){location.hash='sepet';return}
 var t=totals(c),kx=CO.kg==='hz'?FAST:0,ox=CO.od==='kapida'&&CO.st>=3?COD:0;t.x=kx+ox;var S=['Teslimat','Kargo','Ödeme','Onay'],d=CO.d;
 var ex=(kx?'<div><span>Hızlı teslimat</span><b>'+tl(kx)+'</b></div>':'')+(ox?'<div><span>Kapıda ödeme hizmeti</span><b>'+tl(ox)+'</b></div>':'');
 function f(n,l,ty,ac,req,full){return'<div class="fl'+(full?' fw':'')+'"><label for="co-'+n+'">'+l+(req?' <i>*</i>':'')+'</label>'+(ty==='ta'?'<textarea id="co-'+n+'" name="'+n+'" rows="3"'+(req?' required':'')+'>'+esc(d[n]||'')+'</textarea>':'<input id="co-'+n+'" name="'+n+'" type="'+ty+'" autocomplete="'+ac+'"'+(req?' required':'')+' value="'+esc(d[n]||'')+'">')+'</div>'}
 var pane=CO.st===1?'<h2>Teslimat bilgileri</h2><div class="fgr">'+f('ad','Ad soyad','text','name',1)+f('tel','Cep telefonu','tel','tel',1)+f('ep','E-posta','email','email',0,1)+f('il','İl','text','address-level1',1)+f('ilce','İlçe','text','address-level2',1)+f('adr','Açık adres','ta','street-address',1,1)+'</div><div class="nv"><a class="lk" href="#sepet">← Sepete dön</a><button class="btn" type="submit">Kargo seçimine geç</button></div>'
 :CO.st===2?'<h2>Kargo seçimi</h2><div class="rd">'+opt('kg','std','Standart teslimat','1–3 iş gününde kapınızda',t.ship?tl(t.ship):'Ücretsiz',CO.kg)+(FAST?opt('kg','hz','Hızlı teslimat','Ertesi iş günü teslim (büyük şehirler)','+'+tl(FAST),CO.kg):'')+'</div><div class="adr"><small>Teslimat adresi</small><p><b>'+esc(d.ad)+'</b> · '+esc(d.tel)+'<br>'+esc(d.adr)+', '+esc(d.ilce)+' / '+esc(d.il)+'</p><button type="button" class="lk" data-cost="1">Değiştir</button></div><div class="nv"><button type="button" class="lk" data-cost="1">← Geri</button><button class="btn" type="submit">Ödeme adımına geç</button></div>'
 :'<h2>Ödeme yöntemi</h2><div class="rd">'+opt('od','kapida','Kapıda ödeme','Teslimatta nakit ya da kartla ödersiniz',COD?'+'+tl(COD):'',CO.od)+opt('od','havale','Havale / EFT','Hesap bilgisi siparişten sonra e-postayla gönderilir','',CO.od)+(LIVE||DEMO?opt('od','kart','Kredi / banka kartı','Kart bilgisi güvenli ödeme sayfasında alınır; taksit seçenekleri orada görünür','',CO.od):'')+'</div>'
  +'<div class="fl fw"><label for="co-not">Sipariş notu</label><textarea id="co-not" name="not" rows="2" placeholder="Kapı kodu, teslim saati gibi">'+esc(d.not||'')+'</textarea></div>'
  +'<label class="ck ck-l"><input type="checkbox" name="soz" required><span>Ön bilgilendirme formunu ve mesafeli satış sözleşmesini okudum, kabul ediyorum.</span></label><p class="oe" data-coe role="alert"></p>'
  +'<div class="nv"><button type="button" class="lk" data-cost="2">← Geri</button><button class="btn" type="submit">Siparişi onayla · '+tl(t.af+t.ship+t.x)+'</button></div>';
 var h=crumb([['Sepetim','#sepet'],['Ödeme']])+'<section class="w co"><ol class="stp">'+S.map(function(s,i){return'<li class="'+(i+1<CO.st?'ok':i+1===CO.st?'on':'')+'"><i>'+(i+1<CO.st?IC.ok:i+1)+'</i><span>'+s+'</span></li>'}).join('')+'</ol>'
 +'<div class="cog"><form class="cof" data-cof novalidate>'+pane+'</form><aside class="cs"><h2>Sepetiniz <small>'+count()+' ürün</small></h2><ul class="mls">'+c.map(function(x){var p=byId(x.id);return'<li><span class="mi"><img src="'+esc(img(p,160))+'" alt=""><i>'+x.q+'</i></span><span><b>'+esc(p.n)+'</b>'+(x.vl?'<small>'+esc(x.vl)+'</small>':'')+'</span><b>'+tl(p.f*x.q)+'</b></li>'}).join('')+'</ul>'+sumBox(t,ex)+'</aside></div></section>';
 show(h,'Ödeme');var fi=$('.cof input,.cof textarea');if(fi&&CO.st===1&&!d.ad)fi.focus()}
function opt(n,v,t,s,pr,cur){return'<label class="ro'+(cur===v?' on':'')+'"><input type="radio" name="'+n+'" value="'+v+'"'+(cur===v?' checked':'')+'><span><b>'+t+'</b><small>'+s+'</small></span>'+(pr?'<em>'+pr+'</em>':'')+'</label>'}
function coSubmit(fm){var e=$('[data-coe]');if(CO.st===1){var ok=true;$$('[required]',fm).forEach(function(i){var bad=!i.value.trim()||(i.name==='tel'&&i.value.replace(/\D/g,'').length<10);i.classList.toggle('er',bad);if(bad&&ok){ok=false;i.focus()}});
  if(!ok)return;$$('input,textarea',fm).forEach(function(i){CO.d[i.name]=i.value.trim()});CO.st=2;coView();return}
 if(CO.st===2){var k=$('input[name="kg"]:checked',fm);CO.kg=k?k.value:'std';CO.st=3;coView();return}
 var od=$('input[name="od"]:checked',fm);CO.od=od?od.value:'kapida';CO.d.not=(fm.not&&fm.not.value)||'';if(!fm.soz.checked){e.textContent='Devam etmek için sözleşmeyi onaylayın.';return}
 var c=cart(),t=totals(c),tot=t.af+t.ship+(CO.kg==='hz'?FAST:0)+(CO.od==='kapida'?COD:0),no='SP-'+String(Date.now()).slice(-6);
 setCart([]);put(CPK,'');CO.st=4;doneView(no,tot,c)}
function doneView(no,tot,c){var sh=ship();show(crumb([['Sipariş alındı']])+'<section class="w dn"><div class="dni">'+IC.ok+'</div><h1>Siparişiniz alındı</h1><p>Teşekkürler'+(CO.d.ad?' '+esc(CO.d.ad.split(' ')[0]):'')+'. Sipariş numaranız:</p><div class="no">'+no+'</div>'
 +(DEMO?'<p class="dm">Bu bir tema önizlemesidir; sipariş gönderilmedi.</p>':'')+'<ol class="tlm"><li class="on"><b>Sipariş alındı</b><small>Şimdi</small></li><li><b>Hazırlanıyor</b><small>Bugün</small></li><li><b>Kargoya verildi</b><small>Takip kodu SMS ile gelir</small></li><li><b>Teslim</b><small>'+sh.s+'</small></li></ol>'
 +'<div class="dsm"><div><span>Ödenecek tutar</span><b>'+tl(tot)+'</b></div><div><span>Ödeme</span><b>'+({kapida:'Kapıda ödeme',havale:'Havale / EFT',kart:'Kredi / banka kartı'})[CO.od]+'</b></div></div><a class="btn" href="'+(X.home||'#')+'">Ana sayfaya dön</a></section>','Sipariş alındı');CO={st:1,d:{},kg:'std',od:'kapida'}}
function favView(){var a=favs().map(byId).filter(Boolean);show(crumb([['Favorilerim']])+(a.length?'<section class="w lv1"><div class="lt"><div><h1>Favorilerim</h1><small>'+a.length+' ürün</small></div></div><div class="pg">'+a.map(card).join('')+'</div></section>'
 :'<section class="w ce"><div class="ei">'+IC.heart+'</div><h1>Favori listeniz boş</h1><p>Ürünlerdeki kalbe dokunarak beğendiklerinizi burada toplayın.</p><a class="btn" href="#urunler">Ürünlere göz atın</a></section>'),'Favorilerim')}
/* ---- yönlendirme ---- */
function route(){var h='';if(!SHOPOK){home(true);return}try{h=decodeURIComponent(location.hash.slice(1))}catch(e){h=location.hash.slice(1)}var m;doc.body.classList.remove('es-pd','mo','so');
 if(h==='urunler'||(m=h.match(/^urunler\/(.+)$/)))return listView(m?m[1]:'','');
 if((m=h.match(/^ara\/(.*)$/)))return listView('',m[1]);
 if((m=h.match(/^urun\/(.+)$/))){var p=byId(m[1]);if(p){if(LIVE&&p.sl){location.replace('/magaza/urun/'+encodeURIComponent(p.sl));return}return detail(p)}}
 if(h==='sepet'){if(LIVE){location.replace('/magaza#sepet');return}return cartView()}
 if(h==='odeme'){if(LIVE){location.replace('/magaza#sepet');return}if(CO.st===4)CO.st=1;return coView()}
 if(h==='favoriler')return favView();
 home(true);if(VIEW){VIEW.hidden=true;VIEW.innerHTML=''}doc.body.classList.remove('es-r');doc.title=T0;
 if(h){var t=doc.getElementById(h);if(t)setTimeout(function(){t.scrollIntoView({behavior:'smooth',block:'start'})},40)}}
/* ---- olaylar ---- */
doc.addEventListener('click',function(e){var t=e.target,a;
 if((a=t.closest('[data-add]'))){e.preventDefault();var p=byId(a.getAttribute('data-add'));if(!p)return;if(p.v){location.href=purl(p);return}add(p,1);return}
 if((a=t.closest('[data-fav]'))){e.preventDefault();toggleFav(a.getAttribute('data-fav'));return}
 if((a=t.closest('[data-menu]'))){doc.body.classList.toggle('mo');var o=doc.body.classList.contains('mo');a.setAttribute('aria-expanded',String(o));var mm=$('#mm');if(mm)mm.setAttribute('aria-hidden',String(!o));return}
 if(t.closest('[data-mx]')||(t.closest('#mm .dl a'))){doc.body.classList.remove('mo');return}
 if((a=t.closest('[data-search]'))){e.preventDefault();doc.body.classList.toggle('so');var si=$('#hsq input');if(si&&doc.body.classList.contains('so'))si.focus();return}
 if((a=t.closest('[data-tab]'))){$$('[data-tab]').forEach(function(b){b.classList.toggle('on',b===a);b.setAttribute('aria-selected',String(b===a))});homeGrid();return}
 if(t.closest('[data-fo]')){doc.body.classList.add('fo');return}if(t.closest('[data-fx]')){doc.body.classList.remove('fo');return}
 if((a=t.closest('[data-fr]'))){var r=a.getAttribute('data-fr').split('-');F.min=r[0]==='0'?'':r[0];F.max=r[1];$('[data-fmin]').value=F.min;$('[data-fmax]').value=F.max;listRun();return}
 if((a=t.closest('[data-chx]'))){var k=a.getAttribute('data-chx');if(k.indexOf('c:')===0)F.c=F.c.filter(function(s){return s!==k.slice(2)});else if(k==='p'){F.min='';F.max=''}else if(k==='st')F.st=false;else if(k==='ind')F.ind=false;else if(k==='q')F.q='';syncF();listRun();return}
 if(t.closest('[data-fclr]')){F.c=[];F.min='';F.max='';F.st=false;F.ind=false;F.q='';syncF();listRun();return}
 if((a=t.closest('[data-gi]'))){$$('[data-gi]').forEach(function(b){b.classList.toggle('on',b===a)});var gm=$('#es-gm');var u=a.getAttribute('data-gu');gm.src=u.indexOf('images.pexels.com')>-1?u.replace(/([?&])w=\d+/,'$1w=1100'):u;gm.style.objectPosition=a.getAttribute('data-gp');gm.style.transform='scale('+a.getAttribute('data-gz')+')';return}
 if((a=t.closest('.ov [data-v]'))){var op=a.closest('.op'),i=op.getAttribute('data-op');$$('[data-v]',op).forEach(function(b){b.classList.toggle('on',b===a);b.setAttribute('aria-checked',String(b===a))});PSEL[i]=a.getAttribute('data-v');$('[data-ov]',op).textContent=PSEL[i];op.classList.remove('er');$('[data-oe]').textContent='';return}
 if((a=t.closest('[data-q]'))){PQ=Math.max(1,Math.min(20,PQ+(+a.getAttribute('data-q'))));$$('[data-qv]').forEach(function(s){s.textContent=PQ});return}
 if(t.closest('[data-padd]')){pAdd(false);return}if(t.closest('[data-pnow]')){pAdd(true);return}
 if((a=t.closest('[data-tb],[data-tabgo]'))){var n=a.getAttribute('data-tb')||a.getAttribute('data-tabgo');if(a.hasAttribute('data-tabgo'))e.preventDefault();$$('[data-tb]').forEach(function(b){b.classList.toggle('on',b.getAttribute('data-tb')===n);b.setAttribute('aria-selected',String(b.getAttribute('data-tb')===n))});$$('[data-tp]').forEach(function(p){p.classList.toggle('on',p.getAttribute('data-tp')===n)});if(a.hasAttribute('data-tabgo')){var tb=$('.tbs');if(tb)tb.scrollIntoView({behavior:'smooth'})}return}
 if((a=t.closest('[data-size]'))){e.preventDefault();toast(X.size||'');return}
 if((a=t.closest('[data-cq]'))){var c=cart(),key=a.getAttribute('data-cq');c.forEach(function(x){if(x.key===key)x.q=Math.max(1,Math.min(20,x.q+(+a.getAttribute('data-d'))))});setCart(c);cartView();return}
 if((a=t.closest('[data-cr]'))){var key2=a.getAttribute('data-cr');setCart(cart().filter(function(x){return x.key!==key2}));cartView();toast('Ürün sepetten çıkarıldı');return}
 if((a=t.closest('[data-cost]'))){CO.st=+a.getAttribute('data-cost');coView();return}
});
doc.addEventListener('change',function(e){var t=e.target;
 if(t.matches('[data-fc]')){var s=t.getAttribute('data-fc');F.c=F.c.filter(function(x){return x!==s});if(t.checked)F.c.push(s);listRun()}
 else if(t.matches('[data-fst]')){F.st=t.checked;listRun()}else if(t.matches('[data-find]')){F.ind=t.checked;listRun()}
 else if(t.matches('[data-fmin],[data-fmax]')){F.min=$('[data-fmin]').value;F.max=$('[data-fmax]').value;listRun()}
 else if(t.matches('[data-so]')){F.so=t.value;listRun()}
 else if(t.matches('.ro input')){$$('.ro',t.closest('.rd')).forEach(function(l){l.classList.toggle('on',l.contains(t))});if(t.name==='kg'){CO.kg=t.value}else if(t.name==='od'){CO.od=t.value}if(CO.st>1){var nt=($('.cof [name="not"]')||{}).value;if(nt!=null)CO.d.not=nt;var y=W.scrollY;coView();W.scrollTo(0,y)}}
});
function syncF(){$$('[data-fc]').forEach(function(i){i.checked=F.c.indexOf(i.getAttribute('data-fc'))>-1});var a=$('[data-fst]'),b=$('[data-find]');if(a)a.checked=F.st;if(b)b.checked=F.ind;var mi=$('[data-fmin]'),ma=$('[data-fmax]');if(mi)mi.value=F.min;if(ma)ma.value=F.max}
doc.addEventListener('submit',function(e){var f=e.target;
 if(f.id==='hsq'){e.preventDefault();var q=(f.querySelector('input')||{}).value||'';q=q.trim();if(LIVE){location.href='/magaza'+(q?'?q='+encodeURIComponent(q):'');return}location.hash=q?'ara/'+encodeURIComponent(q):'urunler';return}
 if(f.matches('[data-cpf]')){e.preventDefault();var v=f.cp.value.trim().toLocaleUpperCase('tr').replace(/İ/g,'I'),m=$('[data-cpm]');if(!v){put(CPK,'');cartView();return}if((X.cp||{})[v]){put(CPK,v);cartView();toast('İndirim kodu uygulandı')}else{m.textContent='Bu kod geçerli değil.';m.className='er'}return}
 if(f.matches('[data-cof]')){e.preventDefault();coSubmit(f)}
});
doc.addEventListener('input',function(e){var i=e.target;if(i.classList&&i.classList.contains('er')&&i.value.trim())i.classList.remove('er')});
doc.addEventListener('keydown',function(e){if(e.key==='Escape'){doc.body.classList.remove('mo','fo','so')}});
var hd=$('.hd');if(hd){var onS=function(){hd.classList.toggle('sc',W.scrollY>8)};W.addEventListener('scroll',onS,{passive:true});onS()}
W.addEventListener('hashchange',route);W.addEventListener('storage',badge);
// Yayında kategoriler firmanın kendi ürünlerinden gelir: tema örneğindeki kategori bağlantılarını gerçek kategorilere çevir
function syncCats(){var C=cats();if(!C.length)return;var have={};C.forEach(function(c){have[c.s]=1});
 var A=$$('a[href^="#urunler/"]');if(!A.some(function(a){return!have[a.getAttribute('href').slice(9)]}))return;var G=[];
 A.forEach(function(a){var li=a.closest('li'),box=li?li.parentNode:a.parentNode,g=G.filter(function(x){return x.b===box})[0];if(!g){g={b:box,a:[]};G.push(g)}g.a.push(a)});
 G.forEach(function(g){g.a.forEach(function(a,i){var c=C[i],it=a.closest('li')||a;if(!c){it.hidden=true;it.style.display='none';return}a.setAttribute('href','#urunler/'+c.s);
  var h=a.querySelector('h3');if(h){h.textContent=c.l;var sm=a.querySelector('small');if(sm)sm.textContent=c.n+' ürün';var im=a.querySelector('img');if(im)im.src=img(c.p,700)}else a.textContent=c.l})})}
if(!SHOPOK)$$('[data-shop]').forEach(function(e){e.hidden=true});if(LIVE)syncCats();homeGrid();badge();if(location.hash&&location.hash.length>1)route();
})();"""
