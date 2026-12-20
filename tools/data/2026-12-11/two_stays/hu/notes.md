# Hungary v6 – two stays (11 Dec 2026)

Data written by `build_hu_v6.py` (reads app/trip-data-hu.json from git HEAD = v5, writes v6). Raw quotes: `hotels.jsonl`,
`car_discovercars.json`, `car_offer_enterprise.txt`, OSRM answers `osrm_d1/d6/d7/d9/d10.json`.

## Stays
- WestSide Garden Apartments by FirstHost (11462324), 17→21 Aug, 4 nights, €672.11 (accommodations_search price.book;
  room_search: One-Bedroom Apartment max 4, A/C in room facilities, free cancellation until 11 Aug 2027). Booking 9.2 / 1,262.
- Landhaus Forrás (623125), 21→26 Aug, 5 nights, €1,131.00 (coordinates search + AIR_CONDITIONING; room_search: Two-Bedroom
  Apartment with Terrace, 85 m², max 5, A/C, free cancellation until 6 Aug 2027). Booking 9.0 / 43.
- ibis Styles Budapest Airport removed.

## Car (discovercars.com, headless Chrome, site's own search API; IL resident, age 35, EUR)
- BUD = DC location 1879. Search Sat 21 Aug 11:00 → Thu 26 Aug 09:00 (5 rental days), 453 offers.
- Chosen: Enterprise, KIA Ceed STW or similar (Intermediate Estate, IWAR, automatic, 3 bags) €238.78, desk 07:00–23:59,
  "outside of terminal", unlimited km, full to full, excess €1,200, free cancellation to 48 h. Booster extra €29.22 (read
  as per booster per rental) → 2 = €58.44. Cheapest well-known automatic: Enterprise/Alamo Toyota Yaris Cross €215–218,
  but only 2 bags – too small for 2 large suitcases + 2 trolleys. Cheaper estates exist from DiscoverCars choice
  (Ford Focus STW €206.48) and Schiller Rent (Corolla STW €213.18, booster €20, rating 9.5) – not "well-known" brands.

## Routes (OSRM demo, 5 requests)
- D1 BUD→flat 23.2 km/31 min (taxi); D5 reuses v5 D10 (flat→BUD taxi 24.3/32) + v5 D2 (BUD→Veszprém Zoo→Forrás 165.6/126);
  D6 Forrás→Annagora→Forrás 7.3/15; D7 Forrás→Tapolca→Forrás 84.0/89; D8 reuses v5 D3 24.9/36; D9 Forrás→Esterházy→Forrás 5.8/14;
  D10 Forrás→BUD 158.1/116.
- routes_total 493.2 km / 459 min; car_km 445.7. Fuel: same rule as v5 (fuel_km = car_km × 482/446.7 → 481 km; €55/482 km) = €55.

## Weekday / holiday checks
- Fri 20 Aug = St Stephen's Day: air parade + ceremony in the morning, fireworks ≈ 21:00, Danube closed to boats → cruise moved
  to Thu 19; Palatinus open daily (holiday counted at weekend price 18,000 HUF); fireworks optional from Pest embankment by
  Margaret Bridge, walk home. Sources: Time Out Budapest (2026 programme); 2027 times not published yet.
- Tihany Abbey Mon–Sat (Sunday after services) → Tue 24. Tapolca on Mon 23 (weekends sell out). Annagora daily to 30 Aug (Sun 22,
  arrive at opening). Esterházy 9–18 after 23 Aug (Wed 25). Libegő closes on some Tuesdays → Thu 19 fine. Zoo, Veszprém Zoo,
  BAHART boat, ferry, Children's Railway daily in summer.
- New easy day (Wed 25): Esterházy Beach + 1-hour lake boat (both existing attractions, short drive). BalatoniBob summer bobsled
  (Balatonfűzfő) was considered but hours/prices could not be verified (site not reachable) and it has no photo in the app.

## Limits
- render.py picks the "no driving" text by day number (day<6 → no_drive_base "No driving today."), so the Budapest days 2–4
  show that generic line on the page; the app uses no_drive_key = no_drive_city. Not changed (render.py is out of scope).
- render.py taxi note handles only "taxi" / "... then taxi"; D5 "taxi to BUD, then car" shows no taxi note on the page (the app
  draws the first leg dashed); the plan line says taxi.
