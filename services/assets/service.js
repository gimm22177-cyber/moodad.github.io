(() => {
  'use strict';
  const reduced = window.matchMedia('(prefers-reduced-motion: reduce)').matches;
  document.documentElement.classList.add('js');
  const menu = document.querySelector('.nav-services');
  if (menu) {
    document.addEventListener('click', e => { if (menu.open && !menu.contains(e.target)) menu.open = false; });
    document.addEventListener('keydown', e => { if (e.key === 'Escape' && menu.open) { menu.open = false; menu.querySelector('summary').focus(); } });
  }
  function activateGroup(root, btnSelector, panelSelector, listSelector, key) {
    const buttons = [...root.querySelectorAll(btnSelector)], panels = [...root.querySelectorAll(panelSelector)];
    const list = root.querySelector(listSelector);
    if (!buttons.length || buttons.length !== panels.length || !list) return null;
    root.classList.add('is-enhanced'); list.setAttribute('role', 'tablist');
    let index = 0;
    const prev = root.querySelector('[data-previous]'), next = root.querySelector('[data-next]');
    function select(i, focus = false, animate = true) {
      if (i < 0 || i >= buttons.length) return;
      index = i;
      buttons.forEach((button, j) => { button.setAttribute('role','tab'); button.setAttribute('aria-selected',j === i ? 'true' : 'false'); button.tabIndex = j===i?0:-1; });
      panels.forEach((panel,j) => {panel.setAttribute('role','tabpanel');panel.setAttribute('aria-labelledby',buttons[j].id);panel.hidden = j!==i;panel.classList.remove('is-entering');if(j===i&&animate&&!reduced){void panel.offsetWidth;panel.classList.add('is-entering');}});
      if (prev) prev.disabled = i === 0;
      if (next) next.disabled = i === buttons.length - 1;
      if (focus) buttons[i].focus();
    }
    buttons.forEach((button,i) => {button.addEventListener('click',()=>select(i));button.addEventListener('keydown', e => { let j=null; if (e.key==='ArrowRight'||e.key==='ArrowDown') j=(i+1)%buttons.length; if(e.key==='ArrowLeft'||e.key==='ArrowUp') j=(i-1+buttons.length)%buttons.length; if(e.key==='Home')j=0;if(e.key==='End')j=buttons.length-1;if(j!==null){e.preventDefault();select(j,true);} });});
    if(prev)prev.addEventListener('click',()=>select(index-1));if(next)next.addEventListener('click',()=>select(index+1));
    select(0,false,false);return select;
  }
  const offers = document.querySelector('[data-tabs]');
  const selectOffer = offers ? activateGroup(offers,'[data-tab]','[data-panel]','.switch-list','tab') : null;
  if(selectOffer)document.querySelectorAll('[data-choose-tab]').forEach(a=>a.addEventListener('click',()=>selectOffer(Number(a.dataset.chooseTab))));
  const process = document.querySelector('[data-process]');
  if(process)activateGroup(process,'[data-step]','[data-step-panel]','.step-list','step');
  const q = document.querySelector('[data-query-demo]');
  if(q) {
    const examples=[['대구 누수탐지','가까운 곳에서 해결 가능한 업체','작업 가능 지역 · 전문 분야 · 연락처'],['벽지에 물이 새는 이유','문제의 원인과 해결 방법','누수 점검 절차 · 실제 서비스 · 상담 방법'],['주차 가능한 대구 미용실','방문 전 확인할 이용 조건','주차 정보 · 영업시간 · 예약 안내']];
    const btns=[...q.querySelectorAll('[data-query]')],text=q.querySelector('[data-query-text]'),intent=q.querySelector('[data-query-intent]'),answer=q.querySelector('[data-query-answer]');
    btns.forEach((b,i)=>b.addEventListener('click',()=>{btns.forEach((c,j)=>c.setAttribute('aria-pressed',String(j===i)));[text.textContent,intent.textContent,answer.textContent]=examples[i];q.classList.remove('is-updating');void q.offsetWidth;q.classList.add('is-updating');}));
  }
  const device = document.querySelector('[data-device-demo]');
  if(device){const frame=device.querySelector('[data-device-frame]');const bs=[...device.querySelectorAll('[data-device]')];bs.forEach(b=>b.addEventListener('click',()=>{bs.forEach(c=>c.setAttribute('aria-pressed',String(c===b)));frame.classList.toggle('is-mobile',b.dataset.device==='mobile');}));}
  const filters=[...document.querySelectorAll('[data-filter]')], catalog=document.querySelector('.catalog-grid');
  if(filters.length && catalog){const cards=[...catalog.querySelectorAll('[data-category]')];function filter(v){filters.forEach(b=>b.setAttribute('aria-pressed',String(b.dataset.filter===v)));cards.forEach(c=>c.hidden=v!=='전체'&&c.dataset.category!==v);catalog.classList.remove('is-filtering');void catalog.offsetWidth;if(!reduced)catalog.classList.add('is-filtering');}filters.forEach(b=>b.addEventListener('click',()=>filter(b.dataset.filter)));document.querySelectorAll('[data-hub-select]').forEach(a=>a.addEventListener('click',()=>filter(a.dataset.hubSelect)));}
  // Only reveal elements near the viewport. Content remains visible with JS disabled.
  if(!reduced && 'IntersectionObserver' in window) {
    document.documentElement.classList.add('motion-ready');
    const observer=new IntersectionObserver(items=>items.forEach(item=>{if(item.isIntersecting){item.target.classList.add('is-visible');observer.unobserve(item.target);}}),{threshold:.12,rootMargin:'0px 0px -2% 0px'});
    document.querySelectorAll('[data-reveal]').forEach(el=>observer.observe(el));
  }
  const sectionNav=document.querySelector('.section-nav');
  if(sectionNav){const anchors=[...sectionNav.querySelectorAll('[data-section]')], sections=anchors.map(a=>document.getElementById(a.dataset.section));const progress=sectionNav.querySelector('.reading-progress');let pending=false;
    function measure(){pending=false;let active=0;const marker=sectionNav.offsetHeight+130;sections.forEach((s,i)=>{if(s&&s.getBoundingClientRect().top<=marker)active=i;});anchors.forEach((a,i)=>{a.classList.toggle('section-current',i===active);if(i===active)a.setAttribute('aria-current','location');else a.removeAttribute('aria-current');});const max=Math.max(1,document.documentElement.scrollHeight-innerHeight);progress.style.transform=`scaleX(${Math.max(0,Math.min(1,scrollY/max))})`;}
    function schedule(){if(!pending){pending=true;requestAnimationFrame(measure);}}window.addEventListener('scroll',schedule,{passive:true});window.addEventListener('resize',schedule,{passive:true});schedule();
  }
})();
