"""ApexGear — Full-Stack High-Grade PC Accessories Store (Flask + SQLite).

Student: Bhajan Krishna L (CB.PS.I5DAS23118)
Categories: Esports Mice, Pro Mousepads, Mechanical Keyboards
Features:
- Real high-res photography served locally from /static/images/
- Live category, brand, search, and price sort filters
- Product Quick-View modal with detailed hardware specs
- 10% OFF Complete Setup Bundle builder (Mouse + Mousepad + Keyboard)
- Persistent Cart Drawer, Atomic Checkout & Order Receipts (SQLite)
- Live Admin Inventory CRUD (add/remove custom products)
"""

from __future__ import annotations

import json
import os
import sqlite3
import uuid
from contextlib import contextmanager
from datetime import datetime, timezone
from pathlib import Path
from typing import Any, Iterator

from flask import Flask, jsonify, render_template, request

BASE_DIR = Path(__file__).resolve().parent
DEFAULT_DB_PATH = BASE_DIR / "data" / "apexgear.db"
VALID_CATEGORIES = ["Mice", "Mousepads", "Keyboards"]

SEED_PRODUCTS: list[dict[str, Any]] = [
    {
        "name": "G Pro X Superlight 2",
        "brand": "Logitech G",
        "category": "Mice",
        "price_inr": 13995,
        "rating": 4.9,
        "badge": "ESPORTS #1",
        "image_url": "/static/images/mouse_black.jpg",
        "summary": "60g ultralight wireless esports mouse engineered with LIGHTFORCE hybrid switches and HERO 2 sensor.",
        "specs": {"Weight": "60g", "Sensor": "HERO 2 (32,000 DPI)", "Polling": "4000 Hz Wireless", "Battery": "95 Hours"},
    },
    {
        "name": "Viper V3 Pro Wireless",
        "brand": "Razer",
        "category": "Mice",
        "price_inr": 14999,
        "rating": 4.9,
        "badge": "8K DONGLE",
        "image_url": "/static/images/mouse_razer.jpg",
        "summary": "Featherweight 54g symmetrical chassis paired with HyperPolling 8000 Hz wireless receiver.",
        "specs": {"Weight": "54g", "Sensor": "Focus Pro 35K Gen-2", "Polling": "8000 Hz HyperPolling", "Switches": "Optical Gen-3"},
    },
    {
        "name": "G102 Lightsync RGB",
        "brand": "Logitech G",
        "category": "Mice",
        "price_inr": 1495,
        "rating": 4.7,
        "badge": "VALUE PICK",
        "image_url": "/static/images/mouse_g102.jpg",
        "summary": "Classic lightweight wired shape with gaming-grade 8,000 DPI sensor and crisp 3-zone RGB lighting.",
        "specs": {"Weight": "85g", "Sensor": "8,000 DPI Optical", "Polling": "1000 Hz Wired", "Buttons": "6 Programmable"},
    },
    {
        "name": "X2V2 Wireless Pro",
        "brand": "Pulsar",
        "category": "Mice",
        "price_inr": 8499,
        "rating": 4.8,
        "badge": "CLAW GRIP",
        "image_url": "/static/images/mouse_desk2.jpg",
        "summary": "Ultra-minimalist claw-grip mouse built with an upgraded optical encoder and crisp low-latency clicks.",
        "specs": {"Weight": "53g", "Sensor": "PAW3395 (26,000 DPI)", "Polling": "4K Ready", "Battery": "100 Hours"},
    },
    {
        "name": "Ninja FX Zero (XL Soft)",
        "brand": "Artisan",
        "category": "Mousepads",
        "price_inr": 6299,
        "rating": 5.0,
        "badge": "PRO CHOICE",
        "image_url": "/static/images/pad_setup1.jpg",
        "summary": "Japanese-crafted Poron base control pad delivering effortless micro-adjustments and rock-solid stopping power.",
        "specs": {"Dimensions": "490 × 420 × 4 mm", "Base": "Japanese Poron", "Surface": "Balanced Control", "Stitching": "Below-Surface"},
    },
    {
        "name": "SP-004 Desk Pad",
        "brand": "Wallhack",
        "category": "Mousepads",
        "price_inr": 9999,
        "rating": 4.8,
        "badge": "ULTRA SPEED",
        "image_url": "/static/images/pad_setup2.jpg",
        "summary": "Micro-etched low-friction surface designed for silky smooth tracking with near-zero static drag.",
        "specs": {"Dimensions": "490 × 430 × 3.9 mm", "Surface": "Silicate Micro-Etched", "Glide": "Ultra Speed", "Base": "Full Silicone"},
    },
    {
        "name": "QcK Heavy XXL",
        "brand": "SteelSeries",
        "category": "Mousepads",
        "price_inr": 3499,
        "rating": 4.7,
        "badge": "BESTSELLER",
        "image_url": "/static/images/pad_setup3.jpg",
        "summary": "Full-desk 6mm extra-thick micro-woven cloth mat that levels uneven desks and frames your keyboard & mouse.",
        "specs": {"Dimensions": "900 × 400 × 6 mm", "Surface": "Micro-Woven Cloth", "Edge": "Heavy Duty Flat", "Washable": "Yes"},
    },
    {
        "name": "Saturn Pro Extended",
        "brand": "LGG",
        "category": "Mousepads",
        "price_inr": 5499,
        "rating": 4.9,
        "badge": "XL DESK MAT",
        "image_url": "/static/images/kb_custom.jpg",
        "summary": "Tournament-grade extended cloth mat with plush XSoft foam cushion and ultra-low stitched borders.",
        "specs": {"Dimensions": "1000 × 500 × 4 mm", "Base": "Genuine Poron", "Glide": "Smooth Control", "Stitching": "Low Profile"},
    },
    {
        "name": "Wooting 60HE+",
        "brand": "Wooting",
        "category": "Keyboards",
        "price_inr": 17999,
        "rating": 5.0,
        "badge": "RAPID TRIGGER",
        "image_url": "/static/images/kb_mech2.jpg",
        "summary": "Magnetic Hall-effect analog keyboard with adjustable 0.1mm actuation and instant Rapid Trigger resets.",
        "specs": {"Layout": "60% Compact", "Switches": "Lekker Magnetic Hall", "Actuation": "0.1 – 4.0 mm", "Software": "Wootility Web"},
    },
    {
        "name": "Q1 Pro CNC Aluminum",
        "brand": "Keychron",
        "category": "Keyboards",
        "price_inr": 16499,
        "rating": 4.9,
        "badge": "CUSTOM ALU",
        "image_url": "/static/images/kb_minimal.jpg",
        "summary": "Full CNC-machined 6063 aluminum gasket-mount 75% wireless keyboard with QMK/VIA programmability.",
        "specs": {"Layout": "75% + Knob", "Frame": "CNC Aluminum", "Connection": "Bluetooth 5.1 / USB-C", "Keycaps": "PBT Double-Shot"},
    },
    {
        "name": "Apex Pro TKL Gen 3",
        "brand": "SteelSeries",
        "category": "Keyboards",
        "price_inr": 18999,
        "rating": 4.8,
        "badge": "OLED SMART",
        "image_url": "/static/images/kb_neon.jpg",
        "summary": "Tournament tenkeyless board featuring OmniPoint 2.0 adjustable switches and onboard OLED command screen.",
        "specs": {"Layout": "TKL (80%)", "Switches": "OmniPoint Adjustable", "Extras": "OLED + Media Roller", "Wrist Rest": "Magnetic"},
    },
    {
        "name": "RK61 Tri-Mode RGB",
        "brand": "Royal Kludge",
        "category": "Keyboards",
        "price_inr": 4299,
        "rating": 4.6,
        "badge": "HOT-SWAP",
        "image_url": "/static/images/kb_colorful.jpg",
        "summary": "Clean compact mechanical keyboard supporting wired, 2.4GHz wireless, and Bluetooth with hot-swap PCB.",
        "specs": {"Layout": "60% Compact", "PCB": "3/5-Pin Hot-Swap", "Lighting": "Per-Key RGB", "Battery": "1450 mAh"},
    },
]


def get_db_path() -> Path:
    configured = os.environ.get("DB_PATH")
    if configured:
        return Path(configured)
    if os.environ.get("VERCEL"):
        return Path("/tmp/apexgear.db")
    return DEFAULT_DB_PATH


def utc_now_iso() -> str:
    return datetime.now(timezone.utc).isoformat(timespec="seconds")


@contextmanager
def connect_db(db_path: Path | None = None) -> Iterator[sqlite3.Connection]:
    path = db_path or get_db_path()
    path.parent.mkdir(parents=True, exist_ok=True)
    conn = sqlite3.connect(path)
    conn.row_factory = sqlite3.Row
    try:
        yield conn
        conn.commit()
    except Exception:
        conn.rollback()
        raise
    finally:
        conn.close()


def _prod_to_dict(row: sqlite3.Row) -> dict[str, Any]:
    return {
        "id": row["id"],
        "name": row["name"],
        "brand": row["brand"],
        "category": row["category"],
        "price_inr": int(row["price_inr"]),
        "rating": float(row["rating"]),
        "badge": row["badge"],
        "image_url": row["image_url"],
        "summary": row["summary"],
        "specs": json.loads(row["specs_json"]),
        "is_custom": bool(row["is_custom"]),
    }


def init_db(db_path: Path | None = None, seed: bool = True) -> None:
    with connect_db(db_path) as conn:
        conn.execute(
            """
            CREATE TABLE IF NOT EXISTS products (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                name TEXT NOT NULL,
                brand TEXT NOT NULL,
                category TEXT NOT NULL,
                price_inr INTEGER NOT NULL,
                rating REAL NOT NULL DEFAULT 4.8,
                badge TEXT NOT NULL DEFAULT 'NEW',
                image_url TEXT NOT NULL,
                summary TEXT NOT NULL DEFAULT '',
                specs_json TEXT NOT NULL,
                is_custom INTEGER NOT NULL DEFAULT 0,
                created_at TEXT NOT NULL
            )
            """
        )
        conn.execute(
            """
            CREATE TABLE IF NOT EXISTS cart (
                product_id INTEGER PRIMARY KEY,
                qty INTEGER NOT NULL DEFAULT 1,
                FOREIGN KEY (product_id) REFERENCES products (id) ON DELETE CASCADE
            )
            """
        )
        conn.execute(
            """
            CREATE TABLE IF NOT EXISTS orders (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                order_code TEXT NOT NULL UNIQUE,
                customer_name TEXT NOT NULL,
                items_json TEXT NOT NULL,
                subtotal_inr INTEGER NOT NULL,
                discount_inr INTEGER NOT NULL,
                total_inr INTEGER NOT NULL,
                created_at TEXT NOT NULL
            )
            """
        )
        if seed and conn.execute("SELECT COUNT(*) FROM products").fetchone()[0] == 0:
            now = utc_now_iso()
            for p in SEED_PRODUCTS:
                conn.execute(
                    """
                    INSERT INTO products
                        (name, brand, category, price_inr, rating, badge, image_url, summary, specs_json, is_custom, created_at)
                    VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, 0, ?)
                    """,
                    (
                        p["name"], p["brand"], p["category"], p["price_inr"], p["rating"],
                        p["badge"], p["image_url"], p["summary"], json.dumps(p["specs"]), now,
                    ),
                )


def list_products(
    category: str = "All",
    brand: str = "All",
    query: str = "",
    sort: str = "featured",
    db_path: Path | None = None,
) -> list[dict[str, Any]]:
    clauses: list[str] = []
    params: list[Any] = []
    if category and category != "All":
        clauses.append("category = ?")
        params.append(category)
    if brand and brand != "All":
        clauses.append("brand = ?")
        params.append(brand)
    q = query.strip()
    if q:
        like = f"%{q}%"
        clauses.append("(name LIKE ? OR brand LIKE ? OR summary LIKE ? OR category LIKE ?)")
        params.extend([like, like, like, like])

    where_sql = f"WHERE {' AND '.join(clauses)}" if clauses else ""
    order_sql = {
        "price_asc": "ORDER BY price_inr ASC, id ASC",
        "price_desc": "ORDER BY price_inr DESC, id ASC",
        "rating": "ORDER BY rating DESC, id ASC",
    }.get(sort, "ORDER BY id ASC")

    with connect_db(db_path) as conn:
        rows = conn.execute(f"SELECT * FROM products {where_sql} {order_sql}", params).fetchall()
    return [_prod_to_dict(r) for r in rows]


def list_brands(db_path: Path | None = None) -> list[str]:
    with connect_db(db_path) as conn:
        rows = conn.execute("SELECT DISTINCT brand FROM products ORDER BY brand ASC").fetchall()
    return [r["brand"] for r in rows]


def create_product(payload: dict[str, Any], db_path: Path | None = None) -> dict[str, Any]:
    name = str(payload.get("name", "")).strip()
    brand = str(payload.get("brand", "")).strip()
    category = str(payload.get("category", "Mice")).strip()
    badge = str(payload.get("badge", "NEW DROP")).strip()[:18] or "NEW DROP"
    image_url = str(payload.get("image_url", "/static/images/kb_mech2.jpg")).strip()
    summary = str(payload.get("summary", "")).strip()[:280]
    spec_key = str(payload.get("spec_key", "Highlight")).strip()[:24] or "Highlight"
    spec_val = str(payload.get("spec_val", "Esports Grade")).strip()[:40] or "Esports Grade"

    if not name or not brand:
        raise ValueError("Product name and brand are required.")
    if category not in VALID_CATEGORIES:
        raise ValueError("Category must be Mice, Mousepads, or Keyboards.")
    try:
        price_inr = int(payload.get("price_inr", 0))
    except (TypeError, ValueError) as exc:
        raise ValueError("Price must be a whole number in INR.") from exc
    if price_inr < 200 or price_inr > 200000:
        raise ValueError("Price must be between ₹200 and ₹2,00,000.")

    if not (image_url.startswith("/static/") or image_url.startswith("https://")):
        image_url = "/static/images/kb_backlit.jpg"

    specs = {spec_key: spec_val, "Warranty": "2 Years"}
    with connect_db(db_path) as conn:
        cur = conn.execute(
            """
            INSERT INTO products
                (name, brand, category, price_inr, rating, badge, image_url, summary, specs_json, is_custom, created_at)
            VALUES (?, ?, ?, ?, 4.9, ?, ?, ?, ?, 1, ?)
            """,
            (name[:80], brand[:40], category, price_inr, badge, image_url, summary, json.dumps(specs), utc_now_iso()),
        )
        row = conn.execute("SELECT * FROM products WHERE id = ?", (cur.lastrowid,)).fetchone()
    return _prod_to_dict(row)


def delete_product(product_id: int, db_path: Path | None = None) -> bool:
    with connect_db(db_path) as conn:
        conn.execute("DELETE FROM cart WHERE product_id = ?", (product_id,))
        return conn.execute("DELETE FROM products WHERE id = ?", (product_id,)).rowcount > 0


def get_cart(db_path: Path | None = None) -> dict[str, Any]:
    with connect_db(db_path) as conn:
        rows = conn.execute(
            """
            SELECT c.product_id, c.qty, p.name, p.brand, p.category, p.price_inr, p.image_url
            FROM cart c
            JOIN products p ON p.id = c.product_id
            ORDER BY p.category ASC, p.id ASC
            """
        ).fetchall()

    items = []
    subtotal = 0
    categories_in_cart: set[str] = set()
    total_count = 0
    for r in rows:
        line_total = int(r["price_inr"]) * int(r["qty"])
        subtotal += line_total
        total_count += int(r["qty"])
        categories_in_cart.add(r["category"])
        items.append(
            {
                "product_id": r["product_id"],
                "name": r["name"],
                "brand": r["brand"],
                "category": r["category"],
                "price_inr": int(r["price_inr"]),
                "qty": int(r["qty"]),
                "line_total": line_total,
                "image_url": r["image_url"],
            }
        )

    # Automatic 10% Full-Setup Bundle discount when cart has Mouse + Mousepad + Keyboard
    combo_active = len(categories_in_cart) == 3
    discount = int(round(subtotal * 0.10)) if combo_active else 0
    return {
        "items": items,
        "count": total_count,
        "subtotal_inr": subtotal,
        "combo_discount_active": combo_active,
        "discount_inr": discount,
        "total_inr": subtotal - discount,
    }


def upsert_cart(product_id: int, qty_delta: int = 1, set_qty: int | None = None, db_path: Path | None = None) -> dict[str, Any]:
    with connect_db(db_path) as conn:
        if not conn.execute("SELECT 1 FROM products WHERE id = ?", (product_id,)).fetchone():
            raise ValueError("Product not found.")
        cur_row = conn.execute("SELECT qty FROM cart WHERE product_id = ?", (product_id,)).fetchone()
        current = int(cur_row["qty"]) if cur_row else 0
        target = set_qty if set_qty is not None else current + qty_delta
        if target <= 0:
            conn.execute("DELETE FROM cart WHERE product_id = ?", (product_id,))
        else:
            target = min(10, target)
            conn.execute(
                """
                INSERT INTO cart (product_id, qty) VALUES (?, ?)
                ON CONFLICT(product_id) DO UPDATE SET qty = excluded.qty
                """,
                (product_id, target),
            )
    return get_cart(db_path)


def add_bundle(product_ids: list[int], db_path: Path | None = None) -> dict[str, Any]:
    clean_ids = [int(pid) for pid in product_ids if pid]
    if not clean_ids:
        raise ValueError("Select at least one product.")
    for pid in clean_ids:
        upsert_cart(pid, qty_delta=1, db_path=db_path)
    return get_cart(db_path)


def checkout_cart(customer_name: str, db_path: Path | None = None) -> dict[str, Any]:
    clean_name = customer_name.strip()[:80] or "Guest Gamer"
    cart = get_cart(db_path)
    if not cart["items"]:
        raise ValueError("Your cart is empty.")

    order_code = f"AG-{uuid.uuid4().hex[:6].upper()}"
    now = utc_now_iso()
    with connect_db(db_path) as conn:
        conn.execute(
            """
            INSERT INTO orders (order_code, customer_name, items_json, subtotal_inr, discount_inr, total_inr, created_at)
            VALUES (?, ?, ?, ?, ?, ?, ?)
            """,
            (
                order_code, clean_name, json.dumps(cart["items"]),
                cart["subtotal_inr"], cart["discount_inr"], cart["total_inr"], now,
            ),
        )
        conn.execute("DELETE FROM cart")

    return {
        "order_code": order_code,
        "customer_name": clean_name,
        "items": cart["items"],
        "subtotal_inr": cart["subtotal_inr"],
        "discount_inr": cart["discount_inr"],
        "total_inr": cart["total_inr"],
        "created_at": now,
    }


def list_orders(db_path: Path | None = None) -> list[dict[str, Any]]:
    with connect_db(db_path) as conn:
        rows = conn.execute("SELECT * FROM orders ORDER BY id DESC LIMIT 20").fetchall()
    return [
        {
            "order_code": r["order_code"],
            "customer_name": r["customer_name"],
            "items": json.loads(r["items_json"]),
            "subtotal_inr": int(r["subtotal_inr"]),
            "discount_inr": int(r["discount_inr"]),
            "total_inr": int(r["total_inr"]),
            "created_at": r["created_at"],
        }
        for r in rows
    ]


def create_app() -> Flask:
    flask_app = Flask(__name__)
    flask_app.config["JSON_SORT_KEYS"] = False
    init_db()

    @flask_app.get("/")
    def index():
        return render_template("index.html", categories=VALID_CATEGORIES)

    @flask_app.get("/health")
    def health():
        return jsonify({"status": "ok", "service": "apexgear-store"})

    @flask_app.get("/api/bootstrap")
    def api_bootstrap():
        return jsonify(
            {
                "products": list_products(),
                "brands": list_brands(),
                "cart": get_cart(),
                "orders": list_orders(),
            }
        )

    @flask_app.get("/api/products")
    def api_products():
        return jsonify(
            {
                "products": list_products(
                    category=request.args.get("category", "All"),
                    brand=request.args.get("brand", "All"),
                    query=request.args.get("q", ""),
                    sort=request.args.get("sort", "featured"),
                ),
                "brands": list_brands(),
            }
        )

    @flask_app.post("/api/products")
    def api_create_product():
        payload = request.get_json(silent=True) or {}
        try:
            product = create_product(payload)
        except ValueError as exc:
            return jsonify({"error": str(exc)}), 400
        return jsonify({"product": product, "brands": list_brands()}), 201

    @flask_app.delete("/api/products/<int:product_id>")
    def api_delete_product(product_id: int):
        if not delete_product(product_id):
            return jsonify({"error": "Product not found."}), 404
        return jsonify({"deleted": True, "cart": get_cart(), "brands": list_brands()})

    @flask_app.get("/api/cart")
    def api_get_cart():
        return jsonify({"cart": get_cart()})

    @flask_app.post("/api/cart")
    def api_add_cart():
        payload = request.get_json(silent=True) or {}
        try:
            qty = payload.get("set_qty")
            cart = upsert_cart(
                int(payload.get("product_id", 0)),
                qty_delta=int(payload.get("delta", 1)),
                set_qty=int(qty) if qty is not None else None,
            )
        except ValueError as exc:
            return jsonify({"error": str(exc)}), 400
        return jsonify({"cart": cart})

    @flask_app.post("/api/cart/bundle")
    def api_bundle():
        payload = request.get_json(silent=True) or {}
        try:
            cart = add_bundle(payload.get("product_ids", []))
        except ValueError as exc:
            return jsonify({"error": str(exc)}), 400
        return jsonify({"cart": cart})

    @flask_app.post("/api/checkout")
    def api_checkout():
        payload = request.get_json(silent=True) or {}
        try:
            order = checkout_cart(str(payload.get("customer_name", "")))
        except ValueError as exc:
            return jsonify({"error": str(exc)}), 400
        return jsonify({"order": order, "cart": get_cart(), "orders": list_orders()})

    @flask_app.get("/api/orders")
    def api_orders():
        return jsonify({"orders": list_orders()})

    return flask_app


app = create_app()


if __name__ == "__main__":
    port = int(os.environ.get("PORT", "5000"))
    app.run(host="0.0.0.0", port=port, debug=os.environ.get("FLASK_DEBUG", "0") == "1")
