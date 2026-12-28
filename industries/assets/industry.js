document.querySelectorAll('[data-track]').forEach(track=>{
 const buttons=[...track.querySelectorAll('[role=tab]')],panels=[...track.querySelectorAll('[role=tabpanel]')];
 function set(i,focus=false){buttons.forEach((b,n)=>{b.setAttribute('aria-selected',String(n===i));b.tabIndex=n===i?0:-1;panels[n].hidden=n!==i;});if(focus)buttons[i].focus();}
 buttons.forEach((b,i)=>{b.addEventListener('click',()=>set(i));b.addEventListener('keydown',ev=>{let target=ev.key==='ArrowRight'||ev.key==='ArrowDown'?(i+1)%buttons.length:ev.key==='ArrowLeft'||ev.key==='ArrowUp'?(i+buttons.length-1)%buttons.length:ev.key==='Home'?0:ev.key==='End'?buttons.length-1:-1;if(target>=0){ev.preventDefault();set(target,true);}});});set(0);
});
if(!matchMedia('(prefers-reduced-motion: reduce)').matches && 'IntersectionObserver' in window){
 const observer=new IntersectionObserver(entries=>entries.forEach(entry=>{if(entry.isIntersecting){entry.target.classList.add('arrived');observer.unobserve(entry.target);}}),{threshold:0.12});
 document.querySelectorAll('.rec,.track,.hub-tile').forEach(el=>observer.observe(el));
}
if(matchMedia('(hover:hover) and (pointer:fine)').matches&&!matchMedia('(prefers-reduced-motion: reduce)').matches){
 document.querySelectorAll('.hero,.rec').forEach(el=>{
  let raf=0,x=0,y=0;el.dataset.motion='';
  const draw=()=>{raf=0;el.style.setProperty('--mx',x.toFixed(3));el.style.setProperty('--my',y.toFixed(3));};
  el.addEventListener('pointermove',e=>{const r=el.getBoundingClientRect();x=Math.max(-1,Math.min(1,(e.clientX-r.left)/r.width*2-1));y=Math.max(-1,Math.min(1,(e.clientY-r.top)/r.height*2-1));if(!raf)raf=requestAnimationFrame(draw);},{passive:true});
  el.addEventListener('pointerleave',()=>{x=y=0;if(!raf)raf=requestAnimationFrame(draw);});
 });
}
