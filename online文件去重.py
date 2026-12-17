# name: online文件去重
# cron: 3 0 * * *
import json
p = "online_tokens.json"
d = json.load(open(p, encoding="utf-8"))
seen, out = set(), []
for a in d["accounts"]:
    k = (a.get("phone"), a.get("source_token"))
    if k in seen:
        continue
    seen.add(k)
    out.append(a)
d["accounts"] = out
json.dump(d, open(p, "w", encoding="utf-8"), ensure_ascii=False, indent=2)
print("去重后:", len(out))
