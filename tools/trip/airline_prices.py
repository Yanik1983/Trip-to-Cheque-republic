"""Apply flight prices re-checked by hand on the airlines' own sites (or another site) to the built trip data.

usage: python3 tools/trip/airline_prices.py tools/data/<date>/airline_prices.json

The JSON holds, per trip code: "legs" (index 0 = outbound, 1 = return) with the new total for 4 passengers in EUR and
where it was found, and "notes" (en/he) that say what was checked for every leg, priced or not. Only the price of the
chosen flight changes; the other options in the lists keep their earlier prices, and their "€N more" notes are recomputed
against the new price of the chosen flight.
"""
import json, os, re, sys

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))


def money(x):
    return f"€{x:,.0f}"


def renote(rows, new):
    for r in rows:
        if r.get("best"):
            r["price_eur"] = new
            continue
        d = r["price_eur"] - new
        en = "Same price" if d == 0 else f"€{abs(d):g} more" if d > 0 else f"€{abs(d):g} cheaper"
        he = "אותו מחיר" if d == 0 else f"יקרה ב-{abs(d):g} €" if d > 0 else f"זולה ב-{abs(d):g} €"
        r["note"]["en"] = re.sub(r"^(Same price|€[\d,.]+ (more|cheaper))", en, r["note"]["en"])
        r["note"]["he"] = re.sub(r"^(אותו מחיר|(יקרה|זולה) ב-[\d,.]+ €)", he, r["note"]["he"])


def main(path):
    P = json.load(open(path, encoding="utf8"))
    checked = P.pop("_checked")
    for cc, spec in P.items():
        f = os.path.join(ROOT, "app", f"trip-data-{cc}.json")
        D = json.load(open(f, encoding="utf8"))
        fl, old_total = D["flights"], D["budget"]["total_eur"]
        for i, leg in spec.get("legs", {}).items():
            i = int(i)
            c = fl["chosen"][i]
            assert c["flight"] == leg["flight"], (cc, c["flight"], leg["flight"])
            print(f"{cc} {['out', 'back'][i]} {c['flight']}: €{c['price_eur']} → €{leg['eur']}")
            c["price_eur"] = leg["eur"]
            for ch in fl["choices"]["out" if i == 0 else "back"]:
                if ch["default"]:
                    assert ch["fn"] == leg["flight"]
                    ch["price_eur"] = leg["eur"]
            renote(fl["evening_outbound_options" if i == 0 else "return_options"], leg["eur"])
        o, b = fl["chosen"]
        for l in D["budget"]["lines"]:
            if l["key"] == "flights":
                l["eur"] = o["price_eur"] + b["price_eur"]
        D["budget"]["total_eur"] = round(sum(l["eur"] for l in D["budget"]["lines"]), 2)
        D["budget"]["live_part_eur"] = round(sum(l["eur"] for l in D["budget"]["lines"] if l["status"] == "live"), 2)
        new_total = D["budget"]["total_eur"]
        fl["note"] = spec["note"]
        ch0 = D["changes"][0]
        if "change_old_en" in spec:  # a later update: replace the sentence an earlier run wrote
            pat_en = re.escape(spec["change_old_en"]) + r" The estimated total is now about €[\d,]+"
            pat_he = re.escape(spec["change_old_he"]) + r" הסכום המשוער הוא עכשיו כ-[\d,]+ €"
            assert re.search(pat_en, ch0["en"]) and re.search(pat_he, ch0["he"]), cc
        else:
            pat_en = r"The flights are the ones priced on .*? so their prices could not be re-checked\. The estimated total is now about €[\d,]+"
            pat_he = r"הטיסות הן אלה שתומחרו ב-.*?ולכן המחירים שלהן לא נבדקו מחדש\. הסכום המשוער הוא עכשיו כ-[\d,]+ €"
        ch0["en"] = re.sub(pat_en, lambda m: spec["change_en"] + f" The estimated total is now about {money(new_total)}", ch0["en"])
        ch0["he"] = re.sub(pat_he, lambda m: spec["change_he"] + f" הסכום המשוער הוא עכשיו כ-{new_total:,.0f} €", ch0["he"])
        assert spec["change_en"] in ch0["en"] and spec["change_he"] in ch0["he"], cc
        ch2 = next(x for x in D["changes"] if x["en"].startswith("Flights (prices of"))
        ch2["en"] = re.sub(r"^Flights \(prices of [^)]*\)", f"Flights ({spec['prices_of']['en']})", ch2["en"])
        ch2["he"] = re.sub(r"^טיסות \(מחירים מ-[^)]*\)", f"טיסות ({spec['prices_of']['he']})", ch2["he"])
        for L in ("en", "he"):
            U = D["ui"][L]
            assert spec["eyebrow_from"][L] in U["eyebrow"], (cc, L)
            U["eyebrow"] = U["eyebrow"].replace(spec["eyebrow_from"][L], spec["eyebrow_to"][L])
            U["legend"] = U["legend"].replace(spec["eyebrow_from"][L], spec["eyebrow_to"][L])
        json.dump(D, open(f, "w", encoding="utf8"), ensure_ascii=False, indent=1)
        print(f"  {cc} total €{old_total:,.2f} → €{new_total:,.2f}")


if __name__ == "__main__":
    main(sys.argv[1])
