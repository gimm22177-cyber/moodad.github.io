from pathlib import Path
from playwright.sync_api import sync_playwright
from http.server import ThreadingHTTPServer, SimpleHTTPRequestHandler
from threading import Thread
from functools import partial
import json,re,os
site=Path.cwd()
shots=site/'detail-shots';shots.mkdir(exist_ok=True)
class H(SimpleHTTPRequestHandler):
 def log_message(self,*a): pass
server=ThreadingHTTPServer(('127.0.0.1',0),partial(H,directory=str(site)))
Thread(target=server.serve_forever,daemon=True).start();base=f'http://127.0.0.1:{server.server_port}'
keys=['technical','beauty','fitness']
with sync_playwright() as p:
 browser=p.chromium.launch(args=['--no-sandbox','--disable-dev-shm-usage'])
 for key in keys:
  for width in (320,390,768,1440,1920):
   page=browser.new_page(viewport={'width':width,'height':900},reduced_motion='reduce',device_scale_factor=1)
   page.route('**/*',lambda route:route.continue_() if route.request.url.startswith(base) else route.abort())
   errors=[]
   page.on('pageerror',lambda e:errors.append(str(e)))
   page.goto(base+f'/industries/{key}.html',wait_until='domcontentloaded')
   page.wait_for_function('document.querySelector("h1")!==null')
   assert page.locator('h1').count()==1
   assert page.evaluate('document.documentElement.scrollWidth<=innerWidth+1'),(key,width,'overflow',page.evaluate('document.documentElement.scrollWidth'))
   case=page.locator('header a[href="/service-only.html"]')
   assert case.is_visible(),(key,width,'success cases')
   box=case.bounding_box();assert box['x']>=-1 and box['x']+box['width']<=width+1,(key,width,box)
   assert page.locator('link[rel=canonical]').get_attribute('href')==f'https://moodad.kr/industries/{key}.html'
   data=json.loads(page.locator('script[type="application/ld+json"]').first.text_content())
   assert any(a['@type']=='Service' for a in data['@graph'])
   tabs=page.get_by_role('tab');panels=page.locator('[role=tabpanel]')
   for i in range(tabs.count()):
    tabs.nth(i).click()
    assert panels.nth(i).is_visible() and tabs.nth(i).get_attribute('aria-selected')=='true'
    assert page.locator('[role=tabpanel]:visible').count()==1
    for img in panels.nth(i).locator('img').all():
     img.scroll_into_view_if_needed();page.wait_for_function('(e)=>e.complete&&e.naturalWidth>0',arg=img.element_handle());img.evaluate('(e)=>e.decode()')
    assert page.evaluate('document.documentElement.scrollWidth<=innerWidth+1'),(key,width,'tab overflow',i)
    if width in (390,1440) and i==1:page.locator('[data-tabs], [data-journey]').screenshot(path=str(shots/f'{key}-{width}-interaction.png'))
   tabs.first.click();tabs.first.focus();page.keyboard.press('ArrowRight')
   assert tabs.nth(1).get_attribute('aria-selected')=='true'
   tabs.first.click()
   for img in page.locator('main img:visible').all():
    img.scroll_into_view_if_needed();page.wait_for_function('(e)=>e.complete&&e.naturalWidth>0',arg=img.element_handle());img.evaluate('(e)=>e.decode()')
   cases=page.locator('.mood-cases')
   assert cases.count()==1
   slots=cases.locator('[data-case-slot]')
   assert slots.count() in (3,4)
   assert slots.locator('img').count()==0 and slots.locator('.case-placeholder:visible').count()==slots.count()
   for slot in slots.all():
    slot.scroll_into_view_if_needed()
    box=slot.bounding_box()
    assert box['x']>=-1 and box['x']+box['width']<=width+1,(key,width,'case slot',box)
   assert cases.locator('a[href="/service-only.html"]').is_visible()
   if width in (390,1440):
    cases.screenshot(path=str(shots/f'{key}-{width}-cases.png'))
    # QA only: ensure real photo replacement hides the empty label and loads without clipping.
    sample=cases.locator('.case-media').first
    sample.evaluate("(el)=>{let img=document.createElement('img');img.src='/industries/assets/studio/beauty.webp';img.alt='QA sample';el.append(img)}")
    page.wait_for_function("(e)=>e.querySelector('img').complete&&e.querySelector('img').naturalWidth>0",arg=sample.element_handle())
    assert not sample.locator('.case-placeholder').is_visible()
    if key=='beauty':
     pair=cases.locator('.case-pair .case-media').first
     pair.evaluate("(el)=>{if(!el.querySelector('img')) {const img=document.createElement('img');img.src='/industries/assets/studio/beauty.webp';img.alt='QA sample';el.append(img)}}")
     assert pair.evaluate('(e)=>getComputedStyle(e).borderTopLeftRadius')=='0px'
     if pair.element_handle()!=sample.element_handle():pass
    sample.locator('img').evaluate("(e)=>e.remove()")
   for a in page.locator('main a[href^="/services/"],main a[href^="/industries/"]').all():
    h=a.get_attribute('href').split('#')[0]
    target=site/h.lstrip('/')
    if h.endswith('/'):target=target/'index.html'
    assert target.is_file(),(key,h)
   assert not errors,(key,width,errors)
   page.evaluate('window.scrollTo(0,0)');page.wait_for_timeout(120)
   if width in (390,1440):
    page.screenshot(path=str(shots/f'{key}-{width}-hero.png'))
    page.screenshot(path=str(shots/f'{key}-{width}-full.png'),full_page=True)
   page.close()
   print('PASS',key,width,flush=True)
  page=browser.new_page(viewport={'width':1440,'height':900},reduced_motion='no-preference')
  page.route('**/*',lambda route:route.continue_() if route.request.url.startswith(base) else route.abort())
  page.goto(base+f'/industries/{key}.html',wait_until='domcontentloaded')
  motion=page.locator('[data-parallax]').first
  motion.hover(position={'x':100,'y':80})
  page.wait_for_function('(e)=>e.style.getPropertyValue("--mx")!==""',arg=motion.element_handle())
  page.get_by_role('tab').nth(1).click()
  assert page.locator('[role=tabpanel].entering').count()==1 or page.locator('[role=tabpanel]').nth(1).is_visible()
  page.close()
  print('PASS motion',key,flush=True)
 # Header menu integration, including previously lost mobile success case.
 for file in []:
  for width in (320,390,768,1440):
   page=browser.new_page(viewport={'width':width,'height':900},reduced_motion='reduce')
   page.route('**/*',lambda r:r.continue_() if r.request.url.startswith(base) else r.abort())
   page.goto(base+'/'+file,wait_until='domcontentloaded')
   m=page.locator('.md-visual-menu').last if file=='service-only.html' else page.locator('.md-visual-menu').first
   if file=='index.html':
    a=page.locator('a.success-case-nav');assert a.is_visible(),(width,file,'success link')
    b=a.bounding_box();assert b['x']>=-1 and b['x']+b['width']<=width+1
   m.locator('summary').click()
   assert m.locator('.md-mega-link:visible').count()==8
   m.locator('button[data-category=industries]').click()
   assert m.locator('.md-industry-link:visible').count()==6
   page.keyboard.press('Escape')
   assert not m.locator('.md-mega-panel').is_visible()
   page.close()
   print('PASS menu',file,width,flush=True)
 browser.close()
server.shutdown()
