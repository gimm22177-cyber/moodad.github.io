(()=>{"use strict";
document.documentElement.classList.add("enhanced");
const groups=Array.from(document.querySelectorAll("[data-tabs]"));
function activate(group,n,focus=false){
 const tabs=Array.from(group.querySelectorAll("[data-tab]")),panels=Array.from(group.querySelectorAll("[data-panel]"));
 tabs.forEach((tab,i)=>{tab.setAttribute("aria-selected",String(i===n));tab.tabIndex=i===n?0:-1;});
 panels.forEach((panel,i)=>{panel.hidden=i!==n;panel.classList.toggle("is-active",i===n);});
 if(focus)tabs[n]?.focus({preventScroll:true});
}
groups.forEach(group=>{
 const tabs=Array.from(group.querySelectorAll("[data-tab]"));
 activate(group,0);
 tabs.forEach((tab,i)=>{
  tab.addEventListener("click",()=>activate(group,i));
  tab.addEventListener("keydown",ev=>{
   let n; if(ev.key==="ArrowRight"||ev.key==="ArrowDown")n=(i+1)%tabs.length;else if(ev.key==="ArrowLeft"||ev.key==="ArrowUp")n=(i+tabs.length-1)%tabs.length;else if(ev.key==="Home")n=0;else if(ev.key==="End")n=tabs.length-1;else return;
   ev.preventDefault();activate(group,n,true);
  });
 });
});
document.querySelectorAll("[data-select-tab]").forEach(button=>button.addEventListener("click",()=>{
 const [id,n]=button.dataset.selectTab.split(":");
 const group=document.getElementById(id+"-tab0")?.closest("[data-tabs]");
 if(group){activate(group,Number(n),true);group.scrollIntoView({block:"center",behavior:matchMedia("(prefers-reduced-motion: reduce)").matches?"instant":"smooth"});}
}));
document.querySelectorAll("[data-device]").forEach(stage=>{
 stage.querySelectorAll("[data-view]").forEach(btn=>btn.addEventListener("click",()=>{
  stage.dataset.mode=btn.dataset.view;
  stage.querySelectorAll("[data-view]").forEach(b=>b.setAttribute("aria-pressed",String(b===btn)));
 }));
});
document.querySelectorAll("[data-filter]").forEach(btn=>btn.addEventListener("click",()=>{
 document.querySelectorAll("[data-filter]").forEach(b=>b.setAttribute("aria-pressed",String(b===btn)));
 document.querySelectorAll("[data-group]").forEach(g=>g.hidden=btn.dataset.filter!=="all"&&g.dataset.group!==btn.dataset.filter);
}));
const targets=document.querySelectorAll("[data-reveal]");
if("IntersectionObserver" in window&&!matchMedia("(prefers-reduced-motion: reduce)").matches){
 const obs=new IntersectionObserver(entries=>entries.forEach(x=>{if(x.isIntersecting){x.target.classList.add("revealed");obs.unobserve(x.target);}}),{rootMargin:"0px 0px 15% 0px",threshold:0});
 targets.forEach(el=>obs.observe(el));
}else targets.forEach(el=>el.classList.add("revealed"));
})();
