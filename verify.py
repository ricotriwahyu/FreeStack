"""Optional browser smoke test and README screenshot (Playwright + Chrome)."""
import json
from functools import partial
from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from threading import Thread

from playwright.sync_api import sync_playwright


class QuietHandler(SimpleHTTPRequestHandler):
    def log_message(self, *args):
        pass


with ThreadingHTTPServer(('127.0.0.1', 0), partial(QuietHandler, directory='site')) as server, sync_playwright() as p:
    Thread(target=server.serve_forever, daemon=True).start()
    browser = p.chromium.launch(channel='chrome')
    page = browser.new_page(viewport={'width': 1440, 'height': 920})
    errors = []
    page.on('pageerror', lambda e: errors.append(str(e)))
    page.on('response', lambda r: errors.append(r.url) if r.status >= 400 else None)
    page.goto(f'http://127.0.0.1:{server.server_port}/', wait_until='networkidle')
    items = json.loads(Path('site/resources.json').read_text(encoding='utf-8'))['items']
    assert page.locator('article').count() == len(items), errors
    page.screenshot(path='preview.png')
    page.keyboard.press('/')
    page.keyboard.type(items[0]['name'])
    page.locator('article .save').first.click()
    page.locator('article .title').first.click()
    assert page.locator('dialog .primary').get_attribute('href') == items[0]['url']
    page.keyboard.press('Escape')
    page.reload(wait_until='networkidle')
    page.locator('#saved').click()
    assert page.locator('article').count() == 1
    page.locator('#explore').click()
    for i in range(3):
        page.locator('.choose').nth(i).click()
    assert page.locator('.choose').nth(3).is_disabled()
    page.locator('#compare').click()
    assert page.locator('dialog table a').count() == 3
    page.keyboard.press('Escape')
    page.locator('#clear').click()
    assert page.locator('#shortlist').is_hidden()
    page.locator('#filters').click()
    page.locator('#options input').first.check()
    assert page.locator('article').count() == sum(r['card'] == 'No' for r in items)
    page.locator('#query').fill('zzzzmissing')
    page.locator('#reset').click()
    for width in (390, 768, 1024, 1280):
        page.set_viewport_size({'width': width, 'height': 844})
        assert page.evaluate('document.documentElement.scrollWidth <= innerWidth'), width
    page.locator('#categories button').nth(1).click()
    assert page.locator('article').count() == sum(r['category'] == items[0]['category'] for r in items)
    students = json.loads(Path('site/students.json').read_text(encoding='utf-8'))['items']
    page.locator('#students').click()
    page.locator('#benefits').wait_for()
    page.wait_for_load_state('networkidle')
    page.evaluate('document.fonts.ready')
    page.reload(wait_until='networkidle')
    assert page.locator('article').count() == len(students)
    assert page.locator('footer [data-export="csv"]').get_attribute('href') == 'students.csv'
    page.screenshot(path='students-preview.png')
    for model in ('Free', 'Discount', 'Credits', 'Trial'):
        page.locator(f'#types [data-type="{model}"]').click()
        assert page.locator('article').count() == sum(r['model'] == model for r in students)
    page.locator('#types [data-type="Credits"]').click()
    page.locator('#proof').select_option('School email')
    assert page.locator('article').count() == 1
    assert page.locator('.claim').get_attribute('href') == 'https://azure.microsoft.com/en-us/free/students'
    page.locator('.save').click()
    page.locator('.choose').click()
    page.locator('#proof').select_option('GitHub Education')
    page.locator('article').filter(has_text='Heroku').locator('.choose').click()
    page.locator('#compare').click()
    assert 'No rollover' in page.locator('dialog').inner_text()
    assert 'School email' in page.locator('dialog').inner_text()
    page.keyboard.press('Escape')
    page.locator('#clear').click()
    page.locator('#query').fill('no-such-perk')
    page.locator('#reset').click()
    assert page.locator('article').count() == len(students)
    page.locator('#query').fill('Spotify Indonesia')
    assert page.locator('article .badge').inner_text() == 'Discount'
    page.locator('article .title').click()
    assert 'SheerID' in page.locator('dialog').inner_text()
    page.keyboard.press('Escape')
    page.locator('#query').fill('')
    for width in (320, 390, 768, 1024, 1280):
        page.set_viewport_size({'width': width, 'height': 844})
        assert page.evaluate('document.documentElement.scrollWidth <= innerWidth'), width
    page.locator('#saved').click()
    page.locator('#benefits').wait_for(state='hidden')
    assert page.locator('article').count() == 2
    page.locator('#explore').click()
    page.locator('#explore.active').wait_for()
    assert page.locator('article').count() == len(items)
    page.locator('#query').fill('Figma')
    page.get_by_role('button',name='Figma',exact=True).click()
    page.locator('dialog .partner').click()
    assert page.locator('dialog .primary').get_attribute('href') == 'https://www.figma.com/education/'
    page.keyboard.press('Escape')
    page.wait_for_load_state('networkidle')
    assert not errors, errors
    browser.close()
    server.shutdown()
    print('Browser checks passed')
