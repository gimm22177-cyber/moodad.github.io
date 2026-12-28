(() => {
 const reduced=matchMedia('(prefers-reduced-motion: reduce)');
 document.querySelectorAll('[data-tabs]').forEach(group=>{
  const tabs=[...group.querySelectorAll('[role=tab]')],panels=[...group.querySelectorAll('[role=tabpanel]')];
  const show=(idx,focus=false)=>{
   tabs.forEach((tab,i)=>{
    const active=i===idx;
    tab.setAttribute('aria-selected',String(active));tab.tabIndex=active?0:-1;
    panels[i].hidden=!active;panels[i].classList.remove('entering');
   });
   if(!reduced.matches)requestAnimationFrame(()=>panels[idx].classList.add('entering'));
   if(focus)tabs[idx].focus();
  };
  tabs.forEach((tab,i)=>{
   tab.addEventListener('click',()=>show(i));
   tab.addEventListener('keydown',e=>{
    const target=e.key==='ArrowRight'||e.key==='ArrowDown'?(i+1)%tabs.length:e.key==='ArrowLeft'||e.key==='ArrowUp'?(i+tabs.length-1)%tabs.length:e.key==='Home'?0:e.key==='End'?tabs.length-1:-1;
    if(target!==-1){e.preventDefault();show(target,true)}
   });
  });
  show(0);
 });
 if(!reduced.matches && 'IntersectionObserver' in window){
  document.documentElement.classList.add('enhanced');
  const observer=new IntersectionObserver(entries=>entries.forEach(entry=>{if(entry.isIntersecting){entry.target.classList.add('visible');observer.unobserve(entry.target)}}),{threshold:.06,rootMargin:'0px 0px 25px'});
  document.querySelectorAll('[data-reveal]').forEach(x=>observer.observe(x));
 }
 if(!reduced.matches && matchMedia('(hover:hover) and (pointer:fine)').matches){
  document.querySelectorAll('[data-parallax]').forEach(el=>{
   let raf=0,x=0,y=0;
   const apply=()=>{raf=0;el.style.setProperty('--mx',x.toFixed(3));el.style.setProperty('--my',y.toFixed(3))};
   el.addEventListener('pointermove',e=>{const r=el.getBoundingClientRect();x=2*(e.clientX-r.left)/r.width-1;y=2*(e.clientY-r.top)/r.height-1;if(!raf)raf=requestAnimationFrame(apply)},{passive:true});
   el.addEventListener('pointerleave',()=>{x=y=0;if(!raf)raf=requestAnimationFrame(apply)});
  });
 }
})();
