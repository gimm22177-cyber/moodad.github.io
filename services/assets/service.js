/* Progressive enhancement: all content remains visible if scripts are disabled. */
(() => {
  if (!('IntersectionObserver' in window) || matchMedia('(prefers-reduced-motion: reduce)').matches) return;
  const elements = [...document.querySelectorAll('[data-reveal]')];
  if (!elements.length) return;
  const show = element => element.classList.add('is-visible');
  const observer = new IntersectionObserver(entries => {
    entries.forEach(entry => {
      if (entry.isIntersecting) { show(entry.target); observer.unobserve(entry.target); }
    });
  }, { rootMargin: '0px 0px -24px 0px', threshold: 0.06 });
  elements.forEach(element => {
    if (element.getBoundingClientRect().top < innerHeight) show(element);
    observer.observe(element);
  });
  document.documentElement.classList.add('motion-ready');
  // Safety fallback for unusual viewport/observer failures.
  window.setTimeout(() => { elements.forEach(show); observer.disconnect(); }, 12000);
})();
