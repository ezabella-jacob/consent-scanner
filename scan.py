import json, sys
import tldextract
from playwright.sync_api import sync_playwright

def reg_domain(url):
    return tldextract.extract(url).top_domain_under_public_suffix

def scan(url):
    requested = []
    with sync_playwright() as p:
        browser = p.chromium.launch(headless=True)
        context = browser.new_context()
        page = context.new_page()
        page.on("request", lambda req: requested.append(req.url))
        page.goto(url, wait_until="load", timeout=30000)
        page.wait_for_timeout(5000)
        page.screenshot(path="before.png")
        cookies = context.cookies()
        browser.close()

    site = reg_domain(url)
    third_party = sorted({reg_domain(u) for u in requested} - {site, ""})
    return {"url": url, "cookies": cookies, "third_party_domains": third_party}

if __name__ == "__main__":
    result = scan(sys.argv[1])
    with open("scan_before.json", "w") as f:
        json.dump(result, f, indent=2)
    print(len(result["cookies"]), "cookies,", len(result["third_party_domains"]), "third-party domains")
    for c in result["cookies"][:15]:
        print(f'{c["name"][:25]:25} {c["domain"]:28} secure={c["secure"]} expires={c["expires"]}')
    print(result["third_party_domains"])