from pathlib import Path
from playwright.sync_api import sync_playwright
from http.server import ThreadingHTTPServer,SimpleHTTPRequestHandler
from threading import Thread
from functools import partial
import json
site=Path.cwd()
class Handler(SimpleHTTPRequestHandler):
 def log_message(self,*args):pass
server=ThreadingHTTPServer(('127.0.0.1',0),partial(Handler,directory=str(site)))
Thread(target=server.serve_forever,daemon=True).start();base=f'http://127.0.0.1:{server.server_port}'
shots=site/'industry-shots';shots.mkdir(exist_ok=True)
with sync_playwright() as pw:
 browser=pw.chromium.launch(args=['--no-sandbox'])
 for filename in sorted((site/'industries').glob('*.html')):
  file=str(filename.relative_to(site))
  for width in (320,390,768,1440):
   page=browser.new_page(viewport={'width':width,'height':900},reduced_motion='reduce')
   page.route('**/*',lambda route:route.continue_() if route.request.url.startswith(base) else route.abort())
   page.goto(base+'/'+file,wait_until='networkidle')
   assert page.locator('h1').count()==1
   assert page.evaluate('document.documentElement.scrollWidth<=innerWidth+1'),(file,width,'overflow')
   images=page.locator('main img')
   for im in images.all():
    im.scroll_into_view_if_needed();assert im.evaluate('(e)=>e.complete && e.naturalWidth>0'),(file,width,'image')
   if filename.name!='index.html':
    tabs=page.locator('.track-tabs button')
    for i in range(tabs.count()):
     tabs.nth(i).click()
     assert page.locator('.track-panel').nth(i).is_visible(),(file,width,i)
     assert page.locator('.track-panel:visible').count()==1
    tabs.first.click()
    for href in page.locator('.recommendations a').evaluate_all('(els)=>els.map(e=>e.getAttribute("href"))'):
     assert (site/href.lstrip('/')).is_file(),href
   page.evaluate('window.scrollTo(0,0)')
   if width in (390,1440):page.screenshot(path=str(shots/(filename.stem+f'-{width}.png')),full_page=True)
   page.close()
  print('PASS',file,flush=True)
 for file in ['index.html','service-only.html','services/brand-blog.html']:
  for width in (320,360,390,600,768,1024,1440):
   page=browser.new_page(viewport={'width':width,'height':900},reduced_motion='reduce')
   page.route('**/*',lambda route:route.continue_() if route.request.url.startswith(base) else route.abort())
   page.goto(base+'/'+file,wait_until='domcontentloaded')
   m=page.locator('.md-visual-menu').last if file=='service-only.html' else page.locator('.md-visual-menu').first
   if file=='index.html':
    s=page.locator('a.success-case-nav'); assert s.is_visible(),(file,width,'missing success')
    b=s.bounding_box(); assert b['x']>=-1 and b['x']+b['width']<=width+1,(width,b)
   m.locator('summary').click();panel=m.locator('.md-mega-panel')
   assert panel.is_visible(),(file,width)
   b=panel.bounding_box();assert b['x']>=-1 and b['x']+b['width']<=width+1,(file,width,b)
   assert m.locator('.md-mega-link:visible').count()==8
   m.locator('button[data-category=industries]').click();assert m.locator('.md-industry-link:visible').count()==6
   page.wait_for_function("Array.from(document.querySelectorAll('.md-visual-menu[open] .md-industry-link img')).every(i=>i.complete&&i.naturalWidth>0)")
   for link in m.locator('.md-industry-link').all():
    assert (site/link.get_attribute('href').lstrip('/')).is_file()
   if width in (390,1440) and file=='index.html':page.screenshot(path=str(shots/('menu-'+str(width)+'.png')))
   page.keyboard.press('Escape'); assert not panel.is_visible()
   page.close()
  print('PASS',file,'menu',flush=True)
 browser.close()
server.shutdown()
