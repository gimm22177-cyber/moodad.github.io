(()=>{const menus=[...document.querySelectorAll('[data-launch-menu]')];
const pop=typeof HTMLElement.prototype.showPopover==='function';
function panel(m,open){const el=m.querySelector('.ml-panel');if(pop){if(open&&!el.matches(':popover-open'))el.showPopover();if(!open&&el.matches(':popover-open'))el.hidePopover()}}
function close(m,focus=false){panel(m,false);m.open=false;if(focus)m.querySelector('summary').focus()}
function place(m){const r=m.querySelector('summary').getBoundingClientRect();m.style.setProperty('--ml-top',Math.max(8,Math.min(r.bottom+8,innerHeight-100))+'px')}
function preview(m,a){const i=m.querySelector('[data-ad-image]');if(i&&i.getAttribute('src')!==a.dataset.adPhoto){const src=a.dataset.adPhoto;i.dataset.pending=src;const preload=new Image();preload.onload=()=>{if(i.dataset.pending===src){i.src=src;i.animate?.([{opacity:.75},{opacity:1}],{duration:220})}};preload.src=src}else if(i){i.dataset.pending=a.dataset.adPhoto}m.querySelector('[data-ad-caption]').textContent=a.dataset.adTitle;m.querySelector('[data-ad-description]').textContent=a.dataset.adPreview;m.querySelector('[data-ad-preview-link]').href=a.href}
menus.forEach(m=>{const p=m.querySelector('.ml-panel');if(pop)p.setAttribute('popover','manual');const links=[...m.querySelectorAll('.ad-menu-link')];const warm=()=>{if(innerWidth>720&&links.length)preview(m,links.find(a=>a.hasAttribute('aria-current'))||links[0])};m.querySelector('summary').addEventListener('pointerenter',warm);m.querySelector('summary').addEventListener('focus',warm);links.forEach(a=>{if(a.getAttribute('href')===location.pathname)a.setAttribute('aria-current','page');a.addEventListener('pointerenter',()=>{if(innerWidth>720)preview(m,a)});a.addEventListener('focus',()=>{if(innerWidth>720)preview(m,a)})});
m.addEventListener('toggle',()=>{if(m.open){menus.filter(x=>x!==m).forEach(x=>close(x));place(m);panel(m,true);if(innerWidth>720&&links.length)preview(m,links.find(a=>a.hasAttribute('aria-current'))||links[0])}else panel(m,false)});
m.querySelector('.ml-close').addEventListener('click',()=>close(m,true));
m.querySelectorAll('.ml-panel a').forEach(a=>a.addEventListener('click',()=>close(m)));
});
document.addEventListener('pointerdown',e=>menus.forEach(m=>{if(m.open&&!m.contains(e.target))close(m)}));
document.addEventListener('keydown',e=>{if(e.key==='Escape'){const m=menus.find(x=>x.open);if(m){e.preventDefault();close(m,true)}}});
addEventListener('resize',()=>menus.filter(m=>m.open).forEach(m=>{place(m);if(innerWidth>720&&!m.querySelector('[data-ad-image]').src)preview(m,m.querySelector('.ad-menu-link'))}),{passive:true});
addEventListener('scroll',()=>menus.filter(m=>m.open).forEach(place),{passive:true});
document.querySelectorAll('[data-art-interactive]').forEach(g=>{const buttons=[...g.querySelectorAll('[data-art-choice]')];buttons.forEach(b=>b.addEventListener('click',()=>{buttons.forEach(x=>x.setAttribute('aria-pressed',String(x===b)));g.querySelectorAll('[data-art-pane]').forEach(p=>p.hidden=p.dataset.artPane!==b.dataset.artChoice)}))});
})();
