(() => {
  // No remote scripts, no synthetic measurements. Empty frames are replaced with real media later.
  const section=document.querySelector('.mood-cases');
  if(!section) return;
  const empty=[...section.querySelectorAll('.case-media')].some(el=>!el.querySelector('img'));
  if(!empty) section.querySelector('.case-note')?.remove();
  if(matchMedia('(prefers-reduced-motion: reduce)').matches || !('IntersectionObserver' in window))return;
  document.documentElement.classList.add('detail-ready');
  const observer=new IntersectionObserver(entries=>{
    entries.forEach(({isIntersecting,target})=>{
      if(!isIntersecting)return;
      target.setAttribute('data-case-seen','');observer.unobserve(target);
    });
  },{threshold:.25});
  section.querySelectorAll('.case-composition > *').forEach(el=>observer.observe(el));
})();
