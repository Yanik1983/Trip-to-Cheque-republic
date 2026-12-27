#!/usr/bin/env python3
"""Czechia v12 structure: the Lipno stay Jedeme Lipno (A/C not in the room list) becomes Apartmán PŘÍRODNÍ in Slupečná
(A/C in the room, Booking.com 26 Dec 2026). Not beachfront, so the Lipno days are re-routed (OSRM, cached in osrm_cz/)
and the 'beach at the door' texts are rewritten. Reads the published v11 and writes base/trip-data-cz.json."""
import copy, json, os, subprocess

HERE = os.path.dirname(os.path.abspath(__file__))
D = json.loads(subprocess.check_output(["git", "-C", HERE, "show", "2ab846b:app/trip-data-cz.json"]).decode("utf8"))
V11 = copy.deepcopy(D)


def L(en, he):
    return {"en": en, "he": he}


def rep(o, old, new):
    for k, a, b in (("en", old[0], new[0]), ("he", old[1], new[1])):
        assert a in o[k], (k, a)
        o[k] = o[k].replace(a, b)


def gm(pts):
    o, d = pts[0], pts[-1]
    u = f"https://www.google.com/maps/dir/?api=1&origin={o['lat']},{o['lng']}&destination={d['lat']},{d['lng']}&travelmode=driving"
    if len(pts) > 2:
        u += "&waypoints=" + "%7C".join(f"{p['lat']}%2C{p['lng']}" for p in pts[1:-1])
    return u


def osrm(name):
    return json.load(open(os.path.join(HERE, "osrm_cz", name + ".json")))["routes"][0]


def geo(r):
    return [[round(c[0], 6), round(c[1], 6)] for c in r["geometry"]["coordinates"]]


def route(name, names_pts):
    r = osrm(name)
    assert len(r["legs"]) == len(names_pts) - 1, name
    legs = [{"from": names_pts[i][0], "to": names_pts[i + 1][0], "km": round(l["distance"] / 1000, 1), "min": round(l["duration"] / 60)}
            for i, l in enumerate(r["legs"])]
    pts = [{"name": n, "lat": la, "lng": ln} for n, la, ln in names_pts]
    return {"km": round(r["distance"] / 1000, 1), "minutes": round(r["duration"] / 60), "legs": legs, "points": pts,
            "geometry": {"type": "LineString", "coordinates": geo(r)}, "google_maps_url": gm(pts)}


PRI = ("PŘÍRODNÍ apartment, Slupečná", 48.649226, 14.218367)
days = {x["day"]: x for x in D["days"]}
pt = lambda dn, i: (lambda p: (p["name"], p["lat"], p["lng"]))(days[dn]["route"]["points"][i])

# ---- hotel
burl = ("https://www.booking.com/hotel/cz/apartman-prirodni-lipenska-louka-slupecna.html?checkin=2027-08-25&checkout=2027-08-30"
        "&no_rooms=1&group_adults=2&group_children=2&age=5&age=7&selected_currency=EUR")
h = copy.deepcopy(V11["hotels"][1])
assert h["id"] == "hotel_jedeme"
h.update(
    id="hotel_prirodni", gkey="hotel_prirodni", name="Apartmán PŘÍRODNÍ – Lipenská louka Slupečná",
    area=L("Slupečná, Lipno nad Vltavou (Slupečná 27; not on the beach – the Lipno beach, Hopsárium and Aquaworld are 2 km / 4 min by car or "
           "about 1.5 km on foot; the summer bobsled is a short walk and the Treetop Walkway 1.7 km)",
           "סלופצ'נה, ליפנו נאד ולטאבו (Slupečná 27; לא על החוף – החוף של ליפנו, ההופסריום והאקוואוורלד במרחק 2 ק״מ / 4 דק' ברכב או "
           "כ-1.5 ק״מ ברגל; מזחלת הקיץ במרחק הליכה קצרה ושביל צמרות העצים 1.7 ק״מ)"),
    total_eur=665.0, price_per_night_eur=133.0, booking_score=9.0, booking_reviews=21, booking_url=burl,
    room=L("Apartment with lake view, 44 m², for up to 5: two bedrooms and a living room, kitchenette, private entrance; outdoor play area, "
           "garden with barbecue and free parking. A cot costs €15. Free cancellation until 27 Jul 2027. Check-in 14:00–22:00, check-out "
           "06:00–10:00 – so the 06:30 departure on Mon 30 Aug fits; send your ETA. Only 21 reviews so far, so read the latest ones before "
           "booking. My pick to replace Jedeme Lipno (no A/C in its room list) – you have not chosen it yet.",
           "דירה עם נוף לאגם, 44 מ״ר, עד 5 אנשים: שני חדרי שינה וסלון, מטבחון, כניסה פרטית; מתקני משחק בחוץ, גינה עם מנגל וחניה חינם. "
           "עריסה ב-15 €. ביטול חינם עד 27.7.2027. צ'ק-אין 14:00–22:00, צ'ק-אאוט 06:00–10:00 – כך שהיציאה ב-06:30 ביום ב' 30 באוגוסט "
           "מסתדרת; לשלוח את שעת ההגעה. רק 21 ביקורות עד עכשיו, כדאי לקרוא את החדשות לפני ההזמנה. זו הבחירה שלי במקום Jedeme Lipno "
           "(בלי מיזוג ברשימת מתקני החדר) – עוד לא בחרתם בה."),
    ac=L("Air conditioning confirmed at room level (Booking room list, 26 Dec 2026: the apartment with lake view lists 'Air conditioning').",
         "מיזוג אוויר מאושר ברמת החדר (רשימת החדרים ב-Booking, 26.12.2026: בדירה עם הנוף לאגם מופיע 'מיזוג אוויר')."),
    alt=L("Checked 26–27 Dec 2026 for 25–30 Aug (free cancellation, A/C in the room, price for 2 adults + 2 children): Molo Lipno Apartment B201 "
          "(Lipno Home) at the Molo by the beach, one-bedroom 70 m² for up to 5 with a sauna €1,217.05 (Booking 9.7, 18 reviews). Molo Lipno "
          "apartment by Míra Hejda, one-bedroom 85 m² with lake view €1,240 (Booking 9.8, 17 reviews). Rejected: Jedeme Lipno (the v11 choice, "
          "now €615) and Apartmán Dara (€608) – A/C is not in their room lists; Molo Lipno Rezidence – only non-refundable rates.",
          "נבדק ב-26–27.12.2026 ל-25–30 באוגוסט (ביטול חינם, מיזוג בחדר, מחיר ל-2 מבוגרים + 2 ילדים): Molo Lipno Apartment B201 (Lipno Home) "
          "במולו ליד החוף, דירת חדר שינה 70 מ״ר עד 5 אנשים עם סאונה, 1,217.05 € (Booking 9.7, 18 ביקורות). Molo Lipno apartment by Míra "
          "Hejda, דירת חדר שינה 85 מ״ר עם נוף לאגם, 1,240 € (Booking 9.8, 17 ביקורות). נפסלו: Jedeme Lipno (הבחירה בגרסה 11, עכשיו 615 €) "
          "ו-Apartmán Dara (608 €) – מיזוג לא מופיע ברשימת מתקני החדר; Molo Lipno Rezidence – רק תעריפים בלי החזר."),
    google={"name": "Apartmán PŘÍRODNÍ – Lipenská louka Slupečná", "lat": PRI[1], "lng": PRI[2],
            "address": "Slupečná 27, 382 78 Lipno nad Vltavou, Czechia",
            "maps_url": "https://www.google.com/maps/search/?api=1&query=48.649226%2C14.218367",
            "nav_url": "https://www.google.com/maps/dir/?api=1&destination=48.649226,14.218367&travelmode=driving"},
    ratings=[{"source": "Booking.com", "score": 9.0, "out_of": 10, "reviews": 21, "url": burl}],
    photos=[])
D["hotels"][1] = h

# ---- routes from the new apartment
old_km = sum(days[n]["route"]["km"] for n in range(5, 11) if days[n].get("route"))
r5 = days[5]["route"]
zoo = r5["points"][3]
last = osrm("c5last")
cut = min(range(len(r5["geometry"]["coordinates"])),
          key=lambda i: (r5["geometry"]["coordinates"][i][0] - zoo["lng"]) ** 2 + (r5["geometry"]["coordinates"][i][1] - zoo["lat"]) ** 2)
r5["geometry"]["coordinates"] = r5["geometry"]["coordinates"][:cut + 1] + geo(last)[1:]
r5["legs"][3].update(to=PRI[0], km=round(last["distance"] / 1000, 1), min=round(last["duration"] / 60))
r5["points"][4] = {"name": PRI[0], "lat": PRI[1], "lng": PRI[2]}
r5["km"] = round(sum(l["km"] for l in r5["legs"]), 1)
r5["minutes"] = sum(l["min"] for l in r5["legs"])
r5["google_maps_url"] = gm(r5["points"])
assert V11["days"][4]["route"]["google_maps_url"] == gm(V11["days"][4]["route"]["points"])     # same link format as v11
days[6]["route"] = route("c6", [PRI, pt(6, 1), PRI])
days[7]["route"] = route("c7", [PRI, pt(7, 1), PRI])
days[8]["route"] = route("c8", [PRI, pt(8, 1), PRI])
days[9]["route"] = route("c9", [PRI, ("Hopsárium & Aquaworld Lipno", 48.640733, 14.223518), PRI])
days[9].pop("no_drive_key", None)
days[10]["route"] = route("c10", [PRI, pt(10, 1)])
for n in range(5, 10):
    days[n]["overnight"] = "hotel_prirodni"
new_km = sum(days[n]["route"]["km"] for n in range(5, 11))

# ---- texts
rep(days[5]["plan"][4], (
    "16:40 drive 1h08 to Lipno, self check-in at about 17:50 (the listed check-in ends at 18:00, so send your ETA) and a first walk to the lake "
    "(the beach is at the door). Total driving 3h20",
    "16:40 נסיעה של 1:08 שעות לליפנו, צ'ק-אין עצמי בסביבות 17:50 (הצ'ק-אין הרשום מסתיים ב-18:00, אז לשלוח את שעת ההגעה) והליכה ראשונה "
    "לאגם (החוף ממש ליד הדלת). סך הכול 3:20"), (
    "16:40 drive 1h09 to Lipno, check in at about 17:50 (check-in 14:00–22:00; send your ETA) and a first look at the lake from the apartment, "
    "or the beach in the centre (4 min by car). Total driving 3h21",
    "16:40 נסיעה של 1:09 שעות לליפנו, צ'ק-אין בסביבות 17:50 (צ'ק-אין 14:00–22:00; לשלוח את שעת ההגעה) ומבט ראשון על האגם מהדירה, "
    "או החוף במרכז (4 דק' ברכב). סך הכול 3:21"))
rep(days[6]["plan"][2], ("(open to 18:00), then the beach in front of the apartment until dinner.", "(פתוחה עד 18:00), ואז החוף מול הדירה עד ארוחת הערב."),
    ("(open to 18:00; a short walk from the apartment), then the Lipno beach (4 min by car) until dinner.",
     "(פתוחה עד 18:00; הליכה קצרה מהדירה), ואז החוף של ליפנו (4 דק' ברכב) עד ארוחת הערב."))
rep(days[7]["plan"][0], ("35-min drive.", "נסיעה של 35 דקות."), ("34-min drive.", "נסיעה של 34 דקות."))
rep(days[8]["plan"][0], ("20 min to Frymburk.", "20 דקות לפרימבורק."), ("10 min to Frymburk (about 20 back).", "10 דקות לפרימבורק (כ-20 בחזרה)."))
rep(days[8]["plan"][2], ("at the beach by the apartment", "בחוף ליד הדירה"), ("at the Lipno beach (4 min by car)", "בחוף של ליפנו (4 דק' ברכב)"))
rep(days[9]["title"], ("all on foot", "הכול ברגל"), ("4 min from the apartment", "4 דקות מהדירה"))
rep(days[9]["plan"][0], ("Hopsárium (500 m walk)", "הופסריום (500 מ' הליכה)"),
    ("Hopsárium (4 min by car, or 20–25 min on foot)", "הופסריום (4 דק' ברכב, או 20–25 דקות ברגל)"))
rep(days[9]["plan"][0], ("the beach in front of the apartment instead", "והחוף מול הדירה במקום"), ("the beach next to it instead", "והחוף שלידו במקום"))
rep(days[10]["plan"][1], ("(key drop agreed with the host;", "(השארת מפתח בתיאום עם המארח;"),
    ("(check-out from 06:00 is allowed – agree the key handover with the host;", "(צ'ק-אאוט מ-06:00 מותר – לתאם את מסירת המפתח עם המארח;"))
rep(days[10]["plan"][1], ("Drive 2h54", "נסיעה של 2:54"), ("Drive 2h55", "נסיעה של 2:55"))
A = D["attractions"]
rep(A["hopsarium"]["time"], ("(500 m from the apartment, on foot)", "(500 מ' מהדירה, ברגל)"),
    ("(2 km from the apartment: 4 min by car or about 20–25 min on foot)", "(2 ק״מ מהדירה: 4 דק' ברכב או כ-20–25 דקות ברגל)"))
rep(A["hopsarium"]["kids"], ("An easy day without the car, in one building 500 m from the apartment:", "יום קל בלי רכב, בבניין אחד 500 מ' מהדירה:"),
    ("An easy day close to the apartment (4 min by car), in one building:", "יום קל קרוב לדירה (4 דק' ברכב), בבניין אחד:"))
rep(A["zoo_ohrada"]["kids"], ("Then 1h08 on to Lipno and a self check-in.", "אחר כך 1:08 שעות לליפנו וצ'ק-אין עצמי."),
    ("Then 1h09 on to Lipno and the check-in.", "אחר כך 1:09 שעות לליפנו והצ'ק-אין."))
A["lipno_beach"]["kids"] = L("Grassy beach with a shallow entry in Lipno's centre, next to Hopsárium – 4 min by car from the apartment (about 1.5 km on foot).",
                             "חוף דשא עם כניסה רדודה במרכז ליפנו, ליד ההופסריום – 4 דק' ברכב מהדירה (כ-1.5 ק״מ ברגל).")
rep(D["trip"]["lede"], ("(a beachfront apartment,", "(דירה על החוף,"), ("(an apartment with a lake view,", "(דירה עם נוף לאגם,"))

# ---- totals: km, fuel (same km→litre and €/km ratios as v11)
D["routes_total"]["km"] = round(sum(x["route"]["km"] for x in D["days"] if x.get("route")), 1)
D["routes_total"]["minutes"] = sum(x["route"]["minutes"] for x in D["days"] if x.get("route"))
D["car_km"] = round(V11["car_km"] + new_km - old_km, 1)
B, B0 = D["budget"], V11["budget"]
fl0 = next(l for l in B0["lines"] if l["key"] == "fuel")
fuel_km = round(D["car_km"] * B0["fuel_km"] / V11["car_km"])
for l in B["lines"]:
    if l["key"] == "fuel":
        l["eur"] = round(fuel_km * fl0["eur"] / B0["fuel_km"])
        rep(l["label"], (str(B0["fuel_km"]), str(B0["fuel_km"])), (str(fuel_km), str(fuel_km)))
B["fuel_km"] = fuel_km

txt = json.dumps(D["days"][4:] + [D["trip"], D["attractions"], D["car"], D["driving_notes"], D["ui"]], ensure_ascii=False)
for bad in ("Jedeme", "beach is at the door", "in front of the apartment", "by the apartment", "500 m", "hotel_jedeme", "מול הדירה", "ליד הדירה"):
    assert bad not in txt, bad
json.dump(D, open(os.path.join(HERE, "base", "trip-data-cz.json"), "w"), ensure_ascii=False, indent=1)
print("cz v12 base written: car_km", V11["car_km"], "→", D["car_km"], "fuel_km", B0["fuel_km"], "→", fuel_km, "routes", D["routes_total"],
      [(n, days[n]["route"]["km"], days[n]["route"]["minutes"]) for n in range(5, 11)])
