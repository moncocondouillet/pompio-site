(() => {
const focus = document.querySelector('.duo');
if (!focus) return;
const phones = [...focus.querySelectorAll('.phone')];
const toggles = [...focus.querySelectorAll('.switcher button')];
const dialog = document.querySelector('.zoom');
const shots = [...phones,...document.querySelectorAll('.showcase .device')];
const unique=shots.filter((s,i)=>shots.findIndex(x=>x.querySelector('img').src===s.querySelector('img').src)===i);
let index = 0;
const select = i => {
  focus.dataset.active = i;
  toggles.forEach((b,j)=>b.setAttribute('aria-pressed',String(i===j)));
};
toggles.forEach((b,i)=>b.onclick=()=>select(i));
const update = i => {
  index=(i+unique.length)%unique.length;
  const shot=unique[index].querySelector('img');
  dialog.querySelector('img').src=shot.src;
  dialog.querySelector('img').alt=shot.alt;
  dialog.querySelector('strong').textContent=unique[index].dataset.title || unique[index].closest('figure').querySelector('figcaption b').textContent;
};
shots.forEach((s,i)=>{
  if(i>=2){
    s.setAttribute('role','button');s.tabIndex=0;
    s.setAttribute('aria-label','Agrandir · '+s.closest('figure').querySelector('figcaption b').textContent);
    s.onkeydown=e=>{if(e.key==='Enter'||e.key===' '){e.preventDefault();s.click()}};
  }
  s.onclick=()=>{if(i<2)select(i); update(unique.findIndex(x=>x.querySelector('img').src===s.querySelector('img').src));dialog.showModal()};
});
dialog.querySelector('.prev').onclick=()=>update(index-1);
dialog.querySelector('.next').onclick=()=>update(index+1);
dialog.querySelector('.close').onclick=()=>dialog.close();
dialog.onkeydown=e=>{if(e.key==='ArrowRight')update(index+1);if(e.key==='ArrowLeft')update(index-1)};
let touch;
dialog.addEventListener('touchstart',e=>{touch=e.touches.length===1?e.touches[0].clientX:null},{passive:true});
dialog.addEventListener('touchend',e=>{if(touch==null)return;const d=e.changedTouches[0].clientX-touch;if(Math.abs(d)>65)update(index+(d<0?1:-1));touch=null},{passive:true});
dialog.onclick=e=>{if(e.target===dialog)dialog.close()};
})();
