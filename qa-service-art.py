from pathlib import Path
from playwright.sync_api import sync_playwright
from http.server import ThreadingHTTPServer,SimpleHTTPRequestHandler
from threading import Thread
from functools import partial
from lxml import html
import json,xml.etree.ElementTree as ET
root=Path(__file__).resolve().parent; shots=root/'screens';shots.mkdir(exist_ok=True)
class Handler(SimpleHTTPRequestHandler):
 def log_message(self,*args):pass
server=ThreadingHTTPServer(('127.0.0.1',0),partial(Handler,directory=str(root)));Thread(target=server.serve_forever,daemon=True).start();base=f'http://127.0.0.1:{server.server_port}'
pages=sorted((root/'services').glob('*.html'));assert len(pages)==9
locs=[el.text for el in ET.parse(root/'sitemap.xml').findall('.//{*}loc')]
for p in pages:
 tree=html.fromstring(p.read_text());canonical=tree.xpath('//head/link[@rel="canonical"]/@href')[0];assert canonical in locs;assert len(tree.xpath('//h1'))==1
 assert '순위상승' not in p.read_text()
 graph=json.loads(tree.xpath('//script[@type="application/ld+json"]/text()')[0]);assert graph['@context']=='https://schema.org'
 for path in tree.xpath('//a/@href|//img/@src'):
  if path.startswith('/services/'):assert (root/path.lstrip('/')).exists(),(p,path)
 if p.name!='index.html':assert len(tree.xpath('//section[contains(@class,"faq-section")]//details'))==3
with sync_playwright() as pw:
 browser=pw.chromium.launch(headless=True,args=['--no-sandbox'])
 for p in pages:
  for w,h in [(1440,900),(1024,768),(768,900),(390,844),(320,800)]:
   page=browser.new_page(viewport={'width':w,'height':h},device_scale_factor=1,reduced_motion='reduce')
   page.route('**/*',lambda r:r.continue_() if r.request.url.startswith(base) else r.abort())
   errs=[];page.on('pageerror',lambda e:errs.append(str(e)))
   assert page.goto(base+'/services/'+p.name,wait_until='domcontentloaded').status==200
   page.wait_for_function('document.documentElement.classList.contains("enhanced")')
   page.wait_for_function("[...document.querySelectorAll('.hero img')].every(im=>im.complete&&im.naturalWidth>0)");page.evaluate("Promise.all([...document.querySelectorAll('.hero img')].map(im=>im.decode()))");page.wait_for_timeout(300)
   def widthcheck():
    r=page.evaluate('''() => ({w:document.documentElement.scrollWidth,v:innerWidth,clip:[...document.querySelectorAll('h1,h2,h3,button,summary')].filter(x=>x.getBoundingClientRect().width>0&&x.scrollWidth>x.clientWidth+2).map(x=>[x.innerText,x.scrollWidth,x.clientWidth])})''')
    assert r['w']<=w+1,(p.name,w,r);assert not r['clip'],(p.name,w,r)
   widthcheck()
   if w in (1440,390):page.screenshot(path=str(shots/f'{p.stem}-{w}-hero.png'))
   for tabs in page.locator('[data-tabs]').all():
    for n,btn in enumerate(tabs.locator('[data-tab]').all()):
     btn.click();assert tabs.locator(f'[data-panel="{n}"]').is_visible();assert tabs.locator('.tab-panel:visible').count()==1;widthcheck()
    tabs.locator('[data-tab="0"]').click();tabs.locator('[data-tab="0"]').press('ArrowRight');assert tabs.locator('[data-panel="1"]').is_visible()
   for btn in page.locator('[data-select-tab]').all():
    key,n=btn.get_attribute('data-select-tab').split(':');btn.click();assert page.locator(f'#{key}-panel{n}').is_visible()
   if p.name=='website-production.html':
    page.locator('[data-view="mobile"]').click();assert page.locator('[data-device]').get_attribute('data-mode')=='mobile';widthcheck()
    if w in (1440,390):page.locator('.showcase').scroll_into_view_if_needed();page.screenshot(path=str(shots/f'{p.stem}-{w}-mobile.png'))
    page.locator('[data-view="desktop"]').click();assert page.locator('[data-device]').get_attribute('data-mode')=='desktop'
   if p.name=='index.html':
    page.locator('[data-filter="content"]').click();assert page.locator('.directory-group:visible').count()==1
    page.locator('[data-filter="all"]').click();assert page.locator('.directory-group:visible').count()==3
   else:
    for d in page.locator('details').all():
     d.locator('summary').click();assert d.get_attribute('open') is not None;widthcheck();d.locator('summary').click();assert d.get_attribute('open') is None
   if w in (1440,390):
    page.locator('main>section:not(.hero)').first.scroll_into_view_if_needed();page.screenshot(path=str(shots/f'{p.stem}-{w}-body.png'))
    if p.name=='place-search.html':page.locator('.contact').scroll_into_view_if_needed();page.screenshot(path=str(shots/f'{p.stem}-{w}-contact.png'))
   assert not errs,(p,w,errs);page.close()
  print('PASS',p.name,flush=True)
 page=browser.new_page(viewport={'width':390,'height':844},java_script_enabled=False);page.route('**/*',lambda r:r.continue_() if r.request.url.startswith(base) else r.abort());page.goto(base+'/services/brand-blog.html');assert page.locator('.tab-panel:visible').count()==2;page.locator('.faq details summary').first.click();assert page.locator('.faq details').first.get_attribute('open') is not None;page.close()
 page=browser.new_page(viewport={'width':390,'height':844});page.route('**/*',lambda r:r.continue_() if r.request.url.startswith(base) else r.abort());page.goto(base+'/services/brand-blog.html');page.locator('.contact').scroll_into_view_if_needed();page.wait_for_timeout(950);assert page.locator('.contact-inner').evaluate('(el)=>getComputedStyle(el).opacity')=='1';page.close();browser.close()
server.shutdown();print('PASS — 45 viewport checks, interactive controls, metadata, no-JS and motion',flush=True)
