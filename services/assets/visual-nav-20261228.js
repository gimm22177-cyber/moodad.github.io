/* Native disclosure keeps all real HTML links available without JavaScript. */
(() => {
  const menus = [...document.querySelectorAll('[data-md-mega]')];
  if (!menus.length) return;
  document.documentElement.classList.add('md-mega-js');
  const close = (menu, focus = false) => {
    if (!menu.open) return;
    menu.open = false;
    if (focus) menu.querySelector('summary')?.focus();
  };
  menus.forEach(menu => {
    menu.addEventListener('toggle', () => {
      if (menu.open) menus.filter(other => other !== menu).forEach(other => close(other));
    });
    menu.querySelector('.md-mega-close')?.addEventListener('click', () => close(menu, true));
    menu.addEventListener('focusout', event => {
      if (event.relatedTarget && !menu.contains(event.relatedTarget)) close(menu);
    });
    menu.querySelectorAll('a[href]').forEach(link => link.addEventListener('click', () => close(menu)));
  });
  document.addEventListener('pointerdown', event => {
    menus.forEach(menu => { if (!menu.contains(event.target)) close(menu); });
  });
  document.addEventListener('keydown', event => {
    if (event.key !== 'Escape') return;
    const open = menus.find(menu => menu.open);
    if (open) { event.preventDefault(); close(open, true); }
  });
})();
document.querySelectorAll('.md-visual-menu').forEach(menu=>{
 const tabs=[...menu.querySelectorAll('[data-category]')], panels=[...menu.querySelectorAll('[data-category-panel]')];
 function select(name){tabs.forEach(t=>{t.classList.toggle('active',t.dataset.category===name);t.setAttribute('aria-pressed',String(t.dataset.category===name));});panels.forEach(p=>p.hidden=p.dataset.categoryPanel!==name);}
 tabs.forEach(tab=>tab.addEventListener('click',()=>select(tab.dataset.category)));
 select('services');
});
