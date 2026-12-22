import ipaddress
import socket
import threading
import time
from collections import Counter, defaultdict, deque
from urllib.parse import urlparse

from fastapi import FastAPI, HTTPException, Request
from fastapi.staticfiles import StaticFiles
from pydantic import BaseModel

from label import label_cookie
from scan_consent import scan_consent

app = FastAPI()
lock = threading.Lock()

RATE_LIMIT = 20
RATE_WINDOW = 3600
CACHE_TTL = 3600

hits = defaultdict(deque)
cache = {}


class ScanRequest(BaseModel):
    url: str


def clean_url(raw):
    url = raw.strip()
    if not url.startswith(("http://", "https://")):
        url = "https://" + url
    parts = urlparse(url)
    if parts.scheme not in ("http", "https") or not parts.hostname:
        raise HTTPException(status_code=400, detail="Enter a valid website address.")
    if parts.port not in (None, 80, 443):
        raise HTTPException(status_code=400, detail="Only standard web ports are allowed.")
    try:
        infos = socket.getaddrinfo(parts.hostname, None)
    except socket.gaierror:
        raise HTTPException(status_code=400, detail="That address could not be found.")
    for info in infos:
        ip = ipaddress.ip_address(info[4][0])
        if not ip.is_global:
            raise HTTPException(status_code=400, detail="That address is not a public website.")
    return url


def check_rate(ip):
    now = time.time()
    q = hits[ip]
    while q and now - q[0] > RATE_WINDOW:
        q.popleft()
    if len(q) >= RATE_LIMIT:
        raise HTTPException(status_code=429, detail="Scan limit reached. Try again later.")
    q.append(now)


def build_result(url, r):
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


@app.post("/scan")
def scan(req: ScanRequest, request: Request):
    url = clean_url(req.url)

    cached = cache.get(url)
    if cached and time.time() - cached[0] < CACHE_TTL:
        return {**cached[1], "cached": True}

    ip = request.client.host if request.client else "unknown"
    if not lock.acquire(blocking=False):
        raise HTTPException(status_code=429, detail="Another scan is running. Try again in a minute.")
    try:
        check_rate(ip)
        r = scan_consent(url)
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail="Scan failed: " + type(e).__name__)
    finally:
        lock.release()

    result = build_result(url, r)
    cache[url] = (time.time(), result)
    return result


app.mount("/", StaticFiles(directory="static", html=True), name="static")