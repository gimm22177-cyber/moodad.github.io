from pathlib import Path
from playwright.sync_api import sync_playwright
from http.server import ThreadingHTTPServer,SimpleHTTPRequestHandler
from threading import Thread
from functools import partial
import json
site=Path.cwd(); shots=site/'faq-shots';shots.mkdir(exist_ok=True)
class H(SimpleHTTPRequestHandler):
 def log_message(self,*a):pass
server=ThreadingHTTPServer(('127.0.0.1',0),partial(H,directory=str(site)))
Thread(target=server.serve_forever,daemon=True).start();base=f'http://127.0.0.1:{server.server_port}'
with sync_playwright() as p:
 browser=p.chromium.launch(args=['--no-sandbox','--disable-dev-shm-usage'])
 for key in ['professional','technical','beauty','education','food','fitness']:
  for width in (320,390,768,1440,1920):
   page=browser.new_page(viewport={'width':width,'height':900},reduced_motion='reduce')
   page.route('**/*',lambda route:route.continue_() if route.request.url.startswith(base) else route.abort())
   errors=[];page.on('pageerror',lambda e:errors.append(str(e)))
   page.goto(base+f'/industries/{key}.html',wait_until='domcontentloaded')
   faq=page.locator('#faq')
   assert faq.count()==1
   assert page.locator('header a[href="/service-only.html"]').is_visible()
   assert faq.locator('details').count()==6
   questions=faq.locator('summary')
   data=json.loads(page.locator('script[type="application/ld+json"]').first.text_content())['@graph']
   assert any(v['@type']=='Service' for v in data)
   part=next(v for v in data if v['@type']=='WebPageElement')
   for i,q in enumerate(questions.all()):
    q.scroll_into_view_if_needed()
    assert q.inner_text().strip()==part['mainEntity'][i]['name']
    q.click()
    details=faq.locator('details').nth(i)
    assert details.get_attribute('open') is not None
    ans=details.locator('.faq-answer')
    assert ans.is_visible() and ans.inner_text().strip()==part['mainEntity'][i]['acceptedAnswer']['text']
    assert page.evaluate('document.documentElement.scrollWidth<=innerWidth+1'),(key,width,i,'overflow')
    if i==0 and width in (390,1440):faq.screenshot(path=str(shots/f'{key}-{width}.png'))
    q.click();assert details.get_attribute('open') is None
   questions.first.focus();page.keyboard.press('Enter');assert faq.locator('details').first.get_attribute('open') is not None
   page.keyboard.press('Space');assert faq.locator('details').first.get_attribute('open') is None
   assert faq.locator('summary').first.evaluate('(e)=>getComputedStyle(e).cursor')=='pointer'
   assert not errors,(key,width,errors)
   assert page.locator('main .mood-cases').count()==1
   assert page.locator('main .closing').count()==1
   print('PASS',key,width,flush=True)
   page.close()
 browser.close()
server.shutdown()
