#!/usr/bin/env python3
"""Slovakia v1 (28 Dec 2026): a new trip under the same rules as the other seven.
Flights to Vienna (VIE): no rental car in Bratislava (Days 1-4, taxis), car from Bratislava Airport (BTS) on Day 5,
5 nights at Banská Bystrica (the High Tatras / Liptov are over 3 h from Bratislava: more than the 2.5-h rule), car back
to BTS and a taxi to VIE on Day 10.
Writes base/trip-data-sk.json (the plan), then runs update.apply() for flights, prices, versions and the date table,
and writes app/trip-data-sk.json.
Sources: flights.json (agg.py, 28 Dec), hotel_matrix_sk.jsonl (Booking.com, 28 Dec), car offer 28P9 (discovercars.com,
28 Dec), Google Maps listings (rating, position, photo; 28 Dec), routes osrm/ (router.project-osrm.org via osrm_get.py),
ticket prices from the official sites' 2026 price lists where found (else EST)."""
import copy, datetime, json, os, sys
from urllib.parse import quote

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, "..", "..", "..", ".."))
sys.path.insert(0, os.path.join(ROOT, "tools", "trip"))
import engine, update  # noqa: E402

CZ = json.load(open(os.path.join(ROOT, "app", "trip-data-cz.json"), encoding="utf8"))      # field layout and shared UI texts
START = datetime.date(2027, 8, 22)


def L(en, he):
    return {"en": en, "he": he}


def gm(pts):
    o, d = pts[0], pts[-1]
    u = f"https://www.google.com/maps/dir/?api=1&origin={o['lat']},{o['lng']}&destination={d['lat']},{d['lng']}&travelmode=driving"
    if len(pts) > 2:
        u += "&waypoints=" + "%7C".join(f"{p['lat']}%2C{p['lng']}" for p in pts[1:-1])
    return u


def route(name, names_pts):
    r = json.load(open(os.path.join(HERE, "osrm", name + ".json")))["routes"][0]
    assert len(r["legs"]) == len(names_pts) - 1, name
    legs = [{"from": names_pts[i][0], "to": names_pts[i + 1][0], "km": round(l["distance"] / 1000, 1), "min": round(l["duration"] / 60)}
            for i, l in enumerate(r["legs"])]
    pts = [{"name": n, "lat": la, "lng": ln} for n, la, ln in names_pts]
    return {"km": round(r["distance"] / 1000, 1), "minutes": round(r["duration"] / 60), "legs": legs, "points": pts,
            "geometry": {"type": "LineString", "coordinates": [[round(c[0], 6), round(c[1], 6)] for c in r["geometry"]["coordinates"]]},
            "google_maps_url": gm(pts)}


def nav(lat, lng):
    return f"https://www.google.com/maps/dir/?api=1&destination={lat:.6f},{lng:.6f}&travelmode=driving"


# Google Maps listings, 28 Dec 2026: name, rating (Google's limited view shows no review count), lat, lng, address, website,
# place_id, photo size (img/sk/<id>-1.jpg, the listing's photo)
G = {
    "michael_gate": ("Michael's Gate", 4.7, 48.1451796, 17.1067314, 'Michalská 22, 811 01 Bratislava, Slovakia', None, None, (500, 667)),
    "ba_castle": ('Bratislava Castle', 4.5, 48.1421086, 17.1002348, 'Hrad, 811 06 Bratislava, Slovakia', 'https://www.visitbratislava.com/sk/miesta/bratislavsky-hrad/', None, (534, 667)),
    "ufo": ('UFO Observation Deck', 4.5, 48.1367327, 17.1045998, 'Most SNP, 851 01 Bratislava, Slovakia', 'http://www.u-f-o.sk/', None, (1000, 321)),
    "ba_zoo": ('Zoo Bratislava', 4.2, 48.1566878, 17.0757307, 'Mlynská dolina 1A, 842 27 Bratislava, Slovakia', 'http://www.zoobratislava.sk/', None, (1000, 562)),
    "kamzik_bob": ('Bratislava Bobsleigh', 4.4, 48.1834457, 17.0994302, 'Cesta na Kamzík, 830 00 Nové Mesto, Slovakia', 'http://www.bobodraha.sk/', None, (889, 667)),
    "devin": ('Múzeum mesta Bratislavy – Hrad Devín', 4.7, 48.1738903, 16.9781171, 'Muránska 10, 841 10 Devín, Slovakia', 'https://hraddevin.mmb.sk/en/', None, (667, 667)),
    "senec": ('AQUAPARK Senec', 4.2, 48.220903, 17.4156841, 'Slnečné jazerá - sever, 903 01 Senec, Slovakia', 'https://www.aquaparksenec.sk/', None, (999, 667)),
    "bb_square": ('Námestie SNP, Banská Bystrica', None, 48.7351436, 19.145255, 'Námestie SNP, 974 01 Banská Bystrica, Slovakia', None, None, (500, 667)),
    "bojnice_castle": ('Bojnice Castle', 4.7, 48.7802456, 18.5775439, 'Zámok a okolie 1, 972 01 Bojnice, Slovakia', 'http://www.bojnicecastle.sk/', None, (889, 667)),
    "bojnice_zoo": ('Národná zoologická záhrada Bojnice', 4.4, 48.7811976, 18.5774772, 'Zámok a okolie 939/6, 972 01 Bojnice, Slovakia', 'http://www.zoobojnice.sk/', None, (1000, 667)),
    "habakuky": ('Habakuky', 4.2, 48.8791134, 19.2329435, 'Donovaly 83, 976 39 Donovaly, Slovakia', 'http://www.habakuky.eu/', None, (500, 667)),
    "donovaly_bob": ('Bobová dráha FunAréna Donovaly', 4.4, 48.8785376, 19.2367484, 'Donovaly 812, 976 39 Donovaly, Slovakia', 'https://www.funarena.sk/', None, (1000, 666)),
    "chz": ('Čiernohronská railway', 4.7, 48.7462689, 19.6573475, 'Hlavná 246/52, 976 52 Čierny Balog, Slovakia', 'http://www.chz.sk/', None, (889, 667)),
    "bystrianska": ('Bystrianska Cave', 4.6, 48.8400347, 19.5958323, 'Bystrianska jaskyňa, 977 01 Brezno, Slovakia', 'http://www.ssj.sk/sk/jaskyna/3-bystrianska-jaskyna', None, (889, 667)),
    "stiavnica_mine": ('Slovak Mining Museum - Mining Museum in Nature', 4.7, 48.4512622, 18.8885729, 'Jozefa Karola Hella 12, 969 01 Banská Štiavnica, Slovakia', 'http://www.muzeumbs.sk/', None, (500, 667)),
    "pocuvadlo": ('Počúvadlianske jazero', 4.7, 48.4075, 18.854444, '969 01 Banská Štiavnica, Slovakia', None, 'ChIJ8fNah6XNakcReQuq-jbWBnY', (1000, 562)),
    "tatralandia": ('Aquapark Tatralandia', 4.3, 49.1050372, 19.5725901, 'Ráztocká 21, 031 05 Liptovský Mikuláš, Slovakia', 'https://www.tatralandia.sk/', None, (1000, 562)),
    "hotel_ba": ('Home in the heart of the City', 4.6, 48.1443444, 17.1163235, 'Grösslingová 25, 811 09 Bratislava, Slovakia', None, 'ChIJNwZ_RUGJbEcR2UppHnoySuk', (640, 479)),
    "hotel_bb": ('Apartman DANKA', 4.6, 48.742965, 19.1575018, 'Cesta k nemocnici 47, 974 01 Banská Bystrica, Slovakia', None, None, (1000, 562)),
}


def google(k):
    name, rating, lat, lng, addr, web, pid, _ = G[k]
    q = quote(name if pid else f"{name}, {addr}")
    url = f"https://www.google.com/maps/search/?api=1&query={q}" + (f"&query_place_id={pid}" if pid else "")
    return {"name": name, "rating": rating, "reviews": None, "lat": lat, "lng": lng, "address": addr, "website": web, "place_id": pid,
            "maps_url": url, "nav_url": nav(lat, lng)}


def photo(k):
    w, h = G[k][7]
    return {"file": f"img/sk/{k}-1.jpg", "w": w, "h": h, "source_page": google(k)["maps_url"], "credit": "Google Maps listing photo"}


def att(k, name, hours, price_text, price_eur, estimate, time, kids, optional=False, sources=()):
    g = google(k)
    return {"id": k, "name": name, "hours": hours, "price_text": price_text, "price_czk": price_eur, "price_eur": price_eur,
            "estimate": estimate, "time": time, "kids": kids, "optional": optional, "google": g,
            "rating": {"source": "Google Maps", "score": g["rating"], "out_of": 5, "reviews": None, "url": g["maps_url"]},
            "photo": photo(k), "sources": [list(s) for s in sources]}


# ---------------------------------------------------------------- attractions
A = {}
A["michael_gate"] = att(
    "michael_gate", L("Old Town walk: Michael's Gate, Čumil and the Main Square", "סיור בעיר העתיקה: שער מיכאל, צ'ומיל והכיכר הראשית"),
    L("The streets are open all day. Michael's Tower (a small arms museum with a view gallery) keeps its own museum hours.",
      "הרחובות פתוחים כל היום. במגדל מיכאל (מוזיאון נשק קטן עם מרפסת תצפית) יש שעות פתיחה של מוזיאון."),
    L("Free (on foot). The tower's view gallery is a small extra ticket (not checked).",
      "חינם (ברגל). מרפסת התצפית במגדל היא כרטיס קטן נוסף (לא נבדק)."),
    0, True, L("2 h (9:30–11:30)", "שעתיים (9:30–11:30)"),
    L("A small, car-free old town that suits a 5- and a 7-year-old: the bronze Čumil peeking out of a manhole, the Napoleonic soldier leaning on "
      "a bench on the Main Square, the fountain, and Michael's Gate, the last of the town gates. The pale-blue Art Nouveau 'Blue Church' is "
      "2 minutes from the flat.",
      "עיר עתיקה קטנה ובלי מכוניות שמתאימה לילדים בני 5 ו-7: פסל הברונזה צ'ומיל שמציץ מתוך פתח ביוב, החייל של נפוליאון שנשען על ספסל "
      "בכיכר הראשית, המזרקה, ושער מיכאל – האחרון משערי העיר. 'הכנסייה הכחולה' בסגנון אר נובו נמצאת 2 דקות מהדירה."))
A["ba_castle"] = att(
    "ba_castle", L("Bratislava Castle and its gardens", "טירת ברטיסלבה והגנים שלה"),
    L("The grounds and the Baroque garden are open until the evening and free. The museum inside (SNM – Museum of History) has its own hours, "
      "and SNM museums usually close on Mondays – the plan uses only the free grounds.",
      "השטח והגן הבארוקי פתוחים עד הערב ובחינם. למוזיאון שבפנים (המוזיאון הלאומי – מוזיאון ההיסטוריה) יש שעות משלו, ומוזיאוני SNM "
      "בדרך כלל סגורים בימי שני – בתוכנית יש רק את השטח החינמי."),
    L("Grounds and gardens free. Museum inside (optional): family ticket €33 (2 adults + up to 3 children under 15); adults €14, children 6+ €7, "
      "under 6 free (snm.sk, 2026).",
      "השטח והגנים בחינם. המוזיאון בפנים (אופציונלי): כרטיס משפחתי 33 € (2 מבוגרים + עד 3 ילדים מתחת לגיל 15); מבוגר 14 €, ילד מגיל 6 7 €, "
      "מתחת לגיל 6 חינם (snm.sk, 2026)."),
    0, False, L("1 h (18:00–19:00)", "שעה (18:00–19:00)"),
    L("The big white castle with four corner towers above the Danube: lawns, the Baroque garden and a wide view over the river, the UFO bridge "
      "and Austria. A 20-minute walk up from the old town (steep cobbles at the end) or a 5-minute taxi to the gate.",
      "הטירה הלבנה הגדולה עם ארבעה מגדלי פינה מעל הדנובה: מדשאות, הגן הבארוקי ונוף רחב על הנהר, גשר ה-UFO ואוסטריה. 20 דקות הליכה "
      "בעלייה מהעיר העתיקה (אבני מרצפת תלולות בסוף) או 5 דקות במונית עד השער."),
    sources=[("SNM – Museum of History admission fees", "https://www.snm.sk/en/museums/museum-of-history/museum-of-history/visit/admission-fees")])
A["ufo"] = att(
    "ufo", L("UFO observation deck on the SNP bridge", "תצפית UFO על גשר SNP"),
    L("Open daily until late evening (check u-f-o.sk). Go up for the sunset, about 19:50 on 23 Aug.",
      "פתוח מדי יום עד שעות הערב המאוחרות (לבדוק ב-u-f-o.sk). לעלות לשקיעה, בסביבות 19:50 ב-23 באוגוסט."),
    L("Afternoon, evening and weekend prices: adults €12.50, children €9.30 (a child under 111 cm is free) → €34.30–43.60 for the family; "
      "20% off with the Bratislava CARD (u-f-o.sk, 2026).",
      "מחירי אחר הצהריים, הערב וסוף השבוע: מבוגר 12.50 €, ילד 9.30 € (ילד מתחת ל-111 ס\"מ חינם) ← 34.30–43.60 € למשפחה; "
      "20% הנחה עם Bratislava CARD (u-f-o.sk, 2026)."),
    43.6, False, L("45 min", "45 דקות"),
    L("A lift takes you 95 m up the bridge's 'flying saucer' to a deck high over the Danube, with the castle and the old town across the water. "
      "Short, spectacular and a 10-minute walk down from the castle hill.",
      "מעלית עולה 95 מטר ל'צלחת המעופפת' שעל עמוד הגשר, למרפסת גבוהה מעל הדנובה, עם הטירה והעיר העתיקה מעבר למים. קצר, מרהיב "
      "ו-10 דקות הליכה בירידה מגבעת הטירה."),
    sources=[("u-f-o.sk", "http://www.u-f-o.sk/")])
A["ba_zoo"] = att(
    "ba_zoo", L("Zoo Bratislava with DinoPark", "גן החיות של ברטיסלבה עם דינופארק"),
    L("Open daily in the season (March–November); be at the gate at opening on Tue 24 Aug, before the heat (hours on zoobratislava.sk).",
      "פתוח מדי יום בעונה (מרץ–נובמבר); להגיע לשער בפתיחה ביום ג' 24 באוגוסט, לפני החום (השעות ב-zoobratislava.sk)."),
    L("Family ticket (2 adults + 2 children 3–15) €33; adults €11, children €8; DinoPark is included (zoobratislava.sk, prices from 1 Apr 2026).",
      "כרטיס משפחתי (2 מבוגרים + 2 ילדים 3–15) 33 €; מבוגר 11 €, ילד 8 €; הדינופארק כלול (zoobratislava.sk, מחירים מ-1.4.2026)."),
    33, False, L("3–4 h (9:00–13:00)", "3–4 שעות (9:00–13:00)"),
    L("A green, partly shaded zoo in the Mlynská dolina woods with the DinoPark inside – life-size dinosaurs and a dinosaur playground, the "
      "highlight for a 5- and a 7-year-old. 12 minutes from the flat by taxi.",
      "גן חיות ירוק ומוצל בחלקו ביער מלינסקה דולינה, ובתוכו הדינופארק – דינוזאורים בגודל טבעי ומגרש משחקים של דינוזאורים, השיא לילדים "
      "בני 5 ו-7. 12 דקות במונית מהדירה."),
    sources=[("zoobratislava.sk", "http://www.zoobratislava.sk/")])
A["kamzik_bob"] = att(
    "kamzik_bob", L("Kamzík hill: summer bobsled by the TV tower", "גבעת קמזיק: מזחלת קיץ ליד מגדל הטלוויזיה"),
    L("In summer about 10:00–18:00, but the sources disagree on which days it runs (daily, weekends only, or Thursday–Sunday from September) – "
      "phone +421 918 683 202 before going.",
      "בקיץ בערך 10:00–18:00, אבל המקורות חלוקים באילו ימים היא פועלת (כל יום, רק בסופי שבוע, או חמישי–ראשון מספטמבר) – "
      "להתקשר ל-+421 918 683 202 לפני שיוצאים."),
    L("About €3–4 per ride (older price lists, ESTIMATE); a child rides with an adult.",
      "בערך 3–4 € לנסיעה (מחירונים ישנים, הערכה); ילד נוסע עם מבוגר."),
    16, True, L("1.5 h", "שעה וחצי"),
    L("A stainless-steel bobsled track down the forest slope under the TV tower: each child rides with a parent, who brakes. Woods and shade "
      "around the tower, cooler than the city on a hot afternoon; 15 minutes by taxi.",
      "מסלול מזחלת מנירוסטה במורד היער מתחת למגדל הטלוויזיה: כל ילד נוסע עם הורה שבולם. יער וצל סביב המגדל, קריר יותר מהעיר "
      "באחר צהריים חם; 15 דקות במונית."),
    optional=True, sources=[("panorama.sk – summer bobsled on Koliba", "http://www.panorama.sk/sk/sprievodca/bobova-draha/444"),
                            ("lanovky.sk – Kamzík", "https://www.lanovky.sk/sk/stredisko/zelezna-studnicka-koliba-kamzik")])
A["devin"] = att(
    "devin", L("Devín Castle, by boat on the Danube", "טירת דווין, בשיט על הדנובה"),
    L("Boat: in summer 10:00 from the passenger port on Fajnorovo nábrežie (7 min on foot from the flat), arriving 11:30 – check the 2027 days and "
      "times on lod.sk. Castle: April–September 10:00–19:00 (last entry 18:30), closed on Mondays (older official pages).",
      "שיט: בקיץ ב-10:00 מנמל הנוסעים ב-Fajnorovo nábrežie (7 דקות הליכה מהדירה), הגעה ב-11:30 – לבדוק את הימים והשעות של 2027 "
      "ב-lod.sk. טירה: אפריל–ספטמבר 10:00–19:00 (כניסה אחרונה 18:30), סגורה בימי שני (דפים רשמיים ישנים)."),
    L("Boat Bratislava → Devín one way: adults €23, children 2–12 €18 = €82 (lod.sk, 2026). Castle: family ticket €10; adults €5, children 6–14 "
      "€2.50, under 6 free (older official prices, ESTIMATE). Together €92.",
      "שיט ברטיסלבה ← דווין בכיוון אחד: מבוגר 23 €, ילד 2–12 18 € = 82 € (lod.sk, 2026). טירה: כרטיס משפחתי 10 €; מבוגר 5 €, ילד 6–14 "
      "2.50 €, מתחת לגיל 6 חינם (מחירים רשמיים ישנים, הערכה). יחד 92 €."),
    92, True, L("4 h with the boat (10:00–14:00)", "4 שעות עם השיט (10:00–14:00)"),
    L("Ruins on a high rock where the Morava meets the Danube, with Austria across the river: the little Maiden Tower on the cliff, walls to "
      "explore and wide lawns. The 1.5-hour boat ride up the Danube is the kids' part of the day; back by taxi in 20 minutes.",
      "חורבות על סלע גבוה במקום שבו המורבה נשפכת לדנובה, ואוסטריה מעבר לנהר: 'מגדל העלמה' הקטן על הצוק, חומות לחקור ומדשאות רחבות. "
      "השיט של שעה וחצי במעלה הדנובה הוא החלק של הילדים ביום; חזרה במונית ב-20 דקות."),
    sources=[("lod.sk – boat Bratislava–Devín", "https://www.lod.sk/en/cruises/sightseeing-cruises/bratislava-devin-bratislava"),
             ("Devín Castle (City Museum)", "https://hraddevin.mmb.sk/en/")])
A["senec"] = att(
    "senec", L("Aquapark Senec (optional on the way)", "אקווה-פארק סנץ (אופציונלי בדרך)"),
    L("Summer season, daily (aquaparksenec.sk). It is 20 minutes from the car pick-up at BTS and next to the motorway to Banská Bystrica.",
      "עונת הקיץ, מדי יום (aquaparksenec.sk). 20 דקות מאיסוף הרכב בשדה התעופה של ברטיסלבה וליד הכביש המהיר לבנסקה ביסטריצה."),
    L("3.5-hour ticket €21.90 at the desk (€20.90 online), day ticket €32.90 – the same for adults and children over 6; children under 6 free "
      "(at most 2 per adult) → about €66 for the family with the 3.5-hour ticket (aquaparksenec.sk, price list from 30 May 2026).",
      "כרטיס ל-3.5 שעות 21.90 € בקופה (20.90 € באינטרנט), כרטיס יומי 32.90 € – אותו מחיר למבוגר ולילד מעל גיל 6; ילדים מתחת לגיל 6 חינם "
      "(עד 2 לכל מבוגר) ← כ-66 € למשפחה בכרטיס ל-3.5 שעות (aquaparksenec.sk, מחירון מ-30.5.2026)."),
    65.7, False, L("3.5 h (11:00–14:30)", "3.5 שעות (11:00–14:30)"),
    L("Pools, water slides and children's pools by the Senec lakes – a swim that splits the drive from Bratislava (then 1h55 to the apartment). "
      "Leave nothing visible in the car.",
      "בריכות, מגלשות מים ובריכות ילדים ליד אגמי סנץ – שחייה שמחלקת את הנסיעה מברטיסלבה (ואחריה שעה ו-55 דקות לדירה). "
      "לא להשאיר שום דבר גלוי ברכב."),
    optional=True, sources=[("aquaparksenec.sk – price list", "https://www.aquaparksenec.sk/cennik-aquapark-1780074094")])
A["bb_square"] = att(
    "bb_square", L("Banská Bystrica main square (Námestie SNP)", "הכיכר הראשית של בנסקה ביסטריצה (נאמסטי SNP)"),
    L("Always open; cafés and ice cream until the evening.", "פתוחה תמיד; בתי קפה וגלידה עד הערב."),
    L("Free.", "חינם."), 0, False, L("1–1.5 h", "שעה עד שעה וחצי"),
    L("A long, car-free square of colourful old houses, a leaning clock tower and fountains – an easy first evening after the drive, 5 minutes by "
      "car (or 20 on foot) from the apartment.",
      "כיכר ארוכה בלי מכוניות עם בתים ישנים צבעוניים, מגדל שעון נטוי ומזרקות – ערב ראשון קל אחרי הנסיעה, 5 דקות ברכב (או 20 ברגל) מהדירה."))
A["bojnice_castle"] = att(
    "bojnice_castle", L("Bojnice Castle", "טירת בויניצה"),
    L("Guided tours through the day in summer (times on bojnicecastle.sk). Fri 27 Aug is a weekday – arrive early, tours fill up later.",
      "סיורים מודרכים לאורך היום בקיץ (השעות ב-bojnicecastle.sk). יום ו' 27 באוגוסט הוא יום חול – להגיע מוקדם, הסיורים מתמלאים מאוחר יותר."),
    L("Adults €16, children 6–15 €8, children 3–6 €4, under 3 free → €44 for the family (bojnicecastle.sk, 2026).",
      "מבוגר 16 €, ילד 6–15 8 €, ילד 3–6 4 €, מתחת לגיל 3 חינם ← 44 € למשפחה (bojnicecastle.sk, 2026)."),
    44, False, L("1.5 h (tour about 1 h)", "שעה וחצי (הסיור כשעה)"),
    L("Slovakia's fairy-tale castle: pointed towers, a moat, courtyards and a cave under the castle. The zoo is next door, so one car park serves both.",
      "טירת האגדות של סלובקיה: צריחים מחודדים, חפיר, חצרות ומערה מתחת לטירה. גן החיות צמוד, כך שחניה אחת מספיקה לשניהם."),
    sources=[("bojnicecastle.sk – entrance fee", "https://www.bojnicecastle.sk/en/entrance-fee")])
A["bojnice_zoo"] = att(
    "bojnice_zoo", L("Bojnice Zoo", "גן החיות של בויניצה"),
    L("Open daily (zoobojnice.sk).", "פתוח מדי יום (zoobojnice.sk)."),
    L("Family ticket (2 adults + 2 children up to 15) €35; adults €12, children 4–15 €7, under 4 free (zoobojnice.sk, 2026).",
      "כרטיס משפחתי (2 מבוגרים + 2 ילדים עד גיל 15) 35 €; מבוגר 12 €, ילד 4–15 7 €, מתחת לגיל 4 חינם (zoobojnice.sk, 2026)."),
    35, False, L("2.5 h", "שעתיים וחצי"),
    L("Slovakia's oldest zoo, on the wooded slope right next to the castle: big cats, bears and many more along shaded paths (some slopes).",
      "גן החיות הוותיק בסלובקיה, על המדרון המיוער ממש ליד הטירה: חתולים גדולים, דובים ועוד הרבה לאורך שבילים מוצלים (עם עליות)."),
    sources=[("zoobojnice.sk", "http://www.zoobojnice.sk/")])
A["habakuky"] = att(
    "habakuky", L("Habakuky fairy-tale village, Donovaly", "כפר האגדות הבקוקי, דונובלי"),
    L("In summer daily, about 10:00–18:00, with shows through the day (older press reports; check habakuky.eu).",
      "בקיץ מדי יום, בערך 10:00–18:00, עם הצגות לאורך היום (כתבות ישנות; לבדוק ב-habakuky.eu)."),
    L("€15 per person from age 3, under 3 €1 → €60 for the family (habakuky.eu; the site also shows an older list of €12.50 adult / €10.50 pupil – "
      "ESTIMATE).",
      "15 € לאדם מגיל 3, מתחת לגיל 3 1 € ← 60 € למשפחה (habakuky.eu; באתר מופיע גם מחירון ישן של 12.50 € למבוגר / 10.50 € לתלמיד – הערכה)."),
    60, True, L("3 h (10:00–13:00)", "3 שעות (10:00–13:00)"),
    L("A fairy-tale village in the Donovaly mountains built for children of about 3–10: costumed characters lead the kids through the houses with "
      "games, riddles and short shows (in Slovak, but easy to follow).",
      "כפר אגדות בהרי דונובלי שנבנה לילדים בני 3–10 בערך: דמויות בתחפושות מובילות את הילדים בין הבתים עם משחקים, חידות והצגות קצרות "
      "(בסלובקית, אבל קל לעקוב)."),
    sources=[("habakuky.eu", "https://www.habakuky.eu/")])
A["donovaly_bob"] = att(
    "donovaly_bob", L("Summer bobsled, FunArena Donovaly", "מזחלת קיץ, פאן-ארנה דונובלי"),
    L("In summer during the day (funarena.sk); a 5-minute walk from Habakuky.", "בקיץ במהלך היום (funarena.sk); 5 דקות הליכה מהבקוקי."),
    L("€6 per ride, 2 rides €11.50, the same for adults and children; children under 8 ride with an adult → about €23 for 2 sleds × 2 rides "
      "(funarena.sk; whether a child on an adult's sled pays is not stated – ESTIMATE).",
      "6 € לנסיעה, 2 נסיעות 11.50 €, אותו מחיר למבוגר ולילד; ילדים מתחת לגיל 8 נוסעים עם מבוגר ← כ-23 € ל-2 מזחלות × 2 נסיעות "
      "(funarena.sk; לא כתוב אם ילד על המזחלת של מבוגר משלם – הערכה)."),
    23, True, L("1 h", "שעה"),
    L("A rail bobsled down the Nová hoľa slope: each child rides with a parent, who controls the brake.",
      "מזחלת על מסילה במורד מדרון נובה הוליה: כל ילד נוסע עם הורה ששולט בבלם."),
    sources=[("funarena.sk", "https://www.funarena.sk/")])
A["chz"] = att(
    "chz", L("Čierny Hron forest railway, Čierny Balog", "רכבת היער של צ'יירני הרון, צ'יירני בלוג"),
    L("In 2026 the trains ran daily 28 Feb – 15 Sep; each departure needs at least 6 full-fare tickets. Check the 2027 timetable on chz.sk. "
      "Cash on the train, cards at the Čierny Balog office.",
      "ב-2026 הרכבות נסעו מדי יום מ-28.2 עד 15.9; כל יציאה צריכה לפחות 6 כרטיסים במחיר מלא. לבדוק את לוח הזמנים של 2027 ב-chz.sk. "
      "מזומן ברכבת, כרטיס אשראי במשרד בצ'יירני בלוג."),
    L("A return trip on one route: €15 basic, €7.50 reduced (children) → €45 for the family (chz.sk fares, 2026).",
      "נסיעה הלוך-חזור במסלול אחד: 15 € מלא, 7.50 € מוזל (ילדים) ← 45 € למשפחה (מחירון chz.sk, 2026)."),
    45, False, L("2–2.5 h", "שעתיים עד שעתיים וחצי"),
    L("A narrow-gauge forest railway: open wagons behind a small engine through the village – it famously crosses the football ground – and "
      "into the forest. Sunday 29 Aug is a public holiday (SNP Day): come early.",
      "רכבת יער צרה: קרונות פתוחים אחרי קטר קטן דרך הכפר – היא חוצה את מגרש הכדורגל, וזה המפורסם בה – ואל תוך היער. "
      "יום א' 29 באוגוסט הוא חג (יום ההתקוממות הלאומית): להגיע מוקדם."),
    sources=[("chz.sk – fares", "https://www.chz.sk/en/fares")])
A["bystrianska"] = att(
    "bystrianska", L("Bystrianska Cave", "מערת ביסטריאנסקה"),
    L("Summer tours every hour 9:00–16:00 (at least 4 visitors); check ssj.sk.", "בקיץ סיורים כל שעה 9:00–16:00 (לפחות 4 מבקרים); לבדוק ב-ssj.sk."),
    L("Adults €10, children 4–15 €5 → €30 for the family (ssj.sk, May 2026).", "מבוגר 10 €, ילד 4–15 5 € ← 30 € למשפחה (ssj.sk, מאי 2026)."),
    30, False, L("1 h", "שעה"),
    L("A short, easy cave tour with dripstones, 25 minutes from Čierny Balog; it is cold underground – bring jackets.",
      "סיור מערה קצר וקל עם נטיפים, 25 דקות מצ'יירני בלוג; קר מתחת לאדמה – להביא מעילים."),
    optional=True, sources=[("ssj.sk – Bystrianska Cave", "http://www.ssj.sk/sk/jaskyna/3-bystrianska-jaskyna")])
A["stiavnica_mine"] = att(
    "stiavnica_mine", L("Mining Museum in Nature, Banská Štiavnica", "מוזיאון הכרייה בטבע, בנסקה שטיאבניצה"),
    L("1 Jul – 31 Aug: daily, guided underground entries every hour 9:00–17:00 (muzeumbs.sk, 2026) – Mon 30 Aug fits.",
      "1.7–31.8: מדי יום, כניסות מודרכות למכרה כל שעה 9:00–17:00 (muzeumbs.sk, 2026) – יום ב' 30 באוגוסט מתאים."),
    L("Underground tour: adults about €14, reduced €7 (children over 6), under 6 free → about €35 for the family (2026 figures from a museum "
      "guide site, ESTIMATE; the museum's own price list could not be read).",
      "סיור במכרה: מבוגר כ-14 €, מוזל 7 € (ילדים מעל גיל 6), מתחת לגיל 6 חינם ← כ-35 € למשפחה (נתוני 2026 מאתר מדריך מוזיאונים, הערכה; "
      "את המחירון של המוזיאון עצמו לא ניתן היה לקרוא)."),
    35, True, L("2 h (tour 90–100 min)", "שעתיים (הסיור 90–100 דקות)"),
    L("Helmets, coats and lamps on, then into a real old mine: narrow galleries, mining machines and the story of the silver town. Underground it "
      "is 8–10 °C with about 130 steps – jackets and closed shoes; children under 15 stay with an adult.",
      "חובשים קסדות, לובשים מעילים ולוקחים פנסים, ונכנסים למכרה ישן אמיתי: מנהרות צרות, מכונות כרייה והסיפור של עיר הכסף. במכרה "
      "8–10 מעלות ובערך 130 מדרגות – מעילים ונעליים סגורות; ילדים מתחת לגיל 15 נשארים עם מבוגר."),
    sources=[("muzeumbs.sk", "http://www.muzeumbs.sk/"),
             ("museumsatlas.com – Mining Museum in Nature", "https://museumsatlas.com/en/slovakia/museum/banske-muzeum-v-prirode-banska-stiavnica/")])
A["pocuvadlo"] = att(
    "pocuvadlo", L("Počúvadlo lake", "אגם פוצ'ובדלו"),
    L("Open all the time; swimming in summer.", "פתוח תמיד; רחצה בקיץ."),
    L("Free to walk round; the swimming area may charge a small entry (not checked).", "ההליכה סביב האגם חינם; ייתכן שבאזור הרחצה יש דמי כניסה קטנים (לא נבדק)."),
    0, True, L("2.5 h (14:00–16:30)", "שעתיים וחצי (14:00–16:30)"),
    L("A small lake in the forest, 15 minutes from Banská Štiavnica: a grassy shore for swimming and paddling in fresh mountain water and an easy "
      "level path round the lake.",
      "אגם קטן ביער, 15 דקות מבנסקה שטיאבניצה: חוף דשא לשחייה ולשכשוך במים צלולים וקרירים של הרים ושביל קל ומישורי סביב האגם."))
A["tatralandia"] = att(
    "tatralandia", L("Aquapark Tatralandia (hot-day alternative)", "אקווה-פארק טטרלנדיה (חלופה ליום חם)"),
    L("Open daily in summer (tatralandia.sk).", "פתוח מדי יום בקיץ (tatralandia.sk)."),
    L("AQUA day ticket €40 (€38 online); children up to 6 free; summer price for children 6–12 €29–32 → about €105–112 for the family "
      "(tatralandia.sk, 2026).",
      "כרטיס יומי AQUA 40 € (38 € באינטרנט); ילדים עד גיל 6 חינם; מחיר קיץ לילד 6–12 29–32 € ← כ-105–112 € למשפחה (tatralandia.sk, 2026)."),
    105, False, L("A full day; 1h20 each way", "יום שלם; שעה ו-20 דקות לכל כיוון"),
    L("Slovakia's biggest water park, in the Liptov valley: many slides, a wave pool and children's areas. A swap for Day 7 on a very hot day, "
      "but it means 2h40 of driving.",
      "פארק המים הגדול בסלובקיה, בעמק ליפטוב: הרבה מגלשות, בריכת גלים ואזורים לילדים. החלפה ליום 7 ביום חם מאוד, אבל זה שעתיים ו-40 דקות נהיגה."),
    optional=True, sources=[("tatralandia.sk", "https://www.tatralandia.sk/")])

# ---------------------------------------------------------------- places on the routes
VIE = ("Vienna Airport (VIE)", 48.1179477, 16.5662578)
BTS = ("Bratislava Airport (BTS) – car", 48.1693871, 17.2073656)
HBA = ("Home in the heart of the City, Bratislava", 48.144346, 17.116323)
HBB = ("Apartmán Danka, Banská Bystrica", 48.743005, 19.15756)
ZOO = ("Zoo Bratislava + DinoPark", 48.1566878, 17.0757307)
KAM = ("Kamzík summer bobsled", 48.1834457, 17.0994302)
DEV = ("Devín Castle", 48.1738903, 16.9781171)
BOJ = ("Bojnice Castle and Zoo", 48.7802456, 18.5775439)
HAB = ("Habakuky and the Donovaly bobsled", 48.8791134, 19.2329435)
CHZ = ("Čierny Balog forest railway", 48.7462689, 19.6573475)
BYS = ("Bystrianska Cave", 48.8400347, 19.5958323)
STI = ("Mining Museum in Nature, Banská Štiavnica", 48.4512622, 18.8885729)
POC = ("Počúvadlo lake", 48.4075, 18.854444)


def day(n, title, trail, overnight, plan, atts, rt=None, no_drive=None):
    dt = START + datetime.timedelta(days=n - 1)
    d = {"day": n, "date": dt.isoformat(), "weekday": L(update.WD_EN[dt.weekday()], update.WD_HE[dt.weekday()]), "title": title, "trail": trail,
         "overnight": overnight, "plan": plan, "attractions": atts}
    if no_drive:
        d["no_drive_key"] = no_drive
    if rt:
        d["route"] = rt
    return d


OUT, BACK = {"en": "", "he": "", "flight": "out"}, {"en": "", "he": "", "flight": "back"}     # update.flight_lines() writes these
DAYS = [
    day(1, L("Evening flight to Vienna, taxi to the Bratislava flat (Sun 22)", "טיסת ערב לווינה, מונית לדירה בברטיסלבה (א' 22)"), "green", "hotel_ba", [
        OUT,
        L("After bags (about 22:00) a pre-booked taxi with 2 child seats (or your own 2 boosters) to the Bratislava flat: 65 km on the motorway, about "
          "50 min, ≈ €85 fixed price. Contactless check-in at about 23:00 (check-in runs until midnight – send the host the flight number and arrival "
          "time in advance), kids straight to bed.",
          "אחרי איסוף המזוודות (בסביבות 22:00) מונית שהוזמנה מראש עם 2 מושבי ילדים (או 2 הבוסטרים שלכם) לדירה בברטיסלבה: 65 ק\"מ בכביש "
          "המהיר, כ-50 דקות, כ-85 € במחיר קבוע. צ'ק-אין בלי מגע בסביבות 23:00 (הצ'ק-אין פתוח עד חצות – לשלוח למארח מראש את מספר הטיסה "
          "ושעת ההגעה), הילדים ישר למיטה.")], [],
        rt=route("d1", [VIE, HBA])),
    day(2, L("Old town on foot, the castle gardens and the UFO deck at sunset (Mon 23)", "העיר העתיקה ברגל, גני הטירה ותצפית ה-UFO בשקיעה (ב' 23)"),
        "yellow", "hotel_ba", [
        L("09:30 an easy start. 2 minutes to the Blue Church, then 10 minutes on foot into the old town: Michael's Gate, Čumil in his manhole, the "
          "Napoleonic soldier on the Main Square and the fountain; ice cream on the way (about 2 h).",
          "09:30 התחלה רגועה. 2 דקות לכנסייה הכחולה, ואז 10 דקות הליכה לעיר העתיקה: שער מיכאל, צ'ומיל בפתח הביוב, החייל של נפוליאון "
          "בכיכר הראשית והמזרקה; גלידה בדרך (כשעתיים)."),
        L("Lunch in the old town, then back to the flat for the hottest hours (A/C and rest); the riverside promenade is 10 minutes away.",
          "ארוחת צהריים בעיר העתיקה, ואז חזרה לדירה לשעות החמות (מזגן ומנוחה); הטיילת על הנהר במרחק 10 דקות."),
        L("17:30 a 5-minute taxi (or a 20-minute walk uphill) to Bratislava Castle: lawns, the Baroque garden and the view. The museum inside is optional "
          "(SNM museums usually close on Mondays).",
          "17:30 מונית של 5 דקות (או 20 דקות הליכה בעלייה) לטירת ברטיסלבה: מדשאות, הגן הבארוקי והנוף. המוזיאון בפנים אופציונלי "
          "(מוזיאוני SNM בדרך כלל סגורים בימי שני)."),
        L("19:15 walk down (10 min) to the SNP bridge and take the lift up to the UFO deck for the sunset (about 19:50); dinner nearby, then a 15-minute "
          "walk or a short taxi back.",
          "19:15 ירידה ברגל (10 דקות) לגשר SNP ועלייה במעלית לתצפית ה-UFO לשקיעה (בסביבות 19:50); ארוחת ערב בסביבה, ואז 15 דקות הליכה "
          "או מונית קצרה חזרה.")],
        ["michael_gate", "ba_castle", "ufo"], no_drive="no_drive_city"),
    day(3, L("Zoo Bratislava with DinoPark, an afternoon rest, optional Kamzík bobsled (Tue 24)", "גן החיות של ברטיסלבה עם דינופארק, מנוחה, מזחלת בקמזיק כאופציה (ג' 24)"),
        "yellow", "hotel_ba", [
        L("08:45 taxi (12 min, ≈ €12) to Zoo Bratislava, at the gate at opening. The animals first, then the DinoPark (in the ticket) before the midday "
          "heat; lunch at the zoo.",
          "08:45 מונית (12 דקות, כ-12 €) לגן החיות של ברטיסלבה, בשער בפתיחה. קודם החיות, ואז הדינופארק (כלול בכרטיס) לפני חום הצהריים; "
          "ארוחת צהריים בגן החיות."),
        L("About 13:00 taxi back to the flat; rest with the A/C.", "בסביבות 13:00 מונית חזרה לדירה; מנוחה עם המזגן."),
        L("Optional, 16:30: taxi (15 min) up Kamzík hill for the summer bobsled through the forest, cooler than the city. Phone first – the sources disagree "
          "on the weekday hours. Taxi back for dinner near the flat.",
          "אופציונלי, 16:30: מונית (15 דקות) לגבעת קמזיק למזחלת הקיץ ביער, קריר יותר מהעיר. להתקשר קודם – המקורות חלוקים לגבי השעות "
          "באמצע השבוע. מונית חזרה לארוחת ערב ליד הדירה.")],
        ["ba_zoo", "kamzik_bob"], rt=route("d3", [HBA, ZOO, HBA, KAM, HBA])),
    day(4, L("By boat up the Danube to Devín Castle (Wed 25)", "בשיט במעלה הדנובה לטירת דווין (ד' 25)"), "yellow", "hotel_ba", [
        L("09:40 walk 7 minutes to the passenger port on Fajnorovo nábrežie; 10:00 the LOD boat up the Danube to Devín (1.5 h). Buy the tickets online or "
          "at the port office, and check the 2027 days and times on lod.sk.",
          "09:40 הליכה של 7 דקות לנמל הנוסעים ב-Fajnorovo nábrežie; 10:00 הספינה של LOD במעלה הדנובה לדווין (שעה וחצי). לקנות כרטיסים "
          "באינטרנט או במשרד בנמל, ולבדוק את הימים והשעות של 2027 ב-lod.sk."),
        L("11:30–13:30 Devín Castle: the cliff-top ruins, the Maiden Tower and the lawns where the Morava meets the Danube; a picnic or lunch in the village.",
          "11:30–13:30 טירת דווין: החורבות על הצוק, 'מגדל העלמה' והמדשאות במקום שבו המורבה פוגשת את הדנובה; פיקניק או ארוחת צהריים בכפר."),
        L("About 14:00 a taxi back to the flat (20 min, ≈ €20); rest and pack. Evening: a last walk in the old town.",
          "בסביבות 14:00 מונית חזרה לדירה (20 דקות, כ-20 €); מנוחה ואריזה. בערב: הליכה אחרונה בעיר העתיקה.")],
        ["devin"], rt=route("d4", [DEV, HBA])),
    day(5, L("Car at Bratislava Airport, drive to Banská Bystrica (Thu 26)", "רכב בשדה התעופה של ברטיסלבה, נסיעה לבנסקה ביסטריצה (ה' 26)"), "green", "hotel_bb", [
        L("10:00 check out and take a taxi with your boosters to Bratislava Airport (13 min, ≈ €20). 10:30 pick up the car at the Alamo desk in the terminal "
          "(open 08:00–21:00) and fit the 2 boosters.",
          "10:00 צ'ק-אאוט ומונית עם הבוסטרים לשדה התעופה של ברטיסלבה (13 דקות, כ-20 €). 10:30 איסוף הרכב בדלפק Alamo בטרמינל "
          "(פתוח 08:00–21:00) והתקנת 2 הבוסטרים."),
        L("Drive 2h03 (201 km) via Trnava, Nitra and Zvolen (D1 motorway, then the R1 expressway) with a lunch stop; arrive at about 13:45–14:15 "
          "(check-in from 14:00, arranged with the host in advance – there is no reception). Groceries on the way.",
          "נסיעה של שעתיים ו-3 דקות (201 ק\"מ) דרך טרנבה, ניטרה וזבולן (כביש מהיר D1 ואחריו כביש R1) עם עצירה לארוחת צהריים; הגעה בסביבות "
          "13:45–14:15 (צ'ק-אין מ-14:00, בתיאום מראש עם המארח – אין קבלה). קניות בדרך."),
        L("Optional instead of the straight drive: Aquapark Senec, 20 minutes from the airport, 11:00–14:30 with the 3.5-hour ticket, then 1h55 to the "
          "apartment (arrive about 16:30).",
          "אופציה במקום הנסיעה הישירה: אקווה-פארק סנץ, 20 דקות מהשדה, 11:00–14:30 עם כרטיס ל-3.5 שעות, ואז שעה ו-55 דקות לדירה "
          "(הגעה בסביבות 16:30)."),
        L("17:00 the main square, Námestie SNP: colourful houses, the leaning clock tower and fountains; ice cream and dinner in town.",
          "17:00 הכיכר הראשית, נאמסטי SNP: בתים צבעוניים, מגדל השעון הנטוי ומזרקות; גלידה וארוחת ערב בעיר.")],
        ["bb_square", "senec"], rt=route("d5", [HBA, BTS, HBB])),
    day(6, L("Bojnice: the fairy-tale castle and Slovakia's oldest zoo (Fri 27)", "בויניצה: טירת האגדות וגן החיות הוותיק בסלובקיה (ו' 27)"), "blue", "hotel_bb", [
        L("08:45 drive 1h13 (84 km) to Bojnice and park once for both.", "08:45 נסיעה של שעה ו-13 דקות (84 ק\"מ) לבויניצה, וחניה אחת לשניהם."),
        L("10:00 the castle tour (about 1 h; tickets at the gate), then lunch near the castle.", "10:00 הסיור בטירה (כשעה; כרטיסים בשער), ואז ארוחת צהריים ליד הטירה."),
        L("13:00–15:30 Bojnice Zoo, right next to the castle.", "13:00–15:30 גן החיות של בויניצה, ממש ליד הטירה."),
        L("16:00 drive back (1h15); dinner at the apartment.", "16:00 נסיעה חזרה (שעה ו-15 דקות); ארוחת ערב בדירה.")],
        ["bojnice_castle", "bojnice_zoo"], rt=route("d6", [HBB, BOJ, HBB])),
    day(7, L("Habakuky fairy-tale village and the Donovaly bobsled (Sat 28)", "כפר האגדות הבקוקי ומזחלת הקיץ בדונובלי (ש' 28)"), "blue", "hotel_bb", [
        L("09:30 drive 30 minutes (26 km) to Donovaly.", "09:30 נסיעה של 30 דקות (26 ק\"מ) לדונובלי."),
        L("10:00–13:00 Habakuky: the fairy-tale village with costumed characters, games and shows.", "10:00–13:00 הבקוקי: כפר האגדות עם דמויות בתחפושות, משחקים והצגות."),
        L("Lunch at Donovaly, then the summer bobsled (2 rides, each child on a parent's sled) and the playgrounds by the slope.",
          "ארוחת צהריים בדונובלי, ואז מזחלת הקיץ (2 נסיעות, כל ילד על המזחלת של הורה) ומגרשי המשחקים ליד המדרון."),
        L("15:00 back to the apartment (30 min); a quiet evening. On a very hot day, swap the whole day for Aquapark Tatralandia (1h20 each way).",
          "15:00 חזרה לדירה (30 דקות); ערב שקט. ביום חם מאוד אפשר להחליף את כל היום באקווה-פארק טטרלנדיה (שעה ו-20 דקות לכל כיוון).")],
        ["habakuky", "donovaly_bob", "tatralandia"], rt=route("d7", [HBB, HAB, HBB])),
    day(8, L("Čierny Hron forest railway, optional Bystrianska Cave (Sun 29, public holiday)", "רכבת היער של צ'יירני הרון, מערת ביסטריאנסקה כאופציה (א' 29, חג)"),
        "blue", "hotel_bb", [
        L("09:00 drive 51 minutes (48 km) to Čierny Balog. Sunday 29 Aug is SNP Day, a public holiday – come early and buy the tickets at the station office "
          "(cards) or on the train (cash).",
          "09:00 נסיעה של 51 דקות (48 ק\"מ) לצ'יירני בלוג. יום א' 29 באוגוסט הוא יום ההתקוממות הלאומית, חג – להגיע מוקדם ולקנות כרטיסים "
          "במשרד בתחנה (אשראי) או ברכבת (מזומן)."),
        L("10:00–12:30 the forest railway: a return trip on one route with a stop at the far end; lunch in Čierny Balog.",
          "10:00–12:30 רכבת היער: נסיעה הלוך-חזור במסלול אחד עם עצירה בקצה; ארוחת צהריים בצ'יירני בלוג."),
        L("Optional, 13:30: Bystrianska Cave (25 min away; tours every hour; jackets).", "אופציונלי, 13:30: מערת ביסטריאנסקה (25 דקות משם; סיורים כל שעה; מעילים)."),
        L("15:30 drive back to Banská Bystrica (42 min).", "15:30 נסיעה חזרה לבנסקה ביסטריצה (42 דקות).")],
        ["chz", "bystrianska"], rt=route("d8", [HBB, CHZ, BYS, HBB])),
    day(9, L("Banská Štiavnica: into an old silver mine, then Počúvadlo lake (Mon 30)", "בנסקה שטיאבניצה: לתוך מכרה כסף ישן, ואז אגם פוצ'ובדלו (ב' 30)"),
        "blue", "hotel_bb", [
        L("09:00 drive 42 minutes (50 km) to the Mining Museum in Nature above Banská Štiavnica.", "09:00 נסיעה של 42 דקות (50 ק\"מ) למוזיאון הכרייה בטבע מעל בנסקה שטיאבניצה."),
        L("10:00 the underground tour (90–100 min; helmets, coats and lamps provided; 8–10 °C – jackets and closed shoes), then the open-air exhibits.",
          "10:00 הסיור במכרה (90–100 דקות; קסדות, מעילים ופנסים במקום; 8–10 מעלות – מעילים ונעליים סגורות), ואחריו התערוכה בחוץ."),
        L("Lunch in Banská Štiavnica, the old silver-mining town.", "ארוחת צהריים בבנסקה שטיאבניצה, עיר כריית הכסף העתיקה."),
        L("14:00–16:30 Počúvadlo lake (12 min): swimming and the easy path round the lake. 17:00 drive back (55 min) and pack for tomorrow.",
          "14:00–16:30 אגם פוצ'ובדלו (12 דקות): שחייה והשביל הקל סביב האגם. 17:00 נסיעה חזרה (55 דקות) ואריזה למחר.")],
        ["stiavnica_mine", "pocuvadlo"], rt=route("d9", [HBB, STI, POC, HBB])),
    day(10, L("Drive to Bratislava Airport, taxi to Vienna, flight home (Tue 31)", "נסיעה לשדה התעופה של ברטיסלבה, מונית לווינה, טיסה הביתה (ג' 31)"), "green", None, [
        BACK,
        L("07:45 leave the apartment (check-out by 10:00 – agree the key handover with the host). Drive 2h05 (205 km) back to Bratislava Airport with one "
          "short stop, and fill the tank near the airport (full-to-full).",
          "07:45 יציאה מהדירה (צ'ק-אאוט עד 10:00 – לתאם עם המארח את מסירת המפתח). נסיעה של שעתיים ו-5 דקות (205 ק\"מ) חזרה לשדה התעופה "
          "של ברטיסלבה עם עצירה קצרה אחת, ומילוי מיכל ליד השדה (מלא-מלא)."),
        L("Return the car at the Alamo desk by 10:30 (exactly 5 rental days), then the pre-booked taxi with child seats to Vienna Airport (about 50 min, "
          "≈ €90); check in by about 12:00, two hours before the 14:00 departure. Lunch at the terminal.",
          "החזרת הרכב בדלפק Alamo עד 10:30 (בדיוק 5 ימי השכרה), ואז מונית שהוזמנה מראש עם מושבי ילדים לשדה התעופה של וינה (כ-50 דקות, "
          "כ-90 €); צ'ק-אין עד 12:00 בערך, שעתיים לפני ההמראה ב-14:00. ארוחת צהריים בטרמינל.")],
        [], rt=route("d10", [HBB, BTS, VIE])),
]
MODES = {"D1": "taxi", "D3": "taxi", "D4": "taxi", "D5": "taxi to BTS, then car", "D6": "car", "D7": "car", "D8": "car", "D9": "car",
         "D10": "car to BTS, then taxi"}
car_km = round(sum(l["km"] for d in DAYS if d.get("route") for i, l in enumerate(d["route"]["legs"])
                   if MODES[f"D{d['day']}"] == "car" or (MODES[f"D{d['day']}"].startswith("taxi to") and i > 0)
                   or (MODES[f"D{d['day']}"].startswith("car to") and i < len(d["route"]["legs"]) - 1)), 1)
fuel_km = int(car_km * 1.08) + 1                       # as the other trips: + 8 % for town driving and detours
fuel_eur = round(fuel_km * 0.065 * 1.543)              # 6.5 l/100 km, petrol €1.543/l (EU Oil Bulletin, 21 Dec 2026)
att_eur = round(sum(a["price_eur"] for a in A.values() if not a["optional"]))

# ---------------------------------------------------------------- hotels
def booking(slug, ci, co):
    return (f"https://www.booking.com/hotel/sk/{slug}.html?checkin={ci}&checkout={co}&no_rooms=1&group_adults=2&group_children=2&age=5&age=7"
            "&selected_currency=EUR")


def hotel(k, name, slug, ci, co, price, sc, rv, area, room, ac, alt):
    n = (datetime.date.fromisoformat(co) - datetime.date.fromisoformat(ci)).days
    g, burl = google(k), booking(slug, ci, co)
    return {"id": k, "gkey": k, "name": name, "area": area, "checkin": ci, "checkout": co, "nights": n, "total_eur": price,
            "booking_score": sc, "booking_reviews": rv, "booking_url": burl, "room": room, "ac": ac, "alt": alt, "google": g,
            "photos": [photo(k)], "price_per_night_eur": round(price / n, 2),
            "ratings": [{"source": "Booking.com", "score": sc, "out_of": 10, "reviews": rv, "url": burl},
                        {"source": "Google Maps", "score": g["rating"], "out_of": 5, "reviews": None, "url": g["maps_url"]}]}


HOTELS = [
    hotel("hotel_ba", "Home in the heart of the City", "home-in-the-heart-of-the-city", "2027-08-22", "2027-08-26", 404.0, 9.2, 93,
          L("Bratislava Old Town, Grösslingová 25: 2 minutes from the Blue Church, about 10 minutes on foot to the Main Square and Michael's Gate, "
            "7 minutes to the Danube boat port; 65 km / 51 min by taxi from Vienna Airport, 13 min to Bratislava Airport for the car",
            "העיר העתיקה של ברטיסלבה, Grösslingová 25: 2 דקות מהכנסייה הכחולה, כ-10 דקות הליכה לכיכר הראשית ולשער מיכאל, 7 דקות לנמל "
            "הספינות על הדנובה; 65 ק\"מ / 51 דקות במונית משדה התעופה של וינה, 13 דקות לשדה התעופה של ברטיסלבה לאיסוף הרכב"),
          L("One-bedroom apartment, 66 m², for up to 4 (a bedroom and a sofa bed): kitchen, washing machine, balcony. Stairs only. Free cancellation "
            "until 7 Aug 2027. Check-in 15:00–00:00 (private, contactless), check-out by 10:00; children up to 10 stay free on existing beds. "
            "LATE ARRIVAL: you arrive at about 23:00 – inside the check-in hours, but send the host your flight number and arrival time right after booking.",
            "דירת חדר שינה אחד, 66 מ\"ר, עד 4 אנשים (חדר שינה וספה נפתחת): מטבח, מכונת כביסה, מרפסת. מדרגות בלבד. ביטול חינם עד 7.8.2027. "
            "צ'ק-אין 15:00–00:00 (פרטי, בלי מגע), צ'ק-אאוט עד 10:00; ילדים עד גיל 10 חינם במיטות הקיימות. הגעה מאוחרת: מגיעים בסביבות 23:00 – "
            "בתוך שעות הצ'ק-אין, אבל לשלוח למארח את מספר הטיסה ושעת ההגעה מיד אחרי ההזמנה."),
          L("Air conditioning confirmed at room level (Booking room facilities, 28 Dec 2026: 'Air conditioning').",
            "מיזוג אוויר מאושר ברמת החדר (מתקני החדר ב-Booking, 28.12.2026: 'מיזוג אוויר')."),
          L("Checked 28 Dec 2026 for 22–26 Aug (free cancellation and air conditioning, price for 2 adults + 2 children): Apartment Caroline – Old Town, "
            "Laurinská 10, 35 m² €413.60 (Booking 8.9, 155 reviews; free cancellation until 14 Aug) – smaller. The Hive Apartment Old Town €520 "
            "(9.8, 23 reviews). Palace Apartments, Michalská 3 €530 (8.8, 6,323 reviews). Self check-in apartments by Amber €539.60 (8.6, 850 reviews).",
            "נבדק ב-28.12.2026 ל-22–26 באוגוסט (ביטול חינם ומיזוג, מחיר ל-2 מבוגרים + 2 ילדים): Apartment Caroline – Old Town, Laurinská 10, "
            "35 מ\"ר, 413.60 € (Booking 8.9, 155 ביקורות; ביטול חינם עד 14.8) – קטנה יותר. The Hive Apartment Old Town 520 € (9.8, 23 ביקורות). "
            "Palace Apartments, Michalská 3, 530 € (8.8, 6,323 ביקורות). Self check-in apartments by Amber 539.60 € (8.6, 850 ביקורות).")),
    hotel("hotel_bb", "Apartmán Danka", "apartman-danka", "2027-08-26", "2027-08-31", 690.0, 9.7, 77,
          L("Banská Bystrica, Cesta k nemocnici 47: a quiet street 1.3 km from the main square (5 min by car), free private parking. From here: "
            "Donovaly 30 min, Banská Štiavnica 42 min, Čierny Balog 51 min, Bojnice 1h13; 201 km / 2h03 from Bratislava Airport",
            "בנסקה ביסטריצה, Cesta k nemocnici 47: רחוב שקט 1.3 ק\"מ מהכיכר הראשית (5 דקות ברכב), חניה פרטית חינם. מכאן: דונובלי 30 דקות, "
            "בנסקה שטיאבניצה 42 דקות, צ'יירני בלוג 51 דקות, בויניצה שעה ו-13 דקות; 201 ק\"מ / שעתיים ו-3 דקות משדה התעופה של ברטיסלבה"),
          L("Two-bedroom apartment, 70 m², for up to 4: kitchenette, mountain view, free private parking. Stairs only. Free cancellation until 20 Aug 2027. "
            "Check-in from 14:00, check-out by 10:00; there is no reception, so arrange the check-in time with the host in advance. The property asks "
            "for payment by bank transfer before arrival – pay only once the cancellation terms are confirmed in writing.",
            "דירת שני חדרי שינה, 70 מ\"ר, עד 4 אנשים: מטבחון, נוף להרים, חניה פרטית חינם. מדרגות בלבד. ביטול חינם עד 20.8.2027. צ'ק-אין "
            "מ-14:00, צ'ק-אאוט עד 10:00; אין קבלה, ולכן לתאם מראש עם המארח את שעת ההגעה. המקום מבקש תשלום בהעברה בנקאית לפני ההגעה – "
            "לשלם רק אחרי שתנאי הביטול אושרו בכתב."),
          L("Air conditioning confirmed at room level (Booking room list, 28 Dec 2026: 'Air conditioning', a single-room unit – the second bedroom may "
            "be warmer).",
            "מיזוג אוויר מאושר ברמת החדר (רשימת החדרים ב-Booking, 28.12.2026: 'מיזוג אוויר', יחידה לחדר אחד – חדר השינה השני עלול להיות חם יותר)."),
          L("Checked 28 Dec 2026 for 26–31 Aug (free cancellation and air conditioning): a one-bedroom new-build flat in the centre ('2 izbový luxusný "
            "apartmán v novostavbe v centre mesta'), 55 m², free parking €665 (Booking 9.8, 30 reviews; free cancellation until 11 Aug) – €25 less, "
            "but one bedroom. Vila Dolná €738 (8.1, 55 reviews). L69 Apartments – Angel's Apartment €880 (9.4, 192 reviews). Imperial Residence "
            "€965.50 (9.6, 129 reviews).",
            "נבדק ב-28.12.2026 ל-26–31 באוגוסט (ביטול חינם ומיזוג): דירת חדר שינה אחד בבניין חדש במרכז ('2 izbový luxusný apartmán v novostavbe "
            "v centre mesta'), 55 מ\"ר, חניה חינם, 665 € (Booking 9.8, 30 ביקורות; ביטול חינם עד 11.8) – 25 € פחות, אבל חדר שינה אחד. "
            "Vila Dolná 738 € (8.1, 55 ביקורות). L69 Apartments – Angel's Apartment 880 € (9.4, 192 ביקורות). Imperial Residence 965.50 € "
            "(9.6, 129 ביקורות).")),
]

# ---------------------------------------------------------------- car (discovercars.com offer 28P9, 28 Dec 2026)
CAR_EUR, SEATS_EUR = 147.92, 212.18
CAR = {
    "lines": [
        [L("Škoda Octavia or similar (intermediate), automatic, Alamo, 5 days, Thu 26 – Tue 31 Aug (discovercars.com, 28 Dec 2026)",
           "סקודה אוקטביה או דומה (בינונית), אוטומטית, Alamo, 5 ימים, ה' 26 – ג' 31 באוגוסט (discovercars.com, 28.12.2026)"), CAR_EUR, False],
        [L("2 booster seats from Alamo (€106.09 each for the rental; €0 if you bring your own – you need them in the Bratislava taxis too)",
           "2 בוסטרים מ-Alamo (106.09 € כל אחד לכל תקופת ההשכרה; 0 € אם מביאים משלכם – צריך אותם גם במוניות בברטיסלבה)"), SEATS_EUR, False],
        [L("Cross-border fee (the car stays in Slovakia)", "עמלת מעבר גבול (הרכב נשאר בסלובקיה)"), 0, False],
        [L("One-way fee (pick-up and return at Bratislava Airport)", "עמלת החזרה במקום אחר (איסוף והחזרה בשדה התעופה של ברטיסלבה)"), 0, False]],
    "text": L(
        "Pick-up at Bratislava Airport (BTS, desk in the terminal) Thu 26 Aug 10:30, after a 13-min taxi from the Bratislava flat; return there Tue 31 Aug "
        "by 10:30 = 5 rental days. The car is needed only from Day 5, and hiring it in Slovakia avoids a cross-border one-way fee from Vienna; a taxi "
        "links the two airports (about 50 min). Cheapest suitable offer from a well-known company on discovercars.com (28 Dec 2026; driver living in "
        "Israel, age 35): Alamo, Škoda Octavia or similar, automatic, €147.92 for 5 days (full refund up to 48 h before pick-up; unlimited km; "
        "full-to-full fuel; CDW and theft protection with €1,000 excess; €1,143.37 deposit on a credit card; supplier rating 8.8). Alamo desk hours "
        "08:00–21:00, so both times are inside them. The Octavia's big boot (DiscoverCars lists 3 bags) takes 2 large suitcases + 2 trolleys with 2 "
        "high-back boosters on the rear seat. Other big brands: Enterprise Octavia €158.31; the cheapest estates (Thrifty Ford Focus estate €303.00) "
        "cost twice as much. Cheaper offers from small brokers were left out.",
        "איסוף בשדה התעופה של ברטיסלבה (BTS, דלפק בטרמינל) ביום ה' 26 באוגוסט ב-10:30, אחרי 13 דקות מונית מהדירה בברטיסלבה; החזרה שם "
        "ביום ג' 31 באוגוסט עד 10:30 = 5 ימי השכרה. צריך את הרכב רק מיום 5, והשכרה בסלובקיה חוסכת עמלת מעבר גבול והחזרה במקום אחר מווינה; "
        "מונית מחברת בין שני שדות התעופה (כ-50 דקות). ההצעה הזולה המתאימה מחברה מוכרת ב-discovercars.com (28.12.2026; נהג תושב ישראל, "
        "גיל 35): Alamo, סקודה אוקטביה או דומה, אוטומטית, 147.92 € ל-5 ימים (החזר מלא עד 48 שעות לפני האיסוף; קילומטראז' בלי הגבלה; דלק "
        "מלא-מלא; ביטוח CDW והגנה מגניבה עם השתתפות עצמית 1,000 €; פיקדון 1,143.37 € בכרטיס אשראי; דירוג הספק 8.8). שעות הדלפק של Alamo "
        "08:00–21:00, כך ששתי השעות בתוכן. תא המטען הגדול של האוקטביה (ב-DiscoverCars רשומות 3 מזוודות) מכיל 2 מזוודות גדולות ו-2 טרולים, "
        "עם 2 בוסטרים עם גב במושב האחורי. חברות גדולות אחרות: Enterprise אוקטביה 158.31 €; הסטיישנים הזולים (Thrifty פורד פוקוס סטיישן "
        "303.00 €) עולים כפול. הצעות זולות יותר של מתווכים קטנים לא נכללו."),
    "pickup": {"place": "Bratislava Airport (BTS) – Alamo desk in the terminal", "lat": BTS[1], "lng": BTS[2], "when": "2027-08-26T10:30", "nav_url": nav(BTS[1], BTS[2])},
    "dropoff": {"place": "Bratislava Airport (BTS) – Alamo desk in the terminal", "lat": BTS[1], "lng": BTS[2], "when": "2027-08-31T10:30", "nav_url": nav(BTS[1], BTS[2])},
}
DRIVING = [
    L("Bratislava (Days 1–4) without a car: the old town is a short walk from the flat; taxis for the zoo, Kamzík and the ride back from Devín – "
      "taxi apps work in Bratislava. Bring your 2 boosters (you need them in the car anyway).",
      "ברטיסלבה (ימים 1–4) בלי רכב: העיר העתיקה במרחק הליכה קצר מהדירה; מוניות לגן החיות, לקמזיק ולחזרה מדווין – אפליקציות מוניות "
      "עובדות בברטיסלבה. להביא את 2 הבוסטרים (ממילא תצטרכו אותם ברכב)."),
    L("Slovak motorway e-vignette: normally included with a Slovak rental car (if not: 10 days €10.80 in 2026, only at eznamka.sk – resellers add "
      "about €9). The Day 10 taxi to Vienna pays the Austrian tolls itself.",
      "וינייטה אלקטרונית לכבישים מהירים: בדרך כלל כלולה ברכב שכור סלובקי (אם לא – 10 ימים 10.80 € ב-2026, רק ב-eznamka.sk – משווקים "
      "אחרים מוסיפים כ-9 €). המונית לווינה ביום 10 משלמת בעצמה את האגרות באוסטריה."),
    L("Children under 150 cm and under 36 kg must sit in a child seat. High-back boosters suit ages 5 and 7.",
      "ילדים מתחת ל-150 ס\"מ ומתחת ל-36 ק\"ג חייבים מושב בטיחות. בוסטר עם גב מתאים לגילאי 5 ו-7."),
    L("Headlights on day and night. Zero alcohol. Speed limits 50 / 90 / 130 km/h.", "אורות דולקים יום ולילה. אפס אלכוהול. מהירות 50 / 90 / 130 קמ\"ש."),
    L("Petrol ≈ €1.54/l (EU Oil Bulletin, 21 Dec 2026).", "דלק כ-1.54 € לליטר (דוח הנפט של האיחוד, 21.12.2026)."),
]

# ---------------------------------------------------------------- UI: the Czech texts, with the place-specific ones replaced
UI = copy.deepcopy(CZ["ui"])
for lang, vals in (("en", dict(
        bases_s="Bratislava flat 4 + Banská Bystrica 5 nights", sec_car="Car (Slovakia only)", dates="Dates", window="10-day window",
        prague="Bratislava 4 nights", lipno="Banská Bystrica 5 nights", airport_n="Bratislava 4 nights", lipno_n="Banská Bystrica 5 nights",
        no_drive_city="No car in Bratislava; on foot and by taxi.", no_drive_free="Free day.", no_drive_air="Taxi from the terminal to the Bratislava flat.",
        no_drive_walk="No driving today.", plan_eve="evening arrival, taxi to the Bratislava flat",
        legend="LIVE = live price found 28 Dec 2026 (ratings: Oct–Dec 2026) · EST = estimate · CHECKED = official or 2026 ticket price. EUR (Slovakia uses the euro).",
        next_t="Slovakia v1 is in the mobile web app next to the other trips (choose it at the top). Tell me what to change and I'll make the next version.",
        trails={"red": "", "blue": "Banská Bystrica", "green": "Travel day", "yellow": "Bratislava"})),
        ("he", dict(
        bases_s="דירה בברטיסלבה 4 + בנסקה ביסטריצה 5 לילות", sec_car="רכב (סלובקיה בלבד)", dates="תאריכים", window="חלון של 10 ימים",
        prague="ברטיסלבה 4 לילות", lipno="בנסקה ביסטריצה 5 לילות", airport_n="ברטיסלבה 4 לילות", lipno_n="בנסקה ביסטריצה 5 לילות",
        no_drive_city="בלי רכב בברטיסלבה; ברגל ובמוניות.", no_drive_free="יום חופשי.", no_drive_air="מונית מהטרמינל לדירה בברטיסלבה.",
        no_drive_walk="בלי נהיגה היום.", plan_eve="נחיתה בערב, מונית לדירה בברטיסלבה",
        legend="חי = מחיר חי מ-28.12.2026 (דירוגים: אוקטובר–דצמבר 2026) · הערכה = הערכה · נבדק = מחיר כרטיס רשמי או מ-2026. אירו (בסלובקיה משתמשים באירו).",
        next_t="סלובקיה גרסה 1 נמצאת באפליקציית הטלפון ליד שאר הטיולים (בוחרים למעלה). כתבו לי מה לשנות ואכין את הגרסה הבאה.",
        trails={"red": "", "blue": "בנסקה ביסטריצה", "green": "יום נסיעה", "yellow": "ברטיסלבה"}))):
    UI[lang].update(vals)

routes_km = round(sum(d["route"]["km"] for d in DAYS if d.get("route")), 1)
routes_min = sum(d["route"]["minutes"] for d in DAYS if d.get("route"))
hotels_eur = sum(h["total_eur"] for h in HOTELS)
BUDGET = [
    {"key": "flights", "eur": 0, "status": "live", "label": L("Flights", "טיסות")},              # update.apply() fills flights, bags and hotels
    {"key": "bags", "eur": 320, "status": "estimate", "label": L("Baggage – 2 cabin trolleys + 2 suitcases each way", "כבודה – 2 טרולים + 2 מזוודות לכל כיוון")},
    {"key": "car", "eur": CAR_EUR, "status": "live", "label": L("Car – Alamo Škoda Octavia or similar, automatic, 5 days (discovercars.com)",
                                                                "רכב – Alamo סקודה אוקטביה או דומה, אוטומטית, 5 ימים (discovercars.com)")},
    {"key": "seats", "eur": SEATS_EUR, "status": "live", "label": L("2 booster seats from the rental company (€0 if you bring your own)",
                                                                    "2 בוסטרים מחברת ההשכרה (0 € אם מביאים משלכם)")},
    {"key": "border", "eur": 0, "status": "live", "label": L("Cross-border fee", "עמלת מעבר גבול")},
    {"key": "transfers", "eur": 270, "status": "estimate",
     "label": L("Taxis with child seats: Vienna Airport → Bratislava flat at night (≈ €85), Bratislava days, flat → BTS for the car, BTS → Vienna Airport "
                "on the last day (≈ €90)",
                "מוניות עם מושבי ילדים: שדה התעופה של וינה ← הדירה בברטיסלבה בלילה (כ-85 €), ימי ברטיסלבה, הדירה ← שדה התעופה של ברטיסלבה "
                "לאיסוף הרכב, ושדה התעופה של ברטיסלבה ← שדה התעופה של וינה ביום האחרון (כ-90 €)")},
    {"key": "vignette", "eur": 0, "status": "estimate", "label": L("Motorway e-vignette (normally included with a Slovak rental car)",
                                                                   "וינייטה לכבישים מהירים (בדרך כלל כלולה ברכב שכור סלובקי)")},
    {"key": "fuel", "eur": fuel_eur, "status": "estimate", "label": L(f"Fuel – ≈ {fuel_km} km", f"דלק – כ-{fuel_km} ק\"מ")},
    {"key": "parking", "eur": 25, "status": "estimate", "label": L("Parking", "חניה")},
    {"key": "hotels", "eur": hotels_eur, "status": "live", "label": L("Hotels – 2 stays, 9 nights, free cancellation", "מלונות – 2 מקומות, 9 לילות, ביטול חינם")},
    {"key": "att", "eur": att_eur, "status": "mixed", "label": L("Attractions on the planned days (optional ones not included)",
                                                                 "אטרקציות בימים המתוכננים (בלי האופציונליות)")},
]

D = {
    "no_airport_hotel": True,
    "country": {"id": "sk", "name": L("Slovakia", "סלובקיה"), "currency": "EUR", "per_eur": 1,
                "airport": {"code": "VIE", "name": "Vienna International Airport", "lat": VIE[1], "lng": VIE[2], "city": L("Vienna", "ווינה")},
                "city": L("Bratislava", "ברטיסלבה"), "base": L("Banská Bystrica (central Slovakia)", "בנסקה ביסטריצה (מרכז סלובקיה)")},
    "variant": "eve",
    "version": {"id": "v0", "date": "2026-12-28", "label": L("Slovakia v0", "סלובקיה גרסה 0")},
    "taxi_days": ["D1", "D2", "D3", "D4"],
    "car_km": car_km,
    "changes": [],
    "trip": {"dates": {"start": START.isoformat(), "end": (START + datetime.timedelta(days=9)).isoformat(), "days": 10, "nights": 9},
             "title": L("Slovakia Family Trip for Kids: Bratislava, Dinosaurs, a Danube Boat, Castles, Zoos, a Forest Railway & a Silver Mine",
                        "טיול משפחתי לילדים בסלובקיה: ברטיסלבה, דינוזאורים, שיט בדנובה, טירות, גני חיות, רכבת יער ומכרה כסף"),
             "lede": L("Sun 22 – Tue 31 August 2027 · 10 days / 9 nights · 2 adults + 2 children (5 & 7) · from Tel Aviv. Two places to stay: an evening "
                       "flight to Vienna and a 50-minute taxi to a Bratislava old-town flat for 4 nights without a car (old town walk, the castle gardens and "
                       "the UFO deck, Zoo Bratislava with DinoPark, Kamzík bobsled, a Danube boat to Devín Castle), then a rental car from Bratislava Airport "
                       "to a two-bedroom apartment in Banská Bystrica for 5 nights (Bojnice fairy-tale castle and zoo, the Habakuky fairy-tale village and "
                       "the Donovaly bobsled, the Čierny Hron forest railway, an old silver mine at Banská Štiavnica and a forest lake), and on the last "
                       "morning back to Bratislava Airport and a taxi to Vienna for the flight home.",
                       "ראשון 22 – שלישי 31 באוגוסט 2027 · 10 ימים / 9 לילות · 2 מבוגרים + 2 ילדים (5 ו-7) · מתל אביב. שני מקומות לינה: טיסת ערב "
                       "לווינה ומונית של 50 דקות לדירה בעיר העתיקה של ברטיסלבה ל-4 לילות בלי רכב (סיור בעיר העתיקה, גני הטירה ותצפית ה-UFO, גן "
                       "החיות של ברטיסלבה עם דינופארק, מזחלת בקמזיק, שיט בדנובה לטירת דווין), ואז רכב שכור משדה התעופה של ברטיסלבה לדירת שני "
                       "חדרי שינה בבנסקה ביסטריצה ל-5 לילות (טירת האגדות וגן החיות של בויניצה, כפר האגדות הבקוקי ומזחלת הקיץ בדונובלי, רכבת היער "
                       "של צ'יירני הרון, מכרה כסף ישן בבנסקה שטיאבניצה ואגם ביער), ובבוקר האחרון חזרה לשדה התעופה של ברטיסלבה ומונית לווינה "
                       "לטיסה הביתה.")},
    "currency": "EUR", "local_per_eur": 1, "local_currency": "EUR",
    "flights": {"chosen": [{"dir": L("Outbound", "הלוך"), "date": START.isoformat(), "flight": "", "airline": "", "dep": "", "arr": "", "price_eur": 0},
                           {"dir": L("Return", "חזור"), "date": (START + datetime.timedelta(days=9)).isoformat(), "flight": "", "airline": "", "dep": "",
                            "arr": "", "price_eur": 0}],
                "choices": {"out": [], "back": [], "variant": "eve", "note": copy.deepcopy(CZ["flights"]["choices"]["note"])},
                "evening_outbound_options": [], "return_options": [], "baggage_eur": 0, "baggage_text": L("", ""), "note": L("", "")},
    "date_options": [],
    "airports": {"VIE": {"name": "Vienna International Airport", "lat": VIE[1], "lng": VIE[2], "nav_url": nav(VIE[1], VIE[2])},
                 "BTS": {"name": "Bratislava Airport (car pick-up and return)", "lat": BTS[1], "lng": BTS[2], "nav_url": nav(BTS[1], BTS[2])}},
    "sources": [["eznamka.sk – e-vignette types and prices", "https://eznamka.sk/en/evignettes/types-and-prices"],
                ["EU Weekly Oil Bulletin – petrol prices, 21 Dec 2026 (fuel-prices.eu)", "https://www.fuel-prices.eu/weekly/"],
                ["Transfeero – Vienna Airport to Bratislava, fixed price", "https://www.transfeero.com/en/vienna-international-airport-transfers-vie/transfer-from-vienna-airport-to-bratislava/"]],
    "car": CAR, "driving_notes": DRIVING, "hotels": HOTELS, "attractions": A, "days": DAYS,
    "routes_total": {"km": routes_km, "minutes": routes_min},
    "budget": {"lines": BUDGET, "total_eur": 0, "live_part_eur": 0, "attractions_local": att_eur, "fuel_km": fuel_km},
    "ui": UI,
    "approved": {"version": "sk v0", "approved_on": "2026-12-28", "by": "traveller"},
    "map": {"country_outline_file": "slovakia.geojson", "outline_source": "Natural Earth (public domain) via world-atlas 2.0.2", "center": [48.7, 19.5],
            "zoom": 7, "tiles_online": copy.deepcopy(CZ["map"]["tiles_online"])},
    "route_modes": MODES,
    "points_of_interest_types": {"airport": "VIE – arrival and departure; BTS – car pick-up and return", "hotel": "overnight stays", "attraction": "activities"},
}
for k in D["attractions"].values():                    # every planned stop is on that day's route or in Bratislava
    assert os.path.exists(os.path.join(ROOT, "app", k["photo"]["file"])), k["id"]
assert all(a in A for d in DAYS for a in d["attractions"])
os.makedirs(os.path.join(HERE, "base"), exist_ok=True)
json.dump(D, open(os.path.join(HERE, "base", "trip-data-sk.json"), "w", encoding="utf8"), ensure_ascii=False, indent=1)

# ---------------------------------------------------------------- prices, flights, version (update.apply), then the v1 notes
t = engine.Trip("sk", HERE)
D2, rep, opt = update.apply(t, "2026-12-28", "v1", start=START)
o, b = opt["out"], opt["back"]
rows = sorted(D2["date_options"], key=lambda r: r["total_eur"])
fb = lambda r: r["out"]["eur"] + r["out"]["bags_eur"] + r["back"]["eur"] + r["back"]["bags_eur"]
nxt = [r for r in rows if not r["chosen"]][:2]
sp = lambda r, L_: update.span(datetime.date.fromisoformat(r["start"]), datetime.date.fromisoformat(r["end"]))[L_]
cheapest = rows[0]["chosen"]
D2["changes"] = [
    L("Version 1, built 28 Dec 2026 under the same rules as the other trips: the cheapest dates and flights at any hour (at most one stop, no overnight "
      "connection, two one-way tickets), kids first, little hiking, short days, at most 2 places to stay – both with free cancellation and air "
      "conditioning – no car in the city and at most about 2.5 hours of driving on the day you move.",
      "גרסה 1, נבנתה ב-28.12.2026 לפי אותם כללים כמו שאר הטיולים: התאריכים והטיסות הזולים בכל שעה (עד עצירה אחת, בלי קונקשן לילי, שני "
      "כרטיסים בכיוון אחד), הילדים קודם, מעט הליכה, ימים קצרים, עד 2 מקומות לינה – בשניהם ביטול חינם ומיזוג – בלי רכב בעיר ועד כשעתיים "
      "וחצי נהיגה ביום המעבר."),
    L(f"Dates {update.span(START, opt['end'], True)['en']}: {'the cheapest' if cheapest else 'chosen'} of the {len(rows)} start dates 14–22 Aug that have flights "
      f"that fit – flights + bags {update.money(opt['flights_bags'])}, hotels {update.money(opt['hotels'])} and the car together ≈ {update.money(opt['total'])}. "
      + " ".join(f"{'Next' if i == 0 else 'Then'}: {sp(r, 'en')} ≈ {update.money(r['total_eur'])} (+{update.money(r['total_eur'] - opt['total'])})." for i, r in enumerate(nxt))
      + " Hotel prices were the same on every date, so the flights decide.",
      f"תאריכים {update.span(START, opt['end'], True)['he']}: {'הזולים' if cheapest else 'נבחרו'} מבין {len(rows)} תאריכי ההתחלה ב-14–22 באוגוסט שיש להם טיסות "
      f"מתאימות – טיסות + כבודה {opt['flights_bags']:,} €, מלונות {opt['hotels']:,.0f} € והרכב יחד כ-{opt['total']:,.0f} €. "
      + " ".join(f"{'הבא בתור' if i == 0 else 'אחריו'}: {sp(r, 'he')} כ-{r['total_eur']:,.0f} € (+{r['total_eur'] - opt['total']:,.0f} €)." for i, r in enumerate(nxt))
      + " מחירי המלונות היו זהים בכל התאריכים, כך שהטיסות קובעות."),
    L(f"Flights to Vienna (VIE), 65 km from Bratislava: out {update.fl_short(o, 'en')}, back {update.fl_short(b, 'en')}. The last morning needs time "
      "for the 2-hour drive to Bratislava Airport and the 50-minute taxi to Vienna, so only return flights from 13:30 count. (A SKY express via "
      "Athens that lands at 13:00 is €63 cheaper outbound, but it leaves TLV at 06:30 and the plan is built for the evening arrival, as in the other trips.)",
      f"טיסות לווינה (VIE), 65 ק\"מ מברטיסלבה: הלוך {update.fl_short(o, 'he')}, חזור {update.fl_short(b, 'he')}. בבוקר האחרון צריך זמן לנסיעה של "
      "שעתיים לשדה התעופה של ברטיסלבה ול-50 דקות מונית לווינה, ולכן נספרות רק טיסות חזור מ-13:30. (טיסת סקיי אקספרס דרך אתונה שנוחתת "
      "ב-13:00 זולה ב-63 € בהלוך, אבל ממריאה מנתב\"ג ב-06:30 והתוכנית בנויה לנחיתה בערב, כמו בשאר הטיולים.)"),
    L("Why Banská Bystrica: the High Tatras and Liptov are more than 3 hours from Bratislava – over the 2.5-hour limit – while Banská Bystrica is "
      "2 hours away and 30–75 minutes from Bojnice, Donovaly, Čierny Balog and Banská Štiavnica.",
      "למה בנסקה ביסטריצה: הטטרה הגבוהים וליפטוב רחוקים יותר מ-3 שעות מברטיסלבה – מעבר למגבלה של שעתיים וחצי – ובנסקה ביסטריצה "
      "במרחק שעתיים, ו-30–75 דקות מבויניצה, דונובלי, צ'יירני בלוג ובנסקה שטיאבניצה."),
    L("Car only from Day 5, picked up at Bratislava Airport (13 min from the flat) and returned there: no cross-border or one-way fee. Alamo Škoda "
      "Octavia, automatic, €147.92 for 5 days; their 2 boosters cost €212.18 – bring your own and save that.",
      "רכב רק מיום 5, נאסף בשדה התעופה של ברטיסלבה (13 דקות מהדירה) ומוחזר שם: בלי עמלת מעבר גבול או החזרה במקום אחר. Alamo סקודה "
      "אוקטביה, אוטומטית, 147.92 € ל-5 ימים; 2 הבוסטרים שלהם עולים 212.18 € – מביאים משלכם וחוסכים."),
    L("Ticket prices are from the official sites' 2026 price lists where available; older or third-party figures are marked EST.",
      "מחירי הכרטיסים מהמחירונים הרשמיים של 2026 כשיש; נתונים ישנים יותר או ממקורות אחרים מסומנים כהערכה."),
]
json.dump(D2, open(os.path.join(ROOT, "app", "trip-data-sk.json"), "w", encoding="utf8"), ensure_ascii=False, indent=1)
print("\n".join(rep))
print(f"car_km {car_km}, fuel {fuel_km} km €{fuel_eur}, attractions €{att_eur}, routes {routes_km} km {routes_min} min, total €{D2['budget']['total_eur']}")
for r in rows:
    print(f"  {r['start']} €{r['total_eur']:.2f} fl+bags {fb(r)} {r['out']['flight']} {r['back']['flight']}{' *' if r['chosen'] else ''}")
