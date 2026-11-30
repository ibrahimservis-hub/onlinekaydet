(function(){var g=document.getElementById('z-ara-g');if(!g)return;var l=document.getElementById('z-ara-l'),y=document.querySelector('.z-ara-y'),li=[].slice.call(l.children);
function n(s){return s.toLocaleLowerCase('tr').normalize('NFD').replace(/[̀-ͯ]/g,'').replace(/ı/g,'i')}
li.forEach(function(x){x._k=n(x.textContent)});
function f(){var q=n(g.value.trim()),k=0;if(!q){l.hidden=true;y.hidden=true;return}
li.forEach(function(x){var on=x._k.indexOf(q)>-1;x.hidden=!on;if(on)k++});l.hidden=!k;y.hidden=!!k}
g.addEventListener('input',f);
g.addEventListener('keydown',function(e){if(e.key==='Enter'){var a=li.filter(function(x){return!x.hidden})[0];if(a&&!l.hidden){e.preventDefault();location.href=a.querySelector('a').href}}else if(e.key==='ArrowDown'){var b=li.filter(function(x){return!x.hidden})[0];if(b){e.preventDefault();b.querySelector('a').focus()}}else if(e.key==='Escape'){g.value='';f()}});
l.addEventListener('keydown',function(e){var v=li.filter(function(x){return!x.hidden}),i=v.indexOf(document.activeElement.parentNode);if(e.key==='ArrowDown'&&v[i+1]){e.preventDefault();v[i+1].querySelector('a').focus()}else if(e.key==='ArrowUp'){e.preventDefault();(i>0?v[i-1].querySelector('a'):g).focus()}});
})();
