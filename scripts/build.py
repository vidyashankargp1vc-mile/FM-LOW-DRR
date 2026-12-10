"""Build site/data.json from the newest data/Low_DRR_*.zip. Usage: ZIP_PASSWORD=... python scripts/build.py"""
import csv, glob, io, json, os, re, sys, zipfile
from collections import Counter, defaultdict

zips = sorted(glob.glob("data/Low_DRR_*.zip"), key=lambda p: re.findall(r"\d{8}", p)[:1] or [""])
if not zips: sys.exit("no zip in data/")
z = zipfile.ZipFile(zips[-1]); z.setpassword(os.environ["ZIP_PASSWORD"].encode())
rd = lambda n: list(csv.DictReader(io.TextIOWrapper(z.open(n), encoding="utf-8-sig")))
num = lambda v: float(v) if v not in ("", None) else 0.0

summary, pivot, raw = rd("Summary.csv"), rd("Pivot.csv"), rd("Raw_Data.csv")
hubs = defaultdict(lambda: [0, 0, 0.0, 0.0])  # locs, orders, expected, picked
for r in pivot:
    h = hubs[r["Hub"] or "Unknown"]
    h[0] += 1; h[1] += int(num(r["Count of order_external_id"])); h[2] += num(r["Expected"]); h[3] += num(r["Picked"])
cnt = lambda col: Counter(r[col] or "NA" for r in raw).most_common(12)

out = {
  "source": os.path.basename(zips[-1]),
  "date": (re.findall(r"(\d{4})(\d{2})(\d{2})", zips[-1]) or [("","","")])[0],
  "summary": [{"metric": r["Metric"], "count": int(r["Count"]), "orders": int(r["Order Count"])} for r in summary],
  "hubs": sorted(([k, *v] for k, v in hubs.items()), key=lambda x: -x[1]),
  "sellers": [{"seller_id": r["seller_id"], "loc": r["Location_ID"], "name": r["display_name"],
               "orders": int(r["Order_Count"]), "drr": num(r["Sales_DRR"])} for r in rd("Top_Sellers.csv")],
  "pivot_cols": ["loc", "seller", "dist", "orders", "drr_bucket", "sales_drr", "hub", "otc", "expected", "picked", "attempt"],
  "pivot": [[r["Row Labels"], r["seller_id"], r["seller_to_hub_distance_km"], int(num(r["Count of order_external_id"])),
             r["DRR"], num(r["Sales_DRR"]), r["Hub"], r["Otc_status"], num(r["Expected"]), num(r["Picked"]), r["Attempt"]] for r in pivot],
  "raw_rows": len(raw),
  "breakdowns": {"mp_status": cnt("mp_status"), "remark": cnt("remark"), "seller_state": cnt("seller_state"),
                 "seller_live_flag": cnt("seller_live_flag"), "city": cnt("city")},
}
os.makedirs("site", exist_ok=True)
json.dump(out, open("site/data.json", "w"), separators=(",", ":"))
print("built from", zips[-1], len(pivot), "pivot rows")
