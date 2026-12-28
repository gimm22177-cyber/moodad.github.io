from pathlib import Path
from playwright.sync_api import sync_playwright
from http.server import ThreadingHTTPServer,SimpleHTTPRequestHandler
from threading import Thread
from functools import partial
root=Path(__file__).parent
class H(SimpleHTTPRequestHandler):
 def log_message(self,*a): pass
s=ThreadingHTTPServer(('127.0.0.1',0),partial(H,directory=str(root)))
Thread(target=s.serve_forever,daemon=True).start();base=f'http://127.0.0.1:{s.server_port}'
out=root/'hotfix-shots';out.mkdir(exist_ok=True)
with sync_playwright() as p:
 b=p.chromium.launch(headless=True,args=['--no-sandbox'])
 for w in (320,360,375,390,412,480,600,768,1440):
  page=b.new_page(viewport={'width':w,'height':844},reduced_motion='reduce')
  page.route('**/*',lambda r:r.continue_() if r.request.url.startswith(base) else r.abort())
  page.goto(base,wait_until='domcontentloaded')
  case=page.locator('.topbar .topnav>a.success-case-nav')
  assert case.is_visible(),(w,'case missing')
  assert case.get_attribute('href')=='service-only.html'
  for selector in ('.topbar .brand','.topbar .md-mega-trigger','.topbar .topnav>a.success-case-nav','.topbar .topnav>a.moodad-direct-contact-nav'):
   bb=page.locator(selector).bounding_box()
   assert bb and bb['x']>=-1 and bb['x']+bb['width']<=w+1,(w,selector,bb)
  page.evaluate('window.scrollTo(0,700)')
  assert case.is_visible()
  page.locator('.topbar .md-mega-trigger').click();assert page.locator('.topbar .md-mega-panel').is_visible()
  page.keyboard.press('Escape');assert not page.locator('.topbar .md-mega-panel').is_visible()
  if w in (320,390,1440):page.screenshot(path=str(out/f'{w}.png'))
  print('PASS',w,flush=True);page.close()
 b.close()
s.shutdown()
