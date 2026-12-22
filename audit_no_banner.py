import json, os
from playwright.sync_api import sync_playwright

os.makedirs("audit", exist_ok=True)

urls = []
for line in open("bulk_results.jsonl"):
    r = json.loads(line)
    if r.get("banner_found") is False:
        urls.append(r["url"])

print(len(urls), "sites to check")

with sync_playwright() as p:
    browser = p.chromium.launch(headless=True)
    for url in urls:
        name = url.split("//")[1].replace("www.", "").split("/")[0]
        context = browser.new_context()
        page = context.new_page()
        try:
            page.goto(url, wait_until="load", timeout=30000)
            page.wait_for_timeout(5000)
            page.screenshot(path=f"audit/{name}.png")
            print("saved", name)
        except Exception as e:
            print(name, "failed:", type(e).__name__)
        context.close()
    browser.close()