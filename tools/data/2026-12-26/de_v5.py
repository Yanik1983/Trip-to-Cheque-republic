#!/usr/bin/env python3
"""Black Forest v5 structure: the Schluchsee base (Schönhier: a fan, no A/C) becomes Zum Rebberg in Freiburg-Waltershofen
(A/C in the room), with the Badeparadies water world as a planned day ("Freiburg + water park", the owner's choice).
Reads the published v4 and writes base/trip-data-de.json; update.py then sets flights, prices, version and notes.
Routes: OSRM (router.project-osrm.org), cached in osrm_de/ by osrm_get.py."""
import copy, json, os, subprocess

HERE = os.path.dirname(os.path.abspath(__file__))
D = json.loads(subprocess.check_output(["git", "-C", HERE, "show", "2ab846b:app/trip-data-de.json"]).decode("utf8"))
V4 = copy.deepcopy(D)


def L(en, he):
    return {"en": en, "he": he}


def rep(o, old, new):
    """Replace text in an {en, he} pair; old/new are (en, he) and must be present."""
    for k, a, b in (("en", old[0], new[0]), ("he", old[1], new[1])):
        assert a in o[k], (k, a)
        o[k] = o[k].replace(a, b)


def gm(pts):
    o, d = pts[0], pts[-1]
    u = f"https://www.google.com/maps/dir/?api=1&origin={o['lat']},{o['lng']}&destination={d['lat']},{d['lng']}&travelmode=driving"
    if len(pts) > 2:
        u += "&waypoints=" + "%7C".join(f"{p['lat']}%2C{p['lng']}" for p in pts[1:-1])
    return u


def route(name, names_pts):
    r = json.load(open(os.path.join(HERE, "osrm_de", name + ".json")))["routes"][0]
    assert len(r["legs"]) == len(names_pts) - 1, name
    legs = [{"from": names_pts[i][0], "to": names_pts[i + 1][0], "km": round(l["distance"] / 1000, 1), "min": round(l["duration"] / 60)}
            for i, l in enumerate(r["legs"])]
    pts = [{"name": n, "lat": la, "lng": ln} for n, la, ln in names_pts]
    return {"km": round(r["distance"] / 1000, 1), "minutes": round(r["duration"] / 60), "legs": legs, "points": pts,
            "geometry": {"type": "LineString", "coordinates": [[round(c[0], 6), round(c[1], 6)] for c in r["geometry"]["coordinates"]]},
            "google_maps_url": gm(pts)}


ZRH = ("Zurich Airport (ZRH) – car", 47.4502, 8.5622)
REB = ("Zum Rebberg apartment, Freiburg-Waltershofen", 48.02667, 7.7172)
MUN = ("Mundenhof animal park", 48.0164472, 7.7780524)
BAD = ("Badeparadies Schwarzwald, Titisee", 47.906964, 8.159151)
TIT = ("Titisee boat pier", 47.8986741, 8.1539724)
STW = ("Steinwasen-Park", 47.899763, 7.922365)
TOD = ("Todtnau waterfall car park", 47.8440161, 7.9390748)
HAS = ("Hasenhorn Coaster, Todtnau", 47.8288434, 7.9490315)
TRI = ("Triberg waterfalls", 48.1283833, 8.2301745)
EBL = ("Eble Uhren-Park (giant cuckoo clock)", 48.1475498, 8.2410928)
VOG = ("Vogtsbauernhof, Gutach", 48.2702497, 8.2009171)
RUS = (V4["days"][5]["route"]["points"][-1]["name"], 48.267369, 7.730772)
FRE = ("Freiburg old town (Münsterplatz)", 47.9955824, 7.8527895)
SCH = ("Schauinsland gondola valley station, Horben", 47.9393, 7.8724)

# ---- hotel: Zum Rebberg replaces Schönhier (Booking.com, 26 Dec 2026; price row in hotel_matrix_de.jsonl)
burl = ("https://www.booking.com/hotel/de/zum-rebberg-ferienwohnungen.html?checkin=2027-08-15&checkout=2027-08-20"
        "&no_rooms=1&group_adults=2&group_children=2&age=5&age=7&selected_currency=EUR")
h = copy.deepcopy(V4["hotels"][0])
h.update(
    id="hotel_freiburg", gkey="hotel_freiburg", name="Zum Rebberg Ferienwohnungen",
    area=L("Freiburg-Waltershofen, Zum Rebberg 1 (a quiet wine village on the western edge of Freiburg: 14 km / 22 min to the old town, "
           "10 km to the Mundenhof animal park, 45 km / 57 min to Lake Titisee; 150 km / 1h53 from Zurich Airport)",
           "פרייבורג-ולטרסהופן, Zum Rebberg 1 (כפר יין שקט בקצה המערבי של פרייבורג: 14 ק״מ / 22 דק' לעיר העתיקה, "
           "10 ק״מ לפארק החיות מונדנהוף, 45 ק״מ / 57 דק' לאגם טיטיזה; 150 ק״מ / 1:53 משדה התעופה של ציריך)"),
    total_eur=828.42, price_per_night_eur=165.68, booking_score=9.4, booking_reviews=89, booking_url=burl,
    room=L("Two-bedroom deluxe apartment with garden view, 55 m², for up to 4: fully equipped kitchen (dishwasher, oven), patio, garden and "
           "barbecue, free private parking; cots and a high chair. Free cancellation until 15 Jul 2027 (the price includes the €59 cleaning fee). "
           "Check-in 17:00–22:00, check-out by 10:00. LATE ARRIVAL: with the evening landing you arrive at about 21:45, just inside the 22:00 "
           "limit, and the host asks to be told your arrival time in advance – send the flight number and ETA right after booking and agree in "
           "writing what happens if the flight is late (key box or a later handover).",
           "דירת דלוקס עם שני חדרי שינה ונוף לגינה, 55 מ״ר, עד 4 אנשים: מטבח מאובזר (מדיח, תנור), פטיו, גינה ומנגל, חניה פרטית חינם; "
           "עריסה וכיסא תינוק. ביטול חינם עד 15.7.2027 (המחיר כולל דמי ניקיון של 59 €). צ'ק-אין 17:00–22:00, צ'ק-אאוט עד 10:00. "
           "הגעה מאוחרת: עם נחיתת הערב מגיעים בסביבות 21:45, ממש לפני הגבול של 22:00, והמארח מבקש לדעת מראש את שעת ההגעה – "
           "לשלוח את מספר הטיסה ושעת ההגעה מיד אחרי ההזמנה ולסכם בכתב מה קורה אם הטיסה מתעכבת (כספת מפתחות או מסירה מאוחרת)."),
    ac=L("Air conditioning confirmed at room level (Booking room list, 26 Dec 2026: the two-bedroom apartment lists 'Air conditioning').",
         "מיזוג אוויר מאושר ברמת החדר (רשימת החדרים ב-Booking, 26.12.2026: בדירת שני חדרי השינה מופיע 'מיזוג אוויר')."),
    alt=L("Checked 26–27 Dec 2026 for 15–20 Aug (free cancellation, A/C in the room, price for 2 adults + 2 children): B&B Hotel Freiburg-Süd "
          "family room 19 m² €597.24 (Booking 8.0, 685 reviews; a hotel room, no kitchen). Aparthotel Adagio Access Freiburg family studio "
          "27 m² with kitchenette €972.90 (Booking 7.9, 4,379 reviews). Hotel Zum Schiff family room 26 m² €1,045 (Booking 8.4, 5,124 reviews). "
          "Rejected: Das Waldhotel at the Notschrei pass – its family rooms have no A/C (only a suite for 2 does); Schönhier in Schluchsee "
          "(the v4 choice) – a fan, not air conditioning.",
          "נבדק ב-26–27.12.2026 ל-15–20 באוגוסט (ביטול חינם, מיזוג בחדר, מחיר ל-2 מבוגרים + 2 ילדים): B&B Hotel Freiburg-Süd, חדר משפחה "
          "19 מ״ר, 597.24 € (Booking 8.0, 685 ביקורות; חדר מלון בלי מטבח). Aparthotel Adagio Access Freiburg, סטודיו משפחתי 27 מ״ר עם "
          "מטבחון, 972.90 € (Booking 7.9, 4,379 ביקורות). Hotel Zum Schiff, חדר משפחה 26 מ״ר, 1,045 € (Booking 8.4, 5,124 ביקורות). "
          "נפסלו: Das Waldhotel במעבר נוטשריי – בחדרי המשפחה אין מיזוג (רק בסוויטה לזוג); Schönhier בשלוכזה (הבחירה בגרסה 4) – "
          "מאוורר ולא מיזוג."),
    google={"name": "Zum Rebberg Ferienwohnungen", "lat": 48.02667, "lng": 7.7172,
            "address": "Zum Rebberg 1, 79112 Freiburg im Breisgau, Germany",
            "maps_url": "https://www.google.com/maps/search/?api=1&query=Zum%20Rebberg%20Ferienwohnungen%2C%20Zum%20Rebberg%201%2C%20Freiburg",
            "nav_url": "https://www.google.com/maps/dir/?api=1&destination=48.02667,7.7172&travelmode=driving"},
    ratings=[{"source": "Booking.com", "score": 9.4, "out_of": 10, "reviews": 89, "url": burl}],
    photos=[])
D["hotels"][0] = h

# ---- attractions
A = D["attractions"]
for k in ("schluchsee_lido", "schluchsee_boat"):
    del A[k]
b = A["badeparadies"]
b["optional"] = False
rep(b["name"], (" (rainy-day option)", " (אופציה ליום גשום)"), ("", ""))
rep(b["hours"], ("As the rain option on a weekday (Mon 16 – Thu 19 Aug) the kids can use the Galaxy only.",
                 "כאופציה ליום גשום באמצע השבוע (ב' 16 – ה' 19 באוגוסט) הילדים יכולים להיכנס רק ל-Galaxy."),
    ("Planned on Tue 17 Aug, a weekday, so the kids can use the Galaxy only.",
     "מתוכנן ליום ג' 17 באוגוסט, יום חול, ולכן הילדים יכולים להיכנס רק ל-Galaxy."))
rep(b["kids"], ("; 18 min from the apartment. Rain option for a weekday at the Schluchsee base (Mon 16 – Thu 19 Aug; Galaxy only on a weekday); "
                "on the weekend (Sat 21 / Sun 22 Aug) families may also use the palm lagoon, but then it is a long drive from Rust and Rulantica "
                "is the better rain plan.",
                "; 18 דקות מהדירה. אופציה ליום גשום באמצע השבוע בבסיס שלוכזה (ב' 16 – ה' 19 באוגוסט; ביום חול רק Galaxy); בסוף השבוע "
                "(ש' 21 / א' 22 באוגוסט) משפחות יכולות להיכנס גם ללגונת הדקלים, אבל אז זו נסיעה ארוכה מרוסט ורולנטיקה היא תוכנית הגשם הטובה יותר."),
    ("; 48 min from the apartment. Planned for the morning of Tue 17 Aug (Galaxy only on a weekday); on a rainy day it swaps easily with "
     "Steinwasen or Todtnau.",
     "; 48 דקות מהדירה. מתוכנן לבוקר יום ג' 17 באוגוסט (ביום חול רק Galaxy); ביום גשום קל להחליף אותו עם שטיינוואזן או טודטנאו."))
rep(A["mundenhof"]["hours"], ("On Saturday 21 Aug the car park fills in the afternoon – go straight after lunch.",
                              "בשבת 21 באוגוסט החניון מתמלא אחר הצהריים – להגיע מיד אחרי ארוחת הצהריים."),
    ("Planned for Mon 16 Aug, a quiet weekday.", "מתוכנן ליום ב' 16 באוגוסט, יום חול שקט."))
s = A["schauinsland"]
s["optional"] = False
rep(s["name"], (" (optional, add to the Steinwasen day)", " (אופציונלי, בתוספת ליום שטיינוואזן)"), ("", ""))
rep(s["hours"], ("The top station is 6 km / 19 min from Steinwasen-Park.", "התחנה העליונה במרחק 6 ק״מ / 19 דק' משטיינוואזן."),
    ("The valley station in Horben is 8 km / 16 min from Freiburg's old town.", "תחנת העמק בהורבן במרחק 8 ק״מ / 16 דק' מהעיר העתיקה של פרייבורג."))
rep(s["kids"], ("Driving adds about 35 min to Day 4, so only if the kids still have energy after Steinwasen.",
                "הנסיעה מוסיפה כ-35 דקות ליום 4, לכן רק אם לילדים נשאר כוח אחרי שטיינוואזן."),
    ("Planned for Sat 21 Aug, after the old town.", "מתוכנן לשבת 21 באוגוסט, אחרי העיר העתיקה."))
f = A["feldbergbahn"]
f["optional"] = True
rep(f["name"], (" (1,493 m)", " (1,493 מ')"), (", 1,493 m (optional)", ", 1,493 מ' (אופציונלי)"))
f["kids"]["en"] += " Optional on Day 5, 12 km / 14 min from the Hasenhorn."
f["kids"]["he"] += " אופציונלי ביום 5, 12 ק״מ / 14 דק' מהזנהורן."

# ---- days 1-7 (days 8-10 keep their plan; day 10 gets the new return times)
old = {x["day"]: x for x in V4["days"]}


def day(n, ten, the, trail, night, plan, atts, rt):
    x = copy.deepcopy(old[n])
    x.update(title=L(ten, the), trail=trail, overnight=night, plan=plan, attractions=atts, route=rt)
    return x


HF = "hotel_freiburg"
r1 = route("d1", [ZRH, REB])
days = [
    day(1, "Flight to Zurich, car pick-up, evening drive to Freiburg", "טיסה לציריך, איסוף רכב ונסיעת ערב לפרייבורג", "green", HF, [
        old[1]["plan"][0],  # flight line, rewritten by update.py
        L("Pick up the car at the ZRH car rental centre at about 19:45 (allow 45 min after landing; the desks are open until about 23:30 per the "
          "earlier check – re-verify and book with the flight number) with 2 boosters. Check the Swiss vignette is on the car and that the contract "
          "allows Germany. Sunday tip: German shops are closed all day, so buy breakfast and snacks at the airport shops before leaving (opening "
          "hours not verified); the first proper grocery shop is on Monday. Same price, earlier: Iberia IB 1874 + IB 629 lands at 14:00 (26 Dec "
          "check) – you would reach the apartment at about 17:00, when check-in opens, and drive in daylight; worth considering when you book.",
          "איסוף הרכב במרכז השכרת הרכב בשדה ציריך בסביבות 19:45 (להקצות 45 דקות אחרי הנחיתה; הדלפקים פתוחים עד כ-23:30 לפי הבדיקה הקודמת – "
          "לאמת שוב ולהזמין עם מספר הטיסה) עם 2 בוסטרים. לוודא שהוינייטה השווייצרית על הרכב ושהחוזה מתיר נסיעה לגרמניה. טיפ ליום ראשון: "
          "החנויות בגרמניה סגורות כל היום, אז לקנות ארוחת בוקר וחטיפים בחנויות השדה לפני היציאה (שעות הפתיחה לא אומתו); הקנייה הגדולה "
          "הראשונה ביום שני. באותו מחיר ומוקדם יותר: איבריה IB 1874 + IB 629 נוחתת ב-14:00 (בדיקה מ-26.12) – מגיעים לדירה בסביבות 17:00, "
          "כשהצ'ק-אין נפתח, ונוסעים באור יום; כדאי לשקול בזמן ההזמנה."),
        L("Drive 150 km / 1h53 (allow about 2 hours at night): Swiss A1 and A3 to Rheinfelden, into Germany there, then the A98 and A5 north to "
          "Freiburg and the last minutes to Waltershofen. Arrive about 21:45 – Zum Rebberg's check-in runs 17:00–22:00 and the host asks for your "
          "arrival time in advance: send the flight number and ETA right after booking and agree in writing what happens if the flight is late. "
          "The kids sleep in the car.",
          "נסיעה של 150 ק״מ / 1:53 (בלילה כשעתיים): A1 ו-A3 בשווייץ עד ריינפלדן, כניסה לגרמניה שם, ואז A98 ו-A5 צפונה לפרייבורג והדקות "
          "האחרונות לוולטרסהופן. מגיעים בסביבות 21:45 – הצ'ק-אין ב-Zum Rebberg בין 17:00 ל-22:00 והמארח מבקש לדעת מראש את שעת ההגעה: "
          "לשלוח את מספר הטיסה ושעת ההגעה מיד אחרי ההזמנה ולסכם בכתב מה קורה אם הטיסה מתעכבת. הילדים ישנים ברכב.")],
        [], r1),
    day(2, "Slow start: groceries and the Mundenhof animal park", "בוקר רגוע: קניות ופארק החיות מונדנהוף", "blue", HF, [
        L("Sleep in after the late arrival; breakfast from the airport shopping. Shops were closed on Sunday, so do the first grocery shop today "
          "(Mon 16) at a supermarket on the way (opening hours not verified).",
          "שינה ארוכה אחרי ההגעה המאוחרת; ארוחת בוקר מהקניות בשדה. החנויות היו סגורות ביום ראשון, אז הקנייה הגדולה הראשונה היום (ב' 16) "
          "בסופרמרקט בדרך (שעות הפתיחה לא אומתו)."),
        L("The Mundenhof animal park (10 km / 19 min, free, open all day): bison, camels, the monkey and meerkat house, playgrounds and the kiosk – "
          "calm on a Monday. Afternoon rest and the garden at the apartment. Total driving 40 min.",
          "פארק החיות מונדנהוף (10 ק״מ / 19 דק', חינם, פתוח כל היום): ביזונים, גמלים, בית הקופים והמירקטים, מגרשי משחקים והקיוסק – רגוע "
          "ביום שני. אחר הצהריים מנוחה וגינה בדירה. סך הכול 40 דקות נסיעה.")],
        ["mundenhof"], route("d2", [REB, MUN, REB])),
    day(3, "Badeparadies water world and a Titisee boat", "עולם המים באדפרדיז ושיט בטיטיזה", "blue", HF, [
        L("Drive 42 km / 48 min to Badeparadies Schwarzwald in Titisee (daily 9:00–22:00) for the morning: on a weekday the children can use only "
          "the Galaxy slide world (23 slides, wave pool and kids' area).",
          "נסיעה של 42 ק״מ / 48 דק' לבאדפרדיז שוורצוואלד בטיטיזה (מדי יום 9:00–22:00) לשעות הבוקר: ביום חול הילדים יכולים להיכנס רק לעולם "
          "המגלשות Galaxy (23 מגלשות, בריכת גלים ואזור ילדים)."),
        L("Late lunch, then 3 km / 10 min to the Titisee pier: the 25-minute boat round trip, the promenade and an ice cream. Back to Freiburg "
          "(57 min). Total driving 1h54.",
          "ארוחת צהריים מאוחרת, ואז 3 ק״מ / 10 דק' למזח בטיטיזה: שיט סיבוב של 25 דקות, הטיילת וגלידה. חזרה לפרייבורג (57 דק'). סך הכול "
          "1:54 שעות נסיעה.")],
        ["badeparadies", "titisee"], route("d3", [REB, BAD, TIT, REB])),
    day(4, "Steinwasen-Park: animals, suspension bridge and rides", "פארק שטיינוואזן: חיות, גשר תלוי ומתקנים", "blue", HF, [
        L("Drive 30 km / 36 min to Steinwasen-Park near Oberried (open daily) for the 10:00 opening – a Wednesday is calmer than a weekend.",
          "נסיעה של 30 ק״מ / 36 דק' לפארק שטיינוואזן ליד אוברריד (פתוח מדי יום) לפתיחה ב-10:00 – יום רביעי רגוע יותר מסוף שבוע."),
        L("4–5 hours: the mountain animals, the 218 m suspension bridge, the toboggan and the family rides; lunch in the park. Back to the "
          "apartment (37 min). Total driving 1h14.",
          "4–5 שעות: חיות ההרים, הגשר התלוי באורך 218 מ', מגלשת המזחלות והמתקנים המשפחתיים; ארוחת צהריים בפארק. חזרה לדירה (37 דק'). "
          "סך הכול 1:14 שעות נסיעה.")],
        ["steinwasen"], route("d4", [REB, STW, REB])),
    day(5, "Todtnau waterfall and the Hasenhorn coaster (Feldberg optional)", "מפל טודטנאו ומגלשת ההרים בהזנהורן (פלדברג אופציונלי)", "blue", HF, [
        L("Drive 40 km / 46 min to the Todtnau waterfall car park; the 15-minute easy path to the main fall and back.",
          "נסיעה של 40 ק״מ / 46 דק' לחניון מפל טודטנאו; שביל קל של 15 דקות עד המפל הראשי וחזרה."),
        L("6.6 km / 11 min to the Hasenhorn Coaster (daily 10:00–16:30): chairlift up and 2.9 km down – each child rides with a parent; a "
          "Thursday has shorter queues than a weekend.",
          "6.6 ק״מ / 11 דק' למגלשת ההרים בהזנהורן (מדי יום 10:00–16:30): רכבל כיסאות למעלה ו-2.9 ק״מ למטה – כל ילד עם הורה; ביום חמישי "
          "התורים קצרים יותר מבסוף השבוע."),
        L("Optional: the Feldbergbahn gondola (12 km / 14 min further) for the view – then the day's driving is 2h11 instead of 1h47. Back to "
          "the apartment (50 min). Pack tonight.",
          "אופציונלי: רכבל פלדברג (עוד 12 ק״מ / 14 דק') לנוף – ואז הנסיעה היומית 2:11 במקום 1:47. חזרה לדירה (50 דק'). לארוז בערב.")],
        ["todtnau_falls", "hasenhorn", "feldbergbahn"], route("d5", [REB, TOD, HAS, REB])),
    day(6, old[6]["title"]["en"], old[6]["title"]["he"], "yellow", "hotel_rust", [
        L("Check out by 10:00 and drive 68.5 km / 1h10 to Triberg: the lower part of the waterfalls and the squirrels (1 h).",
          "צ'ק-אאוט עד 10:00 ונסיעה של 68.5 ק״מ / 1:10 לטריברג: החלק התחתון של המפלים והסנאים (שעה)."),
        L("3 km / 7 min to the Eble Uhren-Park giant cuckoo clock (arrive on the hour or half hour), then 15 km / 18 min to Gutach: the "
          "Vogtsbauernhof open-air museum (children's workshops run in the school holidays) and the summer toboggan next door.",
          "3 ק״מ / 7 דק' לשעון הקוקייה הענק באאבלה אוהרן-פארק (להגיע בשעה עגולה או בחצי שעה), ואז 15 ק״מ / 18 דק' לגוטאך: מוזיאון "
          "החוות הפתוח פוגטסבאוארנהוף (סדנאות לילדים בחופשת בית הספר) ומגלשת הקיץ הסמוכה."),
        L("71 km / 59 min to Rust; check-in from 16:00 (self check-in); supermarket in Rust or Ringsheim. Total driving 2h34 – the longest day. "
          "Optional: Rulantica evening ticket (17:00–22:00) if the kids still have energy.",
          "71 ק״מ / 59 דק' לרוסט; צ'ק-אין מ-16:00 (צ'ק-אין עצמי); סופרמרקט ברוסט או ברינגסהיים. סך הכול 2:34 שעות נסיעה – היום הארוך "
          "ביותר. אופציונלי: כרטיס ערב לרולנטיקה (17:00–22:00) אם לילדים נשאר כוח.")],
        old[6]["attractions"], route("d6", [REB, TRI, EBL, VOG, RUS])),
    day(7, "Freiburg: the Bächle, the Saturday cathedral market and the Schauinsland gondola",
        "פרייבורג: תעלות הבֶּכְלֶה, שוק השבת ליד הקתדרלה ורכבל שאואינסלנד", "blue", "hotel_rust", [
        L("Drive 30 min to Freiburg by 10:00 (park in a central garage – Saturday is busy); the Bächle with a little wooden boat, the Münstermarkt "
          "(Sat 7:30–14:00) and a 'Lange Rote' sausage; organ music in the cathedral at 11:30 on many Saturdays.",
          "נסיעה של 30 דק' לפרייבורג עד 10:00 (חניון מרכזי – בשבת עמוס); תעלות הבֶּכְלֶה עם סירת עץ קטנה, שוק המינסטר (שבת 7:30–14:00) "
          "ונקניקיית 'לנגה רוטה'; מוזיקת עוגב בקתדרלה ב-11:30 בהרבה שבתות."),
        L("After lunch, 8 km / 16 min to the Schauinsland gondola valley station in Horben: 20 minutes up, the lookout tower and the meadows on "
          "top. Back to Rust (45 min). Total driving 1h31. Shops are open until about 20:00 – stock up for Sunday.",
          "אחרי ארוחת הצהריים, 8 ק״מ / 16 דק' לתחנת העמק של רכבל שאואינסלנד בהורבן: 20 דקות עלייה, מגדל התצפית והאחו למעלה. חזרה לרוסט "
          "(45 דק'). סך הכול 1:31 שעות נסיעה. החנויות פתוחות עד כ-20:00 – להצטייד ליום ראשון.")],
        ["freiburg_old", "schauinsland"], route("d7", [RUS, FRE, SCH, RUS])),
] + [copy.deepcopy(old[n]) for n in (8, 9, 10)]
D["days"] = days
r1["points"][0]["name"] = r1["legs"][0]["from"] = ZRH[0]

# day 10: the new return (Lufthansa LH 1187 + LH 694, 11:20 from ZRH) needs an earlier start
rep(days[8]["plan"][2], ("07:30", "07:30"), ("06:45", "06:45"))
days[9]["plan"][1] = L(
    "Leave Rust at about 06:45 (07:00 at the latest – allow for Tuesday-morning traffic around Basel and Zurich): self check-out with the key "
    "left as agreed (official check-out is by 10:00). Drive 182 km / 2h00: A5 and A98 to Rheinfelden, into Switzerland, Swiss A3/A1/A11 to "
    "Zurich Airport.",
    "יוצאים מרוסט בסביבות 06:45 (לכל המאוחר 07:00 – לתנועת בוקר של יום שלישי סביב בזל וציריך): צ'ק-אאוט עצמי והשארת המפתח כפי שסוכם "
    "(הצ'ק-אאוט הרשמי עד 10:00). נסיעה של 182 ק״מ / 2:00: A5 ו-A98 עד ריינפלדן, כניסה לשווייץ, ואז A3/A1/A11 לשדה התעופה של ציריך.")
days[9]["plan"][2] = L(
    "Return the car at the rental centre and be at the terminal by about 09:15 (allow 15–20 min for the car), then check in. For a relaxed "
    "morning: Lufthansa LH 1191 + LH 690 at 14:35 (lands 23:15) cost the same on 26 Dec (€1,087) – then leave Rust at about 10:00.",
    "החזרת הרכב במרכז ההשכרה והגעה לטרמינל עד כ-09:15 (להקצות 15–20 דקות לרכב), ואז צ'ק-אין. לבוקר רגוע: לופטהנזה LH 1191 + LH 690 "
    "ב-14:35 (נחיתה ב-23:15) עלתה אותו דבר ב-26.12 (1,087 €) – ואז יוצאים מרוסט בסביבות 10:00.")

# ---- texts around the trip
D["trip"]["title"] = L("Black Forest Family Trip: Freiburg, Titisee, Todtnau, Triberg & Europa-Park",
                       "טיול משפחתי ביער השחור: פרייבורג, טיטיזה, טודטנאו, טריברג ואירופה-פארק")
D["trip"]["lede"] = L(
    "Sun 15 – Tue 24 August 2027 · 10 days / 9 nights · 2 adults + 2 children (5 & 7) · from Tel Aviv. Fly to Zurich (evening landing), pick up "
    "a car and cross straight into Germany (the only border crossing is the airport drive): 5 nights in an air-conditioned two-bedroom apartment "
    "with a garden on the edge of Freiburg (the Mundenhof animal park, the Badeparadies water world and a Titisee boat, Steinwasen-Park, Todtnau "
    "waterfall and the Hasenhorn coaster), then 4 nights in an air-conditioned apartment in Rust, a 10-minute walk from Europa-Park (Freiburg's "
    "Bächle and the Schauinsland gondola, Rulantica water world, and Europa-Park on a Monday), with Triberg's waterfalls and the Black Forest "
    "farm museum on the way.",
    "ראשון 15 – שלישי 24 באוגוסט 2027 · 10 ימים / 9 לילות · 2 מבוגרים + 2 ילדים (5 ו-7) · מתל אביב. טסים לציריך (נחיתה בערב), אוספים רכב "
    "ועוברים ישר לגרמניה (מעבר הגבול היחיד הוא הנסיעה מהשדה ואליו): 5 לילות בדירה ממוזגת עם שני חדרי שינה וגינה בקצה פרייבורג (פארק החיות "
    "מונדנהוף, עולם המים באדפרדיז ושיט בטיטיזה, פארק שטיינוואזן, מפל טודטנאו ומגלשת ההרים בהזנהורן), ואחר כך 4 לילות בדירה ממוזגת ברוסט, "
    "10 דקות הליכה מאירופה-פארק (תעלות הבֶּכְלֶה בפרייבורג ורכבל שאואינסלנד, עולם המים רולנטיקה ואירופה-פארק ביום שני), עם מפלי טריברג "
    "ומוזיאון החוות של היער השחור בדרך.")
D["country"]["base"] = L("Freiburg (southern Black Forest)", "פרייבורג (דרום היער השחור)")
rep(D["car"]["text"], ("after the 19:45 landing on Sun 15 Aug (about 20:30); return there on Tue 24 Aug by about 09:30",
                       "אחרי הנחיתה ב-19:45 ביום א' 15 באוגוסט (בסביבות 20:30); החזרה שם ביום ג' 24 באוגוסט עד כ-09:30"),
    ("after the evening landing on Sun 15 Aug (allow about 45 minutes); return there on Tue 24 Aug about 2 hours before the flight",
     "אחרי נחיתת הערב ביום א' 15 באוגוסט (להקצות כ-45 דקות); החזרה שם ביום ג' 24 באוגוסט כשעתיים לפני הטיסה"))
rep(D["car"]["text"], ("(Schluchsee base, move day, Freiburg, and the 2-hour airport drive)", "(הבסיס בשלוכזה, יום המעבר, פרייבורג והנסיעה של שעתיים לשדה)"),
    ("(Freiburg base, move day, and the 2-hour airport drive)", "(הבסיס בפרייבורג, יום המעבר והנסיעה של שעתיים לשדה)"))
D["driving_notes"][0] = L(
    "Border: the only crossings are the airport drives, both at the Rheinfelden motorway border. In: Zurich Airport → Swiss A1/A3 "
    "(Baden–Brugg–Frick) → Rheinfelden, into Germany on the A861 → A98 → A5 north to Freiburg (150 km / 1h53). Out: Rust → German A5 and A98 → "
    "Rheinfelden (A861/A3) → Swiss A3/A1/A11 to the airport (182 km / 2h00). Basel–Weil am Rhein (A5/A2) is the other nearby crossing if "
    "traffic is bad. Germany has run temporary checks at its land borders since 2023–24: carry passports and expect short delays.",
    "גבול: המעברים היחידים הם הנסיעות מהשדה ואליו, שתיהן במעבר הכביש המהיר בריינפלדן. בהלוך: שדה ציריך ← A1/A3 השווייצרי (באדן–ברוג–פריק) "
    "← ריינפלדן, כניסה לגרמניה ב-A861 ← A98 ← A5 צפונה לפרייבורג (150 ק״מ / 1:53). בחזור: רוסט ← A5 ו-A98 הגרמני ← ריינפלדן (A861/A3) ← "
    "A3/A1/A11 השווייצרי לשדה (182 ק״מ / 2:00). בזל–וייל אם ריין (A5/A2) הוא המעבר הקרוב האחר אם יש עומס. גרמניה מפעילה בדיקות זמניות "
    "בגבולות היבשה מאז 2023–24: לשאת דרכונים ולצפות לעיכובים קצרים.")
D["driving_notes"][5] = L(
    "Longest drives: Day 6 (Fri 20, move day) 2h34 in total, split into 1h10 + 7 min + 18 min + 59 min with stops; Day 10 (Tue 24) 2h00 straight "
    "to Zurich Airport in the early morning; the Sunday-evening arrival drive is 1h53. On other days the driving is 40 min–1h54 in total "
    "(2h11 on Day 5 with the optional Feldberg).",
    "הנסיעות הארוכות: יום 6 (ו' 20, יום המעבר) 2:34 שעות בסך הכול, מחולקות ל-1:10 + 7 דק' + 18 דק' + 59 דק' עם עצירות; יום 10 (ג' 24) "
    "שעתיים ישר לשדה ציריך מוקדם בבוקר; הנסיעה בערב יום ראשון מהשדה היא 1:53. בשאר הימים 40 דקות עד 1:54 שעות נסיעה בסך הכול "
    "(2:11 ביום 5 עם פלדברג האופציונלי).")
for lang, blue, bases in (("en", "Freiburg base", "Freiburg apartment 5 + Rust (Europa-Park) apartment 4 nights"),
                          ("he", "בסיס פרייבורג", "דירה בפרייבורג 5 + דירה ברוסט (אירופה-פארק) 4 לילות")):
    D["ui"][lang]["trails"]["blue"] = blue
    D["ui"][lang]["bases_s"] = bases
D["map"]["center"] = [47.98, 7.95]

# ---- totals: routes, fuel (same km→litre ratio as v4) and attractions
km = round(sum(x["route"]["km"] for x in days if x["route"]), 1)
D["routes_total"] = {"km": km, "minutes": sum(x["route"]["minutes"] for x in days if x["route"])}
D["car_km"] = km
fuel_km = round(km * V4["budget"]["fuel_km"] / V4["car_km"])
att = sum(a["price_eur"] for a in A.values() if not a.get("optional"))
B = D["budget"]
B["fuel_km"], B["attractions_local"] = fuel_km, att
for l in B["lines"]:
    if l["key"] == "fuel":
        l["eur"] = round(fuel_km * 102 / 745)
        l["label"] = L(f"Fuel – ≈ {fuel_km} km", f"דלק – כ-{fuel_km} ק\"מ")
    if l["key"] == "att":
        l["eur"] = att
        l["label"] = L(f"Attractions & Rust (Europa-Park) public transport ({att} EUR)",
                       f"אטרקציות ותחבורה ציבורית ברוסט (אירופה-פארק) ({att} EUR)")
# budget total stays v4's here (update.py reports it as the old total, then recomputes it from the lines)

# self-checks
used = {a for x in days for a in x["attractions"]}
assert used <= set(A), used - set(A)
assert att == 943.0, att
assert all(x["overnight"] in (None, "hotel_freiburg", "hotel_rust") for x in days)
txt = json.dumps({k: D[k] for k in ("days", "trip", "car", "driving_notes", "ui", "country", "attractions")}, ensure_ascii=False)
for bad in ("Schluchsee", "שלוכזה", "Schönhier", "19:45 landing"):
    assert bad not in txt, bad
json.dump(D, open(os.path.join(HERE, "base", "trip-data-de.json"), "w"), ensure_ascii=False, indent=1)
print("de v5 base written:", D["routes_total"], "fuel_km", fuel_km, "att", att, "days", [(x["day"], x["route"]["km"] if x["route"] else None) for x in days])
