import json, copy
ROOT = "/home/user/Trip-to-Cheque-republic"
DF = ROOT + "/app/trip-data-hu.json"
OS = ROOT + "/tools/data/2026-12-11/two_stays/hu/"
import subprocess
D = json.loads(subprocess.check_output(["git", "-C", ROOT, "show", "HEAD:app/trip-data-hu.json"]).decode("utf8"))
D0 = copy.deepcopy(D)
old_days = {d["day"]: d for d in D0["days"]}
H0 = {h["id"]: h for h in D0["hotels"]}

def L(en, he):
    return {"en": en, "he": he}

def osrm(n):
    r = json.load(open(OS + f"osrm_{n}.json"))["routes"][0]
    return r

def gm(pts):
    o, d = pts[0], pts[-1]
    u = f"https://www.google.com/maps/dir/?api=1&origin={o['lat']},{o['lng']}&destination={d['lat']},{d['lng']}&travelmode=driving"
    if len(pts) > 2:
        u += "&waypoints=" + "%7C".join(f"{p['lat']}%2C{p['lng']}" for p in pts[1:-1])
    return u

def route_from(n, names_pts):
    r = osrm(n)
    legs = []
    for i, l in enumerate(r["legs"]):
        legs.append({"from": names_pts[i][0], "to": names_pts[i + 1][0], "km": round(l["distance"] / 1000, 1), "min": round(l["duration"] / 60)})
    pts = [{"name": n_, "lat": la, "lng": ln} for n_, la, ln in names_pts]
    return {"km": round(r["distance"] / 1000, 1), "minutes": round(r["duration"] / 60), "legs": legs, "points": pts,
            "geometry": {"type": "LineString", "coordinates": [[round(c[0], 6), round(c[1], 6)] for c in r["geometry"]["coordinates"]]},
            "google_maps_url": gm(pts)}

BUD = ("Budapest Airport (BUD)", 47.433, 19.2617)
FLAT = ("WestSide Garden Apartments, Budapest", 47.51864, 19.0694)
FOR = ("Landhaus Forrás, Balatonfüred", 46.96961, 17.89081)
ANN = ("Annagora Aquapark", 46.94813, 17.87225)
TAP = ("Tapolca Lake Cave", 46.88324, 17.44342)
EST = ("Esterházy Beach, Balatonfüred", 46.95605, 17.90226)

# ---------------- hotels
ws = copy.deepcopy(H0["hotel_westside"])
fo = copy.deepcopy(H0["hotel_forras"])
BK = "&no_rooms=1&group_adults=2&group_children=2&age=5&age=7&selected_currency=EUR"
ws.update(checkin="2027-08-17", checkout="2027-08-21", nights=4, total_eur=672.11, price_per_night_eur=168.03,
          booking_score=9.2, booking_reviews=1262,
          booking_url="https://www.booking.com/hotel/hu/westside-garden-by-urbanrent-budapest.html?checkin=2027-08-17&checkout=2027-08-21" + BK)
ws["room"] = L(
    "One-bedroom apartment for 4: queen bed in the bedroom + sofa bed in the living room, fully equipped kitchenette, air conditioning, lift, garden courtyard, free cancellation until 11 Aug 2027. Self check-in with a key safe, so the arrival at about 00:30 after the late flight is no problem – ask FirstHost for the code and the night-arrival instructions before you fly. Check-out on Sat 21 in the morning, before the taxi to the airport. A two-bedroom apartment in the same building costs €873.56 for the 4 nights (free cancellation) if you want a real second bedroom.",
    "דירת חדר שינה אחד ל-4: מיטת קווין בחדר + ספה נפתחת בסלון, מטבחון מאובזר, מיזוג, מעלית, חצר עם גינה, ביטול חינם עד 11.8.2027. צ'ק-אין עצמי עם כספת מפתחות, כך שההגעה בסביבות 00:30 אחרי הטיסה המאוחרת אינה בעיה – לבקש מ-FirstHost את הקוד ואת ההוראות להגעה בלילה לפני הטיסה. צ'ק-אאוט בשבת 21 בבוקר, לפני המונית לשדה התעופה. דירת 2 חדרי שינה באותו בניין עולה 873.56 € ל-4 הלילות (ביטול חינם), אם רוצים חדר שינה שני אמיתי.")
ws["alt"] = L(
    "Re-checked 11 Dec 2026 for 17–21 Aug (free cancellation, A/C): Near Deák tér (3 metro lines), with an indoor play area: Budapest Center Residence €1,031.68 (Booking 9.1, 1,470 reviews). With 24-hour reception: Florin Apart Hotel €1,261.29 (Booking 9.1, 6,547 reviews). Same building, two bedrooms: WestSide two-bedroom apartment €873.56.",
    "נבדק שוב ב-11.12.2026 ל-17–21 באוגוסט (ביטול חינם, מיזוג): ליד כיכר דאק (3 קווי מטרו), עם פינת משחקים מקורה: Budapest Center Residence ב-1,031.68 € (Booking 9.1, 1,470 ביקורות). עם קבלה 24 שעות: Florin Apart Hotel ב-1,261.29 € (Booking 9.1, 6,547 ביקורות). באותו בניין, 2 חדרי שינה: דירת 2 חדרים ב-WestSide ב-873.56 €.")
ws["ac"] = L("Yes – the one-bedroom apartment lists air conditioning in its room facilities, at no extra charge (Booking.com, 11 Dec 2026).",
             "יש – בדירת חדר השינה האחד מופיע מיזוג אוויר ברשימת המתקנים של החדר, בלי תוספת תשלום (Booking.com, 11.12.2026).")
for r in ws["ratings"]:
    if r["source"].startswith("Booking"):
        r.update(score=9.2, reviews=1262, url=ws["booking_url"])

fo.update(checkin="2027-08-21", checkout="2027-08-26", nights=5, total_eur=1131.0, price_per_night_eur=226.2,
          booking_url="https://www.booking.com/hotel/hu/landhaus-forra-s.html?checkin=2027-08-21&checkout=2027-08-26" + BK)
fo["room"] = L(
    "Two-bedroom apartment with terrace (85 m², sleeps up to 5) with a full kitchen (dishwasher, microwave, oven), free cancellation until 6 Aug 2027. Seasonal outdoor pool in the garden under a retractable cover, garden with BBQ, free private parking. Check-in from 15:00 (you arrive about 16:00 on Sat 21). Check-out is normally by 10:00, but you leave at 06:30 on Thu 26 – agree with the host where to leave the key. The pool is not very big; the lake beaches are a 5–10 min drive.",
    "דירת 2 חדרי שינה עם מרפסת (85 מ\"ר, עד 5) עם מטבח מלא (מדיח, מיקרוגל, תנור), ביטול חינם עד 6.8.2027. בריכה חיצונית עונתית בגינה עם כיסוי נפתח, גינה עם מנגל, חניה פרטית חינם. צ'ק-אין מ-15:00 (מגיעים בסביבות 16:00 בשבת 21). הצ'ק-אאוט בדרך כלל עד 10:00, אבל יוצאים ב-06:30 ביום ה' 26 – לתאם עם המארח איפה משאירים את המפתח. הבריכה לא גדולה; החופים של האגם במרחק 5–10 דקות נסיעה.")
fo["alt"] = L(
    "Re-checked 11 Dec 2026 for 21–26 Aug (free cancellation, A/C): Same address: Landhaus Forrás 2 €1,131 (Booking 8.6, 34 reviews). South shore (very shallow water), with a pool: Happy Apartments, Balatonlelle, €1,122.05 (Booking 9.0, 117 reviews). Indoor pool and kids' play equipment: Balazs Villa, Balatonfüred, €1,271.45 (Booking 8.7, 169 reviews). No pool: Robinson szigete, Balatonfüred – not available with free cancellation on these dates (11 Dec 2026).",
    "נבדק שוב ב-11.12.2026 ל-21–26 באוגוסט (ביטול חינם, מיזוג): באותה כתובת: Landhaus Forrás 2 ב-1,131 € (Booking 8.6, 34 ביקורות). החוף הדרומי (מים רדודים מאוד), עם בריכה: Happy Apartments, בלטונלה, ב-1,122.05 € (Booking 9.0, 117 ביקורות). בריכה מקורה וציוד משחקים לילדים: Balazs Villa, בלטונפירד, ב-1,271.45 € (Booking 8.7, 169 ביקורות). בלי בריכה: Robinson szigete, בלטונפירד – לא זמין עם ביטול חינם בתאריכים האלה (11.12.2026).")
fo["ac"] = L("Yes – the two-bedroom apartment lists air conditioning in its room facilities, at no extra charge (Booking.com, 11 Dec 2026).",
             "יש – בדירת 2 חדרי השינה מופיע מיזוג אוויר ברשימת המתקנים של החדר, בלי תוספת תשלום (Booking.com, 11.12.2026).")
for r in fo["ratings"]:
    if r["source"].startswith("Booking"):
        r.update(url=fo["booking_url"])
D["hotels"] = [ws, fo]
D["no_airport_hotel"] = True

# ---------------- attractions (weekday / holiday facts)
A = D["attractions"]
A["palatinus"]["price_czk"] = 18000
A["palatinus"]["price_eur"] = round(18000 / 363, 2)
A["palatinus"]["price_text"] = L(
    "Family ticket for 4: 16,500 HUF weekdays / 18,000 HUF weekends (≈ €45 / €50), price list valid from 13 June 2026. Fri 20 Aug is a public holiday – counted here at the weekend price.",
    "כרטיס משפחתי ל-4: 16,500 פורינט בימי חול / 18,000 בסופי שבוע (כ-45 € / 50 €), מחירון מ-13 ביוני 2026. ו' 20 באוגוסט הוא חג לאומי – חושב כאן במחיר של סוף שבוע.")
A["palatinus"]["hours"] = L(
    "Daily 9:00–19:00 (cash desk closes 1 h earlier), also on the 20 Aug holiday (expect crowds); slides and the main pool until 31 August",
    "מדי יום 9:00–19:00 (הקופה נסגרת שעה קודם), גם בחג של 20 באוגוסט (צפוי עומס); המגלשות והבריכה הגדולה עד 31 באוגוסט")
A["margaret_island"]["hours"] = L(
    "Island open 24/7; musical fountain shows 10:00–22:00 (light show 21:00); mini zoo 10:00–18:00. On 20 Aug (national holiday) the island is busy and has a family programme; the fountain times may change that evening.",
    "האי פתוח תמיד; מופעי המזרקה המוזיקלית 10:00–22:00 (מופע אורות ב-21:00); גן החיות הקטן 10:00–18:00. ב-20 באוגוסט (חג לאומי) יש עומס באי ותוכנית למשפחות; ייתכן ששעות המזרקה ישתנו בערב.")
A["danube_cruise"]["hours"] = L(
    "Several daytime departures; 1 h 10 min (check legenda.hu for 2027 times). Not on 20 Aug: the river is closed for the air parade and the fireworks.",
    "כמה הפלגות ביום; שעה ו-10 דקות (לבדוק ב-legenda.hu את זמני 2027). לא ב-20 באוגוסט: הנהר סגור בגלל מצעד המטוסים והזיקוקים.")

# ---------------- days
def day(n, date, wen, whe, ten, the, trail, night, plan, atts, route=None, nd=None):
    d = {"day": n, "date": date, "weekday": L(wen, whe), "title": L(ten, the), "trail": trail, "overnight": night,
         "plan": plan, "attractions": atts, "route": route}
    if nd:
        d["no_drive_key"] = nd
    return d

o1 = old_days[1]["plan"][0]          # generated flight line (out)
b10 = old_days[10]["plan"][0]        # generated flight line (back)

r1 = route_from("d1", [BUD, FLAT])
r1["points"][0]["name"] = r1["legs"][0]["from"] = "Budapest Airport (BUD) – arrival"

# D5: taxi flat -> BUD (old D10 route) + car BUD -> Veszprém Zoo -> Forrás (old D2 route)
t10, c2 = old_days[10]["route"], old_days[2]["route"]
legs5 = [dict(t10["legs"][0], to="Budapest Airport (BUD) – car pick-up")] + copy.deepcopy(c2["legs"])
pts5 = [copy.deepcopy(t10["points"][0])] + copy.deepcopy(c2["points"])
r5 = {"km": round(t10["km"] + c2["km"], 1), "minutes": t10["minutes"] + c2["minutes"], "legs": legs5, "points": pts5,
      "geometry": {"type": "LineString", "coordinates": t10["geometry"]["coordinates"] + c2["geometry"]["coordinates"][1:]},
      "google_maps_url": gm(pts5)}
r6 = route_from("d6", [FOR, ANN, FOR])
r7 = route_from("d7", [FOR, TAP, FOR])
r8 = copy.deepcopy(old_days[3]["route"])
r9 = route_from("d9", [FOR, EST, FOR])
r10 = route_from("d10", [FOR, ("Budapest Airport (BUD) – car return", 47.433, 19.2617)])

days = [
    day(1, "2027-08-17", "Tue", "ג'", "Evening flight, taxi to the Budapest apartment", "טיסת ערב, מונית לדירה בבודפשט", "green", "hotel_westside", [
        o1,
        L("Pre-booked taxi with 2 child seats from Terminal 2 straight to the apartment (about 30 min, ≈ €35). Self check-in with the key safe; kids in bed at about 00:30.",
          "מונית מוזמנת מראש עם 2 מושבי ילדים מטרמינל 2 ישר לדירה (כ-30 דקות, כ-35 €). צ'ק-אין עצמי עם כספת המפתחות; הילדים במיטה בסביבות 00:30."),
    ], [], r1),
    day(2, "2027-08-18", "Wed", "ד'", "Slow start, Budapest Zoo", "התחלה רגועה, גן החיות של בודפשט", "yellow", "hotel_westside", [
        L("Sleep in after the late arrival; breakfast at the apartment. Start the 72-hour transport tickets (they cover Wed–Fri).",
          "לישון עד מאוחר אחרי ההגעה בלילה; ארוחת בוקר בדירה. מפעילים את כרטיסי התחבורה ל-72 שעות (מכסים ד'–ו')."),
        L("Trolleybus/metro to City Park (≈ 20 min); the zoo about 10:30–15:00 with lunch inside (weekday hours 9:00–18:00).",
          "טרוליבוס/מטרו לפארק העירוני (כ-20 דקות); גן החיות בערך 10:30–15:00 עם ארוחת צהריים בפנים (בימי חול 9:00–18:00)."),
        L("Rest at the apartment; evening playground in City Park. Rainy day? Aquaworld (indoor water park) or the Tropicarium shark aquarium instead.",
          "מנוחה בדירה; בערב מגרש משחקים בפארק העירוני. יורד גשם? אקוואוורלד (פארק מים מקורה) או אקווריום הכרישים טרופיקריום במקום."),
    ], ["budapest_zoo", "aquaworld", "tropicarium"], None, "no_drive_city"),
    day(3, "2027-08-19", "Thu", "ה'", "Children's Railway + chairlift, Danube cruise", "רכבת הילדים + רכבל כיסאות, שיט בדנובה", "yellow", "hotel_westside", [
        L("Metro M3 + tram to Hűvösvölgy (≈ 45 min), the Children's Railway up to János-hegy station (≈ 40 min).",
          "מטרו M3 וחשמלית להווישווילג' (כ-45 דקות), ורכבת הילדים עד תחנת הר יאנוש (כ-40 דקות)."),
        L("Short flat forest path (≈ 700 m) to the chairlift and ride the Libegő down to Zugliget; bus 291 back to the city.",
          "שביל יער מישורי וקצר (כ-700 מ') לרכבל, ונסיעה בליבגו למטה לזוגליגט; אוטובוס 291 חזרה לעיר."),
        L("Rest, then tram 2 to the pier and the 70-minute Danube cruise in the late afternoon – today, because on Friday 20 Aug the river is closed for the holiday air parade and fireworks.",
          "מנוחה, ואז חשמלית 2 למזח ושיט של 70 דקות בדנובה אחר הצהריים – היום, כי ביום ו' 20 באוגוסט הנהר סגור בגלל מצעד המטוסים והזיקוקים של החג."),
        L("Optional instead of the rest: bus 16 up to Castle Hill and the funicular down.",
          "אופציונלי במקום המנוחה: אוטובוס 16 לגבעת הטירה והפוניקולר למטה."),
    ], ["children_railway", "libego", "danube_cruise", "castle_hill"], None, "no_drive_city"),
    day(4, "2027-08-20", "Fri", "ו'", "St Stephen's Day: Palatinus pools, Margaret Island, fireworks", "יום סטפן הקדוש: בריכות פלטינוס, האי מרגיט, זיקוקים", "yellow", "hotel_westside", [
        L("Hungary's national holiday: a ceremony and an air parade over the Danube in the morning, big crowds and closed riverside roads all day, fireworks over the river in the evening (about 21:00). Keep away from Parliament and the central embankments; trams and buses run, some on changed routes (check BKK).",
          "החג הלאומי של הונגריה: טקס ומצעד מטוסים מעל הדנובה בבוקר, המוני אנשים וכבישים סגורים לאורך הנהר כל היום, וזיקוקים מעל הנהר בערב (בסביבות 21:00). להתרחק מהפרלמנט ומהטיילות המרכזיות; החשמליות והאוטובוסים נוסעים, חלקם במסלול משתנה (לבדוק ב-BKK)."),
        L("Bus to Margaret Island from the north end, away from the centre: Palatinus Strand about 10:00–15:00 (open on the holiday; holiday/weekend price), then the free mini zoo, the bike carriages and the musical fountain.",
          "אוטובוס לאי מרגיט מהקצה הצפוני, הרחק מהמרכז: פלטינוס בערך 10:00–15:00 (פתוח בחג; מחיר של חג/סוף שבוע), ואחר כך גן החיות הקטן והחינמי, כרכרות האופניים והמזרקה המוזיקלית."),
        L("Rest and pack the bags at the apartment. Optional: walk about 20 min to the Pest embankment by Margaret Bridge for the fireworks – go early, hold the kids' hands and walk home afterwards instead of taking the crowded transport. Too tired? Skip it.",
          "מנוחה ואריזת המזוודות בדירה. אופציונלי: הליכה של כ-20 דקות לטיילת בצד פשט ליד גשר מרגיט לזיקוקים – להגיע מוקדם, להחזיק את הילדים ביד ולחזור ברגל במקום בתחבורה הצפופה. עייפים מדי? מוותרים."),
    ], ["palatinus", "margaret_island"], None, "no_drive_city"),
    day(5, "2027-08-21", "Sat", "ש'", "Taxi to the airport, car pick-up, Veszprém Zoo, on to Balatonfüred", "מונית לשדה, איסוף רכב, גן החיות של וספרם, והלאה לבלטונפירד", "green", "hotel_forras", [
        L("Check out at about 10:00 and take a taxi with 2 child seats to Budapest Airport (32 min, ≈ €35), straight to the Enterprise car-rental office (desk open 07:00–23:59).",
          "צ'ק-אאוט בסביבות 10:00 ומונית עם 2 מושבי ילדים לשדה התעופה של בודפשט (32 דקות, כ-35 €), ישר למשרד השכרת הרכב של Enterprise (הדלפק פתוח 07:00–23:59)."),
        L("Pick up the car at 11:00 and fit the boosters. Drive 1h44 on the M0/M7 motorway to Veszprém Zoo (open every day): about 2–3 hours with lunch inside.",
          "איסוף הרכב ב-11:00 והתקנת הבוסטרים. נסיעה של שעה ו-44 דקות בכביש המהיר M0/M7 לגן החיות של וספרם (פתוח כל יום): כ-2–3 שעות, עם ארוחת צהריים בפנים."),
        L("22 min to Balatonfüred, check in at about 16:00, swim in the apartment pool, shopping for the kitchen.",
          "22 דקות לבלטונפירד, צ'ק-אין בסביבות 16:00, שחייה בבריכה של הדירה וקניות למטבח."),
    ], ["veszprem_zoo"], r5),
    day(6, "2027-08-22", "Sun", "א'", "Aquapark day", "יום פארק מים", "blue", "hotel_forras", [
        L("7 min to Annagora Aquapark – be there at the 10:00 opening, Sunday is the busiest day. Wave pool, children's pool with small slides, big tube slides; stay until about 15:00.",
          "7 דקות לפארק המים אנהגורה – להגיע בפתיחה ב-10:00, יום ראשון הוא היום העמוס ביותר. בריכת גלים, בריכת ילדים עם מגלשות קטנות, מגלשות צינור גדולות; עד בערך 15:00."),
        L("Rest and the apartment pool; evening stroll on the Tagore promenade.",
          "מנוחה ובריכת הדירה; בערב טיול בטיילת טאגורה."),
    ], ["annagora"], r6),
    day(7, "2027-08-23", "Mon", "ב'", "Boat ride inside a cave", "שיט בסירה בתוך מערה", "blue", "hotel_forras", [
        L("44 min to Tapolca (book a morning slot online – a weekday is calmer than the weekend). Lake Cave with the rowing boat (≈ 1.5 h), then the little mill pond in the town centre and lunch.",
          "44 דקות לטאפולצה (להזמין שעה בבוקר באינטרנט – יום חול רגוע יותר מסוף השבוע). מערת האגם עם סירת המשוטים (כשעה וחצי), ואז בריכת הטחנה הקטנה במרכז העיירה וארוחת צהריים."),
        L("45 min back; afternoon in the apartment pool.",
          "45 דקות חזרה; אחר הצהריים בבריכה של הדירה."),
    ], ["tapolca_cave"], r7),
    day(8, "2027-08-24", "Tue", "ג'", "Ferry to the shallow south-shore beach, then Tihany", "מעבורת לחוף הרדוד בדרום, ואז טיהאני", "blue", "hotel_forras",
        copy.deepcopy(old_days[3]["plan"]), ["tihany_ferry", "szantod_beach", "tihany_abbey"], r8),
    day(9, "2027-08-25", "Wed", "ד'", "Easy last lake day: Esterházy Beach + lake boat", "יום אחרון ורגוע באגם: חוף אסטרהאזי + שיט", "blue", "hotel_forras", [
        L("6 min to Esterházy Beach (9:00–18:00 from 24 Aug): the big lawn, a gentle entry into the lake, the 40–60 cm children's pool and playgrounds. Lunch at the beach.",
          "6 דקות לחוף אסטרהאזי (9:00–18:00 מ-24 באוגוסט): מדשאה גדולה, כניסה הדרגתית לאגם, בריכת ילדים של 40–60 ס\"מ ומגרשי משחקים. ארוחת צהריים בחוף."),
        L("Walk about 10 min along the promenade to the pier for the 1-hour sightseeing boat in the afternoon, ice cream on the Tagore promenade, then 6 min home.",
          "הליכה של כ-10 דקות לאורך הטיילת למזח לשיט של שעה אחר הצהריים, גלידה בטיילת טאגורה, ואז 6 דקות הביתה."),
        L("Pack everything and load the car in the evening; early to bed (alarm at about 05:45).",
          "אורזים הכול ומעמיסים את הרכב בערב; הולכים לישון מוקדם (שעון מעורר בסביבות 05:45)."),
    ], ["esterhazy_strand", "bahart_boat"], r9),
    day(10, "2027-08-26", "Thu", "ה'", "Early drive to the airport, return the car, fly home", "נסיעה מוקדמת לשדה, החזרת הרכב, טיסה הביתה", "green", None, [
        b10,
        L("Breakfast to go (sandwiches and fruit in the car); leave Balatonfüred at 06:30 and leave the key as agreed with the host.",
          "ארוחת בוקר לדרך (כריכים ופירות ברכב); יוצאים מבלטונפירד ב-06:30 ומשאירים את המפתח כפי שסוכם עם המארח."),
        L("Drive 1h56 on the M7/M0 (one short stop; allow for morning traffic around Budapest), refuel near the airport (full to full) and return the car at the Enterprise office at about 09:00.",
          "נסיעה של שעה ו-56 דקות בכביש M7/M0 (עצירה קצרה אחת; לקחת בחשבון פקקי בוקר סביב בודפשט), תדלוק ליד השדה (מלא-מלא) והחזרת הרכב במשרד של Enterprise בסביבות 09:00."),
        L("Transfer to Terminal 2 and check in from about 09:30 – 2 hours before the 11:40 flight.",
          "מעבר לטרמינל 2 וצ'ק-אין מ-09:30 בערך – שעתיים לפני הטיסה של 11:40."),
    ], [], r10),
]
D["days"] = days
D["route_modes"] = {"D1": "taxi", "D5": "taxi to BUD, then car", "D6": "car", "D7": "car", "D8": "car", "D9": "car", "D10": "car"}
D["taxi_days"] = ["D1"]

tot_km = round(sum(d["route"]["km"] for d in days if d["route"]), 1)
tot_min = sum(d["route"]["minutes"] for d in days if d["route"])
taxi_km = r1["km"] + r5["legs"][0]["km"]
D["routes_total"] = {"km": tot_km, "minutes": tot_min}
D["car_km"] = round(tot_km - taxi_km, 1)
eur_per_km = 55 / 482
fuel_km = round(D["car_km"] * 482 / 446.7)
fuel = round(fuel_km * eur_per_km)

# ---------------- car
CAR, BOOST = 238.78, 58.44
C = D["car"]
C["lines"][0] = [L("Intermediate estate, automatic (Enterprise, KIA Ceed SW or similar), 5 rental days, Sat 21 – Thu 26 Aug",
                   "רכב סטיישן בינוני אוטומטי (Enterprise, KIA Ceed SW או דומה), 5 ימי השכרה, ש' 21 – ה' 26 באוגוסט"), CAR, False]
C["lines"][1] = [L("2 booster seats, Enterprise extra (€29.22 each for the rental; €0 if you bring your own)",
                   "2 בוסטרים, תוספת של Enterprise (29.22 € לכל אחד לכל תקופת ההשכרה; 0 € אם מביאים משלכם)"), BOOST, False]
C["lines"][2][0] = L("Motorway e-vignette (usually included with Hungarian rental cars – confirm at the desk; otherwise 10-day D1 e-matrica 6,900 HUF ≈ €19)",
                     "מדבקת כביש מהיר אלקטרונית (בדרך כלל כלולה ברכב שכור הונגרי – לוודא בדלפק; אחרת e-matrica ל-10 ימים 6,900 פורינט, כ-19 €)")
C["text"] = L(
    "Pick-up Budapest Airport (Enterprise, rental office outside the terminal) Sat 21 Aug 11:00, return there Thu 26 Aug at 09:00 (5 rental days; no grace period – do not be late). Desk hours 07:00–23:59 on both days. Offer found on discovercars.com on 11 Dec 2026 (driver living in Israel, age 35): KIA Ceed SW or similar, automatic, intermediate estate, 3 large bags + hand luggage, unlimited km, full to full, collision cover with €1,200 excess, free cancellation up to 48 h before pick-up – €238.78. Boosters are booked as extras (€29.22 each), paid at the desk and subject to availability, so bring your own if you can. Confirm the e-vignette (e-matrica) is included. In Budapest (Days 1–4) you have no car.",
    "איסוף בשדה התעופה של בודפשט (Enterprise, משרד ההשכרה מחוץ לטרמינל) בשבת 21 באוגוסט ב-11:00, החזרה שם ביום ה' 26 באוגוסט ב-09:00 (5 ימי השכרה; אין זמן חסד – לא לאחר). הדלפק פתוח 07:00–23:59 בשני הימים. ההצעה נמצאה ב-discovercars.com ב-11.12.2026 (נהג תושב ישראל, בן 35): KIA Ceed SW או דומה, אוטומטית, סטיישן בינוני, 3 מזוודות גדולות + תיקי יד, ק\"מ בלי הגבלה, מלא-מלא, ביטוח נזק עם השתתפות עצמית של 1,200 €, ביטול חינם עד 48 שעות לפני האיסוף – 238.78 €. הבוסטרים מוזמנים כתוספת (29.22 € לכל אחד), משלמים בדלפק ובכפוף לזמינות, אז עדיף להביא משלכם אם אפשר. לוודא שמדבקת הכביש המהיר (e-matrica) כלולה. בבודפשט (ימים 1–4) אין רכב.")
C["pickup"]["when"] = "2027-08-21T11:00"
C["dropoff"]["when"] = "2027-08-26T09:00"

# ---------------- budget
att_local = 0
for a in A.values():
    if not a.get("optional"):
        att_local += a["price_czk"]
att_local += 17250        # Budapest 72-hour transport tickets, as before
att_eur = round(att_local / 363)
B = D["budget"]
hot = round(ws["total_eur"] + fo["total_eur"], 2)
vals = {"car": CAR, "seats": BOOST, "fuel": fuel, "hotels": hot, "att": att_eur, "transfers": 70, "parking": 30}
old_lines = {l["key"]: l["eur"] for l in B["lines"]}
for l in B["lines"]:
    k = l["key"]
    if k in vals:
        l["eur"] = vals[k]
    if k == "car":
        l["status"] = "live"
        l["label"] = L("Estate car, automatic, 5 days (Enterprise via discovercars.com)", "רכב סטיישן אוטומטי, 5 ימים (Enterprise דרך discovercars.com)")
    if k == "seats":
        l["status"] = "live"
        l["label"] = L("2 booster seats (rental extra)", "2 בוסטרים (תוספת להשכרה)")
    if k == "transfers":
        l["label"] = L("Taxis with child seats: airport → apartment (night of Day 1) and apartment → airport (Day 5)",
                       "מוניות עם מושבי ילדים: שדה ← דירה (לילה של יום 1) ודירה ← שדה (יום 5)")
    if k == "fuel":
        l["label"] = L(f"Fuel – ≈ {fuel_km} km", f"דלק – כ-{fuel_km} ק\"מ")
    if k == "hotels":
        l["label"] = L("Hotels – 2 stays, 9 nights, free cancellation", "מלונות – 2 מקומות, 9 לילות, ביטול חינם")
    if k == "att":
        l["label"] = L(f"Attractions & Budapest public transport ({att_local:,} HUF)", f"אטרקציות ותחבורה ציבורית בבודפשט ({att_local:,} פורינט)")
B["total_eur"] = round(sum(l["eur"] for l in B["lines"]), 2)
B["live_part_eur"] = round(sum(l["eur"] for l in B["lines"] if l["status"] == "live"), 2)
B["attractions_local"] = att_local
B["fuel_km"] = fuel_km
tot_old, tot_new = D0["budget"]["total_eur"], B["total_eur"]

# ---------------- trip texts
D["trip"]["title"] = L("Hungary Family Trip: Budapest & Lake Balaton", "טיול משפחתי בהונגריה: בודפשט ואגם בלטון")
D["trip"]["lede"] = L(
    "Tue 17 – Thu 26 August 2027 · 10 days / 9 nights · 2 adults + 2 children (5 & 7) · from Tel Aviv. Two places to stay: a taxi from the evening landing straight to a Budapest apartment for 4 nights without a car (zoo, the Children's Railway and a chairlift, a Danube cruise, Margaret Island pools and St Stephen's Day on 20 Aug), then a rental car to Veszprém Zoo and 5 nights at Lake Balaton (apartment with a pool, an aquapark, a boat ride inside a cave, a ferry to a shallow beach and a lake boat), and on the last morning a 2-hour drive to the airport.",
    "ג' 17 – ה' 26 באוגוסט 2027 · 10 ימים / 9 לילות · 2 מבוגרים + 2 ילדים (5 ו-7) · מתל אביב. שני מקומות לינה: מונית מהנחיתה בערב ישר לדירה בבודפשט ל-4 לילות בלי רכב (גן חיות, רכבת הילדים ורכבל כיסאות, שיט בדנובה, הבריכות באי מרגיט ויום סטפן הקדוש ב-20 באוגוסט), אחר כך רכב שכור לגן החיות של וספרם ו-5 לילות באגם בלטון (דירה עם בריכה, פארק מים, שיט בסירה בתוך מערה, מעבורת לחוף רדוד ושיט באגם), ובבוקר האחרון נסיעה של שעתיים לשדה התעופה.")

h_old = sum(h["total_eur"] for h in D0["hotels"])
car_old = old_lines["car"] + old_lines["seats"]
new_note = L(
    f"What changed in v6: at most 2 places to stay (your decision of 11 Dec 2026). The night next to the airport is gone: a taxi with child seats takes you from the evening landing straight to the Budapest apartment (nights 1–4), then the car to Lake Balaton (nights 5–9), and on the last morning you drive about 2 hours to the airport and return the car there. Hotels re-priced on Booking.com on 11 Dec 2026: €{h_old:,.2f} → €{hot:,.2f} (the airport hotel's €234.80 is saved, but the Budapest apartment on 17–21 Aug and a fifth Balaton night cost more). The car is now a live quote from discovercars.com for Sat 21 – Thu 26 Aug: €{CAR + BOOST:,.2f} with 2 boosters (was an estimate of €{car_old:,.0f}). Budapest now comes first, so Fri 20 Aug – St Stephen's Day, Hungary's national holiday – is a Budapest day: pools on Margaret Island and the evening fireworks, with the Danube cruise moved to Thursday. Estimated total about €{tot_new:,.0f} (was €{tot_old:,.0f}).",
    f"מה השתנה בגרסה 6: לכל היותר 2 מקומות לינה (ההחלטה שלך מ-11.12.2026). הלילה ליד שדה התעופה בוטל: מונית עם מושבי ילדים לוקחת אתכם מהנחיתה בערב ישר לדירה בבודפשט (לילות 1–4), אחר כך רכב לאגם בלטון (לילות 5–9), ובבוקר האחרון נוסעים כשעתיים לשדה ומחזירים שם את הרכב. המלונות תומחרו מחדש ב-Booking.com ב-11.12.2026: {h_old:,.2f} € ← {hot:,.2f} € (חוסכים את 234.80 € של המלון בשדה, אבל הדירה בבודפשט ב-17–21 באוגוסט ולילה חמישי בבלטון עולים יותר). הרכב הוא עכשיו הצעה חיה מ-discovercars.com לשבת 21 – יום ה' 26 באוגוסט: {CAR + BOOST:,.2f} € עם 2 בוסטרים (היה הערכה של {car_old:,.0f} €). בודפשט באה עכשיו קודם, ולכן יום ו' 20 באוגוסט – יום סטפן הקדוש, החג הלאומי של הונגריה – הוא יום בבודפשט: בריכות באי מרגיט וזיקוקים בערב, והשיט בדנובה עבר ליום ה'. הסכום המשוער כ-{tot_new:,.0f} € (היה {tot_old:,.0f} €).")
dates_note = L(
    "Dates Tue 17 – Thu 26 Aug 2027 (evening arrival) are kept. The per-date comparison table was removed in v6: it was priced for the old three-stay shape, and flights could not be priced for other dates, so the dates were not compared again.",
    "התאריכים ג' 17 – ה' 26 באוגוסט 2027 (נחיתה בערב) נשארים. טבלת ההשוואה לפי תאריכים הוסרה בגרסה 6: היא תומחרה לפי המבנה הישן של שלושה מקומות לינה, ולא היה אפשר לתמחר טיסות לתאריכים אחרים, ולכן התאריכים לא הושוו מחדש.")
rules = L("Same rules as the Czech plan: no border crossings, at most 2 places to stay, all with free cancellation and air conditioning, lots of kids' attractions, little hiking, short days, no car in the city.",
          "אותם כללים כמו בתוכנית לצ'כיה: בלי מעבר גבולות, לכל היותר 2 מקומות לינה, כולם עם ביטול חינם ומיזוג, הרבה אטרקציות לילדים, מעט הליכה, ימים קצרים, בלי רכב בעיר.")
old = D0["changes"]
D["changes"] = [new_note, dates_note, old[0], old[2], rules]
D["date_options"] = []

D["version"] = {"id": "v6", "date": "2026-12-11", "label": L("Hungary v6", "הונגריה גרסה 6")}

U = D["ui"]
U["en"].update(eyebrow="Hungary v6 research · hotels and car checked 11 Dec 2026, flights 10 Dec 2026 · awaiting your approval",
               bases_v="2 places", bases_s="Budapest apartment 4 + Lake Balaton 5 nights", drive_s="car Days 5–10 only",
               legend="LIVE = live price (hotels and car 11 Dec 2026, flights 10 Dec 2026; ratings Oct–Dec 2026) · EST = estimate · CHECKED = official or 2026 ticket price. EUR; 1 € ≈ 363 HUF.",
               next_t=U["en"]["next_t"].replace(" v5 is in the mobile", " v6 is in the mobile"),
               plan_eve="evening arrival, taxi to the city")
U["he"].update(eyebrow="הונגריה גרסה 6 · מלונות ורכב נבדקו 11.12.2026, טיסות 10.12.2026 · ממתין לאישורך",
               bases_v="2 מקומות", bases_s="דירה בבודפשט 4 + אגם בלטון 5 לילות", drive_s="רכב רק בימים 5–10",
               legend="חי = מחיר חי (מלונות ורכב 11.12.2026, טיסות 10.12.2026; דירוגים אוקטובר–דצמבר 2026) · הערכה = הערכה · נבדק = מחיר כרטיס רשמי או מ-2026. אירו; 1 € ≈ 363 פורינט.",
               next_t=U["he"]["next_t"].replace(" גרסה 5 נמצאת", " גרסה 6 נמצאת"),
               plan_eve="נחיתה בערב, מונית לעיר")

D["sources"] = [s for s in D["sources"] if "cheapflights" not in s[1]] + [
    ["DiscoverCars – Budapest Airport offers, 21–26 Aug 2027 (searched 11 Dec 2026)", "https://www.discovercars.com/hungary/budapest/bud"],
    ["Time Out Budapest – St Stephen's Day (20 Aug) fireworks and programme", "https://www.timeout.com/hu/budapest/hirek/augusztus-20-i-tuzijatek-minden-amit-tudnod-erdemes-az-idei-unneplesrol-072126"],
]

json.dump(D, open(DF, "w", encoding="utf8"), ensure_ascii=False, indent=1)
print("hotels", h_old, "->", hot, "| car", car_old, "->", CAR + BOOST, "| fuel_km", fuel_km, "fuel", fuel, "| att", att_local, att_eur)
print("routes", tot_km, tot_min, "car_km", D["car_km"])
for l in B["lines"]:
    print(f"  {l['key']:10} {old_lines[l['key']]:>9} -> {l['eur']:>9} {l['status']}")
print("total", tot_old, "->", B["total_eur"], "live", B["live_part_eur"])
