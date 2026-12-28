from pathlib import Path
from playwright.sync_api import sync_playwright
from http.server import ThreadingHTTPServer,SimpleHTTPRequestHandler
from threading import Thread
from functools import partial
from lxml import html
site=Path(__file__).parent
class Handler(SimpleHTTPRequestHandler):
 def log_message(self,*args):pass
sv=ThreadingHTTPServer(('127.0.0.1',0),partial(Handler,directory=str(site)))
Thread(target=sv.serve_forever,daemon=True).start();base=f'http://127.0.0.1:{sv.server_port}'
pages=sorted(site.rglob('*.html'))
assert len(pages)==11
shots=site/'mega-qa-shots'; shots.mkdir(exist_ok=True)
with sync_playwright() as pw:
 browser=pw.chromium.launch(args=['--no-sandbox'])
 for path in pages:
  file=path.relative_to(site).as_posix()
  tree=html.fromstring(path.read_bytes())
  for menu in tree.xpath('//details[@data-md-mega]'):
   links=menu.xpath('.//a[@class="md-mega-link"]/@href');assert len(links)==len(set(links))==8
   assert all((site/u.lstrip('/')).is_file() for u in links)
  for w in [320,390,768,1024,1440]:
   page=browser.new_page(viewport={'width':w,'height':900},reduced_motion='reduce')
   page.route('**/*',lambda r:r.continue_() if r.request.url.startswith(base) else r.abort())
   page.goto(base+'/'+file,wait_until='domcontentloaded')
   m=page.locator('.md-mega').last if file=='service-only.html' else page.locator('.md-mega').first
   trigger=m.locator('summary'); assert trigger.is_visible(),(file,w,'trigger absent')
   trigger.click();p=m.locator('.md-mega-panel');assert p.is_visible(),(file,w,'panel absent')
   b=p.bounding_box(); assert b and b['x']>=-1 and b['x']+b['width']<=w+1,(file,w,b)
   assert m.locator('.md-mega-link').count()==8
   color=p.locator('.md-mega-link strong').first.evaluate("(el)=>getComputedStyle(el).color")
   assert all(int(x)>175 for x in color.replace('rgb(','').replace(')','').split(',')),(file,w,color)
   pt=p.locator('.md-mega-link').first.bounding_box()
   assert page.evaluate('(xy)=>!!document.elementFromPoint(xy[0],xy[1])?.closest(".md-mega-panel")',[pt['x']+5,pt['y']+10]),(file,w,'panel clipped')
   over=page.evaluate('''() => Array.from(document.querySelectorAll('.md-mega[open] .md-mega-link strong')).filter(e=>e.scrollWidth>e.clientWidth+2).map(e=>e.innerText)''')
   assert not over,(file,w,over)
   if file in ('index.html','services/brand-blog.html','service-only.html') and w in (320,390,1440):page.screenshot(path=str(shots/(file.replace('/','-')+f'-{w}.png')))
   page.keyboard.press('Escape');assert not p.is_visible()
   trigger.press('Enter');assert p.is_visible()
   m.locator('.md-mega-close').click();assert not p.is_visible()
   if file=='service-only.html':
    page.evaluate('window.scrollTo(0,400)'); mini=page.locator('.moodad-scroll-mini-nav .md-mega');mini.locator('summary').click()
    b=mini.locator('.md-mega-panel').bounding_box(); assert b and b['x']>=-1 and b['x']+b['width']<=w+1,(file,w,'mini',b)
    page.keyboard.press('Escape');assert not mini.locator('.md-mega-panel').is_visible()
   page.close()
  print('PASS',file,flush=True)
 browser.close()
sv.shutdown()
