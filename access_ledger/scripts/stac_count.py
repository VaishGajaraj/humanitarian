"""Count STAC items on Microsoft Planetary Computer for a collection, bbox and date range.
Metadata only (ids), paging through results. Usage: stac_count.py COLL W S E N START END [MAX_CLOUD]
With MAX_CLOUD, only items whose eo:cloud_cover is below it are counted."""
import json, sys, urllib.request
coll, w, s, e, n, start, end = sys.argv[1], *map(float, sys.argv[2:6]), sys.argv[6], sys.argv[7]
max_cloud = float(sys.argv[8]) if len(sys.argv) > 8 else None
url = "https://planetarycomputer.microsoft.com/api/stac/v1/search"
body = {"collections": [coll], "bbox": [w, s, e, n], "datetime": f"{start}/{end}",
        "limit": 1000, "fields": {"include": ["id", "properties.datetime"], "exclude": ["assets", "links", "geometry"]}}
if max_cloud is not None:
    body["query"] = {"eo:cloud_cover": {"lt": max_cloud}}
total, pages, days = 0, 0, set()
req = urllib.request.Request(url, data=json.dumps(body).encode(), headers={"Content-Type": "application/json"})
while True:
    with urllib.request.urlopen(req, timeout=120) as r:
        d = json.load(r)
    feats = d["features"]; total += len(feats); pages += 1
    days.update(f["properties"]["datetime"][:10] for f in feats if f.get("properties", {}).get("datetime"))
    nxt = [l for l in d.get("links", []) if l.get("rel") == "next"]
    if not nxt or not feats or pages > 40: break
    l = nxt[0]
    req = urllib.request.Request(l["href"], data=json.dumps(l.get("body", body)).encode() if l.get("method","GET")=="POST" else None,
                                 headers={"Content-Type": "application/json"}, method=l.get("method", "GET"))
print(json.dumps({"collection": coll, "bbox": [w, s, e, n], "start": start, "end": end, "items": total, "distinct_days": len(days), "pages": pages,
                  **({"max_cloud": max_cloud} if max_cloud is not None else {})}))
