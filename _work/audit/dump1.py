import json, sys
sys.stdout.reconfigure(encoding="utf-8")
d = json.load(open("_work/audit/shots/structure.json", encoding="utf-8"))
for k in ["en:home", "fa:home", "ar:home"]:
    r = d[k]
    print("="*80); print(k, "|", r["title"], "| dir", r["dir"])
    for n in r["nav"]:
        print("  NAV:", n["text"], n["href"], "children:", n["children"])
    print("  FOOT:", [f["text"] for f in r["footLinks"]])
    print("  SOCIAL:", r["social"])
    print("  TEL:", r["tels"])
    print("  COPY:", r["copyright"])
