# Scraper module

Live price lane ki koshish karta hai, na mile to backend seed data dikhata hai.

- `requests` + `BeautifulSoup`: public page ka HTML parse karna
- `Playwright`: JavaScript se banne wale page ke liye asli browser
- CAPTCHA/block aaye to ruk jana hai, bypass nahi karna
- Rate limit: har request ke beech 2 second rukna
- Production me: cron schedule se refresh, product matching naam se,
  aur Blinkit/Zepto se official API/permission lena sahi rasta hai

Chalao: `python price_scraper.py`
