import unittest,os,json,csv
from pathlib import Path
from playwright.sync_api import sync_playwright
R=Path(__file__).resolve().parents[1]
class DashboardTests(unittest.TestCase):
 def check_viewport(self,w,h):
  with sync_playwright() as p:
   kwargs={'args':['--no-sandbox']}; exe=os.environ.get('CHROMIUM_PATH');
   if exe:kwargs['executable_path']=exe
   b=p.chromium.launch(**kwargs);page=b.new_page(viewport={'width':w,'height':h},accept_downloads=True);errors=[];page.on('pageerror',lambda e:errors.append(str(e)))
   page.route('https://fonts.googleapis.com/**',lambda r:r.abort());page.route('https://fonts.gstatic.com/**',lambda r:r.abort());page.set_content((R/'index.html').read_text());self.assertEqual(page.locator('#records tr').count(),46)
   for k,n in [('effective',12),('effective_qualified',1),('insufficient_information',12),('partially_effective',11),('not_effective',7),('not_applicable',3)]:
    page.select_option('#category',k);self.assertEqual(page.locator('#records tr').count(),n)
   page.click('#reset');page.fill('#search','10.2');self.assertEqual(page.locator('#records tr').count(),1);page.click('#reset');page.select_option('#imp','unresolved');self.assertEqual(page.locator('#records tr').count(),1);page.click('#reset')
   with page.expect_download() as dl:page.click('#json')
   self.assertEqual(len(json.loads(Path(dl.value.path()).read_text())),46)
   with page.expect_download() as dl:page.click('#csv')
   with Path(dl.value.path()).open() as f:self.assertEqual(len(list(csv.DictReader(f))),46)
   page.locator('#records details summary').first.click();self.assertTrue(page.locator('#records details').first.evaluate('(e)=>e.open'))
   self.assertIn('permitted',page.locator('#gate').inner_text());page.fill('#outcome','150');self.assertIn('invalid measure',page.locator('#gate').inner_text());page.fill('#outcome','82.5');self.assertIn('fractional participant count',page.locator('#gate').inner_text());page.fill('#outcome','70');self.assertIn('target not met',page.locator('#gate').inner_text());page.fill('#outcome','85');page.select_option('#delivery','no');self.assertIn('acceptance missing',page.locator('#gate').inner_text());page.select_option('#delivery','yes');page.select_option('#baseline','no');self.assertIn('baseline missing',page.locator('#gate').inner_text());page.select_option('#baseline','yes');page.select_option('#publication','no');self.assertIn('published result missing',page.locator('#gate').inner_text());page.select_option('#publication','yes')
   self.assertTrue(page.evaluate('document.documentElement.scrollWidth <= innerWidth'));self.assertFalse(errors,errors)
   page.evaluate('window.scrollTo(0,0)');page.screenshot(path=f'/mnt/data/SBJ-ICANN-V1.1.1-SBJ-preview-{w}.png') if os.environ.get('SBJ_SCREENSHOTS') else None;b.close()
 def test_aggregates_disclosure(self):
  with sync_playwright() as p:
   opts={'args':['--no-sandbox']};exe=os.environ.get('CHROMIUM_PATH')
   if exe:opts['executable_path']=exe
   b=p.chromium.launch(**opts)
   for width,touch in [(1440,False),(390,True)]:
    with self.subTest(width=width):
     page=b.new_page(viewport={'width':width,'height':844},has_touch=touch,java_script_enabled=False)
     page.route('https://fonts.googleapis.com/**',lambda r:r.abort());page.route('https://fonts.gstatic.com/**',lambda r:r.abort())
     page.set_content((R/'index.html').read_text())
     summary=page.locator('#aggregate-disclosure>summary'); entries=page.locator('#aggregates .aggregate-entry')
     self.assertEqual(entries.count(),8)
     self.assertTrue(entries.first.is_visible());self.assertIn('Implemented: 25',entries.first.inner_text())
     self.assertIn('Partially implemented: 11',entries.nth(2).inner_text())
     self.assertEqual(entries.nth(2).locator('a').get_attribute('href').split('#page=')[1],'57')
     (summary.tap if touch else summary.click)();self.assertFalse(entries.first.is_visible())
     (summary.tap if touch else summary.click)();self.assertTrue(entries.last.is_visible())
     summary.focus();summary.press('Enter');self.assertFalse(entries.first.is_visible())
     summary.press('Space');self.assertTrue(entries.first.is_visible())
     page.close()
   b.close()
 def test_section_navigation(self):
  with sync_playwright() as p:
   opts={'args':['--no-sandbox']};exe=os.environ.get('CHROMIUM_PATH')
   if exe:opts['executable_path']=exe
   b=p.chromium.launch(**opts)
   for width,touch in [(1440,False),(390,True)]:
    with self.subTest(width=width):
     page=b.new_page(viewport={'width':width,'height':844},has_touch=touch)
     page.route('https://fonts.googleapis.com/**',lambda r:r.abort());page.route('https://fonts.gstatic.com/**',lambda r:r.abort())
     page.set_content((R/'index.html').read_text())
     for target in ['briefing','roadmap','overview','evidence','worked','integrity','report']:
      link=page.locator(f'nav a[href="#{target}"]')
      (link.tap if touch else link.click)()
      self.assertEqual(page.evaluate('location.hash'),f'#{target}')
      self.assertTrue(page.locator(f'#{target} h2').is_visible())
      self.assertTrue(page.locator(f'#{target} h2').evaluate('(e)=>{const r=e.getBoundingClientRect();return r.bottom>0 && r.top<innerHeight}'))
     page.close()
   b.close()
 def test_brand_tokens(self):
  page=(R/"index.html").read_text()
  for token,value in {"white":"FFFFFF","ghost":"FAF7FD","veil":"F0EAF9","deep":"3D1F6E","mid":"6B3FA0","light":"9B6FD0","lavender":"C4A8E8","ink":"1A1A2E","muted":"5B5B72","line":"E4DBF2"}.items():self.assertIn(f"--{token}:#{value}",page)
  for font in ("Instrument Serif","IBM Plex Sans","IBM Plex Mono"):self.assertIn(font,page)
 def test_desktop(self):self.check_viewport(1440,900)
 def test_mobile(self):self.check_viewport(390,844)
if __name__=='__main__':unittest.main(verbosity=2)
