#!/usr/bin/env python3
"""Fetch OSRM driving routes (simplified GeoJSON) for named point lists and cache them as JSON.
usage: osrm_get.py <outdir> <name> "lat,lng" "lat,lng" ...   (skips the call when <outdir>/<name>.json exists)"""
import json, os, sys, time, urllib.request

def get(outdir, name, pts):
    path = os.path.join(outdir, name + ".json")
    if os.path.exists(path):
        return json.load(open(path))
    coords = ";".join(f"{lng},{lat}" for lat, lng in pts)
    url = f"https://router.project-osrm.org/route/v1/driving/{coords}?overview=simplified&geometries=geojson&steps=false"
    r = json.load(urllib.request.urlopen(urllib.request.Request(url, headers={"User-Agent": "trip-planner"}), timeout=60))
    if r.get("code") != "Ok":
        sys.exit(f"{name}: {r.get('code')} {r.get('message')}")
    json.dump(r, open(path, "w"))
    time.sleep(1)                      # the public demo server asks for at most 1 request per second
    return r

if __name__ == "__main__":
    outdir, name, *pp = sys.argv[1:]
    r = get(outdir, name, [tuple(map(float, p.split(","))) for p in pp])["routes"][0]
    print(name, round(r["distance"] / 1000, 1), "km", round(r["duration"] / 60), "min", [(round(l["distance"] / 1000, 1), round(l["duration"] / 60)) for l in r["legs"]])
