#!/usr/bin/env python3
"""Hand-written notes for the 26 Dec 2026 update, saved as patch_<cc>.json (update.py applies them).
Run after a first update.py pass (it reads the generated texts from app/); running it again is a no-op."""
import json, os, subprocess

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, "..", "..", ".."))


def gen(cc):
    return json.load(open(os.path.join(ROOT, "app", f"trip-data-{cc}.json")))


def flights_part(c):
    """The generated flight sentences of changes[0] (between the sources and the hotel sentence)."""
    en = c["en"].split("hotels on Booking.com. ", 1)[1].split(" Hotels (the same ones", 1)[0]
    he = c["he"].split("מלונות ב-Booking.com. ", 1)[1].split(" מלונות (אותם מלונות", 1)[0]
    return en, he


def head(c):
    return c["en"].split("hotels on Booking.com. ", 1)[0] + "hotels on Booking.com.", c["he"].split("מלונות ב-Booking.com. ", 1)[0] + "מלונות ב-Booking.com."


def insert_before_total(c, en, he):
    a, b = c["en"].split(" The estimated total", 1), c["he"].split(" הסכום המשוער", 1)
    return {"en": a[0] + " " + en + " The estimated total" + a[1], "he": b[0] + " " + he + " הסכום המשוער" + b[1]}


def total(d):
    return d["budget"]["total_eur"]


patches = {}

d = gen("cz")
c = d["changes"][0]
h0, (fe, fh) = head(c), flights_part(c)
t = total(d)
patches["cz"] = {"changes.0": {
    "en": f"{h0[0]} {fe} Lake Lipno: Jedeme Lipno does not list air conditioning in its room list, so it is replaced by Apartmán PŘÍRODNÍ in "
          f"Slupečná – two bedrooms, A/C in the room, free cancellation, €665 instead of €523. This is my pick; you have not chosen it yet. It is not "
          f"on the beach (the beach, Hopsárium and Aquaworld are 4 min by car), so days 5–10 were re-routed. Hotels €1,244 → €1,352 (The Nova Apart "
          f"Hotel €721 → €687). The estimated total is now about €{t:,.0f} (it was €4,396).",
    "he": f"{h0[1]} {fh} באגם ליפנו: ב-Jedeme Lipno מיזוג לא מופיע ברשימת מתקני החדר, ולכן הוא מוחלף ב-Apartmán PŘÍRODNÍ בסלופצ'נה – שני חדרי "
          f"שינה, מיזוג בחדר, ביטול חינם, 665 € במקום 523 €. זו הבחירה שלי; עוד לא בחרתם בה. הדירה לא על החוף (החוף, ההופסריום והאקוואוורלד "
          f"במרחק 4 דק' ברכב), ולכן המסלולים בימים 5–10 חושבו מחדש. מלונות: 1,244 € ← 1,352 € (The Nova Apart Hotel 721 € ← 687 €). הסכום "
          f"המשוער הוא עכשיו כ-{t:,.0f} € (היה 4,396 €)."}}

d = gen("de")
c = d["changes"][0]
h0, (fe, fh) = head(c), flights_part(c)
t = total(d)
patches["de"] = {"changes.0": {
    "en": f"{h0[0]} Your choice 'Freiburg + water park' is now the plan: Schönhier in Schluchsee turned out to have a fan, not air conditioning, so "
          f"the first 5 nights move to Zum Rebberg in Freiburg-Waltershofen – a two-bedroom apartment with a garden, A/C in the room, free "
          f"cancellation, €828 instead of €1,298 – and the Badeparadies water world becomes a planned day. Days 1–7 were re-planned around the new "
          f"base (drive times from OSRM); days 8–10 in Rust stay as they were. {fe} Same price, other times: Iberia IB 1874 + IB 629 lands at 14:00 "
          f"(easier for the 17:00–22:00 check-in) and Lufthansa LH 1191 + LH 690 leaves at 14:35 (a relaxed last morning). Hotels €2,057 → €1,601 "
          f"(Busch's in Rust €760 → €773). The estimated total is now about €{t:,.0f} (it was €5,980).",
    "he": f"{h0[1]} הבחירה שלכם 'פרייבורג + פארק מים' היא עכשיו התוכנית: התברר שב-Schönhier בשלוכזה יש מאוורר ולא מיזוג, ולכן 5 הלילות "
          f"הראשונים עוברים ל-Zum Rebberg בפרייבורג-ולטרסהופן – דירה עם שני חדרי שינה וגינה, מיזוג בחדר, ביטול חינם, 828 € במקום 1,298 € – "
          f"ועולם המים באדפרדיז נכנס כיום מתוכנן. ימים 1–7 תוכננו מחדש סביב הבסיס החדש (זמני נסיעה לפי OSRM); ימים 8–10 ברוסט נשארו כמו "
          f"שהיו. {fh} באותו מחיר בשעות אחרות: איבריה IB 1874 + IB 629 נוחתת ב-14:00 (נוח יותר לצ'ק-אין 17:00–22:00), ולופטהנזה LH 1191 + "
          f"LH 690 ממריאה ב-14:35 (בוקר אחרון רגוע). מלונות: 2,057 € ← 1,601 € (Busch's ברוסט 760 € ← 773 €). הסכום המשוער הוא עכשיו "
          f"כ-{t:,.0f} € (היה 5,980 €)."}}

d = gen("si")
c = d["changes"][0]
rt_en = "Both Lufthansa flights are one round-trip ticket on Expedia ($2,355.12 ≈ €2,199 for the four of you), shown split by their one-way prices."
rt_he = "שתי טיסות לופטהנזה הן כרטיס הלוך-חזור אחד ב-Expedia ($2,355.12, כ-2,199 € לארבעתכם), כאן מחולק לפי המחיר של כל כיוון לבד."
c = {"en": c["en"].replace(" Hotels (the same ones", f" {rt_en} Hotels (the same ones", 1),
     "he": c["he"].replace(" מלונות (אותם מלונות", f" {rt_he} מלונות (אותם מלונות", 1)}
c = insert_before_total(c, "v7 used Muznik's rate for fewer guests by mistake; €1,050 is Booking's price for 2 adults + 2 children.",
                        "גרסה 7 השתמשה בטעות במחיר של Muznik לפחות אורחים; 1,050 € הוא המחיר של Booking ל-2 מבוגרים + 2 ילדים.")
v6 = json.loads(subprocess.check_output(["git", "-C", ROOT, "show", "23759e3:app/trip-data-si.json"]).decode("utf8"))["days"][9]
p1 = dict(v6["plan"][1])
p1["en"] += " The relaxed 14:20 return of v7 (LH 1461 + LH 690) now costs €1,440 on its own."
p1["he"] += " החזור הרגוע של 14:20 מגרסה 7 (LH 1461 + LH 690) עולה עכשיו 1,440 € לבד."
patches["si"] = {
    "changes.0": c,
    "flights.note": {
        "en": "Live prices found 26 Dec 2026, total for 2 adults + 2 children, bags not included. The chosen flights are one Lufthansa round-trip "
              "ticket on Expedia ($2,355.12 ≈ €2,199 for 4), split between the legs in proportion to their one-way prices; the other options are "
              "one-way fares from Kiwi.com + Skiplagged. Flights with more than one stop are left out.",
        "he": "מחירים חיים מ-26.12.2026, סה\"כ ל-2 מבוגרים + 2 ילדים, ללא כבודה. הטיסות שנבחרו הן כרטיס הלוך-חזור אחד של לופטהנזה ב-Expedia "
              "($2,355.12, כ-2,199 € ל-4), מחולק בין הכיוונים לפי המחיר של כל כיוון לבד; שאר האפשרויות הן מחירים לכיוון אחד מ-Kiwi.com + "
              "Skiplagged. טיסות עם יותר מעצירה אחת לא נכללו."},
    "days.10.title": v6["title"],
    "days.10.plan.1": p1}

patches["hu"] = {"changes.0": insert_before_total(gen("hu")["changes"][0],
    "v7 used WestSide's rate for 2 guests by mistake; €672 is the price for 2 adults + 2 children.",
    "גרסה 7 השתמשה בטעות במחיר של WestSide לשני אורחים; 672 € הוא המחיר ל-2 מבוגרים + 2 ילדים.")}
patches["ge"] = {"changes.0": insert_before_total(gen("ge")["changes"][0],
    "v7 used rates for fewer guests by mistake; the new prices are the ones Booking shows for 2 adults + 2 children.",
    "גרסה 7 השתמשה בטעות במחירים לפחות אורחים; המחירים החדשים הם אלה ש-Booking מציג ל-2 מבוגרים + 2 ילדים.")}

for cc, P in patches.items():
    f = os.path.join(HERE, f"patch_{cc}.json")
    if os.path.exists(f):
        print("exists, kept:", f)
        continue
    json.dump(P, open(f, "w", encoding="utf8"), ensure_ascii=False, indent=1)
    print("written", f, list(P))
