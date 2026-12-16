#!/usr/bin/env python3
"""Publisher Instagram (Instagram API with Instagram Login). DEFAULT = DRY RUN.
Posting sungguhan hanya bila env PUBLISH=1. Hanya baris: approved=Y, status='Siap Posting',
belum tayang, jadwal (WIB) sudah lewat, dan lolos lint.
Env: IG_TOKEN, MEDIA_BASE_URL (mis. https://USER.github.io/REPO), opsional IG_API_VERSION, MAX_PER_RUN."""
import csv, os, sys, time, datetime as dt
from pathlib import Path
import requests
sys.path.insert(0, str(Path(__file__).resolve().parent))
import lint
ROOT = lint.ROOT
WIB = dt.timezone(dt.timedelta(hours=7))
LIVE = os.environ.get("PUBLISH") == "1"
VER = os.environ.get("IG_API_VERSION", "")
BASE = f"https://graph.instagram.com{('/' + VER) if VER else ''}"
TOKEN = os.environ.get("IG_TOKEN", "")
MEDIA = os.environ.get("MEDIA_BASE_URL", "").rstrip("/")

def api(method, path, **params):
    params["access_token"] = TOKEN
    r = requests.request(method, f"{BASE}/{path}", data=params if method == "POST" else None,
                         params=params if method == "GET" else None, timeout=60)
    j = r.json()
    if r.status_code >= 400 or "error" in j: raise RuntimeError(j.get("error", j))
    return j

def url_ok(u):
    try: return requests.head(u, timeout=20, allow_redirects=True).status_code == 200
    except Exception: return False

def wait(cid):
    for _ in range(30):
        s = api("GET", cid, fields="status_code")["status_code"]
        if s == "FINISHED": return
        if s in ("ERROR", "EXPIRED"): raise RuntimeError(f"container {s}")
        time.sleep(10)
    raise RuntimeError("timeout menunggu container")

def publish(r, igid):
    urls = [f"{MEDIA}/{m}" for m in r["media"].split(";") if m]
    for u in urls:
        if not url_ok(u): raise RuntimeError(f"media belum dapat diakses publik: {u}")
    cap, j = r["caption"], r["jenis"]
    if j == "Feeds":
        c = api("POST", f"{igid}/media", image_url=urls[0], caption=cap)["id"]
    elif j == "Reels":
        c = api("POST", f"{igid}/media", media_type="REELS", video_url=urls[0], caption=cap)["id"]; wait(c)
    elif j == "Carousel":
        kids = [api("POST", f"{igid}/media", image_url=u, is_carousel_item="true")["id"] for u in urls]
        c = api("POST", f"{igid}/media", media_type="CAROUSEL", children=",".join(kids), caption=cap)["id"]
    else: raise RuntimeError(f"jenis tidak didukung: {j}")
    return api("POST", f"{igid}/media_publish", creation_id=c)["id"]

def main():
    p = ROOT / "queue" / "queue.csv"
    rows = list(csv.DictReader(open(p, encoding="utf-8"))); cols = list(rows[0].keys())
    now = dt.datetime.now(WIB); done = 0; cap = int(os.environ.get("MAX_PER_RUN", "2"))
    igid = None
    for r in rows:
        if r["approved"] != "Y" or r["status"] != "Siap Posting" or r["posted_id"]: continue
        when = dt.datetime.fromisoformat(f"{r['tanggal']}T{r['jam']}").replace(tzinfo=WIB)
        if when > now: continue
        if done >= cap: break
        errs, _ = lint.check(r)
        if errs: r["error"] = "lint: " + "; ".join(errs); print(f"#{r['nomor']} DITAHAN", r["error"]); continue
        if not LIVE:
            print(f"[DRY-RUN] #{r['nomor']} {r['jenis']} akan tayang ({r['tanggal']} {r['jam']} WIB)"); done += 1; continue
        try:
            igid = igid or api("GET", "me", fields="user_id")["user_id"]
            r["posted_id"] = publish(r, igid); r["posted_at"] = now.isoformat(timespec="seconds"); r["status"] = "Tayang"; r["error"] = ""
            print(f"#{r['nomor']} TAYANG id={r['posted_id']}"); done += 1
        except Exception as ex:
            r["error"] = str(ex)[:300]; print(f"#{r['nomor']} GAGAL {r['error']}")
    with open(p, "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, cols); w.writeheader(); w.writerows(rows)

if __name__ == "__main__":
    main()
