# cz v11 – two stays (11 Dec 2026)

Skeleton: Sat 21 taxi PRG -> The Nova (nights 21-25), Prague Days 2-4, Wed 25 taxi to PRG + car + Hluboka/Ohrada -> Jedeme Lipno (nights 25-30), Lipno Days 6-9, Mon 30 early drive -> PRG car return -> QS 1284 12:45.

Hotels (Booking.com connector, free cancellation, EUR, 2 adults + 5/7, il):
- The Nova Apart Hotel (16113463) 21-25 Aug: One-Bedroom Apartment with A/C EUR 721 (free cancel to 15 Aug 2027). Cheapest unit EUR 689 = lower-ground apartment WITHOUT A/C in its facility list -> not used. Check-in 15:00-23:00; late arrival ~22:45-23:00 not confirmed by Q&A -> tell ETA.
- Jedeme Lipno (14475148) 25-30 Aug: EUR 523 (free cancel to 25 Jul 2027). A/C: in property facilities + Q&A "listed"; NOT in the room facility list of this rate -> ask host. Check-in 15:00-18:00, check-out from 08:00 (we leave 06:30 -> key drop).
- Alternatives: hotel_quotes.jsonl; Lipno area raw search: lipno_search_raw.json.

Car (discovercars.com, headless Chrome, PRG OTA location id 1620 – the SystemLocationId 1733 resolves to Kuopio!): 25 Aug 10:00 – 30 Aug 10:00, IL, age 35, EUR. 452 offers.
Chosen: Alamo Hyundai i30 Wagon (CWAR) automatic, offer page EUR 188.88 (search list 197.74), desk 07:00-22:00, booster EUR 90.75 each (2 = 181.50). Small brokers (NUCarrentals EUR 66, DiscoverCars choice, RENT PLUS) skipped as not well-known. Raw: car_discovercars_*.api.json, car_quotes.json, car_offer_alamo_i30.txt.

Routes: no OSRM calls needed – all legs reused from v10 (D1 = v10 D6 leg PRG->Nova with v10 D10 geometry reversed; D5 = v10 D10 leg Nova->PRG + v10 D2; D10 = v10 D6 leg Lipno->PRG, geometry points 0-26). car_km 561.6 (unchanged), routes_total 638.4 km / 614 min, fuel 607 km EUR 73 (0.12 EUR/km as before).

Weekdays: NTM closed Mondays -> zoo+NTM on Tue 24; Sun 22 Petřín (late start after late arrival); Mon 23 Aquapalace+DinoPark (weekday). Lipno: Thu 26 treetop, Fri 27 Krumlov, Sat 28 ferry/beach, Sun 29 easy day (Hopsárium open on Sundays by every source; Aquaworld used from 15:00 so both published hour versions fit). No Czech public holiday 21-30 Aug.
Not verified: ntm.cz / lipno.info not reachable from this environment (WebFetch DNS refused); facts from search snippets. Aquaworld 2027 hours and price unknown (estimate 1,000 CZK). No Aquaworld photo – the combined attraction keeps the Hopsárium photo.
