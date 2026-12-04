"""Mocked browser test. Usage: python3 tests/e2e.py <screenshot-dir> [case ...]
Supabase and Google Fonts are intercepted; nothing leaves the machine."""
import sys, json, os, time
from playwright.sync_api import sync_playwright

OUT = sys.argv[1] if len(sys.argv) > 1 else '/tmp/shots'
ONLY = set(sys.argv[2:])
os.makedirs(OUT, exist_ok=True)
URL = 'file://' + os.path.abspath(os.path.join(os.path.dirname(__file__), '..', 'index.html'))
CASES = []
def case(fn): CASES.append(fn); return fn

class Page:
    """One fresh mobile page with Supabase mocked. mode: ok | 500 | abort | slow"""
    def __init__(self, browser, init_script=None, mode='ok'):
        self.ctx = browser.new_context(viewport={'width': 390, 'height': 844}, device_scale_factor=2, is_mobile=True, has_touch=True)
        if init_script: self.ctx.add_init_script(init_script)
        self.pg = self.ctx.new_page(); self.errors = []; self.posted = []; self.mode = mode
        self.pg.set_default_timeout(4000)
        self.pg.on('pageerror', lambda e: self.errors.append(str(e)))
        self.pg.route('**/*', self._route)
        self.pg.goto(URL); self.pg.wait_for_timeout(300)
    def _route(self, route):
        u = route.request.url
        if 'fonts.g' in u: return route.abort()
        if 'supabase.co' not in u: return route.continue_()
        r = route.request
        if r.method == 'POST':
            self.posted.append((u.rsplit('/', 1)[-1], json.loads(r.post_data)))
            if self.mode == 'slow': time.sleep(0.5); return route.fulfill(status=201, body='')
            if self.mode == 'ok': return route.fulfill(status=201, body='')
            if self.mode == '500': return route.fulfill(status=500, body='')
            return route.abort()
        return route.fulfill(status=200, content_type='application/json', body='[]')
    def active(self): return self.pg.evaluate("[...document.querySelectorAll('.view.active')].map(e=>e.id)")
    def visible(self, sel): return self.pg.is_visible(sel)
    def shot(self, name, full=False): self.pg.screenshot(path=f'{OUT}/{name}.png', full_page=full)
    def close(self):
        assert not self.errors, f'page errors: {self.errors}'
        self.ctx.close()

# ---------- Task 2: cover, menu, views, player ----------
@case
def views(b):
    p = Page(b)
    assert p.active() == ['cover'], p.active()
    assert p.visible('#envelope') and p.visible('#menu')
    p.shot('0-cover')
    p.pg.click('#envelope'); p.pg.wait_for_timeout(1300)
    assert p.active() == ['invite'], p.active()
    assert p.pg.get_attribute('#menu a[data-view="invite"]', 'class') == 'current'
    p.pg.click('#menu a[data-view="rsvp"]'); p.pg.wait_for_timeout(200)
    assert p.active() == ['rsvp'], p.active()
    p.pg.click('#menu a[data-view="cover"]'); p.pg.wait_for_timeout(200)
    assert p.active() == ['cover'], p.active()
    p.close()

@case
def player_hidden_without_song(b):
    p = Page(b)
    p.pg.click('#envelope'); p.pg.wait_for_timeout(1500)
    assert not p.visible('#player'), 'player should hide when song.mp3 is missing'
    p.close()

@case
def home_icon_returns_to_cover(b):
    p = Page(b)
    p.pg.click('#envelope'); p.pg.wait_for_timeout(1300)
    p.pg.click('#home'); p.pg.wait_for_timeout(200)
    assert p.active() == ['cover'], p.active()
    p.close()

# ---------- Task 3: invitation sections ----------
def opened(b, **kw):
    p = Page(b, **kw); p.pg.click('#envelope'); p.pg.wait_for_timeout(1300); return p

@case
def sections_in_order(b):
    p = opened(b)
    ids = p.pg.evaluate("[...document.querySelectorAll('#invite > section')].map(s=>s.id)")
    assert ids == ['opening', 'story', 'countdown', 'location', 'kindly', 'timeline', 'dua', 'contact'], ids
    txt = p.pg.inner_text('#timeline')
    for s in ['11.00 AM', 'Guests Arrival', '12.30 PM', 'Arrival of Bride & Groom', '1.00 PM', 'Ceremony & Dining', '1.40 PM', 'Photography Session', '4.00 PM', 'Farewells']:
        assert s in txt, s
    assert 'Aamiin' in p.pg.inner_text('#dua')
    assert '3 July 2027' in p.pg.inner_text('#location') or 'July 3, 2027' in p.pg.inner_text('#location')
    p.pg.evaluate("window.scrollTo(0, document.body.scrollHeight)"); p.pg.wait_for_timeout(600)
    p.shot('1-invite-full', full=True)
    p.close()

@case
def countdown_matches_logic(b):
    p = opened(b)
    want = p.pg.evaluate("String(countdownParts(new Date(), WEDDING_AT).days).padStart(3,'0')")
    assert p.pg.inner_text('#cd-d') == want, (p.pg.inner_text('#cd-d'), want)
    p.close()

@case
def location_links(b):
    p = opened(b)
    links = p.pg.evaluate("mapLinks(CONFIG.venueAddress)")
    assert p.pg.get_attribute('#gmaps', 'href') == links['google']
    assert p.pg.get_attribute('#waze', 'href') == links['waze']
    assert p.pg.get_attribute('#gmaps', 'target') == '_blank'
    p.close()

@case
def contacts_without_phones_have_no_whatsapp(b):
    p = opened(b)
    assert p.pg.locator('#contact .wa').count() == 0
    assert p.pg.locator('#contact .contact').count() == 2
    t = p.pg.inner_text('#contact')
    assert "Groom's Sister" in t and "Bride's Auntie" in t, t
    p.pg.evaluate("CONFIG.contacts[0].phone='0123456789'; renderContacts()")
    assert p.pg.locator('#contact .wa').count() == 1
    assert p.pg.get_attribute('#contact .wa', 'href') == 'https://wa.me/60123456789'
    p.close()

@case
def kindly_opens_rsvp(b):
    p = opened(b)
    p.pg.click('#kindly .heart'); p.pg.wait_for_timeout(200)
    assert p.active() == ['rsvp'], p.active()
    p.close()

@case
def back_to_top(b):
    p = opened(b)
    p.pg.evaluate("window.scrollTo(0, document.body.scrollHeight)"); p.pg.click('#to-top'); p.pg.wait_for_timeout(900)
    assert p.pg.evaluate("scrollY") < 50
    p.close()

if __name__ == '__main__':
    failed = 0
    with sync_playwright() as pw:
        b = pw.chromium.launch()
        for fn in CASES:
            if ONLY and fn.__name__ not in ONLY: continue
            try: fn(b); print('PASS', fn.__name__)
            except Exception as e: failed += 1; print('FAIL', fn.__name__, '-', e)
        b.close()
    print(f'{"FAILED " + str(failed) if failed else "ALL PASS"}')
    sys.exit(1 if failed else 0)
