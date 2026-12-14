import unittest,os,base64,json
from pathlib import Path
from playwright.sync_api import sync_playwright
R=Path(__file__).resolve().parents[1]
class RoadmapTests(unittest.TestCase):
 def test_static_content(self):
  with sync_playwright() as p:
   opts={'args':['--no-sandbox']}
   if os.getenv('CHROMIUM_PATH'):opts['executable_path']=os.environ['CHROMIUM_PATH']
   b=p.chromium.launch(**opts)
   for width,touch in [(1440,False),(390,True)]:
    page=b.new_page(viewport={'width':width,'height':844},has_touch=touch,java_script_enabled=False)
    page.route('https://fonts.googleapis.com/**',lambda r:r.abort());page.route('https://fonts.gstatic.com/**',lambda r:r.abort())
    page.set_content((R/'index.html').read_text())
    self.assertEqual(page.locator('#roadmap .road-step').count(),4)
    self.assertEqual(page.locator('#roadmap .road-choices article h4').all_text_contents(),['Approve','Approve with conditions','Reject','Defer'])
    self.assertEqual(page.locator('#roadmap .road-follow article').count(),3)
    self.assertIn('Continue reporting through deferral',page.locator('#roadmap').inner_text())
    self.assertIn('post-quantum readiness',page.locator('#roadmap').inner_text())
    self.assertIn('original AI-specific matrix remains unchanged',page.locator('#roadmap').inner_text())
    self.assertTrue(page.evaluate('document.documentElement.scrollWidth <= innerWidth'))
    link=page.locator('nav a[href="#roadmap"]');(link.tap if touch else link.click)()
    self.assertEqual(page.evaluate('location.hash'),'#roadmap')
    self.assertTrue(page.locator('#roadmap h2').is_visible())
    source=page.locator('#roadmap a[download]').get_attribute('href').split(',',1)[1]
    self.assertEqual(base64.b64decode(source),(R/'reports/executive-decision-roadmap.html').read_bytes())
    page.close()
   b.close()
 def test_briefing_counts(self):
  summary=json.loads((R/'data/validation-summary.json').read_text());self.assertEqual((summary['historical_total'],summary['applicable_effectiveness_denominator'],summary['layer2']['insufficient_information'],summary['confirmed_effective']),(46,43,12,0))
  s=(R/'dashboard/template.html').read_text(); self.assertIn('12 / 43',s);self.assertIn('27.91%',s);self.assertIn('0 / 46',s)
 def test_print_layout(self):
  with sync_playwright() as p:
   opts={'args':['--no-sandbox']}
   if os.getenv('CHROMIUM_PATH'):opts['executable_path']=os.environ['CHROMIUM_PATH']
   b=p.chromium.launch(**opts);page=b.new_page();page.route('https://fonts.googleapis.com/**',lambda r:r.abort());page.route('https://fonts.gstatic.com/**',lambda r:r.abort());page.set_content((R/'reports/executive-decision-roadmap.html').read_text());page.emulate_media(media='print'); self.assertFalse(page.locator('.print-controls').is_visible());self.assertEqual(page.locator('.road-step').count(),4);self.assertEqual(page.locator('.road-follow article').count(),3);b.close()
