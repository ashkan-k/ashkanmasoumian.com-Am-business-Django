import json, sys
sys.stdout.reconfigure(encoding="utf-8")
d = json.load(open("_work/audit/shots/structure.json", encoding="utf-8"))
for page in ["home","about","services","solutions","work","contact","privacy","terms"]:
    r = d["en:"+page]
    print("="*90); print(page.upper(), "|", r["title"])
    for s in r["secs"]:
        e, h1, h2, h3 = s["eyebrow"], s["h1"], s["h2"], s["h3"]
        if e or h2 or h1:
            dup = " <<< DUP" if e and (e == h2 or e == h3) else ""
            print(f"  [{s['id']}] E={e!r} H1={h1!r} H2={h2!r} H3={h3!r}{dup}")
