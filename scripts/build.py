"""Build site/data.json from the newest data/YYYY-MM-DD.csv (all rows are DRR<10 orders)."""
import csv, glob, json, os
from collections import Counter, defaultdict

files = sorted(glob.glob("data/????-??-??.csv"))
if not files: raise SystemExit("no data/YYYY-MM-DD.csv found")
rows = list(csv.DictReader(open(files[-1], encoding="utf-8-sig")))
num = lambda v: float(v) if v else 0.0
loc = {}
for r in rows:
    k = r["fulfill_item_unit_region"]
    d = loc.setdefault(k, {"seller": r["seller_id"], "name": r["display_name"], "dist": r["seller_to_hub_distance_km"],
        "orders": 0, "drr": num(r["Sales_DRR"]), "hub": r["_resolved_hub"] or "Unknown", "state": r["seller_state"],
        "city": r["city"], "mp": Counter()})
    d["orders"] += 1; d["mp"][r["mp_status"]] += 1
hubs = defaultdict(lambda: [0, 0])
for d in loc.values():
    hubs[d["hub"]][0] += 1; hubs[d["hub"]][1] += d["orders"]
cnt = lambda col: Counter(r[col] or "NA" for r in rows).most_common(12)
top = sorted(loc.items(), key=lambda x: -x[1]["orders"])[:10]
out = {
  "date": os.path.basename(files[-1])[:-4],
  "orders": len(rows), "locations": len(loc), "sellers": len({d["seller"] for d in loc.values()}),
  "hubs": sorted(([k, *v] for k, v in hubs.items()), key=lambda x: -x[1]),
  "top_sellers": [{"name": d["name"] or d["seller"], "orders": d["orders"], "drr": d["drr"]} for _, d in top],
  "cols": ["loc", "seller", "name", "dist", "orders", "sales_drr", "hub", "state", "city", "mp_status"],
  "table": [[k, d["seller"], d["name"], d["dist"], d["orders"], d["drr"], d["hub"], d["state"], d["city"],
             d["mp"].most_common(1)[0][0]] for k, d in loc.items()],
  "breakdowns": {"mp_status": cnt("mp_status"), "remark": cnt("remark"), "seller_state": cnt("seller_state"),
                 "city": cnt("city"), "seller_live_flag": cnt("seller_live_flag")},
}
os.makedirs("site", exist_ok=True)
json.dump(out, open("site/data.json", "w"), separators=(",", ":"))
print(files[-1], len(rows), "orders", len(loc), "locations")
