#!/usr/bin/env python3
"""Flight lists from the Kiwi.com and Skiplagged search servers (MCP over HTTP, no key needed) – used when Google
Flights blocks this environment (HTTP 429 on 26 Dec 2026).

usage: agg.py <snapshot.json> <rawdir> "label|FROM|TO|YYYY-MM-DD" ...
Each search is asked once from each source (raw answers saved in <rawdir>). Kept: at most 1 stop, no overnight
connection, one ticket per direction (self-transfer combinations and hidden-city fares are dropped). The two lists are
merged (same flight numbers -> the lower price) and written into <snapshot.json> in snapshot.py's format; other searches
in the file are kept. Prices: EUR, total for 2 adults + 2 children, cheapest fare, bags not included."""
import datetime
import json
import os
import re
import subprocess
import sys
import time
from urllib.parse import unquote

KIWI, SKIP = "https://mcp.kiwi.com", "https://mcp.skiplagged.com/mcp"
# Google Flights' spelling of the airlines, so names match the earlier snapshots and render.AIRLINE_HE
NAMES = {"LH": "Lufthansa", "LX": "SWISS", "OS": "Austrian", "SN": "Brussels Airlines", "A3": "Aegean", "OA": "Olympic Air",
         "W6": "Wizz Air", "W4": "Wizz Air", "W9": "Wizz Air", "5W": "Wizz Air", "6H": "Israir Airlines", "IZ": "Arkia",
         "LY": "El Al", "QS": "Smartwings", "RO": "TAROM", "IB": "Iberia", "KL": "KLM", "AF": "Air France", "AZ": "ITA",
         "LO": "LOT", "BT": "Air Baltic", "BA": "British Airways", "TP": "Tap Air Portugal", "GQ": "SKY express",
         "J2": "Azerbaijan Airlines", "EY": "Etihad", "5F": "FLYONE", "DE": "Condor", "EW": "Eurowings", "H4": "HiSky",
         "2W": "World2fly", "TK": "Turkish Airlines", "PC": "Pegasus", "U2": "easyJet", "FR": "Ryanair", "UX": "Air Europa",
         "VY": "Vueling", "EN": "Air Dolomiti", "CL": "Lufthansa City Airlines", "A9": "Georgian Airways"}


def mcp(url, name, args):
    body = json.dumps({"jsonrpc": "2.0", "id": 1, "method": "tools/call", "params": {"name": name, "arguments": args}})
    out = subprocess.run(["curl", "-sS", "-m", "120", "-X", "POST", "-H", "Content-Type: application/json",
                          "-H", "Accept: application/json, text/event-stream", "--data-binary", "@-", url],
                         input=body, capture_output=True, text=True).stdout
    for line in reversed(out.splitlines()):
        line = line[6:] if line.startswith("data: ") else line
        if line.startswith("{"):
            return json.loads(line)
    raise RuntimeError(f"no answer from {url}: {out[:200]}")


def airline(codes, fallback=""):
    names = list(dict.fromkeys(NAMES.get(c, fallback or c) for c in codes))
    return names[0] if len(names) == 1 else ", ".join(names[:-1]) + " and " + names[-1]


def flight(price, segs, src, url=""):
    """segs: [(from, to, dep datetime, arr datetime, carrier code, number)], local times (aware when known)."""
    d0, a1 = segs[0][2], segs[-1][3]
    dur = (a1 - d0).total_seconds() / 60 if d0.tzinfo else None
    return dict(price=int(round(price)), stops=len(segs) - 1, airline=airline([s[4] for s in segs]),
                fn=" + ".join(f"{s[4]} {s[5]}" for s in segs), dep=d0.strftime("%H:%M"), arr=a1.strftime("%H:%M"),
                plus=(a1.date() - d0.date()).days, dur=round(dur) if dur is not None else None,
                via=[s[1] for s in segs[:-1]], lay=[round((b[2] - a[3]).total_seconds() / 60) for a, b in zip(segs, segs[1:])],
                src=[src], url=url)


def overnight(segs):
    """A connection that spans midnight or lands at the hub between 00:00 and 05:00."""
    return any(a[3].date() != b[2].date() or a[3].hour < 5 for a, b in zip(segs, segs[1:]))


def ask(raw, url, name, args):
    """One request per search: an answer already saved in <rawdir> is read again instead of asking twice."""
    if os.path.exists(raw):
        return json.load(open(raw))
    r = mcp(url, name, args)
    json.dump(r, open(raw, "w"))
    return r


def kiwi(frm, to, date, raw):
    r = ask(raw, KIWI, "search-flight", {"flyFrom": frm, "flyTo": to, "departureDate": f"{date[8:]}/{date[5:7]}/{date[:4]}",
                                    "adults": 2, "children": 2, "currency": "EUR", "locale": "en", "max_sector_stopovers": 1,
                                    "allow_overnight_stopovers": False, "sort": "price"})
    out = []
    for it in json.loads(r["result"]["content"][0]["text"]).get("itineraries", []):
        if len({p.split("_")[0] for p in it["id"].split("|")}) > 1:      # segments sold separately = self-transfer
            continue
        segs = [(s["from"], s["to"], datetime.datetime.fromisoformat(s["departureTime"]), datetime.datetime.fromisoformat(s["arrivalTime"]),
                 s["carrier"], s["flightNumber"][len(s["carrier"]):]) for s in it["outbound"]["segments"]]
        if len(segs) > 2 or overnight(segs):
            continue
        f = flight(it["price"], segs, "Kiwi.com", it.get("bookingUrl", ""))
        f["dur"] = round(it["outbound"]["durationSeconds"] / 60)          # Kiwi times are local without offset
        out.append(f)
    return out


def skiplagged(frm, to, date, raw):
    r = ask(raw, SKIP, "sk_flights_search", {"origin": frm, "destination": to, "departureDate": date, "adults": 2, "children": 2,
                                         "currency": "EUR", "sort": "price", "maxStops": "one", "includeHiddenCity": False,
                                         "includeVirtualInterlining": False, "limit": 40})
    out = []
    for row in r["result"]["content"][0]["text"].splitlines():
        cells = [c.strip() for c in row.strip().strip("|").split("|")]
        if len(cells) < 7 or "€" not in cells[0] or cells[3] not in ("—", "-", ""):
            continue
        legs = re.findall(r"([A-Z]{3}) → ([A-Z]{3}) \((\S+ \S+) → (\S+ \S+)\)", cells[5])
        fns = re.findall(r'\["([A-Z0-9]{2})(\d{1,4})","[A-Z]{3}"', unquote(cells[6]))     # flight numbers in the booking link
        if not legs or len(legs) != len(fns) or len(legs) > 2:
            continue
        segs = [(a, b, datetime.datetime.fromisoformat(d), datetime.datetime.fromisoformat(e), c, n) for (a, b, d, e), (c, n) in zip(legs, fns)]
        if overnight(segs):
            continue
        out.append(flight(float(re.search(r"€([\d,]+)", cells[0]).group(1).replace(",", "")), segs, "Skiplagged"))
    return out


def main(argv):
    if len(argv) < 3:
        sys.exit(__doc__)
    snap, rawdir, jobs = argv[0], argv[1], argv[2:]
    os.makedirs(rawdir, exist_ok=True)
    F = json.load(open(snap, encoding="utf8")) if os.path.exists(snap) else {}
    for job in jobs:
        label, frm, to, date = job.split("|")
        merged = {}
        for name, fn in (("kiwi", kiwi), ("skiplagged", skiplagged)):
            try:
                got = fn(frm, to, date, os.path.join(rawdir, f"{label}.{name}.json"))
            except Exception as e:                                         # one source down: keep the other
                print(label, name, "failed:", str(e)[:150])
                got = []
            for f in got:
                old = merged.get(f["fn"])
                if not old:
                    merged[f["fn"]] = f
                else:
                    old["src"] = sorted(set(old["src"] + f["src"]))
                    if f["price"] < old["price"]:
                        old.update({k: v for k, v in f.items() if k != "src"})
            print(label, name, len(got))
            time.sleep(3)
        fl = sorted(merged.values(), key=lambda f: (f["price"], f["dur"] or 0))
        F[label] = dict(**{"from": frm, "to": to}, date=date, pax=4, fetched=datetime.datetime.now(datetime.timezone.utc).strftime("%Y-%m-%dT%H:%MZ"), full=False,
                        source="Kiwi.com + Skiplagged (one ticket per direction; Skiplagged USD prices converted by Skiplagged)", flights=fl)
        json.dump(F, open(snap, "w", encoding="utf8"), ensure_ascii=False, indent=1)
    print("written", snap)


if __name__ == "__main__":
    main(sys.argv[1:])
