from pathlib import Path
from playwright.sync_api import sync_playwright
from http.server import ThreadingHTTPServer, SimpleHTTPRequestHandler
from threading import Thread
from functools import partial
from lxml import html
import json, xml.etree.ElementTree as ET
root=Path(__file__).resolve().parent; services=root/'services'; shots=root/'qa-v2-shots';shots.mkdir(exist_ok=True)
class Handler(SimpleHTTPRequestHandler):
 def log_message(self,*args):pass
server=ThreadingHTTPServer(('127.0.0.1',0),partial(Handler,directory=str(root)))
Thread(target=server.serve_forever,daemon=True).start();base=f'http://127.0.0.1:{server.server_port}'
pages=sorted(services.glob('*.html'));assert len(pages)==9
locs=[el.text for el in ET.parse(root/'sitemap.xml').findall('.//{*}loc')];assert len(locs)==len(set(locs))==11
for p in pages:
 src=p.read_text();tree=html.fromstring(src);canonical=tree.xpath('//head/link[@rel="canonical"]/@href')[0];assert canonical in locs;assert len(tree.xpath('//h1'))==1;assert '순위상승' not in src and '순위 상승' not in src
 graph=json.loads(tree.xpath('//script[@type="application/ld+json"]/text()')[0]);assert graph['@context']=='https://schema.org'
 for href in tree.xpath('//a/@href'):
  if href.startswith('/services/'):
   path=root/href.lstrip('/');assert path.exists(),(p,href)
 if p.name!='index.html': assert len(tree.xpath('//figure[@data-photo-slot]'))==1 and len(tree.xpath('//section[@id="questions"]//details'))==3
with sync_playwright() as pw:
 browser=pw.chromium.launch(headless=True,args=['--no-sandbox'])
 for p in pages:
  for w,h in [(1440,900),(1024,850),(768,900),(390,844),(320,800)]:
   page=browser.new_page(viewport={'width':w,'height':h},device_scale_factor=1,reduced_motion='reduce')
   page.route('**/*',lambda route:route.continue_() if route.request.url.startswith(base) else route.abort());errs=[];page.on('pageerror',lambda e:errs.append(str(e)))
   assert page.goto(base+'/services/'+p.name,wait_until='domcontentloaded').status==200
   page.wait_for_function('document.documentElement.classList.contains("js")'); page.locator('.hero').wait_for()
   page.wait_for_function("Array.from(document.querySelectorAll('.hero img')).every(im=>im.complete&&im.naturalWidth>0)")
   def widthcheck():
    r=page.evaluate('''() => ({w:document.documentElement.scrollWidth, v:innerWidth, clip:[...document.querySelectorAll('main h1 span, main h2, main h3')].filter(x=>x.getBoundingClientRect().width>0&&x.scrollWidth>x.clientWidth+2).map(x=>[x.innerText,x.scrollWidth,x.clientWidth])})''')
    assert r['w']<=w+1,(p.name,w,r,page.evaluate("Array.from(document.querySelectorAll('body *')).filter(el=>el.getBoundingClientRect().right>innerWidth+2 && el.getBoundingClientRect().width>0).slice(0,20).map(el=>[el.tagName,el.className,el.getBoundingClientRect().right])"));assert not r['clip'],(p.name,w,'clipped headings',r['clip'])
   widthcheck(); assert not errs,(p,w,errs)
   if w in (1440,390):page.screenshot(path=str(shots/f'{p.stem}-{w}-hero.png'))
   menu=page.locator('.nav-services');menu.locator('summary').click();assert menu.get_attribute('open') is not None;page.keyboard.press('Escape');assert menu.get_attribute('open') is None
   if p.name=='index.html':
    page.locator('[data-filter="콘텐츠 마케팅"]').click();assert page.locator('.catalog-card:visible').count()==3
    page.locator('[data-filter="홈페이지 제작"]').click();assert page.locator('.catalog-card:visible').count()==1
    page.locator('[data-filter="전체"]').click();assert page.locator('.catalog-card:visible').count()==8
    if w in (1440,390):page.locator('#catalog').scroll_into_view_if_needed();page.screenshot(path=str(shots/f'{p.stem}-{w}-catalog.png'))
   else:
    assert page.locator('.tab-panel:visible').count()==1
    for i in range(4):
     page.locator(f'[data-tab="{i}"]').click();assert page.locator(f'[data-panel="{i}"]').is_visible();assert page.locator('.tab-panel:visible').count()==1; widthcheck()
    page.locator('[data-tab="0"]').click();page.locator('[data-tab="0"]').press('ArrowRight');assert page.locator('[data-panel="1"]').is_visible()
    if w in (1440,390):page.locator('#service-offers').scroll_into_view_if_needed();page.screenshot(path=str(shots/f'{p.stem}-{w}-offers.png'))
    page.locator('[data-step="1"]').click();assert page.locator('[data-step-panel="1"]').is_visible();page.locator('[data-next]').click();assert page.locator('[data-step-panel="2"]').is_visible();page.locator('[data-previous]').click();assert page.locator('[data-step-panel="1"]').is_visible()
    if w in (1440,390) and p.name in ('brand-blog.html','place-search.html','website-production.html'):page.locator('#process').scroll_into_view_if_needed();page.screenshot(path=str(shots/f'{p.stem}-{w}-process.png'))
    d=page.locator('.faq details').first;d.locator('summary').click();assert d.get_attribute('open') is not None;d.locator('summary').click();assert d.get_attribute('open') is None
    if p.name=='place-search.html':
     page.locator('[data-query="2"]').click();assert '주차' in page.locator('[data-query-text]').inner_text();widthcheck()
    if p.name=='website-production.html':
     page.locator('[data-device="mobile"]').click();assert 'is-mobile' in page.locator('[data-device-frame]').get_attribute('class');widthcheck()
     if w in (1440,390):page.locator('.hero').scroll_into_view_if_needed();page.screenshot(path=str(shots/f'{p.stem}-{w}-mobile-demo.png'))
     page.locator('[data-device="desktop"]').click();assert 'is-mobile' not in page.locator('[data-device-frame]').get_attribute('class')
    if p.name=='search-ads.html':
     page.locator('[data-choose-tab="2"]').click();assert page.locator('[data-panel="2"]').is_visible()
   assert not errs,(p.name,w,errs);page.close()
  print('PASS',p.name,flush=True)
 page=browser.new_page(viewport={'width':390,'height':844},java_script_enabled=False)
 page.route('**/*',lambda r:r.continue_() if r.request.url.startswith(base) else r.abort());page.goto(base+'/services/brand-blog.html');assert page.locator('.tab-panel:visible').count()==4;assert page.locator('.step-panel:visible').count()==4;page.locator('.faq details summary').first.click();assert page.locator('.faq details').first.get_attribute('open') is not None;page.close()
 page=browser.new_page(viewport={'width':390,'height':844});page.route('**/*',lambda r:r.continue_() if r.request.url.startswith(base) else r.abort());page.goto(base+'/services/brand-blog.html');assert page.evaluate("document.documentElement.classList.contains('motion-ready')");page.locator('#service-offers').scroll_into_view_if_needed();page.wait_for_timeout(950);assert page.locator('#service-offers [data-reveal]').evaluate('(el)=>getComputedStyle(el).opacity')=='1';page.close();browser.close()
server.shutdown();print('PASS — 45 viewports + all interactions, metadata, no-JS and motion',flush=True)
