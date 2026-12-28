from pathlib import Path
from playwright.sync_api import sync_playwright
from http.server import ThreadingHTTPServer,SimpleHTTPRequestHandler
from threading import Thread
from functools import partial
import json,re
site=Path.cwd()
class Handler(SimpleHTTPRequestHandler):
 def log_message(self,*args):pass
server=ThreadingHTTPServer(('127.0.0.1',0),partial(Handler,directory=str(site)))
Thread(target=server.serve_forever,daemon=True).start()
base=f'http://127.0.0.1:{server.server_port}'
shots=site/'professional-craft-shots';shots.mkdir(exist_ok=True)
with sync_playwright() as pw:
 browser=pw.chromium.launch(args=['--no-sandbox'])
 for width,height in [(320,800),(360,850),(390,844),(768,1024),(1024,900),(1440,1000),(1920,1080)]:
  page=browser.new_page(viewport={'width':width,'height':height},reduced_motion='reduce')
  errors=[];page.on('pageerror',lambda error:errors.append(str(error)))
  page.route('**/*',lambda route:route.continue_() if route.request.url.startswith(base) else route.abort())
  page.goto(base+'/industries/professional.html',wait_until='networkidle')
  assert page.locator('h1').count()==1
  assert page.evaluate('document.documentElement.scrollWidth<=innerWidth+1'),(width,'overflow')
  assert page.locator('.case-link').is_visible()
  for el in page.locator('.mast-links>a').all():
   b=el.bounding_box();assert b['x']>=0 and b['x']+b['width']<=width+1,(width,'nav overflow',b)
  for im in page.locator('img:visible').all():
   im.scroll_into_view_if_needed();page.wait_for_function('(el)=>el.complete&&el.naturalWidth>0',arg=im.element_handle())
  for i in range(3):
   tab=page.locator('.journey-tabs button').nth(i)
   tab.click()
   panel=page.locator('.journey-panel').nth(i)
   assert panel.is_visible() and page.locator('.journey-panel:visible').count()==1,(width,i)
   assert page.evaluate('document.documentElement.scrollWidth<=innerWidth+1')
   if width in [390,1440]:
    panel.locator('.journey-art').scroll_into_view_if_needed()
    for im in panel.locator('img:visible').all():page.wait_for_function('(el)=>el.complete&&el.naturalWidth>0',arg=im.element_handle())
    panel.screenshot(path=str(shots/f'journey-{i}-{width}.png'))
  for href in page.locator('.service-piece a[href]').evaluate_all('(els)=>els.map(e=>e.getAttribute("href"))'):
   assert (site/href.lstrip('/')).is_file(),href
  page.locator('.journey-tabs button').nth(0).click()
  page.locator('.journey-tabs button').nth(0).focus();page.keyboard.press('ArrowRight')
  assert page.locator('.journey-panel').nth(1).is_visible()
  page.keyboard.press('End');assert page.locator('.journey-panel').nth(2).is_visible()
  page.locator('.journey-tabs button').first.click()
  for img in page.locator('img:visible').all():img.scroll_into_view_if_needed()
  page.evaluate('window.scrollTo(0,0)')
  if width in [390,1440]:
   page.screenshot(path=str(shots/f'hero-{width}.png'))
   page.screenshot(path=str(shots/f'full-{width}.png'),full_page=True)
  assert page.locator('.piece-web .web-monitor>img').evaluate("(e)=>getComputedStyle(e).position")=='static'
  assert not errors,errors
  print('PASS',width,flush=True)
  page.close()
 # Real motion and pointer test, independent of reduced motion.
 page=browser.new_page(viewport={'width':1440,'height':1000},reduced_motion='no-preference')
 page.route('**/*',lambda route:route.continue_() if route.request.url.startswith(base) else route.abort())
 page.goto(base+'/industries/professional.html',wait_until='networkidle')
 page.mouse.move(1200,350)
 page.wait_for_timeout(400)
 assert page.locator('.hero').evaluate("(e)=>parseFloat(e.style.getPropertyValue('--mx'))")>0
 page.locator('#j-tab-1').click()
 page.wait_for_function("document.querySelector('#j-panel-1').classList.contains('entering')")
 assert page.locator('#j-panel-1 .book-page').evaluate("(e)=>getComputedStyle(e).animationName")=='page-open'
 print('PASS pointer & panel motion',flush=True)
 browser.close()
server.shutdown()
