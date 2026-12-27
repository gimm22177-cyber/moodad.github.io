from pathlib import Path
from playwright.sync_api import sync_playwright
from http.server import ThreadingHTTPServer, SimpleHTTPRequestHandler
from threading import Thread
from functools import partial
import json, re, xml.etree.ElementTree as ET
from lxml import html
root=Path(__file__).parent; services=root/'services'
shots=root/'shots';shots.mkdir(exist_ok=True)
class Handler(SimpleHTTPRequestHandler):
    def log_message(self,*args):pass
server=ThreadingHTTPServer(('127.0.0.1',0),partial(Handler,directory=str(root)))
Thread(target=server.serve_forever,daemon=True).start()
base=f'http://127.0.0.1:{server.server_port}'
pages=sorted(services.glob('*.html'))
urlset=ET.parse(root/'sitemap.xml'); locs=[el.text for el in urlset.findall('.//{*}loc')]
assert len(locs)==len(set(locs))==11,locs
for p in pages:
    src=p.read_text(); tree=html.fromstring(src)
    assert len(tree.xpath('//head/title'))==1 and len(tree.xpath('//h1'))==1
    canonical=tree.xpath('//head/link[@rel="canonical"]/@href')[0]
    assert canonical=='https://moodad.kr/services/'+('' if p.name=='index.html' else p.name)
    assert canonical in locs
    graph=json.loads(tree.xpath('//script[@type="application/ld+json"]/text()')[0])
    assert graph["@context"]=="https://schema.org"
    assert "순위상승" not in src and "순위 상승" not in src
    for href in tree.xpath('//a/@href'):
        if href.startswith('/services/'):
            path=root/href.lstrip('/')
            if str(path).endswith('services'):path=path/'index.html'
            assert path.exists(),(p,href)
    if p.name!='index.html':
        assert len(tree.xpath('//details'))==3 and len(tree.xpath('//figure[@data-photo-slot]'))==1
        assert len([n for n in graph["@graph"] if n["@type"]=="Service"])==1
with sync_playwright() as pw:
    browser=pw.chromium.launch(headless=True,args=['--no-sandbox'])
    for p in pages:
        for width,height in [(1440,900),(768,900),(390,844),(320,800)]:
            page=browser.new_page(viewport={"width":width,"height":height},device_scale_factor=1,reduced_motion='reduce')
            page.route('**/*',lambda route:route.continue_() if route.request.url.startswith(base) else route.abort())
            errors=[]
            page.on('pageerror', lambda ex:errors.append(str(ex)))
            resp=page.goto(base+'/services/'+p.name,wait_until='domcontentloaded')
            assert resp.status==200
            page.wait_for_timeout(100)
            r=page.evaluate("""() => ({ width:document.documentElement.scrollWidth,viewport:innerWidth,title:document.title,heading:document.querySelector('h1').innerText,css:getComputedStyle(document.querySelector('.hero')).backgroundColor,links:document.querySelectorAll('a').length })""")
            assert r["width"]<=width+1,(p.name,width,r)
            assert r['css']!='rgba(0, 0, 0, 0)',(p.name,width,'css absent')
            assert not errors,(p.name,width,errors)
            if p.name!="index.html":
                d=page.locator('details').first;d.locator('summary').click();assert d.get_attribute('open') is not None
                d.locator('summary').click();assert d.get_attribute('open') is None
            if width in (1440,390) and p.name in ('index.html','brand-blog.html','place-search.html','place-management.html','website-production.html'):
                page.screenshot(path=str(shots/f'{p.stem}-{width}.png'),full_page=False)
            page.close()
        print('PASS',p.name,flush=True)
    # normal motion, test reveal and no-script accessibility
    page=browser.new_page(viewport={"width":390,"height":844})
    page.route('**/*',lambda route:route.continue_() if route.request.url.startswith(base) else route.abort())
    page.goto(base+'/services/brand-blog.html')
    assert page.evaluate("document.documentElement.classList.contains('motion-ready')")
    page.locator('.service-list').scroll_into_view_if_needed()
    page.wait_for_timeout(750)
    assert page.locator('.service-list li').first.evaluate("(el)=>getComputedStyle(el).opacity")=='1'
    page.close()
    page=browser.new_page(java_script_enabled=False,viewport={"width":390,"height":844})
    page.goto(base+'/services/brand-blog.html')
    assert page.locator('.intro h2').is_visible()
    d=page.locator('details').first;d.locator('summary').click();assert d.get_attribute('open') is not None
    page.close();browser.close()
server.shutdown()
print("ALL 36 viewport tests + FAQ, schema, sitemap, motion, no-script checks passed")
