# Price scraper: live data lane ki koshish, na mile to seed data
# Approach (interview me yahi samjhana hai):
# 1. Pehle requests + BeautifulSoup se public page padhne ki koshish
# 2. Page JavaScript se banta hai to Playwright (asli browser) use karo
# 3. CAPTCHA/block aaye to ruk jao, bypass nahi karna — seed data dikhao
# 4. Rate limit: har request ke beech rukna, site par load nahi dalna
# 5. Schedule: cron se har kuch ghante me refresh (production me)
import time
import requests
from bs4 import BeautifulSoup

HEADERS = {"User-Agent": "Mozilla/5.0 (compatible; PriceCompareBot/1.0)"}
RATE_LIMIT_SECONDS = 2  # har request ke beech itna ruko


def fetch_with_requests(url: str):
    # Simple tareeka: page ka HTML lao aur parse karo
    try:
        res = requests.get(url, headers=HEADERS, timeout=10)
        if res.status_code != 200:
            return None  # block ya error, aage mat badho
        return BeautifulSoup(res.text, "html.parser")
    except requests.RequestException:
        return None


def fetch_with_playwright(url: str):
    # JavaScript wali site ke liye asli browser chalao
    # Playwright install na ho to chup-chaap None do (seed fallback chalega)
    try:
        from playwright.sync_api import sync_playwright
    except ImportError:
        print("Playwright install nahi hai, seed data use hoga")
        return None
    try:
        with sync_playwright() as pw:
            browser = pw.chromium.launch(headless=True)
            page = browser.new_page()
            page.goto(url, timeout=15000)
            page.wait_for_timeout(2000)  # price load hone do
            html = page.content()
            browser.close()
            if "captcha" in html.lower():
                print("CAPTCHA aaya, ruk rahe hain (bypass nahi karte)")
                return None
            return BeautifulSoup(html, "html.parser")
    except Exception as e:
        print(f"Live fetch fail: {e}")
        return None


def extract_price(soup, selector: str):
    # Page me se price wala hissa nikalo, number saaf karo
    if soup is None:
        return None
    tag = soup.select_one(selector)
    if not tag:
        return None
    # Currency symbol (₹/£/$) hata ke sirf number rakho
    import re
    match = re.search(r"[\d,]+(?:\.\d+)?", tag.get_text())
    if not match:
        return None
    try:
        return float(match.group().replace(",", ""))
    except ValueError:
        return None


def get_live_price(url: str, selector: str):
    # Pehle halka tareeka, phir browser wala, dono fail to None (seed chalega)
    soup = fetch_with_requests(url)
    price = extract_price(soup, selector)
    if price is None:
        time.sleep(RATE_LIMIT_SECONDS)
        soup = fetch_with_playwright(url)
        price = extract_price(soup, selector)
    return price


if __name__ == "__main__":
    # Demo: ek public test page se price lane ki koshish
    demo_url = "https://books.toscrape.com/catalogue/a-light-in-the-attic_1000/index.html"
    price = get_live_price(demo_url, ".price_color")
    print("Live price:", price if price else "nahi mila, seed data chalega")
