# Poland v8 – two stays (11 Dec 2026)

Shape: Tue 17 evening landing (23:30) → taxi to the Kraków flat (nights 17–21) → Sat 21 taxi to KRK, car pick-up,
Rabkoland, Białka Tatrzańska (nights 21–26) → Thu 26 early drive to KRK, car return, LH 1363 11:10.

## Hotels
- PlayRoom Aparthotel (1496273): still no availability for 17–21 Aug (hotel_names_no_availability).
- Chosen city stay: Relaks Apartamenty (477871), Długa 12 (Kleparz, just north of the Old Town walls), Deluxe Two-Bedroom
  Apartment €678.57, room only, free cancellation until 11 Aug 2027, A/C listed, Booking 9.6 / 1,001.
  Why: the only Kazimierz/Old Town apartment where Booking's Q&A confirms 4 proper beds (a double in each bedroom);
  key safe for late arrivals. Habitat (2-bedroom, near Wawel) rejected: 4 flights of stairs, midnight check-in unclear.
- Relaks photos: no image files could be added (brief: edit only the data file). The hotel object points to
  img/pl/hotel_relaks-1.jpg / -2.jpg, which do not exist yet, so the page shows the empty-photo placeholder instead of
  PlayRoom. To fill them, download the two Booking photo_urls saved in hotels.jsonl. The Google rating was not added
  (Google not reachable); google_note says so.
- Base: Góralski Resort Pool & SPA, One-Bedroom Apartment €1,016.61 for 21–26 Aug (cheapest "Apartment" €959.64,
  2-bedroom €1,552.86); free cancellation only until 21 Jun 2027.

## Car (DiscoverCars, KRK location 4146, Sat 21 09:30 – Thu 26 08:30, IL resident, 35, EUR)
- Alamo Toyota Corolla STW (CWAR) €187.07, in terminal, desk 07:00–23:30, free cancellation, full-to-full,
  deposit €800, excess €1,300. Booster (extra-5) €35.98 each → €71.96 (assumed per rental, as DiscoverCars shows).
- Same car at Enterprise €212.34. Cheaper WheeGo / Flex To Go / GreenMotion offers skipped (small firms / shuttle).

## Routes (OSRM, 11 Dec 2026)
- New: KRK→flat 15.6 km/20 min; flat→zoo→flat→Wawel; flat→Wieliczka→flat; flat→Energylandia→flat; Białka→KRK 145.5/112.
- Day 5 flat→KRK: OSRM chose a 52 km motorway loop in that direction, so the reversed Day 1 route (15.6 km) is used.
- Mountain days reuse the v7 routes; KRK→Rabkoland→Białka reuses the v7 Day 2 legs.

## Days / weekdays
- Kraków: Wed 18 zoo (morning; ticket office may close 16:00) + Wawel dragon (by 16:15) + boat;
  Thu 19 Wieliczka + Planty playground + Main Square; Fri 20 Energylandia (summer daily).
- Garden of Experiments no longer fits as a pair with the zoo → optional swap for the boat on Wed.
- Sun 22 easy day (no car): resort pool + Terma Bania; Kotelnica summer chairlift optional (hours/prices not found).
  render.py shows ui.no_drive_city for a car-less day ≥ 6, so that text was made neutral ("No car today: walking,
  taxi or public transport.") and Day 6 uses no_drive_key "no_drive_base" (honoured by the render.py change another session has in the working tree).
- Mon 23 Gubałówka + Mini Zoo; Tue 24 rafts; Wed 25 Niedzica + pool + packing; Thu 26 leave 06:15.
- Sun 22 Aug is not a Polish trading Sunday → shop on Saturday (in the Day 5 text).
- Blocked: rabkoland.pl and bialkatatrzanska.pl (not in the allowed network); hours from search snippets only.

## Budget
flights 2040, bags 320, car 220→187.07, seats 64→71.96, transfers 170→210, fuel 47, parking 30,
hotels 1537.57→1695.18, att 816→803 (3,508 PLN) – total 5,244.57 → 5,404.21.
