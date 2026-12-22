import os, re, sys
from playwright.sync_api import sync_playwright

SITES = [
    "https://www.theguardian.com",
    "https://www.dailymail.co.uk",
    "https://www.spiegel.de",
    "https://www.lemonde.fr",
    "https://www.cnn.com",
    "https://www.ikea.com",
    "https://www.booking.com",
    "https://www.hindustantimes.com",
    "https://timesofindia.indiatimes.com",
    "https://www.wikipedia.org",
]

ACCEPT = re.compile(r"accept|agree|allow all|got it|i understand", re.I)

def find_accept(page):
    for frame in page.frames:
        try:
            btn = frame.get_by_role("button", name=ACCEPT).first
            if btn.is_visible(timeout=500):
                return btn.inner_text().strip()[:40]
        except Exception:
            pass
    return None

os.makedirs("shots", exist_ok=True)

with sync_playwright() as p:
    browser = p.chromium.launch(headless=True)
    for url in SITES:
        name = url.split("//")[1].replace("www.", "").split("/")[0]
        context = browser.new_context()
        page = context.new_page()
        try:
            page.goto(url, wait_until="load", timeout=30000)
            page.wait_for_timeout(5000)
            page.screenshot(path=f"shots/{name}.png")
            n = len(context.cookies())
            print(f"{name:35} cookies={n:3} accept_button={find_accept(page)}")
        except Exception as e:
            print(f"{name:35} FAILED: {type(e).__name__}")
        context.close()
    browser.close()