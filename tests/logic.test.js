const assert = require('assert');
const fs = require('fs');
const path = require('path');
const html = fs.readFileSync(path.join(__dirname, '..', 'index.html'), 'utf8');
const m = html.match(/\/\/ <logic>([\s\S]*?)\/\/ <\/logic>/);
assert(m, 'logic block not found in index.html');
const L = new Function(m[1] + '; return {CONFIG, WEDDING_AT, countdownParts, normalizePhone, validateRsvp, validateWish, postRow, rsvpOpen, formatDeadline, waLink, mapLinks, submitRsvp, validDeadline, WISHES_PAGE, wishesUrl, parseTotal, formatWishDate, fetchWishes, wishStep};')();
let n = 0; const t = async (name, fn) => { await fn(); n++; console.log('ok -', name); };
const okFetch = async () => ({ ok: true });

(async () => {
  const T = L.WEDDING_AT;
  await t('wedding time is 11:00 MYT', () => assert.strictEqual(T.toISOString(), '2027-07-03T03:00:00.000Z'));
  await t('countdown 10 days out', () => { const r = L.countdownParts(new Date(T - 10*864e5), T); assert.strictEqual(r.days, 10); assert.strictEqual(r.passed, false); });
  await t('countdown at target', () => assert.deepStrictEqual(L.countdownParts(T, T), {days:0,hours:0,minutes:0,seconds:0,passed:true}));
  await t('countdown after target has no negatives', () => { const r = L.countdownParts(new Date(+T + 864e5), T); assert.strictEqual(r.passed, true); assert(r.days>=0&&r.hours>=0&&r.minutes>=0&&r.seconds>=0); });

  await t('config: two contacts, sister and auntie', () => {
    assert.deepStrictEqual(L.CONFIG.contacts.map(c => c.label), ["Groom's Sister", "Bride's Auntie"]);
    assert.strictEqual(L.CONFIG.venueAddress, 'No. 201, Lorong TSR 48, Taman Sri Rembau Fasa 2, 71300 Rembau, Negeri Sembilan');
  });

  await t('phone formats', () => {
    assert.strictEqual(L.normalizePhone('012-345 6789'), '0123456789');
    assert.strictEqual(L.normalizePhone('+60123456789'), '+60123456789');
    assert.strictEqual(L.normalizePhone('(012) 3456789'), '0123456789');
    assert.strictEqual(L.normalizePhone('abc'), null);
    assert.strictEqual(L.normalizePhone('12'), null);
  });
  await t('rsvp validation', () => {
    assert.strictEqual(L.validateRsvp({name:'', phone:'0123456789', attendance:'hadir'}).ok, false);
    assert.strictEqual(L.validateRsvp({name:'x'.repeat(81), phone:'0123456789', attendance:'hadir'}).ok, false);
    assert.strictEqual(L.validateRsvp({name:'Ali', phone:'0123456789', attendance:''}).ok, false);
    assert.deepStrictEqual(L.validateRsvp({name:' Ali ', phone:'012-3456789', attendance:'hadir'}), {ok:true, value:{name:'Ali', phone:'0123456789', attendance:'hadir', pax:1}});
  });
  await t('pax rules', () => {
    const v = x => L.validateRsvp(Object.assign({name:'Ali', phone:'0123456789', attendance:'hadir'}, x));
    assert.strictEqual(v({pax:3}).value.pax, 3);
    assert.strictEqual(v({pax:0}).ok, false);
    assert.strictEqual(v({pax:11}).ok, false);
    assert.strictEqual(v({pax:'x'}).ok, false);
    assert.strictEqual(v({attendance:'tidak_hadir', pax:5}).value.pax, 1);
  });
  await t('wish validation', () => {
    assert.strictEqual(L.validateWish({name:'Ali', message:'x'.repeat(501)}).ok, false);
    assert.strictEqual(L.validateWish({name:'Ali', message:'Congrats 🎉'}).ok, true);
    assert.strictEqual(L.validateWish({name:'  ', message:'hi'}).ok, false);
  });
  await t('errors are in English', () => assert.match(L.validateRsvp({name:'', phone:'', attendance:''}).error, /name/i));
  await t('postRow failure paths and request shape', async () => {
    assert.deepStrictEqual(await L.postRow('rsvps', {a:1}, async () => ({ok:false})), {ok:false});
    assert.deepStrictEqual(await L.postRow('rsvps', {a:1}, async () => { throw new Error('offline'); }), {ok:false});
    let seen; const r = await L.postRow('wishes', {a:1}, async (u, o) => { seen = {u, o}; return {ok:true}; });
    assert.strictEqual(r.ok, true);
    assert.strictEqual(seen.u, 'https://cgzgjpptvwliyuqfigzd.supabase.co/rest/v1/wishes');
    assert(seen.o.headers.apikey.startsWith('sb_publishable_'));
    assert.strictEqual(seen.o.method, 'POST');
  });

  await t('rsvp open with no deadline', () => assert.strictEqual(L.rsvpOpen(new Date(), null), true));
  await t('rsvp open on deadline day MYT', () => assert.strictEqual(L.rsvpOpen(new Date('2027-06-01T23:59:00+08:00'), '2027-06-01'), true));
  await t('rsvp closed next day MYT', () => assert.strictEqual(L.rsvpOpen(new Date('2027-06-02T00:00:00+08:00'), '2027-06-01'), false));
  await t('rsvp boundary is MYT not UTC', () => assert.strictEqual(L.rsvpOpen(new Date('2027-06-01T17:00:00Z'), '2027-06-01'), false));
  await t('deadline format', () => {
    assert.strictEqual(L.formatDeadline('2027-06-01'), '1ST JUNE 2027');
    assert.strictEqual(L.formatDeadline('2026-08-16'), '16TH AUGUST 2026');
    assert.strictEqual(L.formatDeadline('2027-05-22'), '22ND MAY 2027');
    assert.strictEqual(L.formatDeadline('2027-05-13'), '13TH MAY 2027');
    assert.strictEqual(L.formatDeadline('2027-05-03'), '3RD MAY 2027');
  });
  await t('wa link', () => {
    assert.strictEqual(L.waLink('012-345 6789'), 'https://wa.me/60123456789');
    assert.strictEqual(L.waLink('+60123456789'), 'https://wa.me/60123456789');
    assert.strictEqual(L.waLink(''), null);
    assert.strictEqual(L.waLink('abc'), null);
  });
  await t('map links', () => {
    const r = L.mapLinks('No. 201, Rembau');
    assert.strictEqual(r.google, 'https://www.google.com/maps/search/?api=1&query=No.%20201%2C%20Rembau');
    assert.strictEqual(r.waze, 'https://waze.com/ul?q=No.%20201%2C%20Rembau&navigate=yes');
  });

  await t('submit: rsvp + wish', async () => {
    const calls = []; const f = async (u, o) => { calls.push([u, JSON.parse(o.body)]); return { ok: true }; };
    const r = await L.submitRsvp({ name: 'Ali', phone: '0123456789', attendance: 'hadir', pax: 2, wish: ' Tahniah ' }, f);
    assert.deepStrictEqual(r, { rsvp: 'ok', wish: 'ok' });
    assert(calls[0][0].endsWith('/rest/v1/rsvps'));
    assert.deepStrictEqual(calls[0][1], { name: 'Ali', phone: '0123456789', attendance: 'hadir', pax: 2 });
    assert(calls[1][0].endsWith('/rest/v1/wishes'));
    assert.deepStrictEqual(calls[1][1], { name: 'Ali', message: 'Tahniah' });
  });
  await t('submit: no wish posts only rsvp', async () => {
    let c = 0; const r = await L.submitRsvp({ name: 'Ali', phone: '0123456789', attendance: 'hadir', pax: 1, wish: '  ' }, async () => { c++; return { ok: true }; });
    assert.deepStrictEqual(r, { rsvp: 'ok', wish: 'none' }); assert.strictEqual(c, 1);
  });
  await t('submit: rsvp fail skips wish', async () => {
    let c = 0; const r = await L.submitRsvp({ name: 'Ali', phone: '0123456789', attendance: 'hadir', pax: 1, wish: 'x' }, async () => { c++; return { ok: false }; });
    assert.strictEqual(r.rsvp, 'fail'); assert.strictEqual(c, 1);
  });
  await t('submit: wish retried once then fail', async () => {
    let c = 0; const r = await L.submitRsvp({ name: 'Ali', phone: '0123456789', attendance: 'hadir', pax: 1, wish: 'x' }, async (u) => { c++; return { ok: u.endsWith('rsvps') }; });
    assert.deepStrictEqual(r, { rsvp: 'ok', wish: 'fail' }); assert.strictEqual(c, 3);
  });
  await t('submit: declined sends pax 1', async () => {
    let body; await L.submitRsvp({ name: 'Ali', phone: '0123456789', attendance: 'tidak_hadir', pax: 4, wish: '' }, async (u, o) => { body = JSON.parse(o.body); return { ok: true }; });
    assert.strictEqual(body.pax, 1);
  });
  await t('submit: invalid never posts', async () => {
    let c = 0; const r = await L.submitRsvp({ name: '', phone: '0123456789', attendance: 'hadir', pax: 1, wish: '' }, async () => { c++; return { ok: true }; });
    assert.strictEqual(r.rsvp, 'invalid'); assert(r.error); assert.strictEqual(c, 0);
  });
  await t('submit: over-long wish is rejected before any post', async () => {
    let c = 0; const r = await L.submitRsvp({ name: 'Ali', phone: '0123456789', attendance: 'hadir', pax: 1, wish: 'x'.repeat(501) }, async () => { c++; return { ok: true }; });
    assert.strictEqual(r.rsvp, 'invalid'); assert.strictEqual(c, 0);
  });
  await t('final fix: mistyped deadline keeps RSVP open', () => {
    for (const bad of ['2027-6-1', '2027-06-1', '01-06-2027', 'June 1', '2027-13-01', '']) {
      assert.strictEqual(L.rsvpOpen(new Date('2027-07-01T00:00:00+08:00'), bad), true, bad);
      assert.strictEqual(L.validDeadline(bad), false, bad);
    }
    assert.strictEqual(L.validDeadline('2027-06-01'), true);
  });
  await t('final fix: international and dotted phone numbers', () => {
    assert.strictEqual(L.normalizePhone('+65 9123 4567'), '+6591234567');
    assert.strictEqual(L.normalizePhone('+44 7700 900123'), '+447700900123');
    assert.strictEqual(L.normalizePhone('012.345.6789'), '0123456789');
    assert.strictEqual(L.normalizePhone('+12'), null);
    assert.strictEqual(L.waLink('+65 9123 4567'), 'https://wa.me/6591234567');
    assert.strictEqual(L.validateRsvp({name:'Tan', phone:'+65 9123 4567', attendance:'hadir'}).ok, true);
  });
  await t('wishes url, first page', () => assert.strictEqual(L.wishesUrl(null), 'https://cgzgjpptvwliyuqfigzd.supabase.co/rest/v1/wishes?select=name,message,created_at&order=created_at.desc&limit=20'));
  await t('wishes url, next page by date (plus sign encoded)', () => assert.strictEqual(L.wishesUrl('2026-12-05T02:00:00+00:00'), 'https://cgzgjpptvwliyuqfigzd.supabase.co/rest/v1/wishes?select=name,message,created_at&order=created_at.desc&limit=20&created_at=lt.2026-12-05T02%3A00%3A00%2B00%3A00'));
  await t('wishes page size', () => assert.strictEqual(L.WISHES_PAGE, 20));
  await t('parse total', () => { assert.strictEqual(L.parseTotal('0-19/48'), 48); assert.strictEqual(L.parseTotal('*/0'), 0); assert.strictEqual(L.parseTotal(null), null); assert.strictEqual(L.parseTotal('junk'), null); });
  await t('wish date is Kuala Lumpur time', () => { assert.strictEqual(L.formatWishDate('2026-12-04T16:30:00Z'), '5 DEC 2026'); assert.strictEqual(L.formatWishDate('2027-07-03T03:00:00+00:00'), '3 JUL 2027'); assert.strictEqual(L.formatWishDate('2026-09-10T00:00:00Z'), '10 SEP 2026'); });
  await t('fetch wishes ok', async () => { let seen, url; const r = await L.fetchWishes(null, async (u, o) => { seen = o; url = u; return { ok: true, headers: { get: h => h.toLowerCase() === 'content-range' ? '0-1/2' : null }, json: async () => [{ name: 'A', message: 'm', created_at: 'x' }, { name: 'B', message: 'n', created_at: 'y' }] }; });
    assert.strictEqual(r.total, 2); assert.strictEqual(r.rows.length, 2); assert.strictEqual(seen.headers.Prefer, 'count=exact'); assert(seen.headers.apikey.startsWith('sb_publishable_')); assert(!url.includes('created_at=lt')); });
  await t('fetch wishes throws on failure', async () => { await assert.rejects(L.fetchWishes(null, async () => ({ ok: false, headers: { get: () => null }, json: async () => [] }))); await assert.rejects(L.fetchWishes(null, async () => { throw new Error('offline'); })); });
  await t('fetch wishes: missing count header gives null total', async () => { const r = await L.fetchWishes('2026-12-05T02:00:00+00:00', async () => ({ ok: true, headers: { get: () => null }, json: async () => [{ name: 'A', message: 'm', created_at: 'x' }] })); assert.strictEqual(r.total, null); assert.strictEqual(r.rows.length, 1); });
  await t('step forward', () => assert.deepStrictEqual(L.wishStep(0, 20, 48, 1), { index: 1, needMore: false }));
  await t('step needs more at batch end', () => assert.deepStrictEqual(L.wishStep(19, 20, 48, 1), { index: 20, needMore: true }));
  await t('step loops at the very end', () => assert.deepStrictEqual(L.wishStep(47, 48, 48, 1), { index: 0, needMore: false }));
  await t('step back wraps to last loaded', () => assert.deepStrictEqual(L.wishStep(0, 20, 48, -1), { index: 19, needMore: false }));
  await t('step unknown total, full batch', () => assert.deepStrictEqual(L.wishStep(19, 20, null, 1), { index: 20, needMore: true }));
  await t('step unknown total, short batch loops', () => assert.deepStrictEqual(L.wishStep(6, 7, null, 1), { index: 0, needMore: false }));
  await t('step nothing loaded', () => assert.deepStrictEqual(L.wishStep(0, 0, 0, 1), { index: 0, needMore: false }));
  console.log(`\n${n} passed`);
})().catch(e => { console.error('FAIL:', e.message); process.exit(1); });
