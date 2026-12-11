# EXPLAIN.md — Poora project samjho (interview ke liye)

Ye file tumhare liye hai Mayank. Interview me jo puchha jaye, jawab yahin se
milega. Pehle FastAPI ke naye concept, phir har file, phir har important function.

---

## 1. FastAPI vs Express — kya naya hai

Tumhe Express aata hai. FastAPI wahi kaam Python me karta hai. 5 nayi cheezein:

### a) Decorator route
Express: `app.get('/products', handler)`
FastAPI: function ke upar `@router.get("/products")` likh do, wahi route ban gaya.
`@` wali line ko decorator kehte hain — function ko route se jod deti hai.

### b) Pydantic validation (schemas.py)
Express me tum khud check karte the `if (!req.body.name)`. FastAPI me
`schemas.py` me class bana do ki data kaisa hona chahiye, galat data aaye to
FastAPI khud 422 error de deta hai. Zod jaisa samjho, bas Python style me.

### c) Dependency injection — `Depends(...)`
Express me middleware lagate the. FastAPI me function ke parameter me
`db: Session = Depends(get_db)` likhne se har request ko database session
apne aap mil jata hai. `user=Depends(require_role("admin"))` matlab
"pehle check karo banda admin hai ya nahi, phir function chalao".

### d) Auto documentation — /docs
Backend chalao aur browser me `http://localhost:8000/docs` kholo. Saari APIs
ki list, test karne ke button ke sath, apne aap bani hui milegi. Interview me
ye dikhana bada plus hai.

### e) Uvicorn
Express me `node server.js` chalata tha. Python me server ka naam **uvicorn**
hai: `uvicorn app.main:app --reload --port 8000`. `--reload` matlab code
badlo to server khud restart (nodemon jaisa).

Ek aur baat: Python me type likhte hain jaise `def login(data: LoginIn)`.
Isse FastAPI ko pata chalta hai data kaisa aayega, validation bhi yahi se hota hai.

---

## 2. Architecture — layered backend

Request aise ghumti hai:

```
Frontend → router (HTTP) → service (business logic) → models (database)
```

- **routers/** — sirf request lena aur jawab dena. Patla layer.
- **services/** — asal dimag: price compare ka hisab, order banana, commission.
- **models.py** — database tables ki definition.
- **schemas.py** — aane wale data ki shape + validation.
- **auth.py** — login security.

Interview line: "Maine layered architecture rakhi hai taaki business logic
HTTP se alag rahe aur test karna asaan ho."

---

## 3. Har file kya karti hai

### backend/
- `requirements.txt` — Python packages ki list (package.json jaisa).
- `.env.example` — environment variables ka sample, asli secret nahi.
- `app/main.py` — app shuru yahan se hota hai. Saare routers judte hain,
  CORS lagta hai (frontend ko backend se baat karne ki permission), startup
  par tables banti hain aur seed data bharta hai.
- `app/database.py` — database connection. `DATABASE_URL` set hai to
  PostgreSQL, nahi to SQLite file. Render/Supabase `postgres://` dete hain,
  code use `postgresql://` me badal deta hai (SQLAlchemy ki demand hai).
  `get_db()` har request ko session deta hai.
- `app/models.py` — 12 tables: Users, Vendors, Categories, Products,
  Inventory, Orders, Order_Items, Payments, Commissions, Platforms,
  Compare_Products, Product_Prices.
- `app/schemas.py` — RegisterIn, LoginIn, ProductIn, CheckoutIn jaise
  validation wale shape.
- `app/auth.py` — password hash, JWT banana/check karna, role check.
- `app/seed.py` — demo data: 1 admin, 2 vendor, 1 customer, 6 product,
  Blinkit/Zepto ke 5 comparison product (PDF wala sample data).
- `app/routers/auth_routes.py` — `/api/auth/register`, `/api/auth/login`.
- `app/routers/compare_routes.py` — `/api/compare?q=milk&sort=savings`.
- `app/routers/product_routes.py` — `/api/products`, `/api/products/{id}`,
  `/api/categories`. Sirf approved vendor ke product dikhte hain.
- `app/routers/order_routes.py` — checkout `POST /api/orders`,
  history `GET /api/orders/mine`.
- `app/routers/vendor_routes.py` — vendor ke apne product CRUD, apne order,
  order status badalna.
- `app/routers/admin_routes.py` — vendor approve/reject, saare product/order,
  category banana, commission report.
- `app/services/compare_service.py` — comparison ka hisab.
- `app/services/order_service.py` — order banana, splitting, commission.

### frontend/
- `app/page.js` — price comparison page (Task 1). Search, sort, lowest badge,
  bachat %, last updated.
- `app/marketplace/page.js` — product listing, search, category filter, cart.
- `app/cart/page.js` — cart, quantity, checkout, payment method.
- `app/orders/page.js` — customer ki order history.
- `app/login/page.js` — login/register, vendor register par dukaan ka naam.
- `app/vendor/page.js` — vendor dashboard.
- `app/admin/page.js` — admin panel.
- `components/Nav.js` — upar wali bar, role ke hisab se link dikhte hain.
- `lib/api.js` — backend call karne ka ek hi function, token apne aap lagta hai.

### scraper/
- `price_scraper.py` — live price lane ki koshish, fail to seed fallback.

---

## 4. Important functions — kya karte hain

### auth.py
- `hash_password()` — password ko salt ke sath hash karta hai. Database me
  asli password kabhi save nahi hota.
- `verify_password()` — login par hash mila ke check karta hai.
- `create_token()` — JWT banata hai: header.payload.signature. Payload me
  user id aur role hai, signature secret key se banta hai taaki koi badal na sake.
- `current_user()` — har protected route se pehle token check karta hai.
- `require_role("admin")` — role wala darwaza. Galat role = 403 error.

### compare_service.py — `search_products()`
1. Naam se product dhundhta hai.
2. Har platform ki price par discount % nikalta hai.
3. Sabse sasti available price ko `is_lowest` mark karta hai.
4. Bachat = sabse mehngi − sabse sasti, % ke sath.
5. Sort: price kam→zyada, zyada→kam, ya bachat ke hisab se.

### order_service.py — `place_order()` (bonus wala hissa)
1. Har cart item check: product hai? stock hai? Nahi to error.
2. Stock ghatata hai.
3. Har item par vendor_id lagta hai — isiliye ek order kai vendor me
   **split** ho jata hai, har vendor ko sirf apne item dikhte hain.
4. Har item par **10% commission** ka record banta hai (platform ki kamai).
5. Payment record banta hai (COD/UPI/card, demo me pending).

### seed.py — `seed()`
Pehli baar server chale to demo data bhar deta hai. Data pehle se ho to
kuch nahi karta. Isiliye reviewer ko khali site nahi dikhti.

### price_scraper.py
- `fetch_with_requests()` — halka tareeka, public page ka HTML.
- `fetch_with_playwright()` — JavaScript wali site ke liye asli browser.
- `extract_price()` — page me se price ka number nikalna.
- `get_live_price()` — pehle halka, phir browser, dono fail to None,
  aur frontend seed data dikhata hai. CAPTCHA aaye to ruk jata hai,
  bypass nahi karta. Har request ke beech 2 second ka rate limit hai.

---

## 5. Interview me bolne wali lines

- **Database design:** "Order_Items me vendor_id rakha hai, isiliye order
  splitting aur per-vendor commission dono asaan hue."
- **Scraping:** "Live fetch ki koshish hoti hai, block aaye to seed fallback.
  Production me scheduled refresh aur official API sahi rasta hai, kyunki
  Blinkit/Zepto ke terms scraping allow nahi karte."
- **Auth:** "JWT token me role hai, har route par role check hota hai —
  vendor admin wala kaam nahi kar sakta."
- **AI use:** "AI agent se architecture aur boilerplate banwaya, har module
  maine padh ke samjha hai, EXPLAIN.md me sab likha hai."
- **Aage kya karoge:** "Payment gateway (Razorpay), image upload, order
  tracking notification, aur scraper ka cron schedule."

### Deploy files (root + frontend)
- `render.yaml` — Render Blueprint: backend web service (uvicorn `$PORT`
  par, health check `/api/health`), free PostgreSQL database jo
  `DATABASE_URL` banke judta hai, aur `JWT_SECRET` auto-generate hota hai.
  Render par New → Blueprint → repo select karne se sab automatic ban jata hai.
- `frontend/vercel.json` — Vercel ko batata hai ki ye Next.js app hai aur
  build command `npm run build` hai. Vercel par Root Directory `frontend`
  rakhna hai aur env var `NEXT_PUBLIC_API_URL` me Render backend ka URL
  dalna hai — frontend `lib/api.js` se wahi URL padhta hai.
- Order hamesha: pehle backend deploy (URL milega), phir frontend.
  Poori submission checklist README.md ke end me hai.

## 6. Chalane ka tareeka (apne system par)

README.md me pura likha hai. Short me:
1. Backend: `cd backend`, venv banao, `pip install -r requirements.txt`,
   `uvicorn app.main:app --reload --port 8000`
2. Frontend: `cd frontend`, `npm install`, `npm run dev`
3. Browser: `http://localhost:3000`, API docs: `http://localhost:8000/docs`

## 7. Bug fixes (11 Dec audit)
- **Marketplace khali dikh raha tha:** demo vendors galti se "rejected" ho gaye
  the aur kuch demo products delete ho gaye the. Ab `seed.py` har startup par
  demo data ensure karta hai (self-heal) — demo vendor hamesha approved,
  delete hua demo product wapas ban jata hai. Asli user data safe rehta hai.
- **Login bahut slow tha (10-90 second):** password hashing ke 100k rounds
  Render free CPU par bhari pad rahe the. Ab 20k rounds hain aur count hash
  me save hota hai (`iterations$salt$digest`), purane hash bhi chalte hain.
- **Loading state:** pehle data aane se pehle "No products found" dikhta tha.
  Ab har page par "Loading…" dikhta hai, search me 300ms debounce hai
  (har keystroke par request nahi), aur vendor/admin dashboard ka data
  parallel (Promise.all) aata hai — pehle 4 request ek ke baad ek jati thi.
- **Chhote fixes:** khali cart par order block, order error par rollback,
  order wala product delete karne par saaf error (500 nahi), category
  duplicate check case-insensitive, DB connection pool_pre_ping.
- **Delay ki asal wajah:** Render free plan par server 15 min idle ke baad
  so jata hai, pehli request par jaghne me 30-60 second lagte hain
  (cold start). Warm hone par API 0.3-1 second me jawab deti hai.

## 8. Images, categories, zyada products (11 Dec)
- **Asli product images:** pehle `placehold.co` ke dummy box the. Ab har
  product ki asli photo hai — Open Food Facts (pack shots) aur Wikimedia
  Commons (banana/tomato/onion/salt) ke stable public URL, sab verify kiye
  hue (200). Seed self-heal purani placeholder image ko startup par asli
  photo se badal deta hai, isliye live DB bhi apne aap update ho jayegi.
- **2 nayi category:** Beverages aur Fruits & Vegetables (kul 5 category).
- **Zyada products:** marketplace 6 → 16 product (dono vendor, har category
  me 3-4), price comparison 5 → 10 product. Naye comparison price bhi
  `source="seed"` hi hain — live claim nahi, scraper block hone par yahi
  fallback design hai.
- Frontend me image `object-contain` hai taaki pack shot crop na ho.
