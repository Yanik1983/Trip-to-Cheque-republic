#!/usr/bin/env python3
"""28 Dec 2026 update: live car-hire quotes (DiscoverCars, via tools/cars/dc.js; raw offers summarised in car_quotes.json)
and re-checked hotel alternatives (Booking.com, alt_<cc>.json), fuel at the 21 Dec 2026 pump prices and the big tickets. Flights and the chosen hotels keep their 26 Dec prices,
so this does not go through update.py (which would say the flights were re-checked).
Reads the published data at commit cb52472 and writes app/trip-data-<cc>.json:  python3 cars_alts.py"""
import copy, json, os, re, subprocess, sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, "..", "..", ".."))
sys.path.insert(0, os.path.join(ROOT, "tools", "trip"))
from update import patch, money  # noqa: E402

BASE = "cb52472"
VER = {"cz": "v13", "hu": "v9", "pl": "v11", "ro": "v9", "si": "v9", "ge": "v9", "de": "v6"}


def L(en, he):
    return {"en": en, "he": he}


def rep(o, old, new):
    for k, a, b in (("en", old[0], new[0]), ("he", old[1], new[1])):
        assert a in o[k], (k, a)
        o[k] = o[k].replace(a, b)


def line(D, key, eur, status=None, label=None):
    l = next(x for x in D["budget"]["lines"] if x["key"] == key)
    l["eur"] = eur
    if status:
        l["status"] = status
    if label:
        l["label"] = label


# ---------------------------------------------------------------- per-trip car changes
def cz(D):
    c = D["car"]
    c["lines"][0][1] = 192.69
    rep(c["lines"][0][0], ("discovercars.com, 11 Dec 2026)", "discovercars.com, 11.12.2026)"), ("discovercars.com, 28 Dec 2026)", "discovercars.com, 28.12.2026)"))
    t = c["text"]
    rep(t, ("(11 Dec 2026; driver", "(11.12.2026; נהג"), ("(28 Dec 2026; driver", "(28.12.2026; נהג"))
    rep(t, ("€188.88 for 5 days (search list €197.74; full refund", "188.88 € ל-5 ימים (ברשימת החיפוש 197.74 €; החזר מלא"),
        ("€192.69 for 5 days (full refund", "192.69 € ל-5 ימים (החזר מלא"))
    rep(t, ("€1,160.93 deposit", "פיקדון 1,160.93 €"), ("€1,168.24 deposit", "פיקדון 1,168.24 €"))
    rep(t, ("the Toyota Corolla Touring at Alamo was €236.95", "טויוטה קורולה טורינג ב-Alamo עלתה 236.95 €"),
        ("the Toyota Corolla Touring at Alamo is €230.93", "טויוטה קורולה טורינג ב-Alamo עולה 230.93 €"))
    rep(t, ("small local brokers (from €66)", "מתווכים מקומיים קטנים (מ-66 €)"), ("small local brokers (from €59 for an estate)", "מתווכים מקומיים קטנים (מ-59 € לסטיישן)"))
    line(D, "car", 192.69)
    return (L("the same Alamo Hyundai i30 Wagon, €188.88 → €192.69 for 5 days", "אותו רכב, Alamo יונדאי i30 סטיישן, 188.88 € ← 192.69 € ל-5 ימים"),
            L("in Prague none is cheaper than The Nova (€687); the closest is MOOo by the Castle at €722.70",
              "בפראג אף אחת לא זולה מ-The Nova (687 €); הכי קרובה MOOo by the Castle ב-722.70 €"))


def hu(D):
    c = D["car"]
    c["lines"][0][1] = 237.03
    t = c["text"]
    rep(t, ("Offer found on discovercars.com on 11 Dec 2026", "ההצעה נמצאה ב-discovercars.com ב-11.12.2026"),
        ("Offer found on discovercars.com on 28 Dec 2026", "ההצעה נמצאה ב-discovercars.com ב-28.12.2026"))
    rep(t, ("collision cover with €1,200 excess, free cancellation up to 48 h before pick-up – €238.78.",
            "ביטוח נזק עם השתתפות עצמית של 1,200 €, ביטול חינם עד 48 שעות לפני האיסוף – 238.78 €."),
        ("collision cover with €1,200 excess, no deposit required (per the offer page), free cancellation up to 48 h before pick-up – €237.03 (Alamo, the same car at the same desk: €239.78).",
         "ביטוח נזק עם השתתפות עצמית של 1,200 €, בלי פיקדון (לפי דף ההצעה), ביטול חינם עד 48 שעות לפני האיסוף – 237.03 € (Alamo, אותו רכב באותו דלפק: 239.78 €)."))
    line(D, "car", 237.03)
    return (L("the same Enterprise KIA Ceed SW, €238.78 → €237.03", "אותו רכב, Enterprise KIA Ceed SW, 238.78 € ← 237.03 €"),
            L("Happy Apartments in Balatonlelle (€1,129.95) costs about the same as Landhaus Forrás (€1,131); the WestSide two-bedroom flat is no longer offered",
              "Happy Apartments בבלטונלה (1,129.95 €) עולה בערך כמו Landhaus Forrás (1,131 €); דירת 2 חדרי השינה ב-WestSide כבר לא מוצעת"))


def pl(D):
    c = D["car"]
    c["lines"][0][1] = 185.24
    t = c["text"]
    rep(t, ("Live quote on DiscoverCars, 11 Dec 2026", "הצעה חיה ב-DiscoverCars מ-11.12.2026"), ("Live quote on DiscoverCars, 28 Dec 2026", "הצעה חיה ב-DiscoverCars מ-28.12.2026"))
    rep(t, ("€187.07 for 5 days", "187.07 € ל-5 ימים"), ("€185.24 for 5 days", "185.24 € ל-5 ימים"))
    rep(t, ("The same car from Enterprise was €212.34", "אותו רכב ב-Enterprise עלה 212.34 €"), ("The same car from Enterprise is €212.78", "אותו רכב ב-Enterprise עולה 212.78 €"))
    line(D, "car", 185.24)
    return (L("the same Alamo Toyota Corolla Touring Sports, €187.07 → €185.24", "אותו רכב, Alamo טויוטה קורולה סטיישן, 187.07 € ← 185.24 €"),
            L("Habitat's two-bedroom flat (€696.43, ground floor, late check-in until 03:00) is now €9 cheaper than Relaks (€705.48); St Agnes (€554.90) and Hotel Kazimierz (€504.24) are cheaper still but smaller; PlayRoom is still full",
              "דירת 2 חדרי השינה ב-Habitat (696.43 €, קומת קרקע, צ'ק-אין מאוחר עד 03:00) זולה עכשיו ב-9 € מ-Relaks (705.48 €); St Agnes (554.90 €) ו-Hotel Kazimierz (504.24 €) זולים עוד יותר אבל קטנים יותר; PlayRoom עדיין מלא"))


def ro(D):
    c = D["car"]
    c["lines"][0] = [L("Estate car, automatic, 5 days (Alamo, Ford Focus Estate or similar), Thu 19 evening – Tue 24 Aug",
                       "רכב סטיישן אוטומטי, 5 ימים (Alamo, פורד פוקוס סטיישן או דומה), ה' 19 בערב – ג' 24 באוגוסט"), 259.67, False]
    c["lines"][1] = [L("2 child boosters, Alamo extra (€30.25 each for the rental; €0 if you bring your own)",
                       "2 בוסטרים לילדים, תוספת של Alamo (30.25 € כל אחד לכל ההשכרה; 0 € אם מביאים משלכם)"), 60.5, False]
    c["pickup"]["when"] = "2027-08-19T20:30"
    c["text"] = L(
        "Pick-up at Bucharest Henri Coandă Airport on arrival, Thu 19 Aug at about 20:30 (landing 19:35), return there Tue 24 Aug by 12:00 = 5 rental days. "
        "Live quote on DiscoverCars, 28 Dec 2026 (driver living in Israel, age 35): Alamo, Ford Focus Estate or similar, automatic, 5 seats, 3 bags, €259.67 for 5 days, "
        "paid now, free cancellation up to 48 h before pick-up, unlimited km, full-to-full fuel. The Alamo desk is in the terminal and open 24 hours, so the evening "
        "pick-up needs no out-of-hours fee; €500 deposit on a credit card, damage excess €1,700. 2 booster seats €30.25 each per rental (paid at the desk). "
        "2 large suitcases + 2 trolleys go in the boot, the 2 boosters on the rear seat. Other big brands: SIXT Seat Leon estate €267.86 (free shuttle), Enterprise "
        "Ford Focus Estate €285.86; a Carwiz Škoda Octavia estate at €145.02 was skipped (supplier score 6.0/10, €2,500 deposit). Kids-first plan: the car is used "
        "for 5 short mountain days (the longest loop is 2h12 of driving).",
        "איסוף בשדה התעופה הנרי קואנדה בבוקרשט עם הנחיתה, ה' 19 באוגוסט בסביבות 20:30 (נחיתה 19:35), החזרה שם ב-ג' 24 באוגוסט עד 12:00 = 5 ימי השכרה. "
        "הצעה חיה ב-DiscoverCars מ-28.12.2026 (נהג תושב ישראל, בן 35): Alamo, פורד פוקוס סטיישן או דומה, אוטומטית, 5 מושבים, 3 מזוודות, 259.67 € ל-5 ימים, "
        "תשלום מראש, ביטול חינם עד 48 שעות לפני האיסוף, ק\"מ בלי הגבלה, דלק מלא-למלא. הדלפק של Alamo בטרמינל ופתוח 24 שעות, כך שהאיסוף בערב לא דורש "
        "תוספת מחוץ לשעות; פיקדון 500 € בכרטיס אשראי, השתתפות עצמית בנזק 1,700 €. 2 בוסטרים ב-30.25 € כל אחד להשכרה (משלמים בדלפק). "
        "2 מזוודות גדולות ו-2 טרולים בתא המטען, 2 הבוסטרים במושב האחורי. חברות גדולות אחרות: SIXT סיאט לאון סטיישן 267.86 € (שאטל חינם), Enterprise "
        "פורד פוקוס סטיישן 285.86 €; שקודה אוקטביה סטיישן של Carwiz ב-145.02 € לא נבחרה (ציון ספק 6.0 מתוך 10, פיקדון 2,500 €). תוכנית ממוקדת ילדים: "
        "הרכב משמש ל-5 ימי הרים קצרים (הסיבוב הארוך ביותר 2:12 שעות נסיעה).")
    d0 = D["days"][0]["plan"][1]
    d0.update(L(
        "Pick up the car at Henri Coandă Airport with 2 child seats at about 20:30 (allow 45–55 min after landing; confirm the rovinieta road vignette is included). "
        "The Alamo desk is in the terminal and open 24 hours (DiscoverCars, 28 Dec 2026), so the evening pick-up is inside desk hours; put your flight number on the booking.",
        "איסוף הרכב בשדה התעופה הנרי קואנדה עם 2 מושבי ילדים בסביבות 20:30 (להקצות 45–55 דקות אחרי הנחיתה; לוודא שהרובינייטה, מדבקת הכביש, כלולה). "
        "הדלפק של Alamo בטרמינל ופתוח 24 שעות (DiscoverCars, 28.12.2026), כך שהאיסוף בערב בתוך שעות הדלפק; לרשום את מספר הטיסה בהזמנה."))
    rep(D["days"][5]["plan"][0], ("(5 rental days: Thu 19 evening – Tue 24, before the 20:15 pick-up hour) before 11:00–12:00.",
                                  "(5 ימי השכרה: ה' 19 בערב עד ג' 24, לפני שעת האיסוף 20:15) לפני 11:00–12:00."),
        ("(5 rental days: Thu 19 evening – Tue 24, before the 20:30 pick-up hour) by 12:00.",
         "(5 ימי השכרה: ה' 19 בערב עד ג' 24, לפני שעת האיסוף 20:30) עד 12:00."))
    line(D, "car", 259.67, "live", L("Estate car, automatic, 5 days (Alamo via DiscoverCars)", "רכב סטיישן אוטומטי, 5 ימים (Alamo דרך DiscoverCars)"))
    line(D, "seats", 60.5, "live", L("2 child boosters (Alamo)", "2 בוסטרים לילדים (Alamo)"))
    return (L("a live quote replaces the estimate – Alamo Ford Focus Estate, automatic, 24-hour desk in the terminal, €259.67 for 5 days (estimate €250), boosters €30.25 each (estimate €40 for both)",
              "הצעה חיה במקום ההערכה – Alamo פורד פוקוס סטיישן, אוטומטית, דלפק 24 שעות בטרמינל, 259.67 € ל-5 ימים (הערכה 250 €), בוסטרים 30.25 € כל אחד (הערכה 40 € לשניים)"),
            L("Parc Suites (€662.09) and ART Escape (€663.20) stay cheaper than Hotel Carpathia (€779.33); Hotel Sinaia's family suite rose to €1,842.35; in Bucharest all three hotels are cheaper than the Maison flat (€967.15) but none has a kitchen",
              "Parc Suites (662.09 €) ו-ART Escape (663.20 €) נשארים זולים מ-Hotel Carpathia (779.33 €); הסוויטה המשפחתית ב-Hotel Sinaia עלתה ל-1,842.35 €; בבוקרשט שלושת המלונות זולים מדירת Maison (967.15 €) אבל לאף אחד מהם אין מטבח"))


def si(D):
    c = D["car"]
    c["lines"][0] = [L("Estate car, automatic, 5 days (Thrifty, Ford Focus Estate or similar), Sun 15 (night pick-up) – Fri 20 Aug (return by about 12:00); includes the €45 out-of-hours pick-up fee paid at the desk",
                       "רכב סטיישן אוטומטי, 5 ימים (Thrifty, פורד פוקוס סטיישן או דומה), א' 15 (איסוף בלילה) – ו' 20 באוגוסט (החזרה עד כ-12:00); כולל 45 € תוספת איסוף מחוץ לשעות שמשלמים בדלפק"), 413.65, False]
    c["lines"][1] = [L("2 child boosters, Thrifty extra (€18.75 each for the rental; €0 if you bring your own)",
                       "2 בוסטרים לילדים, תוספת של Thrifty (18.75 € כל אחד לכל ההשכרה; 0 € אם מביאים משלכם)"), 37.5, False]
    c["lines"][2] = [L("Slovenia e-vignette €16 (often already on the rental car)", "וינייטה אלקטרונית לסלובניה 16 € (לרוב כבר על הרכב השכור)"), 16, True]
    c["pickup"]["when"] = "2027-08-15T22:30"
    c["text"] = L(
        "Pick-up at Ljubljana Airport (LJU, car rental centre) right after the 22:00 landing on Sun 15 Aug (about 22:30); return Fri 20 Aug at the airport by about 12:00 "
        "= 5 rental days. Live quote on DiscoverCars, 28 Dec 2026 (driver living in Israel, age 35): Thrifty, Ford Focus Estate or similar, automatic, 5 seats, 3 bags, "
        "€413.65 for 5 days – €368.65 paid now + a €45 'outside of business hours' fee paid at the desk for the late pick-up; free cancellation up to 48 h before pick-up, "
        "unlimited km, full-to-full fuel, €1,800 deposit and €1,800 damage excess (lower-deposit options are offered when booking). 2 booster seats €18.75 each (paid at "
        "the desk). The Friday return is inside the desk hours (10:00–17:00); no Sunday hours are listed and 15 Aug is a public holiday, so put your flight number on the "
        "booking and ask Thrifty to confirm the 22:30 pick-up in writing. Dollar has the same car for €411.15 but no booster seats; Goldcar (24-hour desk) wanted €726.83. "
        "If the late pick-up is not confirmed: taxi or shared shuttle to Bled the first night (about €60–80, estimate; ask for child seats), Day 2 at the lake on foot "
        "(everything is within 3 km), and collect the car at the airport on Day 3 morning (another ≈ €60–80 and ~2 h round trip, estimate). 2 large suitcases + 2 trolleys "
        "go in the boot, the 2 boosters on the rear seat.",
        "איסוף בשדה התעופה של לובליאנה (LJU, מרכז השכרת הרכב) מיד אחרי הנחיתה ב-22:00 ביום א' 15 באוגוסט (בסביבות 22:30); החזרה ביום ו' 20 באוגוסט בשדה עד כ-12:00 "
        "= 5 ימי השכרה. הצעה חיה ב-DiscoverCars מ-28.12.2026 (נהג תושב ישראל, בן 35): Thrifty, פורד פוקוס סטיישן או דומה, אוטומטית, 5 מושבים, 3 מזוודות, "
        "413.65 € ל-5 ימים – 368.65 € תשלום מראש + 45 € 'מחוץ לשעות הפעילות' שמשלמים בדלפק על האיסוף המאוחר; ביטול חינם עד 48 שעות לפני האיסוף, ק\"מ בלי הגבלה, "
        "דלק מלא-למלא, פיקדון 1,800 € והשתתפות עצמית בנזק 1,800 € (בהזמנה מוצעות אפשרויות עם פיקדון נמוך יותר). 2 בוסטרים ב-18.75 € כל אחד (משלמים בדלפק). "
        "ההחזרה ביום שישי בתוך שעות הדלפק (10:00–17:00); שעות ליום ראשון לא מופיעות ו-15 באוגוסט הוא חג ציבורי, אז לרשום את מספר הטיסה בהזמנה ולבקש מ-Thrifty "
        "אישור בכתב לאיסוף ב-22:30. ל-Dollar אותו רכב ב-411.15 € אבל בלי בוסטרים; Goldcar (דלפק 24 שעות) ביקשה 726.83 €. אם האיסוף המאוחר לא מאושר: מונית או "
        "שאטל משותף לבלד בלילה הראשון (כ-60–80 €, הערכה; לבקש מושבי ילדים), יום 2 באגם ברגל (הכול בתוך 3 ק\"מ), ואיסוף הרכב בשדה בבוקר של יום 3 (עוד כ-60–80 € "
        "וכ-2 שעות הלוך-חזור, הערכה). 2 מזוודות גדולות ו-2 טרולים בתא המטען, 2 הבוסטרים במושב האחורי.")
    D["days"][0]["plan"][1].update(L(
        "Car pick-up at Ljubljana Airport with 2 child seats right after landing (about 22:30). The quoted car (Thrifty, DiscoverCars 28 Dec 2026) includes a €45 "
        "out-of-hours fee for this late pick-up, paid at the desk; no Sunday desk hours are listed and Sun 15 Aug is a public holiday (Assumption), so ask Thrifty to "
        "confirm the 22:30 pick-up in writing against your flight number. Fallback if it is not confirmed: taxi or shuttle to Bled (about €60–80, estimate) and collect "
        "the car later (see the car section).",
        "איסוף הרכב בשדה התעופה של לובליאנה עם 2 מושבי ילדים מיד אחרי הנחיתה (בסביבות 22:30). ברכב שתומחר (Thrifty, DiscoverCars 28.12.2026) כלולה תוספת של 45 € "
        "על האיסוף המאוחר מחוץ לשעות, בתשלום בדלפק; שעות דלפק ליום ראשון לא מופיעות וראשון 15 באוגוסט הוא חג ציבורי (עלייה השמימה), אז לבקש מ-Thrifty אישור בכתב "
        "לאיסוף ב-22:30 מול מספר הטיסה. חלופה אם לא מאשרים: מונית או שאטל לבלד (כ-60–80 €, הערכה) ואיסוף הרכב מאוחר יותר (ראו את פרק הרכב)."))
    line(D, "car", 413.65, "live", L("Estate car, automatic, 5 days (Thrifty via DiscoverCars, incl. €45 out-of-hours pick-up fee)",
                                     "רכב סטיישן אוטומטי, 5 ימים (Thrifty דרך DiscoverCars, כולל 45 € תוספת איסוף מחוץ לשעות)"))
    line(D, "seats", 37.5, "live", L("2 child boosters (Thrifty)", "2 בוסטרים לילדים (Thrifty)"))
    line(D, "vignette", 16, "estimate", L("Slovenia e-vignette (often already on the rental car)", "וינייטה אלקטרונית לסלובניה (לרוב כבר על הרכב השכור)"))
    return (L("a live quote replaces the estimate – Thrifty Ford Focus Estate, automatic, €413.65 for 5 days including the €45 out-of-hours fee for the 22:30 pick-up (estimate €325 + about €50), boosters €18.75 each (estimate €40 for both)",
              "הצעה חיה במקום ההערכה – Thrifty פורד פוקוס סטיישן, אוטומטית, 413.65 € ל-5 ימים כולל 45 € תוספת על האיסוף ב-22:30 מחוץ לשעות (הערכה 325 € + כ-50 €), בוסטרים 18.75 € כל אחד (הערכה 40 € לשניים)"),
            L("Sparakel (€889.13) stays cheaper than Muznik (€1,050) and Kersnikova (€690.30) than Absolutum (€961.30); Barbo Palace is no longer available with free cancellation, and ININ has only a studio for 3",
              "Sparakel (889.13 €) נשאר זול מ-Muznik (1,050 €) ו-Kersnikova (690.30 €) מ-Absolutum (961.30 €); Barbo Palace כבר לא זמין עם ביטול חינם, ול-ININ יש רק סטודיו ל-3"))


def ge(D):
    c = D["car"]
    c["lines"][0][1] = 285.58
    rep(c["lines"][1][0], ("Full Coverage (DiscoverCars; refunds the €400 excess)", "כיסוי מלא (DiscoverCars; מחזיר את ההשתתפות העצמית של 400 €)"),
        ("Full Coverage (DiscoverCars; refunds the €400 excess; price of 11 Dec 2026)", "כיסוי מלא (DiscoverCars; מחזיר את ההשתתפות העצמית של 400 €; מחיר מ-11.12.2026)"))
    t = c["text"]
    rep(t, ("Live DiscoverCars price on 11 Dec 2026", "מחיר חי ב-DiscoverCars ב-11.12.2026"), ("Live DiscoverCars price on 28 Dec 2026", "מחיר חי ב-DiscoverCars ב-28.12.2026"))
    rep(t, ("5 seats) €288.55,", "5 מושבים) ב-288.55 €,"), ("5 seats) €285.58,", "5 מושבים) ב-285.58 €,"))
    rep(t, ("DiscoverCars Full Coverage €80.28 on top;", "כיסוי מלא של DiscoverCars ב-80.28 € נוספים;"),
        ("DiscoverCars Full Coverage €80.28 on top (its 11 Dec price – the 28 Dec check stopped before the cover step);",
         "כיסוי מלא של DiscoverCars ב-80.28 € נוספים (המחיר מ-11.12 – הבדיקה ב-28.12 נעצרה לפני שלב הכיסוי);"))
    rep(t, ("The cheapest big-brand airport offer was Avis", "ההצעה הזולה ביותר של חברה גדולה בשדה הייתה Avis"),
        ("On 11 Dec the cheapest big-brand airport offer was Avis", "ב-11.12 ההצעה הזולה ביותר של חברה גדולה בשדה הייתה Avis"))
    line(D, "car", round(285.58 + 80.28, 2))
    return (L("the same Carwiz Toyota RAV4, Freedom Square → airport, €288.55 → €285.58, full coverage €80.28 as on 11 Dec",
              "אותו רכב, Carwiz טויוטה RAV4, כיכר החירות ← שדה התעופה, 288.55 € ← 285.58 €, כיסוי מלא 80.28 € כמו ב-11.12"),
            L("Kindli (€522.46) and Polifonia Inn (€506.19) stay cheaper than the chosen hotels; at Borjomi Palace a family room for 4 is from €777.17 with breakfast",
              "Kindli (522.46 €) ו-Polifonia Inn (506.19 €) נשארים זולים מהמלונות שנבחרו; ב-Borjomi Palace חדר משפחה ל-4 מ-777.17 € עם ארוחת בוקר"))


def de(D):
    c = D["car"]
    c["lines"][0] = [L("Compact SUV, automatic, 9 days (Alamo, SEAT Arona or similar), Sun 15 – Tue 24 Aug, Zurich Airport",
                       "קרוסאובר קומפקטי אוטומטי, 9 ימים (Alamo, סיאט ארונה או דומה), א' 15 – ג' 24 באוגוסט, שדה התעופה של ציריך"), 660.89, False]
    c["lines"][1] = [L("2 child boosters, Alamo extra (€42.45 each for the rental; €0 if you bring your own)",
                       "2 בוסטרים לילדים, תוספת של Alamo (42.45 € כל אחד לכל ההשכרה; 0 € אם מביאים משלכם)"), 84.9, False]
    c["lines"][3] = [L("Cross-border / use in Germany: the Alamo offer on DiscoverCars is marked as allowed to cross borders, no fee shown – confirm Germany in the contract",
                       "מעבר גבול / שימוש בגרמניה: ההצעה של Alamo ב-DiscoverCars מסומנת כמותרת במעבר גבול, בלי עמלה – לאשר את גרמניה בחוזה"), 0, True]
    c["pickup"]["when"] = "2027-08-15T19:45"
    c["text"] = L(
        "Pick-up at the Zurich Airport car rental centre after the 19:00 landing on Sun 15 Aug (about 19:45); return there on Tue 24 Aug at about 09:30, about 2 hours "
        "before the flight = 9 rental days. Live quote on DiscoverCars, 28 Dec 2026 (driver living in Israel, age 35): Alamo, SEAT Arona or similar (compact SUV), "
        "automatic, 5 seats, 3 bags, €660.89 for 9 days, paid now, free cancellation up to 48 h before pick-up, unlimited km, full-to-full fuel. The Alamo desk is in "
        "the terminal, open 06:00–23:30, so both times are inside desk hours; €1,655 deposit on a credit card (high for this class), damage excess CHF 2,702 "
        "(≈ €2,930). 2 booster seats €42.45 each per rental (paid at the desk). The offer is marked as allowed to cross borders – confirm driving in Germany in the "
        "contract. 2 large suitcases + 2 trolleys are a tight fit in a small SUV; for more boot space the Renault Megane Estate at Alamo is €703.29. The car is "
        "needed for the whole stay (Freiburg base, move day, and the 2-hour airport drive). Swiss rental cars normally carry the vignette; check at pick-up. Fuel: "
        "Germany is the cheaper place to fill up (Super E10 about €2.03–2.13/l in October 2026, ADAC); fill up on Sunday 22 Aug, before the early start.",
        "איסוף במרכז השכרת הרכב בשדה ציריך אחרי הנחיתה ב-19:00 ביום א' 15 באוגוסט (בסביבות 19:45); החזרה שם ביום ג' 24 באוגוסט בסביבות 09:30, כשעתיים לפני "
        "הטיסה = 9 ימי השכרה. הצעה חיה ב-DiscoverCars מ-28.12.2026 (נהג תושב ישראל, בן 35): Alamo, סיאט ארונה או דומה (קרוסאובר קומפקטי), אוטומטית, 5 מושבים, "
        "3 מזוודות, 660.89 € ל-9 ימים, תשלום מראש, ביטול חינם עד 48 שעות לפני האיסוף, ק\"מ בלי הגבלה, דלק מלא-למלא. הדלפק של Alamo בטרמינל, פתוח 06:00–23:30, "
        "כך ששתי השעות בתוך שעות הדלפק; פיקדון 1,655 € בכרטיס אשראי (גבוה לקטגוריה), השתתפות עצמית בנזק 2,702 פרנק (כ-2,930 €). 2 בוסטרים ב-42.45 € כל אחד "
        "להשכרה (משלמים בדלפק). ההצעה מסומנת כמותרת במעבר גבול – לאשר בחוזה נסיעה בגרמניה. 2 מזוודות גדולות ו-2 טרולים נכנסים בדוחק בקרוסאובר קטן; ליותר מקום "
        "בתא המטען, רנו מגאן סטיישן ב-Alamo עולה 703.29 €. הרכב נחוץ לכל השהות (הבסיס בפרייבורג, יום המעבר והנסיעה של שעתיים לשדה). ברכב שכור בשווייץ בדרך כלל "
        "כבר יש וינייטה; לבדוק באיסוף. דלק: בגרמניה זול יותר לתדלק (Super E10 כ-2.03–2.13 € לליטר באוקטובר 2026, ADAC); לתדלק ביום ראשון 22 באוגוסט, לפני היציאה המוקדמת.")
    rep(D["days"][0]["plan"][1], ("the desks are open until about 23:30 per the earlier check – re-verify and book with the flight number",
                                  "הדלפקים פתוחים עד כ-23:30 לפי הבדיקה הקודמת – לאמת שוב ולהזמין עם מספר הטיסה"),
        ("the Alamo desk is open 06:00–23:30 per DiscoverCars, 28 Dec 2026 – book with the flight number",
         "הדלפק של Alamo פתוח 06:00–23:30 לפי DiscoverCars, 28.12.2026 – להזמין עם מספר הטיסה"))
    line(D, "car", 660.89, "live", L("Compact SUV, automatic, 9 days (Alamo via DiscoverCars)", "קרוסאובר קומפקטי אוטומטי, 9 ימים (Alamo דרך DiscoverCars)"))
    line(D, "seats", 84.9, "live", L("2 child boosters (Alamo)", "2 בוסטרים לילדים (Alamo)"))
    return (L("a live quote replaces the estimate – Alamo SEAT Arona (compact SUV), automatic, €660.89 for 9 days (estimate €585), boosters €42.45 each (estimate €100 for both)",
              "הצעה חיה במקום ההערכה – Alamo סיאט ארונה (קרוסאובר קומפקטי), אוטומטית, 660.89 € ל-9 ימים (הערכה 585 €), בוסטרים 42.45 € כל אחד (הערכה 100 € לשניים)"),
            L("Casaina (€596) and Ferienwohnung Paula (€652) stay cheaper than Busch's Gästehaus (€772.80) but are 9–18 km from Europa-Park; AVALON is no longer available with free cancellation",
              "Casaina (596 €) ו-Ferienwohnung Paula (652 €) נשארים זולים מ-Busch's Gästehaus (772.80 €) אבל במרחק 9–18 ק\"מ מאירופה-פארק; AVALON כבר לא זמין עם ביטול חינם"))


# ---------------------------------------------------------------- fuel (estimate) and ticket re-checks
# Petrol: EU Weekly Oil Bulletin of 21 Dec 2026, read through fuel-prices.eu (the Commission site is blocked here);
# Georgia: GlobalPetrolPrices, 21 Dec 2026 (4.11 GEL/l at 3.03 GEL/€). Consumption as the October figures imply: 6.5 l/100 km, 7 for the RAV4.
EU = ["EU Weekly Oil Bulletin – petrol prices, 21 Dec 2026 (fuel-prices.eu)", "https://www.fuel-prices.eu/weekly/"]
FUEL = {  # cc: (€ per litre, l/100 km, where the price sentence is, (old EN, old HE), (new EN, new HE), source)
    "cz": (1.527, 6.5, "driving_notes.4", ("Petrol ≈ €1.85/l (Oct 2026).", "דלק כ-1.85 € לליטר (אוקטובר 2026)."),
           ("Petrol ≈ €1.53/l (EU Oil Bulletin, 21 Dec 2026).", "דלק כ-1.53 € לליטר (דוח הנפט של האיחוד, 21.12.2026)."), EU),
    "hu": (1.574, 6.5, "driving_notes.3", ("Petrol ≈ 642 HUF/l (≈ €1.77, Oct 2026).", "דלק כ-642 פורינט לליטר (כ-1.77 €, אוקטובר 2026)."),
           ("Petrol ≈ 571 HUF/l (≈ €1.57; EU Oil Bulletin, 21 Dec 2026).", "דלק כ-571 פורינט לליטר (כ-1.57 €; דוח הנפט של האיחוד, 21.12.2026)."), EU),
    "pl": (1.311, 6.5, "driving_notes.4", ("Petrol ≈ 6.97 PLN/l (≈ €1.59, Oct 2026).", "דלק כ-6.97 זלוטי לליטר (כ-1.59 €, אוקטובר 2026)."),
           ("Petrol ≈ 5.73 PLN/l (≈ €1.31; EU Oil Bulletin, 21 Dec 2026).", "דלק כ-5.73 זלוטי לליטר (כ-1.31 €; דוח הנפט של האיחוד, 21.12.2026)."), EU),
    "ro": (1.672, 6.5, "driving_notes.4", ("petrol about 10.2 RON/l (≈ €1.90, Oct 2026).", 'בנזין כ-10.2 לי"י לליטר (כ-1.90 €, אוקטובר 2026).'),
           ("petrol about 8.9 RON/l (≈ €1.67; EU Oil Bulletin, 21 Dec 2026).", 'בנזין כ-8.9 לי"י לליטר (כ-1.67 €; דוח הנפט של האיחוד, 21.12.2026).'), EU),
    "si": (1.465, 6.5, "driving_notes.4", ("Euro 95 about €1.56–1.76/l (EU Oil Bulletin / fuel-prices.eu, Aug–Oct 2026).",
                                           "בנזין 95 כ-1.56–1.76 € לליטר (דוח הנפט של האיחוד / fuel-prices.eu, אוגוסט–אוקטובר 2026)."),
           ("Euro 95 about €1.47/l (EU Oil Bulletin, 21 Dec 2026).", "בנזין 95 כ-1.47 € לליטר (דוח הנפט של האיחוד, 21.12.2026)."), EU),
    "ge": (round(4.11 / 3.03, 3), 7.0, "driving_notes.3", ("AI-95 about 3.6 GEL/l (≈ €1.20; June 2026 listing, prices rose in spring 2026).",
                                                           "AI-95 כ-3.6 לארי לליטר (כ-1.20 €; רשימה מיוני 2026, המחירים עלו באביב 2026)."),
           ("AI-95 about 4.1 GEL/l (≈ €1.36; GlobalPetrolPrices, 21 Dec 2026).", "AI-95 כ-4.1 לארי לליטר (כ-1.36 €; GlobalPetrolPrices, 21.12.2026)."),
           ["GlobalPetrolPrices – Georgia petrol, 21 Dec 2026", "https://www.globalpetrolprices.com/Georgia/gasoline_prices/"]),
    "de": (1.904, 6.5, "car.text", ("(Super E10 about €2.03–2.13/l in October 2026, ADAC)", "(Super E10 כ-2.03–2.13 € לליטר באוקטובר 2026, ADAC)"),
           ("(Euro 95 about €1.90/l, EU Oil Bulletin, 21 Dec 2026)", "(בנזין 95 כ-1.90 € לליטר, דוח הנפט של האיחוד, 21.12.2026)"), EU),
}
# tickets re-checked by web search on 28 Dec 2026; only Europa-Park has published 2027 prices
TICKET = {"cz": L("Aquapalace", "אקווה-פאלאס"), "hu": L("Annagora", "אנהגורה"), "pl": L("Energylandia", "אנרג'ילנדיה"),
          "ro": L("Therme București", "תרמה בוקרשט"), "si": L("Postojna Cave", "מערת פוסטוינה"), "ge": L("Gino Paradise", "Gino Paradise")}


def fuel(D, cc):
    eur_l, lpk, path, old, new, src = FUEL[cc]
    o = D
    for k in path.split("."):
        o = o[int(k)] if k.isdigit() else o[k]
    rep(o, old, new)
    D["sources"].append(src)
    f0 = next(x["eur"] for x in D["budget"]["lines"] if x["key"] == "fuel")
    f1 = round(D["budget"]["fuel_km"] * lpk / 100 * eur_l)
    line(D, "fuel", f1)
    s_en, s_he = ("GlobalPetrolPrices", "GlobalPetrolPrices") if cc == "ge" else ("the EU Oil Bulletin", "דוח הנפט של האיחוד")
    return L(f"Fuel was re-estimated from {s_en} of 21 Dec 2026 (petrol ≈ €{eur_l:.2f}/l, ≈ {lpk:g} l/100 km): {money(f0)} → {money(f1)}.",
             f"הדלק הוערך מחדש לפי {s_he} מ-21.12.2026 (בנזין כ-{eur_l:.2f} € לליטר, כ-{lpk:g} ליטר ל-100 ק\"מ): {f0:,.0f} € ← {f1:,.0f} €.")


def tickets(D, cc):
    if cc != "de":
        t = TICKET[cc]
        return L(f"{t['en']} was re-checked too: no 2027 price list is out yet, so the current price stays.",
                 f"גם המחיר של {t['he']} נבדק שוב: מחירון 2027 עוד לא פורסם, אז המחיר הנוכחי נשאר.")
    a = D["attractions"]["europapark"]
    assert a["price_eur"] == 282
    a["price_czk"], a["price_eur"] = 295, 295.0
    a["price_text"] = L(
        "≈ €295: date-based online day tickets for the 2027 season (from 20 Mar 2027) – adult (12+) €70–79.50, child 4–11 €59–68 (announced in Nov 2026; "
        "travelbook.de, freizeit.ch – the official calendar gives the price of each date) → top of the range for August: 2 × 79.50 + 2 × 68. "
        "In 2026 the gate price was €10 more per ticket.",
        "כ-295 €: כרטיסים יומיים מקוונים לפי תאריך לעונת 2027 (מ-20.3.2027) – מבוגר (12+) 70–79.50 €, ילד 4–11 59–68 € (פורסם בנובמבר 2026; "
        "travelbook.de, freizeit.ch – לוח המחירים הרשמי נותן את המחיר לכל תאריך) → הקצה העליון לאוגוסט: 2 × 79.50 + 2 × 68. "
        "ב-2026 בקופה זה עלה 10 € יותר לכרטיס.")
    a["sources"] += [["travelbook – Europa-Park raises its prices for 2027", "https://www.travelbook.de/attraktionen/europa-park-erhoeht-2027-die-preise"],
                     ["freizeit.ch – Europa-Park prices 2027", "https://www.freizeit.ch/?p=25788"]]
    B = D["budget"]
    B["attractions_local"] = round(B["attractions_local"] + 13, 1)
    att = next(x for x in B["lines"] if x["key"] == "att")
    att["eur"] = round(att["eur"] + 13, 2)
    rep(att["label"], ("(943.0 EUR)", "(943.0 EUR)"), ("(956.0 EUR)", "(956.0 EUR)"))
    return L("Europa-Park has announced its 2027 prices (adult €70–79.50, child €59–68, by date), so the park day is now ≈ €295 (it was ≈ €282); "
             "Rulantica and the other tickets have no 2027 prices yet.",
             "אירופה-פארק פרסם את מחירי 2027 (מבוגר 70–79.50 €, ילד 59–68 €, לפי תאריך), אז יום הפארק עכשיו כ-295 € (היה כ-282 €); "
             "לרולנטיקה ולשאר הכרטיסים עדיין אין מחירי 2027.")


# ---------------------------------------------------------------- common part
def run(cc):
    D0 = json.loads(subprocess.check_output(["git", "-C", ROOT, "show", f"{BASE}:app/trip-data-{cc}.json"]).decode("utf8"))
    D, ver = copy.deepcopy(D0), VER[cc]
    n, name = int(ver.lstrip("v")), D["country"]["name"]
    car0 = sum(l[1] for l in D0["car"]["lines"])
    car_txt, alt_txt = globals()[cc](D)
    car1 = round(sum(l[1] for l in D["car"]["lines"]), 2)
    fuel_txt, tick_txt = fuel(D, cc), tickets(D, cc)
    patch(D,{f"hotels.{k}.alt": v for k, v in json.load(open(os.path.join(HERE, f"alt_{cc}.json"), encoding="utf8")).items()})

    D["version"] = {"id": ver, "date": "2026-12-28", "label": {"en": f"{name['en']} {ver}", "he": f"{name['he']} גרסה {n}"}}
    D["approved"] = {"version": f"{cc} {ver}", "approved_on": "2026-12-28", "by": "traveller"}
    B = D["budget"]
    B["total_eur"] = round(sum(l["eur"] for l in B["lines"]), 2)
    B["live_part_eur"] = round(sum(l["eur"] for l in B["lines"] if l["status"] == "live"), 2)
    delta = round(car1 - car0, 2)
    for r in D["date_options"]:                     # the date table uses the plan's car for every date
        r["car_eur"], r["total_eur"] = car1, round(r["total_eur"] + delta, 2)

    t0, t1 = D0["budget"]["total_eur"], B["total_eur"]
    first = {
        "en": f"What changed in {ver}: car hire was re-priced on 28 Dec 2026 on DiscoverCars (driver living in Israel, age 35): {car_txt['en']}. Car + boosters "
              f"{money(car0)} → {money(car1)}. The hotel alternatives under each hotel were re-checked on Booking.com the same day (free cancellation, A/C): {alt_txt['en']}. "
              f"{fuel_txt['en']} {tick_txt['en']} Flights and the chosen hotels keep their 26 Dec 2026 prices. The estimated total is now about {money(t1)} (it was {money(t0)}). "
              f"The plan itself – dates, places and days – is the same.",
        "he": f"מה השתנה בגרסה {n}: השכרת הרכב תומחרה מחדש ב-28.12.2026 ב-DiscoverCars (נהג תושב ישראל, בן 35): {car_txt['he']}. רכב + בוסטרים "
              f"{car0:,.0f} € ← {car1:,.0f} €. החלופות שמתחת לכל מלון נבדקו מחדש ב-Booking.com באותו יום (ביטול חינם, מיזוג): {alt_txt['he']}. "
              f"{fuel_txt['he']} {tick_txt['he']} לטיסות ולמלונות שנבחרו נשארים המחירים מ-26.12.2026. הסכום המשוער הוא עכשיו כ-{t1:,.0f} € (היה {t0:,.0f} €). "
              f"התוכנית עצמה – תאריכים, מקומות וימים – לא השתנתה."}
    old = D["changes"][0]
    pv = D0["version"]["id"]
    rep(old, (f"What changed in {pv}:", f"מה השתנה בגרסה {int(pv[1:])}:"), (f"Earlier, in {pv}:", f"קודם, בגרסה {int(pv[1:])}:"))
    row = next((r for r in D0["date_options"] if r["chosen"]), None)
    if row and delta:
        a, b = row["total_eur"], row["total_eur"] + delta
        rep(D["changes"][1], (f"≈ {money(a)}", f"כ-{a:,.0f} €"), (f"≈ {money(b)}", f"כ-{b:,.0f} €"))
    D["changes"].insert(0, first)

    U = D["ui"]
    U["en"]["eyebrow"] = re.sub(r" v\d+ research", f" {ver} research", U["en"]["eyebrow"]).replace(" · awaiting", " · car hire 28 Dec 2026 · awaiting")
    U["he"]["eyebrow"] = re.sub(r"גרסה \d+", f"גרסה {n}", U["he"]["eyebrow"]).replace(" · ממתין", " · השכרת רכב 28.12.2026 · ממתין")
    for k, a, b in (("en", "found 26 Dec 2026 (", "found 26 Dec 2026, car hire 28 Dec 2026 ("), ("he", "מ-26.12.2026 (", "מ-26.12.2026, השכרת רכב מ-28.12.2026 (")):
        assert a in U[k]["legend"], (cc, k)
        U[k]["legend"] = U[k]["legend"].replace(a, b)
    U["en"]["next_t"] = re.sub(r" v\d+ is in the mobile", f" {ver} is in the mobile", U["en"]["next_t"])
    U["he"]["next_t"] = re.sub(r" גרסה \d+ נמצאת", f" גרסה {n} נמצאת", U["he"]["next_t"])

    out = os.path.join(ROOT, "app", f"trip-data-{cc}.json")
    json.dump(D, open(out, "w", encoding="utf8"), ensure_ascii=False, indent=1)
    print(f"{cc} {ver}: car+boosters €{car0:.2f} → €{car1:.2f}  total €{t0:.2f} → €{t1:.2f}  live €{B['live_part_eur']:.2f}")


if __name__ == "__main__":
    for cc in sys.argv[1:] or VER:
        run(cc)
