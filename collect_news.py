import email.utils, json, re, time, urllib.parse, urllib.request, xml.etree.ElementTree as ET
from datetime import timezone

WARN = ["廉署", "廉政公署", "判囚", "挪用", "拘捕", "起訴", "洩題", "投訴", "爭議", "縮班", "殺校", "停辦", "失當"]
POS = ["關愛", "愛心", "正向", "金獎", "冠軍", "卓越教學", "獲獎", "嘉許", "專訪", "STEM", "STEAM"]

def tone_of(t):
    if any(k in t for k in WARN): return "warn"
    if any(k in t for k in POS): return "pos"
    return "neutral"

def fetch(name):
    url = f"https://news.google.com/rss/search?q={urllib.parse.quote(name)}&hl=zh-HK&gl=HK&ceid=HK:zh-Hant"
    req = urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0"})
    out = []
    try:
        with urllib.request.urlopen(req, timeout=12) as r:
            root = ET.fromstring(r.read())
        for item in root.findall("./channel/item")[:3]:
            raw = (item.findtext("title") or "").strip()
            title = re.sub(r"\s*-\s*[^-]+$", "", raw).strip() or raw
            link = (item.findtext("link") or "").strip()
            pub = (item.findtext("pubDate") or "").strip()
            src_el = item.find("source")
            src = (src_el.text or "Google News").strip() if src_el is not None else "Google News"
            d = ""
            if pub:
                try: d = email.utils.parsedate_to_datetime(pub).astimezone(timezone.utc).strftime("%Y-%m-%d")
                except Exception: d = pub[:10]
            out.append({"tone": tone_of(title), "text": title, "src": f"{src} ({d})" if d else src, "url": link})
    except Exception:
        pass
    return out

schools = json.load(open("hk_primary_all_600.json", "r", encoding="utf-8"))
res = {}
for i, s in enumerate(schools, 1):
    n = s.get("name", "").strip()
    if not n: continue
    items = fetch(n)
    if items: res[n] = items
    time.sleep(0.5)
    if i % 50 == 0: print(f"Done {i}/{len(schools)}")

json.dump(res, open("news_updates.json", "w", encoding="utf-8"), ensure_ascii=False, indent=2)
print("Saved", len(res), "schools")
