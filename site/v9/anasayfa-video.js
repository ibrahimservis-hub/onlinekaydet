(function(){var v=[].slice.call(document.querySelectorAll('video.z-vid'));if(!v.length)return;
var rm=window.matchMedia&&matchMedia('(prefers-reduced-motion: reduce)').matches;
if(rm){v.forEach(function(x){x.removeAttribute('autoplay');x.pause()});return}
if(!('IntersectionObserver' in window)){v.forEach(function(x){try{x.play()}catch(e){}});return}
var o=new IntersectionObserver(function(es){es.forEach(function(e){var x=e.target;if(e.isIntersecting){var p=x.play();if(p&&p.catch)p.catch(function(){})}else x.pause()})},{threshold:.3});
v.forEach(function(x){o.observe(x)})})();
