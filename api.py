import threading
from collections import Counter

from fastapi import FastAPI, HTTPException
from fastapi.staticfiles import StaticFiles
from pydantic import BaseModel

from label import label_cookie
from scan_consent import scan_consent

app = FastAPI()
lock = threading.Lock()


class ScanRequest(BaseModel):
    url: str


@app.post("/scan")
def scan(req: ScanRequest):
    url = req.url.strip()
    if not url.startswith("http"):
        url = "https://" + url

    if not lock.acquire(blocking=False):
        raise HTTPException(status_code=429, detail="Another scan is running. Try again in a minute.")
    try:
        r = scan_consent(url)
    except Exception as e:
        raise HTTPException(status_code=500, detail="Scan failed: " + type(e).__name__)
    finally:
        lock.release()

    if not r["banner_found"]:
        return {
            "banner_found": False,
            "url": url,
            "cookies_before": r["cookies_before"],
            "third_party_before": r["third_party_before"],
        }

    cookies = []
    counts = Counter()
    for c in r["new_cookies"]:
        label, source = label_cookie(c["name"])
        counts[label] += 1
        cookies.append({"name": c["name"], "domain": c["domain"], "label": label, "source": source})

    return {
        "banner_found": True,
        "url": url,
        "cookies_before": r["cookies_before"],
        "cookies_after": r["cookies_after"],
        "new_third_party_domains": r["new_third_party_domains"],
        "label_counts": dict(counts),
        "cookies": cookies,
    }


app.mount("/", StaticFiles(directory="static", html=True), name="static")