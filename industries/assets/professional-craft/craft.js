(() => {
 const reduced=matchMedia('(prefers-reduced-motion: reduce)');
 document.querySelectorAll('[data-journey]').forEach(j=>{
  const tabs=[...j.querySelectorAll('[role="tab"]')],panels=[...j.querySelectorAll('[role="tabpanel"]')];
  const select=(index,focus=false)=>{
   tabs.forEach((tab,i)=>{const active=i===index;tab.setAttribute('aria-selected',String(active));tab.tabIndex=active?0:-1;panels[i].hidden=!active;panels[i].classList.remove('entering');});
   if(!reduced.matches){requestAnimationFrame(()=>panels[index].classList.add('entering'));}
   if(focus)tabs[index].focus();
  };
  tabs.forEach((tab,i)=>{
   tab.addEventListener('click',()=>select(i));
   tab.addEventListener('keydown',e=>{const target=e.key==='ArrowRight'?(i+1)%tabs.length:e.key==='ArrowLeft'?(i+tabs.length-1)%tabs.length:e.key==='Home'?0:e.key==='End'?tabs.length-1:-1;if(target>=0){e.preventDefault();select(target,true)}})
  });
  select(0);
 });
 if(!reduced.matches && 'IntersectionObserver' in window){
  document.documentElement.classList.add('enhanced');
  const observer=new IntersectionObserver(entries=>entries.forEach(entry=>{if(entry.isIntersecting){entry.target.classList.add('visible');observer.unobserve(entry.target)}}),{threshold:.08,rootMargin:'0px 0px 35px'});
  document.querySelectorAll('[data-reveal]').forEach(x=>observer.observe(x));
 }
 if(!reduced.matches && matchMedia('(hover:hover) and (pointer:fine)').matches){
  document.querySelectorAll('[data-parallax]').forEach(el=>{
   let raf=0,x=0,y=0;
   const apply=()=>{raf=0;el.style.setProperty('--mx',x.toFixed(3));el.style.setProperty('--my',y.toFixed(3))};
   el.addEventListener('pointermove',e=>{const r=el.getBoundingClientRect();x=Math.max(-1,Math.min(1,2*(e.clientX-r.left)/r.width-1));y=Math.max(-1,Math.min(1,2*(e.clientY-r.top)/r.height-1));if(!raf)raf=requestAnimationFrame(apply)},{passive:true});
   el.addEventListener('pointerleave',()=>{x=y=0;if(!raf)raf=requestAnimationFrame(apply)});
  });
  const hero=document.querySelector('.hero');let scheduled=false;const scroll=()=>{if(!scheduled){scheduled=true;requestAnimationFrame(()=>{scheduled=false;if(scrollY<hero.offsetHeight*1.4)hero.style.setProperty('--sy',Math.max(0,Math.min(1,scrollY/hero.offsetHeight)).toFixed(3))})}};
  addEventListener('scroll',scroll,{passive:true});
 }
})();
