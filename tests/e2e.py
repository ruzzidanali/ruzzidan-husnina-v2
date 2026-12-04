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
    def __init__(self, browser, init_script=None, mode='ok', wishes=None, wishes_mode='ok', width=390, clock=False, reduced=False, height=844, wish_delay=0):
        self.wishes = list(wishes or []); self.wishes_mode = wishes_mode; self.wish_gets = 0; self.wish_delay = wish_delay
        self.ctx = browser.new_context(viewport={'width': width, 'height': height}, device_scale_factor=2, is_mobile=True, has_touch=True,
                                       reduced_motion='reduce' if reduced else 'no-preference')
        if init_script: self.ctx.add_init_script(init_script)
        self.pg = self.ctx.new_page(); self.errors = []; self.posted = []; self.mode = mode
        self.pg.set_default_timeout(4000)
        self.pg.on('pageerror', lambda e: self.errors.append(str(e)))
        self.pg.route('**/*', self._route)
        if clock: self.pg.clock.install()
        self.pg.goto(URL); self.pg.wait_for_timeout(300)
        if clock: self.pg.clock.pause_at(self.pg.evaluate('Date.now()') + 10)   # time only moves when a test ticks it
    def _route(self, route):
        u = route.request.url
        if 'fonts.g' in u or 'jsdelivr' in u: return route.abort()
        if 'supabase.co' not in u: return route.continue_()
        r = route.request
        if r.method == 'GET' and '/rest/v1/wishes' in u:
            self.wish_gets += 1
            if self.wish_delay and self.wish_gets > 1: time.sleep(self.wish_delay)
            if self.wishes_mode != 'ok': return route.fulfill(status=500, body='')
            from urllib.parse import urlparse, parse_qs
            q = parse_qs(urlparse(u).query); off = int(q.get('offset', ['0'])[0]); lim = int(q.get('limit', ['20'])[0])
            pool = self.wishes
            if 'created_at' in q:   # keyset paging: created_at=lt.<iso>
                before = q['created_at'][0].split('lt.', 1)[1]
                pool = [w for w in self.wishes if w['created_at'] < before]
            page = pool[off:off + lim]; total = len(pool)
            rng = f'{off}-{off + len(page) - 1}/{total}' if page else f'*/{total}'
            return route.fulfill(status=200, content_type='application/json', body=json.dumps(page), headers={'Content-Range': rng, 'Access-Control-Expose-Headers': 'Content-Range'})
        if r.method == 'POST':
            self.posted.append((u.rsplit('/', 1)[-1], json.loads(r.post_data)))
            if u.endswith('/wishes') and self.mode in ('ok', 'slow'):
                w = json.loads(r.post_data); self.wishes.insert(0, {'name': w['name'], 'message': w['message'], 'created_at': '2026-12-05T02:00:00Z'})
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
    p.pg.route('**/assets/song.mp3', lambda r: r.fulfill(status=404, body=''))
    p.pg.goto(URL); p.pg.wait_for_timeout(300)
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

# ---------- Task 4: RSVP view ----------
def rsvp_page(b, **kw):
    p = Page(b, **kw); p.pg.click('#menu a[data-view="rsvp"]'); p.pg.wait_for_timeout(150); return p

def fill(p, att='hadir', pax=None, wish='Congratulations!'):
    p.pg.fill('#r-name', 'Ali'); p.pg.fill('#r-phone', '012-345 6789')
    p.pg.click(f'button[data-att="{att}"]')
    if pax is not None: p.pg.fill('#r-pax', str(pax))
    p.pg.fill('#r-wish', wish)

@case
def rsvp_happy(b):
    p = rsvp_page(b)
    assert p.visible('#pax-row'), 'guest count is always shown, like the video'
    fill(p, pax=2); p.shot('2-rsvp-filled')
    p.pg.click('#r-send'); p.pg.wait_for_selector('#rsvp-thanks', state='visible')
    assert p.posted == [('rsvps', {'name': 'Ali', 'phone': '0123456789', 'attendance': 'hadir', 'pax': 2}),
                        ('wishes', {'name': 'Ali', 'message': 'Congratulations!'})], p.posted
    assert not p.visible('#rsvp-form')
    p.shot('3-rsvp-thanks'); p.close()

@case
def rsvp_double_tap(b):
    p = rsvp_page(b, mode='slow'); fill(p, wish='')
    p.pg.dblclick('#r-send'); p.pg.wait_for_selector('#rsvp-thanks', state='visible')
    assert [t for t, _ in p.posted] == ['rsvps'], p.posted
    p.close()

def failing(b, mode):
    p = rsvp_page(b, mode=mode); fill(p, wish='')
    p.pg.click('#r-send'); p.pg.wait_for_timeout(600)
    assert 'try again' in p.pg.inner_text('#r-status').lower(), p.pg.inner_text('#r-status')
    assert p.pg.input_value('#r-name') == 'Ali'
    assert not p.visible('#rsvp-thanks')
    assert p.pg.is_enabled('#r-send')
    p.mode = 'ok'; p.pg.click('#r-send'); p.pg.wait_for_selector('#rsvp-thanks', state='visible')
    p.close()

@case
def rsvp_server_error(b): failing(b, '500')

@case
def rsvp_offline(b): failing(b, 'abort')

@case
def rsvp_declined(b):
    p = rsvp_page(b); fill(p, att='hadir', pax=4, wish='')
    p.pg.click('button[data-att="tidak_hadir"]')
    p.pg.click('#r-send'); p.pg.wait_for_selector('#rsvp-thanks', state='visible')
    assert p.posted[0][1]['pax'] == 1 and p.posted[0][1]['attendance'] == 'tidak_hadir', p.posted
    p.close()

@case
def rsvp_invalid_shows_error(b):
    p = rsvp_page(b); p.pg.click('#r-send'); p.pg.wait_for_timeout(200)
    assert 'name' in p.pg.inner_text('#r-status').lower()
    assert p.posted == []
    p.close()

@case
def rsvp_closed_after_deadline(b):
    p = rsvp_page(b, init_script="window.__RSVP_DEADLINE__ = new Date(Date.now() - 2*864e5).toISOString().slice(0,10)")
    assert p.visible('#rsvp-closed') and not p.visible('#rsvp-form')
    p.shot('4-rsvp-closed'); p.close()

@case
def rsvp_deadline_line(b):
    p = rsvp_page(b, init_script="window.__RSVP_DEADLINE__ = null")
    assert not p.visible('#deadline-line'), 'no deadline set: line hidden'
    p.close()
    p = rsvp_page(b, init_script="window.__RSVP_DEADLINE__ = '2027-06-01'")
    assert p.pg.inner_text('#deadline-line').replace('\n', '') == 'PLEASE RSVP BEFORE 1ST JUNE 2027', p.pg.inner_text('#deadline-line')
    assert p.visible('#rsvp-form')
    p.close()

@case
def rsvp_back_home(b):
    p = rsvp_page(b); p.pg.click('#back-home'); p.pg.wait_for_timeout(150)
    assert p.active() == ['invite'], p.active()
    p.close()

# ---------- Final review fixes ----------
@case
def back_button_returns_to_invitation(b):
    p = Page(b); p.pg.click('#envelope'); p.pg.wait_for_timeout(1300)
    p.pg.click('#menu a[data-view="rsvp"]'); p.pg.wait_for_timeout(150)
    p.pg.go_back(); p.pg.wait_for_timeout(200)
    assert p.active() == ['invite'], p.active()
    assert p.pg.url.startswith('file://'), 'stayed on the page'
    p.pg.go_back(); p.pg.wait_for_timeout(200)
    assert p.active() == ['cover'], p.active()
    p.close()

@case
def rsvp_link_opens_rsvp(b):
    p = Page(b); p.pg.goto(URL + '#rsvp'); p.pg.wait_for_timeout(300)
    assert p.active() == ['rsvp'], p.active()
    p.close()

@case
def whatsapp_preview_tags(b):
    p = Page(b)
    assert p.pg.get_attribute('meta[property="og:title"]', 'content') == 'Ruzzidan & Husnina'
    assert '3 July 2027' in p.pg.get_attribute('meta[property="og:description"]', 'content')
    assert p.pg.get_attribute('meta[property="og:image"]', 'content') == 'https://ruzzidan-husnina-v2.vercel.app/assets/og.jpg'
    assert p.pg.get_attribute('meta[property="og:url"]', 'content') == 'https://ruzzidan-husnina-v2.vercel.app/'
    assert os.path.exists(os.path.join(os.path.dirname(__file__), '..', 'assets', 'og.jpg'))
    p.close()

# ---------- Cover round 2 ----------
@case
def monogram_uses_couple_logo(b):
    p = Page(b)
    n = p.pg.evaluate("[...document.querySelectorAll('.mono-logo')].filter(e => getComputedStyle(e).webkitMaskImage.includes('data:image/png')).length")
    assert n == 3, n
    assert p.pg.locator('#envelope .mono-logo').count() == 1
    assert p.pg.locator('#contact .mono-logo').count() == 1 and p.pg.locator('#kindly .mono-logo').count() == 1
    p.close()

@case
def fonts_load_from_jsdelivr(b):
    p = Page(b)
    hrefs = p.pg.evaluate("[...document.querySelectorAll('link[rel=stylesheet]')].map(l => l.href)")
    assert any('cdn.jsdelivr.net/npm/@fontsource/pinyon-script' in h for h in hrefs), hrefs
    assert not any('fonts.googleapis.com' in h for h in hrefs), hrefs
    p.close()

@case
def cover_uses_real_art(b):
    p = Page(b); p.pg.wait_for_timeout(500)
    assert p.pg.evaluate("document.querySelector('#cover .lily').classList.contains('has-art')"), 'lily-bg not applied'
    assert p.pg.evaluate("document.getElementById('envelope').classList.contains('has-art')"), 'envelope not applied'
    assert not p.visible('#cover .stem') and not p.visible('.env-svg')
    p.close()

def hint_inside(p):
    return p.pg.evaluate('''(() => { const e = document.getElementById('envelope').getBoundingClientRect(),
      h = document.querySelector('#envelope .hint').getBoundingClientRect();
      return { ok: e.height > 100 && h.top >= e.top && h.bottom <= e.bottom, env: [e.top, e.bottom], hint: [h.top, h.bottom] }; })()''')

@case
def caption_inside_envelope(b):
    p = Page(b); p.pg.wait_for_timeout(500)
    r = hint_inside(p); assert r['ok'], r
    p.close()

@case
def caption_inside_envelope_without_aspect_ratio(b):
    # older phone browsers ignore aspect-ratio on buttons; the envelope must still size itself
    p = Page(b, init_script="document.addEventListener('DOMContentLoaded',()=>{const s=document.createElement('style');s.textContent='#envelope,#envelope *{aspect-ratio:auto!important}';document.head.append(s)})")
    p.pg.wait_for_timeout(500)
    r = hint_inside(p); assert r['ok'], r
    p.close()

@case
def cover_names_pinyon_all_widths(b):
    for w, h, want in [(320, 568, 48), (360, 740, 54), (375, 667, 56.25), (390, 844, 58.5), (412, 915, 61.8), (430, 932, 64), (480, 820, 64)]:
        ctx = b.new_context(viewport={'width': w, 'height': h})
        pg = ctx.new_page(); pg.route('**/*', lambda r: r.abort() if ('fonts.g' in r.request.url or 'jsdelivr' in r.request.url) else r.continue_())
        pg.goto(URL); pg.wait_for_timeout(250)
        r = pg.evaluate('''(() => { const ls = [...document.querySelectorAll('.names-big > span')], f = e => getComputedStyle(e);
          const m = document.getElementById('menu');
          return { t: ls.map(e => e.textContent.trim()), fam: ls.map(e => f(e).fontFamily), size: ls.map(e => parseFloat(f(e).fontSize)),
            right: Math.max(...ls.map(e => e.getBoundingClientRect().right)), menuFits: m.scrollWidth <= m.clientWidth,
            menuText: m.querySelector('a').textContent, vw: innerWidth }; })()''')
        assert r['t'] == ['Husnina', '& Ruzzidan'], (w, r)
        assert all(f.startswith('"Pinyon Script"') for f in r['fam']), (w, r)
        assert all(abs(x - want) < 0.6 for x in r['size']), (w, r)
        assert r['right'] <= r['vw'], (w, r)
        assert r['menuFits'] and r['menuText'] == 'Husnina & Ruzzidan', (w, r)
        ctx.close()

# ---------- Opening screen: napkin + song ----------
def silent_wav(seconds=30, rate=8000):
    import io, wave
    buf = io.BytesIO(); w = wave.open(buf, 'wb'); w.setnchannels(1); w.setsampwidth(1); w.setframerate(rate)
    w.writeframes(bytes([128]) * rate * seconds); w.close(); return buf.getvalue()

@case
def napkin_names_slanted(b):
    p = opened(b)
    r = p.pg.evaluate('''(() => { const n = document.querySelector('#opening .lace-card .napkin-names');
      if (!n) return null; const ls = [...n.children].map(e => e.textContent.trim());
      const m = new DOMMatrix(getComputedStyle(n).transform); return { ls, deg: Math.atan2(m.b, m.a) * 180 / Math.PI, fam: getComputedStyle(n).fontFamily }; })()''')
    assert r and r['ls'] == ['Nina', '& Idan'], r
    assert -16 <= r['deg'] <= -8, r
    assert r['fam'].startswith('"Pinyon Script"'), r
    assert p.pg.inner_text('#opening .married') == 'Are getting married!'
    p.close()

def with_song(b):
    p = Page(b)
    data = silent_wav()
    p.pg.route('**/assets/song.mp3', lambda r: r.fulfill(status=200, body=data, headers={'Content-Type': 'audio/wav', 'Accept-Ranges': 'bytes'}))
    p.pg.goto(URL); p.pg.wait_for_timeout(300)
    p.pg.click('#envelope'); p.pg.wait_for_timeout(1400)
    return p

@case
def song_player_controls(b):
    p = with_song(b)
    assert p.visible('#player'), 'player shows when the song exists'
    assert not p.pg.evaluate("document.getElementById('song').paused"), 'envelope tap starts the song'
    p.pg.click('#play'); p.pg.wait_for_timeout(150)
    p.pg.evaluate("document.getElementById('song').currentTime = 0"); p.pg.wait_for_timeout(150)
    assert p.pg.inner_text('#t-cur') == '0:00' and p.pg.inner_text('#t-left') == '-0:30', (p.pg.inner_text('#t-cur'), p.pg.inner_text('#t-left'))
    assert p.pg.evaluate("document.getElementById('song').paused")
    assert p.pg.get_attribute('#play', 'aria-label') == 'Play'
    p.pg.click('#play'); p.pg.wait_for_timeout(300)
    assert not p.pg.evaluate("document.getElementById('song').paused"), 'play button starts the song'
    assert p.pg.get_attribute('#play', 'aria-label') == 'Pause'
    p.pg.click('#play'); p.pg.wait_for_timeout(100)
    p.pg.evaluate("document.getElementById('song').currentTime = 5")
    p.pg.click('#fwd'); p.pg.wait_for_timeout(150)
    assert abs(p.pg.evaluate("document.getElementById('song').currentTime") - 15) < 0.5
    assert p.pg.inner_text('#t-cur') == '0:15', p.pg.inner_text('#t-cur')
    p.pg.click('#back'); p.pg.click('#back'); p.pg.wait_for_timeout(150)
    assert p.pg.evaluate("document.getElementById('song').currentTime") < 0.5, 'rewind stops at the start'
    box = p.pg.locator('#progress').bounding_box()
    p.pg.mouse.click(box['x'] + box['width'] / 2, box['y'] + box['height'] / 2); p.pg.wait_for_timeout(150)
    assert abs(p.pg.evaluate("document.getElementById('song').currentTime") - 15) < 1.5, 'tap on bar seeks'
    p.shot('5-opening-player')
    p.close()

@case
def mini_player_follows_guest(b):
    p = with_song(b)
    assert not p.visible('#mini'), 'mini hidden while the main player is on screen'
    p.pg.evaluate("document.getElementById('countdown').scrollIntoView()"); p.pg.wait_for_timeout(400)
    assert p.visible('#mini'), 'mini shows once the main player is scrolled away'
    assert 'playing' in (p.pg.get_attribute('#mini', 'class') or '')
    p.pg.click('#mini'); p.pg.wait_for_timeout(150)
    assert p.pg.evaluate("document.getElementById('song').paused")
    assert 'playing' not in (p.pg.get_attribute('#mini', 'class') or '') and p.pg.get_attribute('#mini', 'aria-label') == 'Play our song'
    p.pg.click('#mini'); p.pg.wait_for_timeout(250)
    assert not p.pg.evaluate("document.getElementById('song').paused")
    p.shot('6-mini-player')
    p.pg.click('#menu a[data-view="rsvp"]'); p.pg.wait_for_timeout(300)
    assert p.visible('#mini'), 'mini stays on the RSVP page'
    p.pg.click('#menu a[data-view="cover"]'); p.pg.wait_for_timeout(300)
    assert not p.visible('#mini'), 'no mini on the cover'
    p.close()

@case
def no_mini_without_song(b):
    p = Page(b)
    p.pg.route('**/assets/song.mp3', lambda r: r.fulfill(status=404, body=''))
    p.pg.goto(URL); p.pg.wait_for_timeout(300); p.pg.click('#envelope'); p.pg.wait_for_timeout(1400)
    p.pg.evaluate("document.getElementById('countdown').scrollIntoView()"); p.pg.wait_for_timeout(400)
    assert not p.visible('#mini') and not p.visible('#player')
    p.close()

@case
def player_shows_with_real_song_file(b):
    # no route: the real assets/song.mp3 loads straight from disk, as fast as it ever will
    ctx = b.new_context(viewport={'width': 390, 'height': 844}); pg = ctx.new_page(); errs = []
    pg.on('pageerror', lambda e: errs.append(str(e)))
    pg.goto(URL); pg.wait_for_timeout(1500)
    pg.click('#envelope'); pg.wait_for_timeout(1400)
    assert pg.is_visible('#player'), 'player must show even when the song loads before the page script runs'
    assert not errs, errs
    ctx.close()

@case
def napkin_clear_of_title_and_higher(b):
    for w, h in [(320, 568), (390, 844), (430, 932)]:
        ctx = b.new_context(viewport={'width': w, 'height': h}); pg = ctx.new_page()
        pg.goto(URL); pg.wait_for_timeout(600); pg.click('#envelope'); pg.wait_for_timeout(2600)
        r = pg.evaluate('''(() => { const o = document.getElementById('opening').getBoundingClientRect(),
          n = document.querySelector('#opening .lace-card').getBoundingClientRect(), t = document.querySelector('#opening .married').getBoundingClientRect();
          return { gap: t.top - n.bottom, napkinTop: n.top - o.top, oh: o.height }; })()''')
        assert r['gap'] >= 8, (w, r)
        assert r['napkinTop'] <= 0.16 * r['oh'] + 40, (w, r)
        ctx.close()

@case
def story_lines_run_wide(b):
    for w, h in [(320, 568), (390, 844), (480, 820)]:
        ctx = b.new_context(viewport={'width': w, 'height': h}); pg = ctx.new_page()
        pg.goto(URL + '#invite'); pg.wait_for_timeout(300)
        r = pg.evaluate('''(() => { const p = document.getElementById('story-text').getBoundingClientRect(), s = document.getElementById('story').getBoundingClientRect();
          return { ratio: p.width / s.width }; })()''')
        assert r['ratio'] >= 0.86, (w, r)
        ctx.close()

@case
def frame_art_sits_above_photo(b):
    p = Page(b); p.pg.goto(URL + '#invite'); p.pg.wait_for_timeout(300)
    for sec in ['story', 'dua']:
        r = p.pg.evaluate('''(sec => { const f = document.querySelector('#' + sec + ' .frame'), a = f.querySelector('.frame-art'), ph = f.querySelector('.ph');
          if (!a || !ph) return null; const ar = a.getBoundingClientRect(), fr = f.getBoundingClientRect(), x = fr.left + fr.width / 2, y = fr.top + 4;
          return { after: !!(ph.compareDocumentPosition(a) & Node.DOCUMENT_POSITION_FOLLOWING), pos: getComputedStyle(a).position, cover: Math.abs(ar.width - fr.width) < 1 && Math.abs(ar.height - fr.height) < 1,
            pe: getComputedStyle(a).pointerEvents }; })''', sec)
        assert r and r['after'] and r['pos'] == 'absolute' and r['cover'] and r['pe'] == 'none', (sec, r)
    p.close()

@case
def deep_links_start_whole_page(b):
    for h in ['#invite', '#rsvp']:
        ctx = b.new_context(viewport={'width': 390, 'height': 844}); pg = ctx.new_page()
        pg.goto(URL + h); pg.wait_for_timeout(1500)
        r = pg.evaluate("[document.getElementById('cd-d').textContent, document.getElementById('story-text').textContent.length, typeof renderContacts === 'function' && document.querySelectorAll('#contact .contact').length]")
        assert r[0] != '000' and r[1] > 50 and r[2] == 2, (h, r)
        ctx.close()

@case
def story_photo_in_silver_frame(b):
    p = Page(b); p.pg.goto(URL + '#invite'); p.pg.wait_for_timeout(300)
    p.pg.evaluate("document.getElementById('story').scrollIntoView()"); p.pg.wait_for_timeout(1500)
    r = p.pg.evaluate('''(() => { const f = document.getElementById('story-frame'), ph = f.querySelector('.ph'), fr = f.getBoundingClientRect(), pr = ph.getBoundingClientRect();
      return { frameArt: f.classList.contains('has-art'), photo: ph.classList.contains('has-art'), ratio: fr.width / fr.height,
        l: (pr.left - fr.left) / fr.width, t: (pr.top - fr.top) / fr.height }; })()''')
    assert r['frameArt'] and r['photo'], r
    assert abs(r['ratio'] - 1448 / 1085) < 0.02, r
    assert 0.11 < r['l'] < 0.13 and 0.185 < r['t'] < 0.205, r
    p.shot('7-story')
    p.close()

@case
def story_text_enters_from_left(b):
    ctx = b.new_context(viewport={'width': 390, 'height': 844}); pg = ctx.new_page()
    pg.goto(URL + '#invite'); pg.wait_for_timeout(400)
    r = pg.evaluate('''[...document.querySelectorAll('#story .slide-left')].map(e => { const m = new DOMMatrix(getComputedStyle(e).transform); return [e.id || e.className, m.e, m.f, getComputedStyle(e).opacity]; })''')
    assert len(r) >= 4, r
    assert all(x[1] < -10 and abs(x[2]) < 0.5 for x in r), r
    pg.evaluate("document.getElementById('story-text').scrollIntoView({block:'center'})"); pg.wait_for_timeout(1600)
    m = pg.evaluate("(() => { const m = new DOMMatrix(getComputedStyle(document.getElementById('story-text')).transform); return [m.e, getComputedStyle(document.getElementById('story-text')).opacity]; })()")
    assert abs(m[0]) < 0.5 and m[1] == '1', m
    ctx.close()

@case
def countdown_centred(b):
    for w, h in [(320, 568), (390, 844), (480, 820)]:
        ctx = b.new_context(viewport={'width': w, 'height': h}); pg = ctx.new_page()
        pg.goto(URL + '#invite'); pg.wait_for_timeout(300)
        pg.evaluate("document.getElementById('countdown').scrollIntoView({block:'center'})"); pg.wait_for_timeout(300)
        r = pg.evaluate('''(() => { const band = document.getElementById('countdown').getBoundingClientRect();
          const parts = [...document.querySelectorAll('#countdown > *:not([hidden])')].map(e => e.getBoundingClientRect());
          const top = Math.min(...parts.map(p => p.top)), bottom = Math.max(...parts.map(p => p.bottom));
          const t = document.querySelector('#countdown .script'), nums = document.getElementById('cd-nums');
          const mid = band.left + band.width / 2, c = e => { const r = e.getBoundingClientRect(); return r.left + r.width / 2; };
          const range = document.createRange(); range.selectNodeContents(t); const tr = range.getBoundingClientRect();
          return { align: getComputedStyle(t).textAlign, titleOff: tr.left + tr.width / 2 - mid, numsOff: c(nums) - mid,
            vOff: (top - band.top) - (band.bottom - bottom) }; })()''')
        assert r['align'] == 'center' and abs(r['titleOff']) < 2 and abs(r['numsOff']) < 2, (w, r)
        assert abs(r['vOff']) < 4, (w, r)
        ctx.close()

@case
def countdown_uses_grass_art(b):
    p = Page(b); p.pg.goto(URL + '#invite'); p.pg.wait_for_timeout(600)
    assert p.pg.evaluate("document.getElementById('countdown').classList.contains('has-art')")
    assert 'grass' in p.pg.evaluate("getComputedStyle(document.getElementById('countdown')).backgroundImage")
    p.close()

@case
def kindly_layers_and_logo_fit(b):
    p = Page(b); p.pg.goto(URL + '#invite'); p.pg.wait_for_timeout(300)
    p.pg.evaluate("document.getElementById('kindly').scrollIntoView({block:'center'})"); p.pg.wait_for_timeout(1500)
    r = p.pg.evaluate('''(() => { const q = s => document.querySelector('#kindly ' + s);
      const order = ['.k-back', '.k-doily', '.hshape', '.pcard', '.env2'].map(s => q(s));
      if (order.some(e => !e)) return null;
      const z = order.map(e => +getComputedStyle(e).zIndex);
      const env = q('.env2'), logo = q('.env2 .mono-logo');
      // measure in the envelope's own (unrotated) box
      const ew = env.offsetWidth, eh = env.offsetHeight, lx = logo.offsetLeft + logo.offsetWidth / 2, ly = logo.offsetTop + logo.offsetHeight / 2;
      return { z, cx: lx / ew, cy: ly / eh, w: logo.offsetWidth / ew, photoIn: !!q('.pcard .ph[data-art="photo-rsvp"]'),
        heartText: q('.hshape .htext') && q('.hshape .htext').innerText.replace(/\s+/g, ' ').trim() }; })()''')
    assert r, 'missing layers'
    assert r['z'] == sorted(r['z']) and len(set(r['z'])) == 5, r
    # real envelope: the lace V tip sits at ~86% of its height, so the logo goes in the plain paper below it
    assert abs(r['cx'] - 0.5) < 0.02 and 0.87 < r['cy'] < 0.95 and 0.18 <= r['w'] <= 0.26, r
    assert r['photoIn'] and r['heartText'].lower().startswith('kindly rsvp'), r
    arts = p.pg.evaluate("['.k-back', '.k-doily', '.hshape', '.env2', '.pcard', '.pcard .ph'].map(s => document.querySelector('#kindly ' + s).classList.contains('has-art'))")
    assert all(arts), arts
    p.pg.locator('#kindly').screenshot(path=OUT + '/8-kindly.png')
    p.close()

@case
def kindly_text_bigger_and_doily_diamond(b):
    p = Page(b); p.pg.goto(URL + '#invite'); p.pg.wait_for_timeout(300)
    r = p.pg.evaluate('''(() => { const t = document.querySelector('#kindly .htext'), d = document.querySelector('#kindly .k-doily');
      const m = new DOMMatrix(getComputedStyle(d).transform);
      return { size: parseFloat(getComputedStyle(t).fontSize), deg: Math.atan2(m.b, m.a) * 180 / Math.PI }; })()''')
    assert 37 <= r['size'] <= 41, r
    assert 40 <= abs(r['deg']) <= 50, r
    fit = p.pg.evaluate('''(() => { const d = document.querySelector('#kindly .k-doily').getBoundingClientRect(), e = document.querySelector('#kindly .env2').getBoundingClientRect();
      return { dl: d.left, dr: d.right, el: e.left, er: e.right }; })()''')
    assert fit['dl'] >= fit['el'] + 4 and fit['dr'] <= fit['er'] - 4, fit
    p.close()

@case
def timeline_icons_take_art(b):
    p = Page(b); p.pg.goto(URL + '#invite'); p.pg.wait_for_timeout(300)
    r = p.pg.evaluate("[...document.querySelectorAll('#timeline figure .tl-art')].map(e => [e.dataset.art, getComputedStyle(e).mixBlendMode])")
    assert [x[0] for x in r] == ['tl-arrival', 'tl-rings', 'tl-dining', 'tl-photo', 'tl-car'], r
    assert all(x[1] == 'multiply' for x in r), r
    p.pg.wait_for_timeout(400)
    assert p.pg.evaluate("[...document.querySelectorAll('#timeline .tl-art')].every(e => e.classList.contains('has-art'))"), 'all five drawings in use'
    tops = p.pg.evaluate("[...document.querySelectorAll('#timeline figure b')].map(e => Math.round(e.getBoundingClientRect().top))")
    assert tops[0] == tops[1] == tops[2] and tops[3] == tops[4], tops
    lines = p.pg.evaluate("[...document.querySelectorAll('#timeline figcaption')].map(e => Math.round(e.getBoundingClientRect().height / parseFloat(getComputedStyle(e).lineHeight)))")
    assert all(n == 1 for n in lines), lines
    p.pg.evaluate("document.getElementById('timeline').scrollIntoView()"); p.pg.wait_for_timeout(1300)
    p.pg.locator('#timeline').screenshot(path=OUT + '/9-timeline.png')
    p.close()

@case
def dua_centred_two_lines_then_aamiin(b):
    for w, h in [(320, 568), (360, 740), (390, 844), (430, 932), (480, 820)]:
        ctx = b.new_context(viewport={'width': w, 'height': h}); pg = ctx.new_page()
        pg.goto(URL + '#invite'); pg.wait_for_timeout(400)
        pg.evaluate("document.getElementById('dua').scrollIntoView()"); pg.wait_for_timeout(700)
        r = pg.evaluate('''(() => { const p = document.querySelector('#dua .dua-text'), sec = document.getElementById('dua').getBoundingClientRect();
          if (!p) return null; const rects = [], range = document.createRange(); range.selectNodeContents(p);
          for (const r of range.getClientRects()) { const y = Math.round(r.top); if (!rects.some(t => Math.abs(t.y - y) < 4)) rects.push({ y, l: r.left, r: r.right }); else { const t = rects.find(t => Math.abs(t.y - y) < 4); t.l = Math.min(t.l, r.left); t.r = Math.max(t.r, r.right); } }
          const a = document.querySelector('#dua .aamiin'); const ar = a.getBoundingClientRect(), mid = sec.left + sec.width / 2;
          return { lines: rects.length, align: getComputedStyle(p).textAlign, aamiin: a.textContent.trim(), aOff: ar.left + ar.width / 2 - mid,
            within: rects.every(t => t.l >= sec.left && t.r <= sec.right), photo: document.querySelector('#dua .ph').classList.contains('has-art') }; })()''')
        assert r, 'missing .dua-text'
        assert r['align'] == 'center' and r['lines'] == 3 and r['aamiin'] == 'Aamiin' and abs(r['aOff']) < 2 and r['within'], (w, r)
        assert r['photo'], (w, r)
        ctx.close()

@case
def dua_photo_in_lace_frame(b):
    p = Page(b); p.pg.goto(URL + '#invite'); p.pg.wait_for_timeout(300)
    p.pg.evaluate("document.getElementById('dua').scrollIntoView()"); p.pg.wait_for_timeout(1400)
    r = p.pg.evaluate('''(() => { const f = document.getElementById('dua-frame'), ph = f.querySelector('.ph'), a = f.querySelector('.frame-art'), fr = f.getBoundingClientRect(), pr = ph.getBoundingClientRect();
      return { art: f.classList.contains('has-art'), blend: getComputedStyle(a).mixBlendMode, ratio: fr.width / fr.height,
        l: (pr.left - fr.left) / fr.width, r: (fr.right - pr.right) / fr.width, t: (pr.top - fr.top) / fr.height, b: (fr.bottom - pr.bottom) / fr.height }; })()''')
    assert r['art'] and r['blend'] == 'screen' and abs(r['ratio'] - 0.772) < 0.01, r
    # photo edges tuck just under the lace (opening: 20.2 / 21.1 / 18.2 / 20.3 %)
    assert 19.0 <= r['l'] * 100 <= 20.2 and 20.0 <= r['r'] * 100 <= 21.1 and 17.0 <= r['t'] * 100 <= 18.2 and 19.2 <= r['b'] * 100 <= 20.3, r
    # the frame picture's black corners must vanish into the lilies, not leave a dark box
    import io
    from PIL import Image
    box = p.pg.locator('#dua-frame').bounding_box()
    dpr = p.pg.evaluate("devicePixelRatio")
    pts = [(int((box['x'] + box['width'] * fx) * dpr), int((box['y'] + box['height'] * fy) * dpr)) for fx in (0.004, 0.996) for fy in [i / 40 for i in range(4, 37)]]
    shot = lambda: Image.open(io.BytesIO(p.pg.screenshot())).convert('RGB')
    a = shot()
    p.pg.evaluate("document.querySelector('#dua-frame .frame-art').style.visibility = 'hidden'")
    c = shot()
    p.pg.evaluate("document.querySelector('#dua-frame .frame-art').style.visibility = ''")
    # where the lace is absent the frame must change nothing, so the pixel can only get lighter (lace) or stay; never darker
    darker = [(pt, a.getpixel(pt), c.getpixel(pt)) for pt in pts if sum(c.getpixel(pt)) - sum(a.getpixel(pt)) > 12]
    assert not darker, darker[:3]
    p.pg.locator('#dua').screenshot(path=OUT + '/10-dua.png')
    p.close()

@case
def rsvp_page_heading_lockets_message_deadline(b):
    for w, h in [(320, 568), (360, 740), (390, 844), (430, 932), (480, 820)]:
        ctx = b.new_context(viewport={'width': w, 'height': h}); pg = ctx.new_page()
        pg.goto(URL + '#rsvp'); pg.wait_for_timeout(400)
        r = pg.evaluate('''(() => { const h = document.querySelector('#rsvp .h-script'), m = document.getElementById('rsvp-msg'), d = document.getElementById('deadline-line');
          const lk = document.querySelector('#rsvp .lockets');
          const lh = parseFloat(getComputedStyle(m).lineHeight);
          return { font: getComputedStyle(h).fontFamily, lines: Math.round(m.getBoundingClientRect().height / lh),
            deadline: d.innerText.split(String.fromCharCode(10)).join(''), sup: !!d.querySelector('sup'), visible: d.offsetParent !== null,
            lockets: lk && lk.dataset.art, blend: lk && getComputedStyle(lk).mixBlendMode, art: lk.classList.contains('has-art'), lr: lk.offsetWidth / lk.offsetHeight }; })()''')
        assert r['font'].startswith('"Pinyon Script"'), (w, r)
        assert r['lines'] == 2, (w, r)
        assert r['visible'] and r['deadline'] == 'PLEASE RSVP BEFORE 3RD JULY 2027' and r['sup'], (w, r)
        assert r['lockets'] == 'lockets' and r['blend'] == 'multiply', (w, r)
        assert r['art'] and abs(r['lr'] - 370 / 440) < 0.05, (w, r)
        ctx.close()

@case
def rsvp_guest_count_and_lockets(b):
    p = rsvp_page(b); p.pg.wait_for_timeout(300)
    assert p.visible('#r-pax') and p.pg.get_attribute('#r-pax', 'type') == 'number'
    assert p.pg.inner_text('label[for="r-pax"]') == 'How many guests will be attending including you?'
    order = p.pg.evaluate("[...document.querySelectorAll('#rsvp-form label, #rsvp-form .q')].map(e => e.textContent.trim())")
    assert order.index('Will you be attending our wedding?') < order.index('How many guests will be attending including you?') < order.index("Wishes & Du'a"), order
    assert p.pg.evaluate("document.querySelector('#rsvp .lockets').classList.contains('has-art')")
    p.shot('11-rsvp-top')
    p.close()

# ---------- Wishes & Du'a page ----------
def make_wishes(n):
    # newest first, strictly decreasing timestamps, like the real table ordered by created_at.desc
    return [{'name': f'Guest {i}', 'message': f'Wish number {i}', 'created_at': f'2026-12-{28 - (i // 24):02d}T{23 - (i % 24):02d}:00:00Z'} for i in range(n)]

def wishes_page(b, **kw):
    p = Page(b, **kw); p.pg.click('#menu a[data-view="wishes"]'); p.pg.wait_for_timeout(400); return p

CUR = '#w-stage .note:not(.leave)'
def cur(p, part='.wish-msg'): return p.pg.text_content(f'{CUR} {part}')
def tick(p, ms): p.pg.clock.run_for(ms); p.pg.wait_for_timeout(120)

@case
def wishes_menu_and_count(b):
    p = Page(b, wishes=make_wishes(48), width=320)
    labels = p.pg.evaluate("[...document.querySelectorAll('#menu a')].map(a => a.textContent)")
    assert labels == ['Husnina & Ruzzidan', 'Invitation', 'RSVP', 'Wishes'], labels
    for v in ['cover', 'invite', 'rsvp', 'wishes']:
        p.pg.evaluate(f"showView('{v}', false)"); p.pg.wait_for_timeout(150)
        left = p.pg.evaluate("Math.round(document.querySelector('#menu a').getBoundingClientRect().left)")
        right = p.pg.evaluate("Math.round(document.querySelector('#menu a:last-child').getBoundingClientRect().right)")
        assert left >= 0 and right <= 320, (v, left, right)
    p.pg.evaluate("showView('cover', false)")
    p.pg.click('#menu a[data-view="wishes"]'); p.pg.wait_for_timeout(500)
    assert p.active() == ['wishes'], p.active()
    assert p.pg.text_content('#w-count') == '48 wishes', p.pg.text_content('#w-count')
    assert p.pg.locator('#w-stage .note').count() == 1
    assert cur(p) == 'Wish number 0' and cur(p, '.wish-name') == 'Guest 0' and cur(p, '.wish-date') == '29 DEC 2026'
    assert p.pg.text_content('#w-pos') == '1 / 48'
    assert p.pg.locator('#w-list, #w-more').count() == 0, 'list and Show more are gone'
    p.pg.wait_for_timeout(900); p.shot('12-wishes')
    p.close()

@case
def notes_advance_every_6s(b):
    p = wishes_page(b, wishes=make_wishes(48), clock=True)
    tick(p, 5800); assert cur(p) == 'Wish number 0', 'not yet'
    tick(p, 400); assert cur(p) == 'Wish number 1' and p.pg.text_content('#w-pos') == '2 / 48', cur(p)
    tick(p, 6000); assert cur(p) == 'Wish number 2'
    p.close()

@case
def notes_arrows(b):
    p = wishes_page(b, wishes=make_wishes(48), clock=True)
    p.pg.click('#w-next'); tick(p, 1000); assert cur(p) == 'Wish number 1'
    p.pg.click('#w-prev'); tick(p, 1000); p.pg.click('#w-prev'); tick(p, 1000)
    assert cur(p) == 'Wish number 19' and p.pg.text_content('#w-pos') == '20 / 48', (cur(p), p.pg.text_content('#w-pos'))
    p.close()

@case
def notes_fetch_next_batch(b):
    p = wishes_page(b, wishes=make_wishes(48), clock=True)
    for _ in range(19): p.pg.click('#w-next'); tick(p, 950)
    assert p.pg.text_content('#w-pos') == '20 / 48'
    p.pg.click('#w-next'); tick(p, 1000); p.pg.wait_for_timeout(300)
    assert cur(p) == 'Wish number 20' and p.pg.text_content('#w-pos') == '21 / 48' and p.wish_gets == 2, (cur(p), p.wish_gets)
    p.close()

@case
def notes_loop(b):
    p = wishes_page(b, wishes=make_wishes(3), clock=True)
    for _ in range(3): tick(p, 6000)
    assert cur(p) == 'Wish number 0' and p.pg.text_content('#w-pos') == '1 / 3', cur(p)
    p.close()

@case
def notes_pause_on_tap(b):
    p = wishes_page(b, wishes=make_wishes(10), clock=True)
    p.pg.locator(CUR).click(force=True); tick(p, 20000)      # force: a floating note never holds still
    assert cur(p) == 'Wish number 0', 'paused note stays'
    assert 'paused' in p.pg.get_attribute('#w-stage', 'class')
    p.pg.locator(CUR).click(force=True); tick(p, 6100)
    assert cur(p) == 'Wish number 1', 'resumes after a second tap'
    p.close()

@case
def notes_stop_off_page(b):
    p = wishes_page(b, wishes=make_wishes(48), clock=True)
    gets = p.wish_gets
    p.pg.click('#menu a[data-view="invite"]'); tick(p, 20000)
    assert p.pg.evaluate("wIndex") == 0 and p.wish_gets == gets, (p.pg.evaluate("wIndex"), p.wish_gets)
    p.pg.evaluate("Object.defineProperty(document, 'hidden', {configurable: true, get: () => true}); document.dispatchEvent(new Event('visibilitychange'))")
    p.pg.click('#menu a[data-view="wishes"]'); p.pg.wait_for_timeout(300); tick(p, 20000)
    assert p.pg.evaluate("wIndex") == 0, 'hidden tab does not advance'
    p.close()

@case
def notes_rapid_next(b):
    p = wishes_page(b, wishes=make_wishes(48), clock=True)
    for _ in range(5): p.pg.click('#w-next')
    tick(p, 2100)
    assert p.pg.locator('#w-stage .note').count() == 1, p.pg.locator('#w-stage .note').count()
    assert p.pg.text_content('#w-pos') == '6 / 48' and cur(p) == 'Wish number 5'
    p.close()

@case
def notes_single_wish(b):
    p = wishes_page(b, wishes=make_wishes(1), clock=True)
    assert not p.visible('#w-prev') and not p.visible('#w-next')
    tick(p, 13000)
    assert p.pg.locator('#w-stage .note').count() == 1 and cur(p) == 'Wish number 0'
    assert p.pg.text_content('#w-count') == '1 wish'
    p.close()

@case
def notes_long_wish_fits(b):
    long = ('Semoga Allah memberkati perkahwinan kalian dengan kasih sayang, rahmat dan kesabaran. ' * 6)[:500]
    for w, h in [(320, 568), (375, 667)]:
        p = Page(b, wishes=[{'name': 'Mak Cik', 'message': long, 'created_at': '2026-12-05T02:00:00Z'}, {'name': 'B', 'message': 'short', 'created_at': '2026-12-04T02:00:00Z'}],
                 width=w, height=h, clock=True)
        p.pg.click('#menu a[data-view="wishes"]'); p.pg.wait_for_timeout(2800)
        p.pg.evaluate(f"document.querySelector('{CUR}').scrollIntoView({{block: 'center'}})"); p.pg.wait_for_timeout(200)
        r = p.pg.evaluate(f'''(() => {{ const n = document.querySelector('{CUR}'), m = n.querySelector('.wish-msg'), r = n.getBoundingClientRect();
          return {{ top: r.top, bottom: r.bottom, left: r.left, right: r.right, vh: innerHeight, text: m.textContent.length }}; }})()''')
        assert r['left'] >= 0 and r['right'] <= w and r['top'] >= 0 and r['bottom'] <= r['vh'] and r['text'] == 500, (w, h, r)
        tick(p, 6100)
        assert cur(p) == long, 'a long du\'a stays longer than 6 s'
        tick(p, 20000)
        assert cur(p) == 'short', 'but it does move on'
        p.close()

@case
def wishes_new_wish_between_notes_no_duplicate(b):
    p = wishes_page(b, wishes=make_wishes(48), clock=True)
    p.wishes.insert(0, {'name': 'Late', 'message': 'Arrived while reading', 'created_at': '2026-12-30T10:00:00Z'})
    seen = [cur(p)]
    for _ in range(47): p.pg.click('#w-next'); tick(p, 950); seen.append(cur(p))
    assert len(seen) == len(set(seen)) == 48, (len(seen), len(set(seen)))
    p.close()

@case
def notes_reduced_motion(b):
    p = wishes_page(b, wishes=make_wishes(5), reduced=True)
    p.pg.click('#w-next'); p.pg.wait_for_timeout(200)
    names = p.pg.evaluate("[...document.querySelectorAll('#w-stage .note')].map(n => getComputedStyle(n).animationName)")
    assert not any('fly' in a or 'float' in a for a in names), names
    p.close()

@case
def wishes_empty_and_error(b):
    p = wishes_page(b, wishes=[])
    assert 'Be the first to leave a wish' in p.pg.inner_text('#w-status'), p.pg.inner_text('#w-status')
    assert p.pg.locator('#w-stage .note').count() == 0 and not p.visible('#w-next')
    p.pg.click('#w-leave'); p.pg.wait_for_timeout(200)
    assert p.active() == ['rsvp'], p.active()
    p.close()
    p = wishes_page(b, wishes=make_wishes(3), wishes_mode='500')
    assert "couldn't load" in p.pg.inner_text('#w-status'), p.pg.inner_text('#w-status')
    assert p.visible('#w-retry')
    p.wishes_mode = 'ok'; p.pg.click('#w-retry'); p.pg.wait_for_timeout(500)
    assert p.pg.locator('#w-stage .note').count() == 1 and not p.visible('#w-retry')
    p.close()

@case
def wishes_render_as_text(b):
    evil = '<img src=x onerror="window.__x=1">'
    p = wishes_page(b, wishes=[{'name': '<b>Ali</b>', 'message': evil, 'created_at': '2026-12-05T02:00:00Z'}])
    assert cur(p, '.wish-name') == '<b>Ali</b>' and cur(p) == evil
    assert p.pg.locator('#w-stage img, #w-stage b').count() == 0
    assert p.pg.evaluate("window.__x") is None
    p.close()

@case
def wishes_keep_line_breaks_and_wrap(b):
    p = wishes_page(b, wishes=[{'name': 'Ana', 'message': 'Line one\nLine two', 'created_at': '2026-12-05T02:00:00Z'},
                               {'name': 'Long', 'message': 'x' * 120, 'created_at': '2026-12-05T01:00:00Z'}], width=320, clock=True)
    p.pg.wait_for_timeout(2700)      # let the first note settle before measuring
    lines = p.pg.evaluate(f"(() => {{ const e = document.querySelector('{CUR} .wish-msg'); return Math.round(e.getBoundingClientRect().height / parseFloat(getComputedStyle(e).lineHeight)); }})()")
    assert lines == 2, lines
    p.pg.click('#w-next'); tick(p, 2000); p.pg.wait_for_timeout(2700)     # let the fly-in finish
    fit = p.pg.evaluate(f"(() => {{ const n = document.querySelector('{CUR}'), m = n.querySelector('.wish-msg'); return [m.scrollWidth <= m.clientWidth, Math.round(n.getBoundingClientRect().right)]; }})()")
    assert fit[0] and fit[1] <= 320, fit
    p.close()

@case
def note_has_no_backing_box_once_lace_loads(b):
    p = wishes_page(b, wishes=make_wishes(2)); p.pg.wait_for_timeout(600)
    r = p.pg.evaluate(f"[document.getElementById('w-stage').classList.contains('lace'), getComputedStyle(document.querySelector('{CUR}')).backgroundColor]")
    assert r[0] and r[1] in ('rgba(0, 0, 0, 0)', 'transparent'), r
    p.close()

@case
def notes_step_while_paused_is_visible(b):
    p = wishes_page(b, wishes=make_wishes(10), clock=True)
    p.pg.wait_for_timeout(2700)
    p.pg.locator(CUR).click(force=True); tick(p, 100)
    p.pg.click('#w-next'); tick(p, 2000); p.pg.wait_for_timeout(2700)
    op = p.pg.evaluate(f"getComputedStyle(document.querySelector('{CUR}')).opacity")
    assert op == '1' and cur(p) == 'Wish number 1', (op, cur(p))
    p.close()

@case
def notes_tap_during_fly_in_still_arrives(b):
    p = wishes_page(b, wishes=make_wishes(10), clock=True)
    p.pg.wait_for_timeout(900); p.pg.locator(CUR).click(force=True); p.pg.wait_for_timeout(2200)     # tapped mid-arrival
    op = p.pg.evaluate(f"getComputedStyle(document.querySelector('{CUR}')).opacity")
    assert op == '1', op
    p.close()

@case
def notes_batch_boundary_slow_fetch(b):
    p = wishes_page(b, wishes=make_wishes(48), clock=True, wish_delay=1.2)
    for _ in range(19): p.pg.click('#w-next'); tick(p, 950)
    p.pg.evaluate("window.__pos = []; new MutationObserver(() => __pos.push(document.getElementById('w-pos').textContent)).observe(document.getElementById('w-pos'), {childList: true, characterData: true, subtree: true})")
    # three quick presses from inside the page, all before the slow batch answers
    p.pg.evaluate("for (let i = 0; i < 3; i++) document.getElementById('w-next').click()")
    p.pg.wait_for_timeout(2500); tick(p, 1000)
    seen = p.pg.evaluate("__pos")
    assert '1 / 48' not in seen, seen
    assert p.wish_gets == 2, p.wish_gets
    assert p.pg.text_content('#w-pos') == '21 / 48' and cur(p) == 'Wish number 20', (p.pg.text_content('#w-pos'), cur(p))
    p.close()

@case
def notes_arrows_stay_put(b):
    long = 'Doa ' * 120
    p = wishes_page(b, wishes=[{'name': 'L', 'message': long, 'created_at': '2026-12-05T02:00:00Z'}, {'name': 'S', 'message': 'hi', 'created_at': '2026-12-04T02:00:00Z'}], width=320, clock=True)
    p.pg.wait_for_timeout(2700); y1 = p.pg.evaluate("document.getElementById('w-next').getBoundingClientRect().top + scrollY")
    p.pg.click('#w-next'); tick(p, 2000); p.pg.wait_for_timeout(2700)
    y2 = p.pg.evaluate("document.getElementById('w-next').getBoundingClientRect().top + scrollY")
    assert abs(y1 - y2) < 2, (y1, y2)
    p.close()

@case
def notes_keyboard_and_screen_reader(b):
    p = wishes_page(b, wishes=make_wishes(10), clock=True)
    assert p.pg.get_attribute('#w-stage', 'aria-live') == 'off', 'no announcements while notes move on their own'
    p.pg.focus(CUR); p.pg.keyboard.press('Enter'); tick(p, 20000)
    assert cur(p) == 'Wish number 0' and 'Paused' in p.pg.text_content('#w-pos'), p.pg.text_content('#w-pos')
    p.pg.keyboard.press('Enter'); tick(p, 6100)
    assert cur(p) == 'Wish number 1'
    p.pg.click('#w-next'); tick(p, 300)
    assert p.pg.get_attribute('#w-stage', 'aria-live') == 'polite', 'a guest-chosen note is announced'
    p.close()

@case
def rsvp_then_read_wishes(b):
    p = rsvp_page(b, wishes=make_wishes(5))
    fill(p, wish='Selamat pengantin baru!')
    p.pg.click('#r-send'); p.pg.wait_for_selector('#rsvp-thanks', state='visible')
    assert p.visible('#read-wishes')
    before = p.wish_gets
    p.pg.click('#read-wishes'); p.pg.wait_for_timeout(500)
    assert p.active() == ['wishes'] and p.wish_gets > before, (p.active(), p.wish_gets)
    assert cur(p) == 'Selamat pengantin baru!'
    assert p.pg.text_content('#w-count') == '6 wishes'
    p.close()

@case
def notes_calm_transitions(b):
    p = wishes_page(b, wishes=make_wishes(5), clock=True)
    sec = lambda v: float(v.split(',')[0].strip().rstrip('s'))
    r = p.pg.evaluate(f"(() => {{ const c = getComputedStyle(document.querySelector('{CUR}')); return [c.animationName, c.animationDuration, c.animationDelay, c.animationTimingFunction]; }})()")
    assert r[0].startswith('flyIn') and sec(r[1]) >= 1.8 and 'linear' not in r[3], r
    p.pg.click('#w-next'); tick(p, 50)
    lv = p.pg.evaluate("(() => { const c = getComputedStyle(document.querySelector('#w-stage .note.leave')); return [c.animationName, c.animationDuration]; })()")
    assert lv[0] == 'flyOut' and sec(lv[1]) >= 1.6, lv
    nx = p.pg.evaluate(f"getComputedStyle(document.querySelector('{CUR}')).animationDelay")
    assert sec(nx) >= 0.3, ('the next note waits a moment for the old one to start leaving', nx)
    p.close()

@case
def notes_sit_high_on_one_screen(b):
    # the note starts about 9% of the screen below the arrows (Ruzzidan's red line), not centred
    for w, h in [(320, 568), (390, 844), (430, 932)]:
        p = Page(b, wishes=[{'name': 'Kak Long', 'message': 'Tahniah! Semoga berbahagia hingga ke Jannah.', 'created_at': '2026-12-04T02:00:00Z'},
                            {'name': 'B', 'message': 'hi', 'created_at': '2026-12-03T02:00:00Z'}], width=w, height=h)
        p.pg.click('#menu a[data-view="wishes"]'); p.pg.wait_for_timeout(2800)
        r = p.pg.evaluate('''(() => { const nav = document.getElementById('w-nav').getBoundingClientRect(),
            n = document.querySelector('#w-stage .note:not(.leave)').getBoundingClientRect(), lv = document.getElementById('w-leave').getBoundingClientRect();
            return { gap: n.top - nav.bottom, vh: innerHeight, leaveBottom: lv.bottom, scroll: document.documentElement.scrollHeight }; })()''')
        want = 0.09 * r['vh']
        assert abs(r['gap'] - want) < 14, (w, h, round(r['gap']), round(want))
        assert r['scroll'] <= r['vh'] + 1 and r['leaveBottom'] >= r['vh'] - 90, (w, h, r)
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
