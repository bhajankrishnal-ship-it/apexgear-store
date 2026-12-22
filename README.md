# Website-3: ApexGear — High-Grade PC Accessories Store (Flask + SQLite)

**Student:** Bhajan Krishna L (`CB.PS.I5DAS23118`)

A sleek, full-stack **esports PC peripherals store** featuring **real high-resolution photography** of high-grade gaming mice, pro mousepads, and mechanical keyboards.

## Featured Brands & Categories
- **Mice:** Logitech G (`G Pro X Superlight 2`, `G102 Lightsync`), Razer (`Viper V3 Pro`), Pulsar (`X2V2 Wireless Pro`)
- **Mousepads:** Artisan (`Ninja FX Zero`), Wallhack (`SP-004`), SteelSeries (`QcK Heavy XXL`), LGG (`Saturn Pro Extended`)
- **Keyboards:** Wooting (`60HE+`), Keychron (`Q1 Pro CNC Aluminum`), SteelSeries (`Apex Pro TKL Gen 3`), Royal Kludge (`RK61 Tri-Mode RGB`)

## Full-Stack Features
- Real local photography served from `/static/images/` (fast, zero broken links, works offline & on Render)
- Category, brand, live search, and price/rating sort filters
- **Quick-View Spec Modal** (weight, sensor/switches, dimensions, polling rate, warranty)
- **Setup Builder Tab** with automatic **10% Full-Setup Bundle Discount** (1 Mouse + 1 Mousepad + 1 Keyboard)
- Persistent SQLite **Cart Drawer**, atomic **Checkout**, and **Order Receipts (`AG-XXXXXX`)**
- Live **Add Gear** CRUD tab (`POST /api/products`, `DELETE /api/products/<id>`)

## Run Locally
```powershell
cd C:\Users\bhaja\.gemini\antigravity\scratch\bhajan-ds-submission\website3-apexgear-store
pip install -r requirements.txt
python app.py
```
Open **`http://localhost:5000`**.

## Deploy Free on Render
1. Push `website3-apexgear-store/` to GitHub.
2. On [render.com](https://render.com) → **New + → Blueprint** (uses `render.yaml`) or **Web Service** (`pip install -r requirements.txt` / `gunicorn app:app`).
