# Hakee Suomen golfkentät OpenStreetMapista (Overpass) ja kirjoittaa golf.json-tiedoston sivua varten.
import json, sys, time, urllib.parse, urllib.request
Q = '[out:json][timeout:120];area["ISO3166-1"="FI"][admin_level=2]->.a;nwr["leisure"="golf_course"]["name"](area.a);out center tags;'
HOSTS = ["https://overpass-api.de/api/interpreter", "https://overpass.kumi.systems/api/interpreter", "https://overpass.private.coffee/api/interpreter"]
data = None
for attempt in range(3):
    for h in HOSTS:
        try:
            req = urllib.request.Request(h, data=urllib.parse.urlencode({"data": Q}).encode(),
                headers={"User-Agent": "golfsaa-kenttalista (https://flindeezy.github.io/golfsaa/)", "Referer": "https://flindeezy.github.io/golfsaa/"})
            with urllib.request.urlopen(req, timeout=180) as r:
                j = json.load(r)
            if len(j.get("elements", [])) > 20:
                data = j; break
        except Exception as e:
            print(h, e, file=sys.stderr)
    if data: break
    time.sleep(60)
if not data: sys.exit("Overpass ei vastannut")
seen, out = set(), []
for e in data["elements"]:
    t = e.get("tags", {}); n = t.get("name")
    la = e.get("lat", e.get("center", {}).get("lat")); lo = e.get("lon", e.get("center", {}).get("lon"))
    if not n or la is None or n.lower() in seen: continue
    seen.add(n.lower()); out.append({"name": n, "lat": round(la, 5), "lon": round(lo, 5), "city": t.get("addr:city", "")})
out.sort(key=lambda g: g["name"].lower())
json.dump({"updated": time.strftime("%Y-%m-%d"), "l": out}, open("golf.json", "w"), ensure_ascii=False, separators=(",", ":"))
print(len(out), "kenttää")
