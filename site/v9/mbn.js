(function(){var n=document.querySelector('.mbn');if(!n)return;
var p=location.pathname.replace(/index\.html$/,'/');
[].forEach.call(n.querySelectorAll('a[data-p]'),function(a){if(a.getAttribute('data-p')===p)a.classList.add('on')});
var m=n.querySelector('[data-mbn-menu]');
if(m)m.addEventListener('click',function(){var b=document.querySelector('.uw-bur');if(b)b.click()})})();
