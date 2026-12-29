from pathlib import Path
from playwright.sync_api import sync_playwright
from http.server import ThreadingHTTPServer,SimpleHTTPRequestHandler
from threading import Thread
from functools import partial
import json, traceback
site=Path.cwd(); shots=site/'launch-shots';shots.mkdir(exist_ok=True)
class H(SimpleHTTPRequestHandler):
 def log_message(self,*a):pass
server=ThreadingHTTPServer(('127.0.0.1',0),partial(H,directory=str(site)))
Thread(target=server.serve_forever,daemon=True).start();base=f'http://127.0.0.1:{server.server_port}'
services=['place-management','place-search','daangn-marketing','search-ads','brand-blog','website-production','social-marketing','review-marketing']
industries=['professional','technical','beauty','education','food','fitness']
paths=['/','/service-only.html','/services/','/industries/']+[f'/services/{s}.html' for s in services]+[f'/industries/{s}.html' for s in industries]
fails=[]
with sync_playwright() as p:
 browser=p.chromium.launch(args=['--no-sandbox','--disable-dev-shm-usage'])
 for path in paths:
  for width in (320,390,768,1440):
   name=path.strip('/').replace('/','-').replace('.html','') or 'home'
   page=browser.new_page(viewport={'width':width,'height':900},reduced_motion='reduce')
   page.route('**/*',lambda r:r.continue_() if r.request.url.startswith(base) else r.abort())
   errors=[];page.on('pageerror',lambda e:errors.append(str(e)))
   try:
    res=page.goto(base+path,wait_until='domcontentloaded',timeout=20000)
    assert res.status==200
    page.wait_for_timeout(200)
    for kind,num in [('services',8),('industries',6)]:
     menu=page.locator(f'.top-actions .ml-menu[data-menu-kind="{kind}"]').first if path=='/service-only.html' else page.locator(f'.ml-menu[data-menu-kind="{kind}"]:visible').first
     assert menu.count(), 'menu hidden'
     menu.locator('summary').click(timeout=4000)
     panel=menu.locator('.ml-panel')
     panel.wait_for(state='visible',timeout=3000)
     page.wait_for_timeout(100)
     box=panel.bounding_box();assert box and box['x']>=-1 and box['x']+box['width']<=width+1 and box['y']>=-1 and box['y']+box['height']<=901,('panel outside viewport',box)
     assert panel.locator('.ad-menu-link').count()==num
     link=panel.locator('.ad-menu-link').first
     link.scroll_into_view_if_needed()
     link.click(trial=True,timeout=3500)
     if width>720:
      im=panel.locator('[data-ad-image]')
      im.evaluate('(img)=>img.decode().catch(()=>{})')
      assert im.evaluate('(img)=>img.naturalWidth>0')
      panel.locator('.ad-menu-link').last.hover()
      assert panel.locator('[data-ad-caption]').text_content()==panel.locator('.ad-menu-link').last.get_attribute('data-ad-title')
     if path=='/' and width in (390,1440):page.screenshot(path=str(shots/f'menu-{kind}-{width}.jpg'),quality=84)
     page.keyboard.press('Escape')
     panel.wait_for(state='hidden',timeout=3000)
    if path=='/':
     assert page.locator('header a.success-case-nav').is_visible(),'home success link missing'
     assert page.locator('#marketing-directory .ad-directory-link').count()==14
    if path.startswith('/industries/') and path.endswith('.html'):
     assert page.locator('header a[href="/service-only.html"]:visible').is_visible(),'industry success link missing'
     faq=page.locator('#faq')
     assert faq.count()==1 and faq.locator('details').count() in (6,7)
     q=faq.locator('summary').first
     q.click()
     assert faq.locator('details').first.get_attribute('open') is not None
     q.click()
     assert faq.locator('details').first.get_attribute('open') is None
     assert page.locator('.mood-cases').count()==1
    if path.startswith('/services/') and path.endswith('.html'):
     assert page.locator('.st-main h1').count()==1
     assert page.locator('.st-faq .st-detail').count()>=3
     q=page.locator('.st-faq summary').first
     q.click()
     assert q.locator('..').get_attribute('open') is not None
     q.click()
     assert q.locator('..').get_attribute('open') is None
     for tab in page.locator('[data-st-tab]').all():
      tab.click()
      i=tab.get_attribute('data-st-tab')
      assert page.locator(f'[data-st-page="{i}"]').is_visible()
     for g in page.locator('[data-art-interactive]').all():
      for button in g.locator('[data-art-choice]').all():
       button.click(timeout=3500);assert button.get_attribute('aria-pressed')=='true'
       i=button.get_attribute('data-art-choice')
       if g.locator(f'[data-art-pane="{i}"]').count():assert g.locator(f'[data-art-pane="{i}"]').is_visible()
      g.locator('[data-art-choice]').first.click(timeout=3500)
     assert page.locator('.st-case').count()==1
     assert not page.locator('.st-case').is_visible()
     page.evaluate('scrollTo(0,0)')
     if width in (390,1440):
      page.wait_for_timeout(150)
      page.screenshot(path=str(shots/f'{name}-{width}.jpg'),quality=86)
     for im in page.locator('.st-main img').all():
      im.scroll_into_view_if_needed()
      im.evaluate('(img)=>img.decode().catch(()=>{})')
      assert im.evaluate('(img)=>img.naturalWidth>0'),im.get_attribute('src')
    if path not in ('/','/service-only.html'):
     assert page.evaluate('document.documentElement.scrollWidth<=innerWidth+1'),('page overflow',page.evaluate('document.documentElement.scrollWidth'),page.evaluate('Array.from(document.querySelectorAll("body *")).filter(e=>e.getBoundingClientRect().right>innerWidth+1&&e.getBoundingClientRect().width>0).slice(0,12).map(e=>[e.tagName,e.className,e.getBoundingClientRect().right])'))
     assert not errors,errors
    if path in ('/services/','/industries/') and width in (390,1440):
     page.evaluate('scrollTo(0,0)');page.screenshot(path=str(shots/f'{name}-{width}.jpg'),quality=84)
    print('PASS' ,path,width,flush=True)
   except Exception as e:
    fails.append([path,width,str(e)]);print('FAIL',path,width,str(e),traceback.format_exc(),flush=True)
    try:page.screenshot(path=str(shots/f'FAIL-{name}-{width}.jpg'),quality=75)
    except:pass
   finally:page.close()
 browser.close()
server.shutdown()
(shots/'results.json').write_text(json.dumps(fails,ensure_ascii=False,indent=2))
if fails:raise SystemExit(f'{len(fails)} QA failures')
