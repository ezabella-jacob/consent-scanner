import json, re, sys
import tldextract
from playwright.sync_api import sync_playwright

ACCEPT = re.compile(
    r"accept|agree|allow all|got it|i understand|akzeptieren|zustimmen|einverstanden|accepter|accepte|aceptar|accetta|accetto|consent and continue|^\s*ok\s*$",
    re.I,
)

def dom(url):
    return tldextract.extract(url).top_domain_under_public_suffix

def find_accept(page):
    for frame in page.frames:
        try:
            btn = frame.get_by_role("button", name=ACCEPT).first
            if btn.is_visible(timeout=500):
                return btn
        except Exception:
            pass
    return None

def key(c):
    return (c["name"], c["domain"])

def scan_consent(url):
    requested = []
    site = dom(url)
    with sync_playwright() as p:
        browser = p.chromium.launch(headless=True)
        context = browser.new_context()
        page = context.new_page()
        page.on("request", lambda r: requested.append(r.url))
        page.goto(url, wait_until="domcontentloaded", timeout=60000)
        page.wait_for_timeout(5000)
        before_cookies = context.cookies()
        split = len(requested)
        doms_before = {dom(u) for u in requested[:split]} - {site, ""}

        btn = find_accept(page)
        if btn is None:
            browser.close()
            return {
                "url": url,
                "banner_found": False,
                "cookies_before": len(before_cookies),
                "third_party_before": len(doms_before),
            }

        btn.click(timeout=5000)
        page.wait_for_timeout(8000)
        after_cookies = context.cookies()
        page.screenshot(path="after.png")
        browser.close()

    doms_after = {dom(u) for u in requested[split:]} - {site, ""}
    before_keys = {key(c) for c in before_cookies}

    return {
        "url": url,
        "banner_found": True,
        "cookies_before": len(before_cookies),
        "cookies_after": len(after_cookies),
        "third_party_before": len(doms_before),
        "new_cookies": [c for c in after_cookies if key(c) not in before_keys],
        "new_third_party_domains": sorted(doms_after - doms_before),
    }

if __name__ == "__main__":
    r = scan_consent(sys.argv[1])
    name = dom(sys.argv[1])
    with open(f"consent_{name}.json", "w") as f:
        json.dump(r, f, indent=2)
    if not r["banner_found"]:
        print("No banner found, cookies before:", r["cookies_before"])
    else:
        print(f'cookies {r["cookies_before"]} -> {r["cookies_after"]}')
        print("new cookies:", [c["name"] for c in r["new_cookies"]])
        print("new third-party domains:", r["new_third_party_domains"])