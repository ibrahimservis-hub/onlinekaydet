# -*- coding: utf-8 -*-
"""E-ticaret temalarının ortak stil dosyası. Renk, yazı tipi ve köşe değerleri her temada :root ile gelir."""

CSS = r"""
*,*::before,*::after{box-sizing:border-box}
html{-webkit-text-size-adjust:100%;scroll-behavior:smooth;scroll-padding-top:90px}
body{margin:0;background:var(--bg);color:var(--ink);font:400 16px/1.55 var(--fb);-webkit-font-smoothing:antialiased}
img{max-width:100%;display:block}a{color:inherit}button,input,select,textarea{font:inherit;color:inherit}
h1,h2,h3,h4{font-family:var(--fd);font-weight:var(--hw);letter-spacing:var(--ht);line-height:1.12;margin:0;color:var(--hc,var(--ink));text-transform:var(--hu,none)}
p{margin:0}
.w{width:min(1280px,100% - 40px);margin-inline:auto}
.vh{position:absolute;width:1px;height:1px;overflow:hidden;clip:rect(0 0 0 0)}
:focus-visible{outline:2px solid var(--ac);outline-offset:2px}
svg{width:20px;height:20px;fill:none;stroke:currentColor;stroke-width:1.7;stroke-linecap:round;stroke-linejoin:round;flex:none}
.btn,.btn-o{display:inline-flex;align-items:center;justify-content:center;gap:8px;min-height:48px;padding:0 26px;border-radius:var(--rb);font-weight:600;font-size:.95rem;text-decoration:none;cursor:pointer;border:1.5px solid var(--ac);transition:background .2s,color .2s,border-color .2s;letter-spacing:var(--bt,0);text-transform:var(--bu,none)}
.btn{background:var(--ac);color:var(--aci)}.btn:hover{background:var(--ach,var(--ink));border-color:var(--ach,var(--ink));color:var(--achi,var(--bg))}
.btn-o{background:transparent;color:var(--ink);border-color:var(--ink)}.btn-o:hover{background:var(--ink);color:var(--bg)}
.lk{background:none;border:0;padding:0;cursor:pointer;color:var(--mut);text-decoration:underline;text-underline-offset:3px;font-size:.9rem;display:inline-flex;align-items:center;gap:6px}
.lk svg{width:16px;height:16px}.lk:hover{color:var(--ink)}
.ey{display:inline-block;font:600 .74rem/1 var(--fb);letter-spacing:.14em;text-transform:uppercase;color:var(--ey,var(--ac))}
/* duyuru */
.ann{background:var(--dk);color:var(--dki);font-size:.8rem;overflow:hidden}
.ann .w{display:flex;justify-content:center;gap:34px;min-height:38px;align-items:center}
.ann p{white-space:nowrap}.ann p+p::before{content:"";display:inline-block;width:4px;height:4px;border-radius:50%;background:currentColor;opacity:.5;margin:0 34px 2px 0;vertical-align:middle}
@media(max-width:860px){.ann p:not(:first-child){display:none}}
/* başlık */
.hd{position:sticky;top:0;z-index:40;background:var(--hbg,var(--bg));border-bottom:1px solid transparent;transition:border-color .2s,box-shadow .2s}
.hd.sc{border-bottom-color:var(--ln);box-shadow:0 6px 24px -18px rgba(0,0,0,.35)}
.hd .w{display:grid;grid-template-columns:auto minmax(0,1fr) auto;align-items:center;gap:28px;min-height:74px}
.lg{display:inline-flex;align-items:center;gap:10px;min-width:0;text-decoration:none;color:var(--ink)}
.lm{display:grid;place-items:center;width:36px;height:36px;border-radius:var(--rl,9px);background:var(--ac);color:var(--aci);font:700 1rem/1 var(--fd)}
.ln{font:var(--lw,700) 1.28rem/1 var(--fd);letter-spacing:var(--ht);text-transform:var(--hu,none);white-space:nowrap;overflow:hidden;text-overflow:ellipsis}
.cn{display:flex;flex-wrap:wrap;column-gap:24px;row-gap:0;align-items:center;font-size:.93rem;font-weight:500;min-width:0;height:34px;overflow:hidden}
.cn a{text-decoration:none;padding:6px 0;line-height:22px;position:relative;white-space:nowrap}
.cn a::after{content:"";position:absolute;left:0;right:0;bottom:0;height:1.5px;background:currentColor;transform:scaleX(0);transform-origin:left;transition:transform .25s}
.cn a:hover::after{transform:scaleX(1)}
.ha{display:flex;align-items:center;gap:4px}
.hsq{display:flex;align-items:center;gap:6px;height:42px;padding:0 6px 0 14px;border:1px solid var(--ln);border-radius:var(--rf,999px);background:var(--card);width:230px}
.hsq input{border:0;background:none;outline:0;flex:1;min-width:0;font-size:.9rem}
.hsq button{border:0;background:none;cursor:pointer;padding:6px;display:grid}
.hi{position:relative;display:grid;place-items:center;width:44px;height:44px;border-radius:50%;text-decoration:none;color:var(--ink);background:none;border:0;cursor:pointer}
.hi:hover{background:var(--sf)}
.hi svg{width:22px;height:22px}
[data-cc]{position:absolute;top:3px;right:1px;min-width:18px;height:18px;padding:0 5px;border-radius:9px;background:var(--ac);color:var(--aci);font:700 .68rem/18px var(--fb);font-style:normal;text-align:center;transform:scale(0);transition:transform .2s}
[data-cc].on{transform:scale(1)}
.mnb{display:none}
@media(max-width:1100px){.cn{display:none}.mnb{display:grid}.hd .w{grid-template-columns:auto minmax(0,1fr) auto;gap:8px}.hd .lg{justify-self:start}}
@media(max-width:760px){.hsq{position:absolute;left:12px;right:12px;top:100%;width:auto;margin-top:8px;display:none;background:var(--bg);box-shadow:0 12px 30px -14px rgba(0,0,0,.4);height:48px}
 body.so .hsq{display:flex}.hd .w{min-height:62px}.ln{font-size:1.08rem}.hi-a{display:none}}
@media(min-width:761px){.hi-s{display:none}}
@media(max-width:420px){.ln{font-size:.98rem}.lm{width:32px;height:32px}.lg{gap:8px}.ha{gap:0}.hi{width:42px}}
.hd-c .w{grid-template-columns:minmax(0,1fr) auto minmax(0,1fr)}.hd-c .lg{grid-column:2;grid-row:1}.hd-c .cn{grid-column:1;grid-row:1}.hd-c .ha{grid-column:3;justify-content:flex-end}
@media(max-width:1100px){.hd-c .w{grid-template-columns:auto minmax(0,1fr) auto}.hd-c .lg{grid-column:2;justify-self:center}.hd-c .ha{grid-column:3}.hd-c .mnb{grid-column:1;grid-row:1}}
/* mobil menü */
.pm{position:fixed;inset:0;z-index:80;pointer-events:none}
.pm::before{content:"";position:absolute;inset:0;background:rgba(0,0,0,.45);opacity:0;transition:opacity .25s}
.pm .pmi{position:absolute;top:0;bottom:0;left:0;width:min(360px,88vw);background:var(--bg);transform:translateX(-102%);transition:transform .3s ease;display:flex;flex-direction:column;overflow:auto}
body.mo .pm{pointer-events:auto}body.mo .pm::before{opacity:1}body.mo .pm .pmi{transform:none}
.pmh{display:flex;justify-content:space-between;align-items:center;padding:16px 18px;border-bottom:1px solid var(--ln)}
.pm .dl{display:flex;flex-direction:column;padding:8px 18px}
.pm .dl a{padding:15px 0;border-bottom:1px solid var(--ln);text-decoration:none;font-size:1.05rem;font-weight:500;display:flex;justify-content:space-between}
.pmf{margin-top:auto;padding:18px;font-size:.88rem;color:var(--mut);display:grid;gap:6px}
/* ana görsel */
.hr{position:relative;overflow:hidden;background:var(--hrbg,var(--sf))}
.hrg{display:grid;grid-template-columns:1.02fr 1fr;gap:clamp(24px,5vw,72px);align-items:center;min-height:min(78vh,700px);padding-block:clamp(28px,5vw,64px)}
.hrt h1{font-size:clamp(2.4rem,5.6vw,4.9rem);margin:16px 0 0}
.hrt>p{margin-top:18px;font-size:clamp(1rem,1.4vw,1.15rem);color:var(--mut);max-width:520px}
.hra{display:flex;gap:12px;flex-wrap:wrap;margin-top:30px}
.hrf{list-style:none;padding:0;margin:34px 0 0;display:flex;gap:26px;flex-wrap:wrap;font-size:.86rem;color:var(--mut)}
.hrf li{display:flex;align-items:center;gap:8px}.hrf svg{width:18px;height:18px;color:var(--ink)}
.hri{margin:0;position:relative;height:100%;min-height:420px}
.hri img{position:absolute;inset:0;width:100%;height:100%;object-fit:cover;border-radius:var(--rh,var(--r))}
.hri2{position:absolute;width:42%;aspect-ratio:4/5;right:-4%;bottom:-6%;border:8px solid var(--bg);border-radius:var(--r);overflow:hidden;box-shadow:0 30px 60px -30px rgba(0,0,0,.5)}
.hri2 img{position:static;width:100%;height:100%;object-fit:cover;border-radius:0}
.hrtag{position:absolute;left:18px;bottom:18px;background:var(--bg);color:var(--ink);padding:12px 16px;border-radius:var(--r);font-size:.85rem;display:grid;gap:2px;box-shadow:0 12px 30px -16px rgba(0,0,0,.5)}
.hrtag b{font-family:var(--fd);font-size:1.15rem}
@media(max-width:860px){.hrg{grid-template-columns:1fr;min-height:0}.hri{min-height:0;aspect-ratio:4/4.2;order:-1}.hri2{display:none}.hrf{gap:14px 20px}}
/* kategoriler */
.sec{padding-block:clamp(48px,7vw,96px)}
.sh{display:flex;justify-content:space-between;align-items:end;gap:18px;margin-bottom:clamp(22px,3vw,36px);flex-wrap:wrap}
.sh h2{font-size:clamp(1.7rem,3.2vw,2.6rem)}
.sh p{color:var(--mut);margin-top:8px;max-width:540px}
.sh .lk{font-weight:600;color:var(--ink)}
.kt{display:grid;grid-template-columns:repeat(4,minmax(0,1fr));gap:clamp(10px,1.6vw,20px)}
.kt a{position:relative;display:block;text-decoration:none;border-radius:var(--r);overflow:hidden;background:var(--sf);aspect-ratio:var(--kta,3/4)}
.kt img{width:100%;height:100%;object-fit:cover;transition:transform .6s ease}
.kt a:hover img{transform:scale(1.04)}
.kt span{position:absolute;left:0;right:0;bottom:0;padding:44px 18px 16px;background:linear-gradient(to top,rgba(0,0,0,.62),rgba(0,0,0,0));color:#fff;display:flex;justify-content:space-between;align-items:end;gap:10px}
.kt h3{color:#fff;font-size:clamp(1.05rem,1.8vw,1.35rem)}
.kt small{font-size:.8rem;opacity:.85;white-space:nowrap}
@media(max-width:760px){.kt{grid-template-columns:repeat(2,minmax(0,1fr))}}
/* ürün kartı */
.tabs{display:flex;gap:6px;flex-wrap:wrap}
.tabs button{border:1px solid var(--ln);background:none;border-radius:var(--rf,999px);padding:9px 16px;font-size:.88rem;font-weight:500;cursor:pointer}
.tabs button.on{background:var(--ink);border-color:var(--ink);color:var(--bg)}
.pg{display:grid;grid-template-columns:repeat(4,1fr);gap:clamp(14px,2vw,28px) clamp(10px,1.6vw,22px)}
.pg-l{grid-template-columns:repeat(3,1fr)}
@media(max-width:1000px){.pg{grid-template-columns:repeat(3,1fr)}.pg-l{grid-template-columns:repeat(2,1fr)}}
@media(max-width:700px){.pg,.pg-l{grid-template-columns:1fr 1fr}}
.pc{position:relative;display:flex;flex-direction:column;background:var(--pcb,transparent);border-radius:var(--r);border:var(--pcl,0)}
.pi{position:relative;display:block;aspect-ratio:var(--pa,4/5);overflow:hidden;border-radius:var(--r);background:var(--pib,var(--sf))}
.pi img{width:100%;height:100%;object-fit:var(--pfit,cover);transition:transform .6s ease}
.pc:hover .pi img{transform:scale(1.04)}
.pc.so .pi img{opacity:.55}
.bd{position:absolute;left:10px;top:10px;background:var(--bg);color:var(--ink);font:600 .72rem/1 var(--fb);padding:6px 9px;border-radius:var(--rbd,4px);letter-spacing:.02em}
.bd-s{background:var(--sale,var(--ac));color:#fff}.bd-o{background:var(--ink);color:var(--bg)}
.fv{position:absolute;right:8px;top:8px;width:38px;height:38px;border-radius:50%;border:0;background:var(--bg);display:grid;place-items:center;cursor:pointer;color:var(--ink);box-shadow:0 4px 14px -8px rgba(0,0,0,.45);z-index:2}
.fv svg{width:18px;height:18px}.fv.on svg{fill:var(--sale,var(--ac));stroke:var(--sale,var(--ac))}
.pb{padding:var(--pbp,12px 2px 0);display:flex;flex-direction:column;gap:4px;flex:1}
.pk{font-size:.74rem;color:var(--mut);text-transform:uppercase;letter-spacing:.08em}
.pb h3{font:500 .98rem/1.35 var(--fb);letter-spacing:0;text-transform:none;color:var(--ink)}
.pb h3 a{text-decoration:none}.pb h3 a:hover{text-decoration:underline;text-underline-offset:3px}
.prt{display:flex;align-items:center;gap:6px;text-decoration:none;font-size:.8rem;color:var(--mut)}
.sr{display:inline-flex;gap:2px}.sr i{width:12px;height:12px;background:var(--ln);clip-path:polygon(50% 0,61% 35%,98% 35%,68% 57%,79% 91%,50% 70%,21% 91%,32% 57%,2% 35%,39% 35%)}
.sr i.on{background:var(--star,#e0a526)}.sr i.hf{background:linear-gradient(90deg,var(--star,#e0a526) 50%,var(--ln) 50%)}
.pp{display:flex;align-items:baseline;gap:8px;flex-wrap:wrap;margin-top:2px}
.pp b{font-size:1.02rem;font-weight:700}.pp s{color:var(--mut);font-size:.86rem}
.qa{margin-top:auto;display:flex;align-items:center;justify-content:center;gap:8px;min-height:42px;border:1px solid var(--ink);background:none;border-radius:var(--rb);font-weight:600;font-size:.86rem;cursor:pointer;margin-top:10px;transition:background .2s,color .2s}
.qa:hover{background:var(--ink);color:var(--bg)}.qa svg{width:17px;height:17px}
.qa-o{border-color:var(--ln);color:var(--mut);cursor:default}.qa-o:hover{background:none;color:var(--mut)}
.em{grid-column:1/-1;padding:46px 20px;text-align:center;color:var(--mut);display:grid;gap:10px;justify-items:center}
.em b{color:var(--ink);font-size:1.1rem}
.okall .btn.o{background:none;color:var(--ink);border-color:var(--ink)}
/* kampanya */
.cmp{background:var(--cmb,var(--dk));color:var(--cmi,var(--dki))}
.cmp .w{display:grid;grid-template-columns:1fr auto;gap:30px;align-items:center;padding-block:clamp(40px,6vw,72px)}
.cmp h2{color:inherit;font-size:clamp(1.7rem,3.6vw,3rem);max-width:700px}
.cmp p{margin-top:12px;opacity:.85;max-width:560px}
.cpn{display:flex;align-items:center;gap:14px;flex-wrap:wrap}
.cpn code{font:700 1.1rem/1 var(--fb);letter-spacing:.12em;border:1.5px dashed currentColor;padding:14px 18px;border-radius:var(--rb)}
.cmp .btn{background:var(--cmbt,var(--ac));border-color:var(--cmbt,var(--ac));color:var(--cmbti,var(--aci))}
@media(max-width:760px){.cmp .w{grid-template-columns:1fr}}
/* hikâye */
.sto .w{display:grid;grid-template-columns:1fr 1fr;gap:clamp(28px,6vw,90px);align-items:center}
.sto figure{margin:0;aspect-ratio:4/4.4;overflow:hidden;border-radius:var(--r)}
.sto figure img{width:100%;height:100%;object-fit:cover}
.sto h2{font-size:clamp(1.8rem,3.4vw,2.8rem);margin-top:14px}
.sto p{margin-top:16px;color:var(--mut);font-size:1.04rem;max-width:520px}
.sto blockquote{margin:24px 0 0;padding-left:16px;border-left:2px solid var(--ac);font-family:var(--fd);font-size:1.15rem}
@media(max-width:860px){.sto .w{grid-template-columns:1fr}}
/* avantajlar */
.prk{border-block:1px solid var(--ln)}
.prk ul{list-style:none;margin:0;padding:0;display:grid;grid-template-columns:repeat(4,1fr)}
.prk li{display:flex;gap:14px;padding:28px 22px;align-items:flex-start}
.prk li+li{border-left:1px solid var(--ln)}
.prk svg{width:26px;height:26px;color:var(--ac);margin-top:2px}
.prk h3{font:600 .98rem/1.3 var(--fb);letter-spacing:0;text-transform:none}
.prk p{font-size:.86rem;color:var(--mut);margin-top:4px}
@media(max-width:900px){.prk ul{grid-template-columns:1fr 1fr}.prk li:nth-child(3){border-left:0}.prk li:nth-child(n+3){border-top:1px solid var(--ln)}}
@media(max-width:520px){.prk li{padding:20px 12px;flex-direction:column;gap:8px}}
/* yorumlar */
.rvw .g{display:grid;grid-template-columns:repeat(3,1fr);gap:18px}
.rvw article{background:var(--card);border:1px solid var(--ln);border-radius:var(--r);padding:26px;display:flex;flex-direction:column;gap:14px}
.rvw blockquote{margin:0;font-size:1rem}
.rvw .rf{display:flex;justify-content:space-between;align-items:center;font-size:.85rem;color:var(--mut);margin-top:auto;gap:10px}
.rvw .rf b{color:var(--ink)}
.rsum{display:flex;align-items:center;gap:10px;font-size:.9rem;color:var(--mut)}.rsum b{font:700 1.6rem/1 var(--fd);color:var(--ink)}
@media(max-width:900px){.rvw .g{grid-template-columns:1fr;}.rvw article:nth-child(n+3){display:none}}
/* sss */
.faq .w{display:grid;grid-template-columns:.8fr 1.2fr;gap:clamp(24px,5vw,80px)}
.faq details{border-bottom:1px solid var(--ln)}
.faq summary{list-style:none;cursor:pointer;padding:20px 34px 20px 0;font-weight:600;position:relative}
.faq summary::-webkit-details-marker{display:none}
.faq summary::after{content:"";position:absolute;right:6px;top:50%;width:10px;height:10px;border-right:1.7px solid currentColor;border-bottom:1.7px solid currentColor;transform:translateY(-70%) rotate(45deg);transition:transform .2s}
.faq details[open] summary::after{transform:translateY(-30%) rotate(-135deg)}
.faq details p{padding:0 0 20px;color:var(--mut)}
@media(max-width:860px){.faq .w{grid-template-columns:1fr}}
/* alt bilgi */
.ft{background:var(--fbg,var(--dk));color:var(--fi,var(--dki));padding:clamp(48px,6vw,80px) 0 0;font-size:.92rem}
.ft a{text-decoration:none;opacity:.82}.ft a:hover{opacity:1;text-decoration:underline}
.ftg{display:grid;grid-template-columns:1.4fr 1fr 1fr 1.2fr;gap:30px}
.ft h4{font:600 .78rem/1 var(--fb);letter-spacing:.12em;text-transform:uppercase;margin-bottom:16px;color:inherit;opacity:.7}
.ft ul{list-style:none;margin:0;padding:0;display:grid;gap:10px}.ft li:empty{display:none}
.ft .lg{color:inherit}.ft .lg .ln{font-size:1.4rem}
.ft p{opacity:.8;margin-top:14px;max-width:320px}
.pay{display:flex;gap:8px;flex-wrap:wrap;margin-top:18px}
.pay span{border:1px solid currentColor;opacity:.6;border-radius:6px;padding:5px 9px;font-size:.74rem;font-weight:600}
.fb2{display:flex;justify-content:space-between;gap:16px;flex-wrap:wrap;border-top:1px solid rgba(127,127,127,.3);margin-top:44px;padding:20px 0 calc(20px + var(--mbh,0px));font-size:.82rem;opacity:.75}
.ft .spx-fl{display:flex;flex-wrap:wrap;gap:8px 18px;padding:10px 0;font-size:.85rem}
@media(max-width:860px){.ftg{grid-template-columns:1fr 1fr}.ftg>div:first-child{grid-column:1/-1}}
/* mobil alt çubuk */
.mb{display:none}
@media(max-width:760px){:root{--mbh:64px}
 .mb{display:grid;grid-template-columns:repeat(5,1fr);position:fixed;left:0;right:0;bottom:0;z-index:60;background:var(--bg);border-top:1px solid var(--ln);padding-bottom:env(safe-area-inset-bottom);height:calc(64px + env(safe-area-inset-bottom))}
 .mb a,.mb button{position:relative;display:flex;flex-direction:column;align-items:center;justify-content:center;gap:3px;font-size:.68rem;font-weight:500;text-decoration:none;background:none;border:0;color:var(--ink);cursor:pointer;padding:0}
 .mb svg{width:22px;height:22px}.mb [data-cc]{top:5px;right:calc(50% - 22px)}
 body{padding-bottom:calc(64px + env(safe-area-inset-bottom))}.spx-fab{display:none!important}}
/* görünümler */
.es-hid{display:none!important}
.es-view{min-height:60vh;padding-bottom:clamp(40px,6vw,90px)}
.cr{display:flex;gap:8px;flex-wrap:wrap;align-items:center;font-size:.83rem;color:var(--mut);padding:20px 0}
.cr a{text-decoration:none}.cr a:hover{color:var(--ink)}.cr b{color:var(--ink);font-weight:500}
.lv{display:grid;grid-template-columns:250px 1fr;gap:clamp(24px,3vw,44px);align-items:start}
.lv1 .lt,.lt{display:flex;justify-content:space-between;align-items:end;gap:16px;flex-wrap:wrap;margin-bottom:18px}
.lt h1{font-size:clamp(1.7rem,3vw,2.5rem)}.lt small{color:var(--mut)}
.lc{display:flex;gap:10px;align-items:center}
.lc label.so{display:flex;align-items:center;gap:8px;font-size:.86rem;color:var(--mut)}
.lc select{height:42px;border:1px solid var(--ln);border-radius:var(--rb);padding:0 12px;background:var(--card);color:var(--ink)}
.fbtn{display:none;min-height:42px;padding:0 16px;position:relative}.fbtn[data-n]:not([data-n=""])::after{content:attr(data-n);position:absolute;top:-7px;right:-7px;min-width:20px;height:20px;border-radius:10px;background:var(--ac);color:var(--aci);font-size:.7rem;display:grid;place-items:center}
.flt{position:sticky;top:96px;display:grid;gap:4px}
.fh{display:none}
.fg{border-bottom:1px solid var(--ln);padding:16px 0}
.fg h4{font:600 .82rem/1 var(--fb);text-transform:uppercase;letter-spacing:.1em;margin-bottom:12px;color:var(--ink)}
.ck{display:flex;align-items:center;gap:10px;padding:6px 0;cursor:pointer;font-size:.93rem}
.ck input{width:18px;height:18px;accent-color:var(--ink);margin:0;flex:none}
.ck small{margin-left:auto;color:var(--mut)}
.fp{display:flex;align-items:center;gap:8px}.fp input{width:100%;height:40px;border:1px solid var(--ln);border-radius:var(--rb);padding:0 10px;background:var(--card);min-width:0}
.fq{display:flex;flex-wrap:wrap;gap:6px;margin-top:10px}.fq button{border:1px solid var(--ln);background:none;border-radius:var(--rf,999px);padding:6px 10px;font-size:.78rem;cursor:pointer}
.fgo{display:none}
.chp{display:flex;flex-wrap:wrap;gap:8px;margin-bottom:18px}.chp:empty{display:none}
.chp button{display:inline-flex;align-items:center;gap:6px;border:0;background:var(--sf);border-radius:var(--rf,999px);padding:7px 10px 7px 13px;font-size:.82rem;cursor:pointer}.chp svg{width:14px;height:14px}
.chp .cl{background:none;text-decoration:underline}
@media(max-width:900px){.lv{grid-template-columns:1fr}.fbtn{display:inline-flex}
 .flt{position:fixed;inset:auto 0 0 0;top:auto;max-height:86vh;overflow:auto;background:var(--bg);z-index:90;padding:0 20px 20px;border-radius:16px 16px 0 0;transform:translateY(105%);transition:transform .3s;box-shadow:0 -20px 50px -20px rgba(0,0,0,.4)}
 body.fo .flt{transform:none}.fh{display:flex;justify-content:space-between;align-items:center;position:sticky;top:0;background:var(--bg);padding:16px 0;border-bottom:1px solid var(--ln);z-index:1}
 .fgo{display:flex;margin-top:16px;width:100%}.ib{border:0;background:none;width:40px;height:40px;display:grid;place-items:center;cursor:pointer}}
/* ürün detayı */
.pd{display:grid;grid-template-columns:1.1fr 1fr;gap:clamp(24px,4vw,64px);align-items:start}
.gal{display:grid;grid-template-columns:84px 1fr;gap:14px;position:sticky;top:96px}.gal.g1{grid-template-columns:1fr}.gal.g1 .gm{grid-column:1}
.gm{position:relative;grid-column:2;grid-row:1;aspect-ratio:4/5;overflow:hidden;border-radius:var(--r);background:var(--pib,var(--sf))}
.gm img{width:100%;height:100%;object-fit:var(--pfit,cover);transition:transform .35s}
.gt{grid-column:1;grid-row:1;display:flex;flex-direction:column;gap:10px}
.gt button{padding:0;border:1.5px solid transparent;border-radius:calc(var(--r)*.6);overflow:hidden;aspect-ratio:4/5;cursor:pointer;background:var(--pib,var(--sf))}
.gt button.on{border-color:var(--ink)}
.gt img{width:100%;height:100%;object-fit:var(--pfit,cover)}
.inf h1{font-size:clamp(1.7rem,3vw,2.5rem);margin:8px 0 10px}
.inf .prt{font-size:.88rem;margin-bottom:16px}.inf .prt span{color:var(--ink);font-weight:600}
.pp-l b{font-size:1.65rem}.pp-l s{font-size:1.05rem}.pp-l em{font-style:normal;font-size:.82rem;font-weight:600;color:var(--sale,var(--ac));background:color-mix(in srgb,var(--sale,var(--ac)) 12%,transparent);padding:4px 8px;border-radius:4px}
.ps{margin-top:12px;color:var(--mut)}
.op{margin-top:22px;border-radius:var(--rb)}
.op.er .ol{color:#c0392b}.op.er .ov button{border-color:#e3a19a}
.ol{font-size:.9rem;margin-bottom:10px;display:flex;gap:6px;align-items:baseline}.ol span{color:var(--mut)}
.sg{margin-left:auto;font-size:.82rem;color:var(--mut)}
.ov{display:flex;flex-wrap:wrap;gap:8px}
.ov button{min-width:52px;height:44px;padding:0 14px;border:1px solid var(--ln);background:var(--card);border-radius:var(--rb);cursor:pointer;font-size:.9rem}
.ov button.on{border-color:var(--ink);box-shadow:inset 0 0 0 1px var(--ink);font-weight:600}
.ov.sw button{min-width:0;width:40px;height:40px;padding:0;border-radius:50%;display:grid;place-items:center}
.ov.sw i{width:28px;height:28px;border-radius:50%;background:var(--c);box-shadow:inset 0 0 0 1px rgba(0,0,0,.12)}
.ov.sw button.on{box-shadow:0 0 0 2px var(--bg),0 0 0 3.5px var(--ink);border-color:transparent}
.stk{margin-top:18px;font-size:.88rem;display:flex;align-items:center;gap:8px}
.stk::before{content:"";width:8px;height:8px;border-radius:50%;background:#2f9e5b}.stk.s1::before{background:#e08a1f}.stk.s0::before{background:#b3b3b3}
.buy{display:flex;gap:10px;margin-top:16px}
.qt{display:flex;align-items:center;border:1px solid var(--ln);border-radius:var(--rb);height:52px}
.qt button{width:42px;height:100%;border:0;background:none;cursor:pointer;font-size:1.2rem}.qt span{min-width:28px;text-align:center;font-weight:600}
.add{flex:1;min-height:52px}
.fvb{position:static;width:52px;height:52px;border:1px solid var(--ln);box-shadow:none;border-radius:var(--rb);background:none}
.now{width:100%;margin-top:10px;min-height:52px}
.oe{color:#c0392b;font-size:.88rem;margin-top:8px;min-height:1em}
.dlv{list-style:none;margin:22px 0 0;padding:0;border:1px solid var(--ln);border-radius:var(--r);overflow:hidden}
.dlv li{display:flex;gap:12px;align-items:flex-start;padding:14px 16px;font-size:.88rem}.dlv li+li{border-top:1px solid var(--ln)}
.dlv svg{color:var(--ink);margin-top:1px}
.tbs{margin-top:clamp(40px,6vw,80px)}
.tl{display:flex;gap:28px;border-bottom:1px solid var(--ln);overflow-x:auto;scrollbar-width:none}
.tl button{background:none;border:0;padding:14px 0;font-weight:600;cursor:pointer;color:var(--mut);border-bottom:2px solid transparent;margin-bottom:-1px;white-space:nowrap}
.tl button.on{color:var(--ink);border-bottom-color:var(--ink)}
.tp{display:none;padding:26px 0;max-width:820px;color:var(--mut)}.tp.on{display:block}.tp p+p{margin-top:12px}
.ul{margin:16px 0 0;padding-left:20px;display:grid;gap:6px}
.spt{width:100%;border-collapse:collapse;font-size:.92rem}.spt th,.spt td{text-align:left;padding:12px 0;border-bottom:1px solid var(--ln)}.spt th{width:38%;font-weight:500;color:var(--ink)}
.rvs{display:grid;grid-template-columns:200px 1fr;gap:30px}
.rvt{display:grid;gap:6px;align-content:start}.rvt b{font:700 2.6rem/1 var(--fd);color:var(--ink)}
.rv{border-bottom:1px solid var(--ln);padding:0 0 18px;margin-bottom:18px}.rv div{display:flex;justify-content:space-between}.rv p{margin:10px 0 8px;color:var(--ink)}.rv b{color:var(--ink);font-weight:600;font-size:.9rem}.rv small{font-size:.8rem}
.rl{margin-top:clamp(40px,6vw,72px)}.rl h2{font-size:clamp(1.4rem,2.4vw,1.9rem)}
.sbb{display:none}
@media(max-width:900px){.pd{grid-template-columns:1fr}.gal{position:static;grid-template-columns:1fr}.gm{grid-column:1}.gt{grid-column:1;grid-row:2;flex-direction:row}.gt button{width:68px}.rvs{grid-template-columns:1fr}}
@media(max-width:760px){body.es-pd .sbb{display:flex;position:fixed;left:0;right:0;bottom:calc(64px + env(safe-area-inset-bottom));z-index:55;background:var(--bg);border-top:1px solid var(--ln);padding:10px 16px;gap:12px;align-items:center;justify-content:space-between}
 .sbb div{display:grid;min-width:0}.sbb small{font-size:.75rem;color:var(--mut);white-space:nowrap;overflow:hidden;text-overflow:ellipsis}.sbb .btn{min-height:46px;padding:0 20px}
 body.es-pd .es-view{padding-bottom:90px}}
/* sepet */
.cv,.cog{display:grid;grid-template-columns:1fr 380px;gap:clamp(24px,4vw,56px);align-items:start}
.cv h1,.dn h1,.ce h1{font-size:clamp(1.8rem,3vw,2.5rem)}.cv h1 small{font:400 .95rem var(--fb);color:var(--mut);letter-spacing:0;text-transform:none}
.fsb{margin:20px 0 8px;background:var(--sf);border-radius:var(--r);padding:16px 18px;font-size:.9rem}
.fsb p{display:flex;align-items:center;gap:8px}.fsb.ok svg{color:#2f9e5b}
.bar{height:6px;border-radius:3px;background:var(--ln);margin-top:10px;overflow:hidden}.bar i{display:block;height:100%;background:var(--ac);border-radius:3px;transition:width .4s}
.cls{list-style:none;margin:10px 0 0;padding:0}
.ci{display:grid;grid-template-columns:104px 1fr auto;gap:18px;padding:20px 0;border-bottom:1px solid var(--ln);align-items:start}
.cim{aspect-ratio:4/5;border-radius:calc(var(--r)*.7);overflow:hidden;background:var(--pib,var(--sf))}.cim img{width:100%;height:100%;object-fit:var(--pfit,cover)}
.cin{display:grid;gap:4px}.cin a{text-decoration:none}.cin small{color:var(--mut);font-size:.84rem}
.cia{display:flex;gap:18px;align-items:center;margin-top:10px;flex-wrap:wrap}
.qt-s{height:40px}.qt-s button{width:36px}
.ct{font-size:1.02rem}
.bk{margin-top:20px}
.cs{background:var(--card);border:1px solid var(--ln);border-radius:var(--r);padding:24px;position:sticky;top:96px}
.cs h2{font-size:1.3rem;margin-bottom:16px}.cs h2 small{font:400 .85rem var(--fb);color:var(--mut);letter-spacing:0;text-transform:none}
.sum{display:grid;gap:12px;font-size:.93rem}.sum div{display:flex;justify-content:space-between;gap:10px}.sum span{color:var(--mut)}
.sum .dc b{color:#2f9e5b}.gt2{border-top:1px solid var(--ln);padding-top:14px;margin-top:4px}.gt2 span{color:var(--ink)!important;font-weight:600}.gt2 b{font-size:1.3rem}
.sum>small{color:var(--mut);font-size:.78rem}
.cpf{margin-top:20px;display:grid;gap:8px}.cpf label{font-size:.85rem;font-weight:600}
.cpf div{display:flex;gap:8px}.cpf input{flex:1;min-width:0;height:46px;border:1px solid var(--ln);border-radius:var(--rb);padding:0 12px;background:var(--bg);text-transform:uppercase}
.cpf .btn-o{min-height:46px;padding:0 16px}.cpf p{font-size:.82rem;color:#2f9e5b;min-height:1em}.cpf p.er{color:#c0392b}
.bl{width:100%;margin-top:16px;min-height:54px}
.tr2{list-style:none;padding:0;margin:16px 0 0;display:flex;gap:18px;justify-content:center;font-size:.8rem;color:var(--mut)}.tr2 li{display:flex;gap:6px;align-items:center}.tr2 svg{width:16px;height:16px}
.ce{text-align:center;padding:clamp(40px,8vw,100px) 0;display:grid;justify-items:center;gap:14px}.ce p{color:var(--mut);max-width:420px}
.ei{width:84px;height:84px;border-radius:50%;background:var(--sf);display:grid;place-items:center}.ei svg{width:36px;height:36px}
@media(max-width:900px){.cv,.cog{grid-template-columns:1fr}.cs{position:static}.ci{grid-template-columns:84px 1fr;gap:14px}.ct{grid-column:2}}
/* ödeme */
.stp{list-style:none;padding:0;margin:4px 0 30px;display:flex;gap:6px;counter-reset:s}
.stp li{flex:1;display:flex;align-items:center;gap:10px;font-size:.88rem;color:var(--mut);padding-bottom:12px;border-bottom:2px solid var(--ln)}
.stp i{width:28px;height:28px;border-radius:50%;border:1.5px solid currentColor;display:grid;place-items:center;font-style:normal;font-weight:600;font-size:.8rem;flex:none}.stp i svg{width:15px;height:15px}
.stp li.on{color:var(--ink);border-color:var(--ink);font-weight:600}.stp li.on i{background:var(--ink);color:var(--bg);border-color:var(--ink)}
.stp li.ok{color:var(--ink);border-color:var(--ac)}.stp li.ok i{background:var(--ac);border-color:var(--ac);color:var(--aci)}
@media(max-width:600px){.stp span{display:none}.stp li{justify-content:center}}
.cof h2{font-size:1.4rem;margin-bottom:18px}
.fgr{display:grid;grid-template-columns:1fr 1fr;gap:14px}
.fl{display:grid;gap:6px}.fw{grid-column:1/-1}
.fl label{font-size:.85rem;font-weight:600}.fl label i{color:var(--sale,var(--ac));font-style:normal}
.fl input,.fl textarea{border:1px solid var(--ln);border-radius:var(--rb);padding:12px 14px;background:var(--card);min-height:48px;resize:vertical}
.fl .er,.fl input.er,.fl textarea.er{border-color:#c0392b;background:#fff6f5}
.nv{display:flex;justify-content:space-between;align-items:center;gap:14px;margin-top:26px;flex-wrap:wrap}
.rd{display:grid;gap:10px;margin-bottom:20px}
.ro{display:flex;gap:14px;align-items:center;padding:16px 18px;border:1px solid var(--ln);border-radius:var(--r);cursor:pointer;background:var(--card)}
.ro.on{border-color:var(--ink);box-shadow:inset 0 0 0 1px var(--ink)}
.ro input{width:20px;height:20px;accent-color:var(--ink);margin:0;flex:none}.ro span{display:grid;gap:2px;flex:1}.ro small{color:var(--mut);font-size:.83rem}.ro em{font-style:normal;font-weight:600;font-size:.9rem}
.adr{background:var(--sf);border-radius:var(--r);padding:16px 18px;font-size:.9rem;display:grid;gap:4px;justify-items:start}.adr small{color:var(--mut)}
.ck-l{align-items:flex-start;font-size:.88rem;margin-top:16px}.ck-l input{margin-top:2px}
.mls{list-style:none;margin:0 0 18px;padding:0;display:grid;gap:14px}
.mls li{display:grid;grid-template-columns:56px 1fr auto;gap:12px;align-items:center;font-size:.88rem}
.mls li span:nth-child(2){display:grid}.mls small{color:var(--mut)}
.mi{position:relative;width:56px;aspect-ratio:4/5;border-radius:8px;overflow:hidden;background:var(--pib,var(--sf))}.mi img{width:100%;height:100%;object-fit:var(--pfit,cover)}
.mi i{position:absolute;top:3px;right:3px;min-width:20px;height:20px;border-radius:10px;background:var(--ink);color:var(--bg);font:700 .7rem/20px var(--fb);text-align:center;font-style:normal}
@media(max-width:600px){.fgr{grid-template-columns:1fr}.nv{flex-direction:column-reverse;align-items:stretch}.nv .btn{width:100%}}
.dn{text-align:center;display:grid;justify-items:center;gap:14px;padding:clamp(30px,6vw,70px) 0;max-width:640px}
.dni{width:76px;height:76px;border-radius:50%;background:#2f9e5b;color:#fff;display:grid;place-items:center}.dni svg{width:38px;height:38px;stroke-width:2.2}
.dn>p{color:var(--mut)}.no{font:700 1.4rem/1 var(--fb);letter-spacing:.08em;border:1px dashed var(--ln);padding:14px 20px;border-radius:var(--rb)}
.dm{background:var(--sf);padding:10px 14px;border-radius:var(--rb);font-size:.85rem}
.tlm{list-style:none;padding:0;margin:14px 0;display:grid;grid-template-columns:repeat(4,1fr);gap:8px;width:100%;text-align:left}
.tlm li{border-top:3px solid var(--ln);padding-top:10px;display:grid;gap:2px;font-size:.85rem}.tlm li.on{border-color:#2f9e5b}.tlm small{color:var(--mut);font-size:.78rem}
.dsm{display:grid;grid-template-columns:1fr 1fr;gap:10px;width:100%}.dsm div{background:var(--card);border:1px solid var(--ln);border-radius:var(--r);padding:14px;display:grid;gap:4px;text-align:left}.dsm span{font-size:.8rem;color:var(--mut)}
@media(max-width:600px){.tlm{grid-template-columns:1fr 1fr}}
#es-toast{position:fixed;left:50%;bottom:calc(24px + var(--mbh,0px));transform:translate(-50%,20px);opacity:0;pointer-events:none;background:var(--ink);color:var(--bg);padding:13px 18px;border-radius:var(--rb);display:flex;gap:16px;align-items:center;font-size:.9rem;z-index:100;transition:opacity .25s,transform .25s;box-shadow:0 18px 40px -16px rgba(0,0,0,.5);max-width:calc(100% - 32px)}
#es-toast.on{opacity:1;transform:translate(-50%,0);pointer-events:auto}#es-toast a{color:inherit;font-weight:700}
body.es-pd #es-toast{bottom:calc(96px + var(--mbh,0px))}
#es-view h1:focus,#es-view [tabindex="-1"]:focus{outline:none}
@media(prefers-reduced-motion:reduce){*{transition:none!important;scroll-behavior:auto!important}}
"""
