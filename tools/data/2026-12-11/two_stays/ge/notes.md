# Georgia v6 – two stays (11 Dec 2026)

Input: app/trip-data-ge.json v5. Output: the same file as v6 (built with scratchpad/two-stays/ge_v6.py).

## Stays (Booking.com MCP, 2 adults + children 5 and 7, EUR, free cancellation, user_country_code il)
- Ramada by Wyndham Tbilisi Old City (7671953), 15→19 Aug, 4 nights: family room king + 2 twin beds (45 m², A/C in the room list),
  free cancellation until 13 Aug 2027, room only, €749.29 (block 767195302_334282067_3_2_0 – the "_3_" occupancy block the
  search price uses for this group, as for Steel Tower). The search headline €638.01 is the "1 King + 1 Twin" room: not 4 beds.
  Booking 8.4 / 2,083.
- Steel Tower Borjomi (15479512), 19→23 Aug, 4 nights: quadruple room (king + 2 sofa beds, 29 m², A/C), breakfast included,
  free cancellation until 19 Aug 14:00 UTC, €683.95 (= search price). Booking 9.7 / 604. 19→24 Aug (keeping the room on the
  departure day) €854.93 = +€170.98.
- Alternatives re-priced (see hotels.jsonl).

## Car (DiscoverCars, car_quotes.json)
- Search A airport→airport: cheapest well-known suitable Avis Toyota RAV4 €241.27 (24 h desk; no child seats online).
- Search B Freedom Square→TBS (one-way): Carwiz Toyota RAV4 or similar €288.55, full coverage €80.28, booster €25.02 each,
  desk 08:00–23:00 both ends. CHOSEN: town pick-up keeps Day 5 at 2h30 driving (airport start = 2h50) and saves the taxi.
  The detail page does not print the drop-off place: check the voucher says TBS.
- 5 rental days because the return (21:30–22:00) is after the 09:30 pick-up time.

## Routes (OSRM demo server, osrm_day5.json, osrm_day9.json)
- Day 5: Ramada → Freedom Sq 2.6 km/4 min (taxi), → Uplistsikhe 87.2/73, → Steel Tower 82.0/77 (car 2h30).
- Day 9: Steel Tower → TBS 174.3 km/156 min. Departure 18:30 (≈3 h with traffic + break) → car return ~21:30 (Carwiz until
  23:00) → check-in by 22:20 for 00:20.
- Days 6–8 reuse v5 Days 3–5 routes unchanged. car_km 432.6, fuel_km 467 (same ×1.08 allowance), fuel €39 (same €/km).

## Flights
- Return Israir 6H 898 TBS 00:20 → TLV 02:00 (24 Aug), €957 Google Flights 19 Nov 2026, not re-checked: israir.co.il
  redirects to israir.queue-it.net, which the network proxy refuses (one attempt). Aegean 04:35 kept as option, fit=false.

## Weekday / hours checks
- Tbilisi days re-ordered for the 00:15 arrival: Mon 16 zoo (daily 11–19) + Gino (daily 12–22, Madloba/official site),
  Tue 17 Lisi + Mushtaidi (+ Rike Park), Wed 18 Vake/Turtle + Mtatsminda (open daily; no Monday closure found).
- Borjomi-Kharagauli visitor centre: APA page 09:00–18:00 Mon–Fri, 09:00–16:00 Sat–Sun → Sun 22 09:30 OK.
- Rabati museum closed Mon only → Sun OK. Uplistsikhe "closed Monday" in some sources → Thu OK.
- Bakuriani on Sat 21 and pools on Sun 22: weekend crowds noted in the texts. No Georgian public holiday 15–24 Aug
  (Mariamoba is 28 Aug).
