from pathlib import Path
from playwright.sync_api import sync_playwright
from http.server import ThreadingHTTPServer,SimpleHTTPRequestHandler
from threading import Thread
from functools import partial
from lxml import html
import json
root=Path(__file__).resolve().parent; shots=root/'process-screens';shots.mkdir(exist_ok=True)
class Handler(SimpleHTTPRequestHandler):
 def log_message(self,*args):pass
server=ThreadingHTTPServer(('127.0.0.1',0),partial(Handler,directory=str(root)));Thread(target=server.serve_forever,daemon=True).start();base=f'http://127.0.0.1:{server.server_port}'
pages=sorted(p for p in (root/'services').glob('*.html') if p.name!='index.html');assert len(pages)==8
for p in pages:
 tree=html.fromstring(p.read_text());assert len(tree.xpath('//section[contains(concat(" ",normalize-space(@class)," ")," workflow ")]'))==1;assert not tree.xpath('//section[contains(concat(" ",normalize-space(@class)," ")," process ")]')
 assert len(tree.xpath('//h1'))==1;assert tree.xpath('//head/link[@rel="canonical"]/@href')[0]=='https://moodad.kr/services/'+p.name
 assert json.loads(tree.xpath('//script[@type="application/ld+json"]/text()')[0])['@context']=='https://schema.org'
with sync_playwright() as pw:
 browser=pw.chromium.launch(headless=True,args=['--no-sandbox'])
 for p in pages:
  for w,h in [(1440,900),(1024,768),(768,900),(390,844),(320,800)]:
   page=browser.new_page(viewport={'width':w,'height':h},device_scale_factor=1,reduced_motion='reduce')
   page.route('**/*',lambda r:r.continue_() if r.request.url.startswith(base) else r.abort())
   errs=[];page.on('pageerror',lambda e:errs.append(str(e)))
   assert page.goto(base+'/services/'+p.name,wait_until='domcontentloaded').status==200
   page.wait_for_function('document.documentElement.classList.contains("enhanced")')
   region=page.locator('.workflow');region.scroll_into_view_if_needed()
   page.wait_for_function("!!document.querySelector('link[href*=process-20261227]').sheet")
   page.wait_for_function("[...document.querySelectorAll('.workflow img')].every(im=>im.complete&&im.naturalWidth>0)")
   page.evaluate("Promise.all([...document.querySelectorAll('.workflow img')].map(im=>im.decode()))")
   def widthcheck():
    r=page.evaluate('''() => ({w:document.documentElement.scrollWidth,v:innerWidth,clip:[...document.querySelectorAll('.workflow h2,.workflow h3,.workflow button,.workflow summary,.workflow [role=cell]')].filter(x=>x.getBoundingClientRect().width>0&&x.scrollWidth>x.clientWidth+2).map(x=>[x.innerText,x.scrollWidth,x.clientWidth])})''')
    assert r['w']<=w+1,(p.name,w,r);assert not r['clip'],(p.name,w,r)
   widthcheck()
   if w in (1440,390):region.screenshot(path=str(shots/f'{p.stem}-{w}.png'),animations='disabled')
   if p.name=='website-production.html':
    group=region.locator('[data-tabs]')
    for n,btn in enumerate(group.locator('[data-tab]').all()):
     btn.click();assert group.locator(f'[data-panel="{n}"]').is_visible();assert group.locator('[data-panel]:visible').count()==1;widthcheck()
     if w==1440:region.screenshot(path=str(shots/f'web-stage-{n}.png'),animations='disabled')
    group.locator('[data-tab="0"]').click();group.locator('[data-tab="0"]').press('ArrowRight');assert group.locator('[data-panel="1"]').is_visible()
   if p.name=='place-search.html':
    for d in region.locator('details').all():
     if d.get_attribute('open') is None: d.locator('summary').click()
     assert d.get_attribute('open') is not None;widthcheck()
     d.locator('summary').click();assert d.get_attribute('open') is None
   assert not errs,(p.name,w,errs)
   page.close()
  print('PASS',p.name,flush=True)
 page=browser.new_page(viewport={'width':390,'height':844},java_script_enabled=False);page.route('**/*',lambda r:r.continue_() if r.request.url.startswith(base) else r.abort());page.goto(base+'/services/website-production.html');assert page.locator('.workflow [data-panel]:visible').count()==4;page.close()
 browser.close()
server.shutdown();print('PASS - 40 page/viewport checks, stage interactions, metadata, fallback',flush=True)
