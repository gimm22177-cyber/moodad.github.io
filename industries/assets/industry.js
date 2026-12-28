document.querySelectorAll('[data-track]').forEach(track=>{
 const buttons=[...track.querySelectorAll('[role=tab]')],panels=[...track.querySelectorAll('[role=tabpanel]')];
 function set(i,focus=false){buttons.forEach((b,n)=>{b.setAttribute('aria-selected',String(n===i));b.tabIndex=n===i?0:-1;panels[n].hidden=n!==i;});if(focus)buttons[i].focus();}
 buttons.forEach((b,i)=>{b.addEventListener('click',()=>set(i));b.addEventListener('keydown',ev=>{let target=ev.key==='ArrowRight'||ev.key==='ArrowDown'?(i+1)%buttons.length:ev.key==='ArrowLeft'||ev.key==='ArrowUp'?(i+buttons.length-1)%buttons.length:ev.key==='Home'?0:ev.key==='End'?buttons.length-1:-1;if(target>=0){ev.preventDefault();set(target,true);}});});set(0);
});
if(!matchMedia('(prefers-reduced-motion: reduce)').matches && 'IntersectionObserver' in window){
 const observer=new IntersectionObserver(entries=>entries.forEach(entry=>{if(entry.isIntersecting){entry.target.classList.add('arrived');observer.unobserve(entry.target);}}),{threshold:0.12});
 document.querySelectorAll('.rec,.track,.hub-tile').forEach(el=>observer.observe(el));
}
