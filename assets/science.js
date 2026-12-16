(()=>{const u=(document.querySelector('link[rel=canonical]')||location).href;
const copy=async b=>{let ok=false;try{await navigator.clipboard.writeText(u);ok=true;}catch(e){}
  if(!ok){prompt('이 주소를 복사하세요',u);return;}const t=b.textContent;b.textContent='복사했어요';setTimeout(()=>b.textContent=t,1800);};
document.querySelectorAll('[data-copy]').forEach(b=>b.onclick=()=>copy(b));
document.querySelectorAll('[data-share]').forEach(b=>{if(!navigator.share){b.remove();return;}
  b.onclick=()=>navigator.share({title:b.dataset.title,url:u}).catch(()=>{});});})();
