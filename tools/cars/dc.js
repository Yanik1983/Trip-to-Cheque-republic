#!/usr/bin/env node
// Car-hire quotes from discovercars.com in headless Chromium, done the way the site's own search form does it:
// pick EUR in its currency switcher, look the places up with its autocomplete, create the search
// (POST /api/v2/search/create-search, the form's own call) and open the results page, which fetches the offers.
// usage: dc.js search <outdir> <searches.json>   searches.json: [{"id", "pick": {"q", "place"? | "iata"?}, "drop"?: {...},
//                                                 "from": "YYYY-MM-DD HH:MM", "to": "YYYY-MM-DD HH:MM"}]
//        dc.js offer <outdir> <id>=<offer path or url> ...   saves the offer page text ("Total for N days" = price to pay)
// Driver: lives in Israel, age 35 (as in every earlier quote). Raw answers go to <outdir>/<id>.search.json / <id>.offer.txt.
const { chromium } = require('playwright');
const fs = require('fs');
const SITE = 'https://www.discovercars.com';

async function open(browser) {
  const page = await (await browser.newContext({ locale: 'en-GB' })).newPage();
  await page.goto(SITE + '/', { waitUntil: 'domcontentloaded', timeout: 90000 });
  await page.waitForTimeout(2500);
  await page.locator('.CurrencySwitcher-Wrapper [role=button]').first().click();
  await page.locator('.Currencies-Item', { has: page.locator('.Currencies-ItemCode', { hasText: /^EUR$/ }) }).first().click();
  await page.waitForTimeout(2000);
  const cur = (await page.context().cookies()).find(c => c.name === 'currency');
  if (!cur || cur.value !== 'EUR') throw new Error('currency switch failed: ' + (cur && cur.value));
  return page;
}

async function place(page, p) {
  const res = await page.evaluate(async q => (await (await fetch('/api/v2/autocomplete?location=' + encodeURIComponent(q))).json()).result || [], p.q);
  const hit = res.find(r => p.place ? r.placeID === p.place : p.iata ? r.place.includes('(' + p.iata + ')') : true);
  if (!hit) throw new Error('place not found: ' + JSON.stringify(p) + ' in ' + res.map(r => r.placeID + ' ' + r.place).join('; '));
  return hit;
}

async function search(page, s, outdir) {
  const a = await place(page, s.pick), b = s.drop ? await place(page, s.drop) : a;
  const body = { is_drop_off: a.placeID !== b.placeID, pick_up_country_id: a.countryID, pick_up_city_id: a.cityID, pick_up_location_id: a.placeID,
    pickup_id: a.placeID, drop_off_country_id: b.countryID, drop_off_city_id: b.cityID, drop_off_location_id: b.placeID, dropoff_id: b.placeID,
    pickup_from: s.from, pickup_to: s.to, pick_time: s.from.slice(11), drop_time: s.to.slice(11), driver_age: '35', residence_country: 'IL',
    partnerID: 0, excludeLocations: 0, recent_search: 0, isWhitelabel: false };
  const cr = await page.evaluate(async b => (await fetch('/api/v2/search/create-search?', { method: 'POST', headers: { 'content-type': 'application/json' }, body: JSON.stringify(b) })).json(), body);
  if (!cr.success) throw new Error('create-search failed: ' + JSON.stringify(cr).slice(0, 300));
  const got = page.waitForResponse(r => r.url().includes('/api/v2/search/' + cr.data.searchId) && r.url().includes('searchVersion'), { timeout: 120000 });
  await page.goto(cr.data.url, { waitUntil: 'domcontentloaded', timeout: 120000 });
  const txt = await (await got).text();
  fs.writeFileSync(`${outdir}/${s.id}.search.json`, JSON.stringify({ url: cr.data.url, query: body, places: [a.place, b.place], answer: JSON.parse(txt) }));
  const n = (JSON.parse(txt).data || {}).offers;
  console.log(s.id, a.place, '->', b.place, s.from, '->', s.to, ':', n ? n.length : 0, 'offers');
  await page.waitForTimeout(4000);                                   // one search at a time, at a person's pace
}

(async () => {
  const [mode, outdir, ...rest] = process.argv.slice(2);
  fs.mkdirSync(outdir, { recursive: true });
  const browser = await chromium.launch();
  try {
    const page = await open(browser);
    if (mode === 'search') for (const s of JSON.parse(fs.readFileSync(rest[0], 'utf8'))) await search(page, s, outdir);
    else for (const arg of rest) {
      const [id, url] = [arg.slice(0, arg.indexOf('=')), arg.slice(arg.indexOf('=') + 1)];
      await page.goto(url.startsWith('http') ? url : SITE + url, { waitUntil: 'domcontentloaded', timeout: 120000 });
      await page.waitForTimeout(6000);
      const text = await page.evaluate(() => document.body.innerText);
      fs.writeFileSync(`${outdir}/${id}.offer.txt`, page.url() + '\n' + text);
      console.log(id, (text.match(/Total for \d+ days?\s*€[\d,.]+/) || ['no total found'])[0].replace(/\s+/g, ' '));
      await page.waitForTimeout(3000);
    }
  } finally { await browser.close(); }
})().catch(e => { console.error(String(e)); process.exit(1); });
