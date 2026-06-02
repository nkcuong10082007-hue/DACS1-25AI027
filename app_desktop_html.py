import datetime
import hashlib
import json
import re
import shutil
import sqlite3
import uuid
from pathlib import Path

import webview
from werkzeug.security import check_password_hash, generate_password_hash
from werkzeug.utils import secure_filename

BASE_DIR = Path(__file__).resolve().parent
DB_PATH = BASE_DIR / "pet.db"
WEB_DIR = BASE_DIR / "web"

CATEGORIES = [
    "Tất cả", "Thức ăn cho chó", "Thức ăn cho mèo", "Pate", "Sữa",
    "Bánh thưởng", "Phụ kiện", "Đồ chơi", "Chăm sóc", "Khác"
]
ORDER_STATUS = ["Đang xử lý", "Đã xác nhận", "Đang giao", "Đã giao"]
BOOKING_STATUS = ["Chờ xác nhận", "Đã xác nhận", "Đã huỷ"]


def connect():
    con = sqlite3.connect(DB_PATH)
    con.row_factory = sqlite3.Row
    return con


def old_hash(password):
    return hashlib.sha256(password.encode("utf-8")).hexdigest()


def verify_password(stored, raw):
    if stored == old_hash(raw):
        return True
    try:
        return check_password_hash(stored, raw)
    except Exception:
        return False


def valid_contact(value):
    value = (value or "").strip()
    return bool(
        re.match(r"^[\w.%-]+@[\w.-]+\.[A-Za-z]{2,}$", value)
        or re.match(r"^0\d{8,10}$", value)
    )


def valid_future_date(value):
    try:
        picked = datetime.date.fromisoformat(value)
        return picked >= datetime.date.today()
    except Exception:
        return False


def ensure_column(con, table, column, ddl):
    cols = [r["name"] for r in con.execute(f"PRAGMA table_info({table})")]
    if column not in cols:
        con.execute(f"ALTER TABLE {table} ADD COLUMN {ddl}")


def asset_url(path):
    if not path:
        return ""
    raw = str(path).replace("\\", "/").strip()
    full = Path(raw)
    if not full.is_absolute():
        full = BASE_DIR / raw
    if not full.exists():
        return ""
    return full.resolve().as_uri()


def copy_image_to_assets(src_path, folder):
    src = Path(src_path)
    if not src.exists():
        return None

    target_dir = BASE_DIR / "assets" / folder
    target_dir.mkdir(parents=True, exist_ok=True)

    suffix = src.suffix.lower()
    if suffix not in [".png", ".jpg", ".jpeg", ".webp"]:
        suffix = ".png"

    safe_name = secure_filename(src.stem) or "image"
    dest = target_dir / f"{safe_name}-{uuid.uuid4().hex[:8]}{suffix}"
    shutil.copy2(src, dest)
    return dest.relative_to(BASE_DIR).as_posix()


def init_db():
    with connect() as con:
        con.executescript("""
        CREATE TABLE IF NOT EXISTS users(
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            username TEXT UNIQUE,
            password TEXT,
            contact TEXT,
            address TEXT,
            role TEXT DEFAULT 'user'
        );

        CREATE TABLE IF NOT EXISTS products(
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            name TEXT,
            price INTEGER,
            quantity INTEGER,
            category TEXT DEFAULT 'Khác',
            image TEXT
        );

        CREATE TABLE IF NOT EXISTS cart(
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            username TEXT,
            product_id INTEGER,
            quantity INTEGER DEFAULT 1
        );

        CREATE TABLE IF NOT EXISTS orders(
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            username TEXT,
            items_json TEXT,
            total INTEGER,
            status TEXT DEFAULT 'Đang xử lý',
            created_at TEXT DEFAULT (datetime('now','localtime'))
        );

        CREATE TABLE IF NOT EXISTS bookings(
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            username TEXT,
            type TEXT,
            service TEXT,
            date TEXT,
            days INTEGER DEFAULT 1,
            total INTEGER DEFAULT 0,
            status TEXT DEFAULT 'Chờ xác nhận',
            created_at TEXT DEFAULT (datetime('now','localtime'))
        );

        CREATE TABLE IF NOT EXISTS pets(
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            username TEXT,
            name TEXT,
            species TEXT,
            breed TEXT,
            age INTEGER,
            weight REAL,
            notes TEXT,
            image TEXT
        );

        CREATE TABLE IF NOT EXISTS shop_pets(
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            name TEXT NOT NULL,
            description TEXT,
            image TEXT
        );

        CREATE TABLE IF NOT EXISTS health_history(
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            username TEXT,
            pet_name TEXT,
            weight REAL,
            age INTEGER,
            symptoms TEXT,
            result TEXT,
            date TEXT DEFAULT (date('now','localtime'))
        );

        CREATE TABLE IF NOT EXISTS spa_services(
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            name TEXT NOT NULL,
            icon TEXT DEFAULT '✨',
            price_small INTEGER DEFAULT 0,
            price_medium INTEGER DEFAULT 0,
            price_large INTEGER DEFAULT 0,
            description TEXT
        );

        CREATE TABLE IF NOT EXISTS combos(
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            label TEXT DEFAULT 'COMBO',
            name TEXT NOT NULL,
            price INTEGER DEFAULT 0,
            image TEXT,
            target_page TEXT DEFAULT 'spa',
            features_json TEXT
        );

        CREATE TABLE IF NOT EXISTS hotel_rooms(
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            name TEXT NOT NULL,
            icon TEXT DEFAULT '🏨',
            price INTEGER DEFAULT 0,
            description TEXT
        );

        CREATE INDEX IF NOT EXISTS idx_cart_user ON cart(username);
        CREATE INDEX IF NOT EXISTS idx_orders_user ON orders(username);
        CREATE INDEX IF NOT EXISTS idx_bookings_user ON bookings(username);
        CREATE INDEX IF NOT EXISTS idx_pets_user ON pets(username);
        CREATE INDEX IF NOT EXISTS idx_shop_pets_name ON shop_pets(name);
        """)

        ensure_column(con, "users", "address", "address TEXT")
        ensure_column(con, "users", "role", "role TEXT DEFAULT 'user'")
        ensure_column(con, "orders", "address", "address TEXT")
        ensure_column(con, "bookings", "pet_name", "pet_name TEXT")
        ensure_column(con, "bookings", "pickup_method", "pickup_method TEXT")
        ensure_column(con, "bookings", "pickup_address", "pickup_address TEXT")
        ensure_column(con, "pets", "image", "image TEXT")
        ensure_column(con, "hotel_rooms", "image", "image TEXT")
        ensure_column(con, "hotel_rooms", "image", "image TEXT")
        ensure_column(con, "hotel_rooms", "reference_image", "reference_image TEXT")
        ensure_column(con, "hotel_rooms", "gallery_json", "gallery_json TEXT")
        ensure_column(con, "health_history", "level", "level TEXT DEFAULT 'normal'")
        ensure_column(con, "health_history", "suggestions_json", "suggestions_json TEXT")

        shop_pet_count = con.execute("SELECT COUNT(*) n FROM shop_pets").fetchone()["n"]
        if shop_pet_count == 0:
            con.executemany("""
                INSERT INTO shop_pets(name, description, image)
                VALUES(?,?,?)
            """, [
                (
                    "Cún Poodle nâu",
                    "Poodle nhỏ, lanh lợi, thân thiện với trẻ em. Phù hợp gia đình cần một bé cún dễ chăm sóc.",
                    "assets/pets/chone.png"
                ),
                (
                    "Mèo Anh lông ngắn",
                    "Tính cách hiền, thích được vuốt ve, ăn uống dễ và phù hợp sống trong căn hộ.",
                    ""
                ),
                (
                    "Cún Corgi năng động",
                    "Hoạt bát, thích chơi đùa, phù hợp khách hàng có thời gian dắt pet vận động mỗi ngày.",
                    ""
                )
            ])

        admin = con.execute("SELECT id FROM users WHERE username='admin'").fetchone()
        if not admin:
            con.execute(
                "INSERT INTO users(username,password,contact,address,role) VALUES(?,?,?,?,?)",
                ("admin", generate_password_hash("admin123"), "admin@petshop.com", "Admin address", "admin")
            )

        spa_count = con.execute("SELECT COUNT(*) n FROM spa_services").fetchone()["n"]
        if spa_count == 0:
            con.executemany("""
                INSERT INTO spa_services(name, icon, price_small, price_medium, price_large, description)
                VALUES(?,?,?,?,?,?)
            """, [
                ("Tắm gội", "🛁", 80000, 120000, 170000, "Tắm sạch, sấy khô, thơm lông"),
                ("Cắt móng", "💅", 50000, 70000, 90000, "Cắt móng an toàn cho thú cưng"),
                ("Tỉa lông", "✂️", 120000, 180000, 250000, "Tỉa lông gọn gàng theo dáng"),
                ("Combo làm đẹp", "✨", 220000, 320000, 430000, "Tắm, sấy, cắt móng, tỉa lông"),
                ("Nhuộm tóc", "🎨", 180000, 260000, 360000, "Tạo kiểu màu lông dễ thương"),
                ("Kiểm tra da lông", "🩺", 90000, 120000, 160000, "Kiểm tra tình trạng da và lông")
            ])

        hotel_count = con.execute("SELECT COUNT(*) n FROM hotel_rooms").fetchone()["n"]
        con.execute("""
            UPDATE hotel_rooms
            SET image=?, reference_image=?
            WHERE name=?
        """, (
            "assets/hotel/standard_cover.png",
            "assets/hotel/standard_inside.png",
            "Phòng tiêu chuẩn"
        ))

        con.execute("""
            UPDATE hotel_rooms
            SET image=?, reference_image=?
            WHERE name=?
        """, (
            "assets/hotel/vip_cover.png",
            "assets/hotel/vip_inside.png",
            "Phòng VIP"
        ))

        con.execute("""
            UPDATE hotel_rooms
            SET image=?, reference_image=?
            WHERE name=?
        """, (
            "assets/hotel/large_cover.png",
            "assets/hotel/large_inside.png",
            "Phòng thú lớn"
        ))
        if hotel_count == 0:
            con.executemany("""
                    INSERT INTO hotel_rooms(name, icon, price, description, image, gallery_json)
                    VALUES(?,?,?,?,?,?)
                """, [
                ("Phòng tiêu chuẩn", "🏠", 120000, "Không gian sạch, phù hợp gửi ngắn ngày"),
                ("Phòng VIP", "🌟", 220000, "Phòng rộng hơn, chăm sóc riêng"),
                ("Phòng thú lớn", "🏡", 300000, "Dành cho thú cưng kích thước lớn")
            ])

        combo_count = con.execute("SELECT COUNT(*) n FROM combos").fetchone()["n"]
        if combo_count == 0:
            con.executemany("""
                INSERT INTO combos(label, name, price, image, target_page, features_json)
                VALUES(?,?,?,?,?,?)
            """, [
                ("COMBO 1", "Spa sạch thơm", 499000, "assets/combo/combo1.png", "spa",
                 json.dumps(["Spa", "Tắm", "Khử mùi", "Massage"], ensure_ascii=False)),
                ("COMBO 2", "Tắm & cắt móng", 399000, "assets/combo/combo2.png", "spa",
                 json.dumps(["Tắm sạch", "Cắt móng", "Vệ sinh", "Khử mùi"], ensure_ascii=False)),
                ("COMBO 3", "Gửi pet VIP", 1090000, "assets/combo/combo3.png", "hotel",
                 json.dumps(["Lưu trú", "Ăn uống", "Giám sát", "Chơi đùa"], ensure_ascii=False))
            ])
class Api:
    def combos(self):
        with connect() as con:
            rows = con.execute("SELECT * FROM combos ORDER BY id DESC").fetchall()

        data = []
        for row in rows:
            item = dict(row)
            item["image_url"] = asset_url(item.get("image"))

            try:
                item["features"] = json.loads(item.get("features_json") or "[]")
            except Exception:
                item["features"] = []

            data.append(item)

        return data

    def admin_combos(self, keyword=""):
        if not self.is_admin():
            return []

        keyword = (keyword or "").strip()

        with connect() as con:
            if keyword:
                rows = con.execute("""
                    SELECT * FROM combos
                    WHERE label LIKE ?
                       OR name LIKE ?
                       OR price LIKE ?
                       OR target_page LIKE ?
                       OR features_json LIKE ?
                    ORDER BY id DESC
                """, tuple([f"%{keyword}%"] * 5)).fetchall()
            else:
                rows = con.execute("SELECT * FROM combos ORDER BY id DESC").fetchall()

        data = []
        for row in rows:
            item = dict(row)
            item["image_url"] = asset_url(item.get("image"))

            try:
                item["features"] = json.loads(item.get("features_json") or "[]")
            except Exception:
                item["features"] = []

            data.append(item)

        return data

    def admin_save_combo(self, combo_id, label, name, price, image, target_page, features):
        if not self.is_admin():
            return {"ok": False, "msg": "Không có quyền quản trị"}

        label = (label or "COMBO").strip()
        name = (name or "").strip()
        image = image or ""
        target_page = (target_page or "spa").strip()

        if target_page not in ["spa", "hotel"]:
            return {"ok": False, "msg": "Trang đặt combo không hợp lệ"}

        if not name:
            return {"ok": False, "msg": "Vui lòng nhập tên combo"}

        try:
            price = int(price or 0)
            if price < 0:
                raise ValueError
        except Exception:
            return {"ok": False, "msg": "Giá combo phải là số không âm"}

        feature_list = [
            item.strip()
            for item in re.split(r"[\n,]+", features or "")
            if item.strip()
        ]

        features_json = json.dumps(feature_list, ensure_ascii=False)

        with connect() as con:
            if combo_id:
                con.execute("""
                    UPDATE combos
                    SET label=?, name=?, price=?, image=?, target_page=?, features_json=?
                    WHERE id=?
                """, (label, name, price, image, target_page, features_json, combo_id))
            else:
                con.execute("""
                    INSERT INTO combos(label, name, price, image, target_page, features_json)
                    VALUES(?,?,?,?,?,?)
                """, (label, name, price, image, target_page, features_json))

        return {"ok": True, "msg": "Đã lưu combo"}

    def admin_delete_combo(self, combo_id):
        if not self.is_admin():
            return {"ok": False, "msg": "Không có quyền quản trị"}

        with connect() as con:
            cur = con.execute("DELETE FROM combos WHERE id=?", (combo_id,))

        return {
            "ok": bool(cur.rowcount),
            "msg": "Đã xóa combo" if cur.rowcount else "Không tìm thấy combo"
        }
    def __init__(self):
        self.user = None

    def is_admin(self):
        return bool(self.user and self.user.get("role") == "admin")

    def me(self):
        return self.user

    def login(self, username, password):
        username = (username or "").strip()
        with connect() as con:
            row = con.execute("SELECT * FROM users WHERE username=?", (username,)).fetchone()
            if not row or not verify_password(row["password"], password or ""):
                return {"ok": False, "msg": "Sai tài khoản hoặc mật khẩu"}

            if row["password"] == old_hash(password):
                con.execute(
                    "UPDATE users SET password=? WHERE username=?",
                    (generate_password_hash(password), username)
                )

            self.user = {"username": row["username"], "role": row["role"] or "user"}
            return {"ok": True, "user": self.user}

    def user_profile(self):
        if not self.user:
            return {}

        with connect() as con:
            row = con.execute(
                "SELECT username, contact, address, role FROM users WHERE username=?",
                (self.user["username"],)
            ).fetchone()

        return dict(row) if row else {}

    def register(self, username, password, contact, address):
        username = (username or "").strip()
        contact = (contact or "").strip()
        address = (address or "").strip()

        if not username:
            return {"ok": False, "msg": "Vui lòng nhập tên đăng nhập"}
        if len(password or "") < 6:
            return {"ok": False, "msg": "Mật khẩu phải từ 6 ký tự"}
        if not valid_contact(contact):
            return {"ok": False, "msg": "Gmail hoặc SĐT không hợp lệ"}
        if not address:
            return {"ok": False, "msg": "Vui lòng nhập địa chỉ"}

        try:
            with connect() as con:
                con.execute(
                    "INSERT INTO users(username,password,contact,address,role) VALUES(?,?,?,?,?)",
                    (username, generate_password_hash(password), contact, address, "user")
                )
            return {"ok": True, "msg": "Đăng ký thành công"}
        except sqlite3.IntegrityError:
            return {"ok": False, "msg": "Tên đăng nhập đã tồn tại"}

    def forgot_password(self, username, contact, new_password):
        if len(new_password or "") < 6:
            return {"ok": False, "msg": "Mật khẩu mới phải từ 6 ký tự"}
        with connect() as con:
            cur = con.execute(
                "UPDATE users SET password=? WHERE username=? AND contact=?",
                (generate_password_hash(new_password), username.strip(), contact.strip())
            )
            if cur.rowcount:
                return {"ok": True, "msg": "Đổi mật khẩu thành công"}
        return {"ok": False, "msg": "Thông tin không khớp"}

    def logout(self):
        self.user = None
        return {"ok": True}

    def stats(self):
        if not self.user:
            return {}
        username = self.user["username"]
        with connect() as con:
            data = {
                "products": con.execute("SELECT COUNT(*) n FROM products").fetchone()["n"],
                "pets": con.execute("SELECT COUNT(*) n FROM pets WHERE username=?", (username,)).fetchone()["n"],
                "orders": con.execute("SELECT COUNT(*) n FROM orders WHERE username=?", (username,)).fetchone()["n"],
                "bookings": con.execute("SELECT COUNT(*) n FROM bookings WHERE username=?", (username,)).fetchone()["n"],
            }
            if self.is_admin():
                data.update({
                    "users": con.execute("SELECT COUNT(*) n FROM users").fetchone()["n"],
                    "pending_orders": con.execute("SELECT COUNT(*) n FROM orders WHERE status='Đang xử lý'").fetchone()["n"],
                    "pending_bookings": con.execute("SELECT COUNT(*) n FROM bookings WHERE status='Chờ xác nhận'").fetchone()["n"],
                    "revenue": con.execute("SELECT COALESCE(SUM(total),0) n FROM orders WHERE status!='Đã huỷ'").fetchone()["n"],
                    "low_stock": con.execute("SELECT COUNT(*) n FROM products WHERE quantity<=5").fetchone()["n"],
                })
        return data

    def products(self, keyword="", category="Tất cả"):
        sql = "SELECT * FROM products WHERE 1=1"
        params = []
        if keyword:
            sql += " AND name LIKE ?"
            params.append(f"%{keyword}%")
        if category and category != "Tất cả":
            sql += " AND category=?"
            params.append(category)

        with connect() as con:
            rows = con.execute(sql + " ORDER BY id DESC", params).fetchall()

        data = []
        for r in rows:
            item = dict(r)
            item["image_url"] = asset_url(item.get("image"))
            data.append(item)
        return data

    def choose_image(self, folder):
        try:
            paths = webview.windows[0].create_file_dialog(
                webview.OPEN_DIALOG,
                allow_multiple=False,
                file_types=("Image Files (*.png;*.jpg;*.jpeg;*.webp)",)
            )
        except Exception as e:
            return {"ok": False, "msg": str(e)}

        if not paths:
            return {"ok": False, "msg": "Chưa chọn ảnh"}

        rel = copy_image_to_assets(paths[0], folder)
        if not rel:
            return {"ok": False, "msg": "Không thể lưu ảnh"}

        return {"ok": True, "path": rel, "url": asset_url(rel)}

    def shop_pets(self, keyword=""):
        keyword = (keyword or "").strip()

        with connect() as con:
            if keyword:
                rows = con.execute("""
                    SELECT * FROM shop_pets
                    WHERE name LIKE ?
                       OR description LIKE ?
                    ORDER BY id DESC
                """, (f"%{keyword}%", f"%{keyword}%")).fetchall()
            else:
                rows = con.execute("SELECT * FROM shop_pets ORDER BY id DESC").fetchall()

        data = []
        for row in rows:
            item = dict(row)
            item["image_url"] = asset_url(item.get("image"))
            data.append(item)
        return data

    def shop_pet_detail(self, pet_id): # hiện thi chi tiết Thú cưng
        with connect() as con:
            row = con.execute(
                "SELECT * FROM shop_pets WHERE id=?",
                (pet_id,)
            ).fetchone()

        if not row:
            return None

        item = dict(row)
        item["image_url"] = asset_url(item.get("image"))
        return item

    def admin_save_shop_pet(self, pet_id, name, description, image):
        if not self.is_admin():
            return {"ok": False, "msg": "Không có quyền quản trị"}

        name = (name or "").strip()
        description = (description or "").strip()
        image = image or ""

        if not name:
            return {"ok": False, "msg": "Vui lòng nhập tên thú cưng"}

        if not description:
            return {"ok": False, "msg": "Vui lòng nhập mô tả thú cưng"}

        with connect() as con:
            if pet_id:
                cur = con.execute("""
                    UPDATE shop_pets
                    SET name=?, description=?, image=?
                    WHERE id=?
                """, (name, description, image, pet_id))
                if not cur.rowcount:
                    return {"ok": False, "msg": "Không tìm thấy thú cưng"}
            else:
                con.execute("""
                    INSERT INTO shop_pets(name, description, image)
                    VALUES(?,?,?)
                """, (name, description, image))

        return {"ok": True, "msg": "Đã lưu thú cưng của shop"}

    def admin_delete_shop_pet(self, pet_id):
        if not self.is_admin():
            return {"ok": False, "msg": "Không có quyền quản trị"}

        with connect() as con:
            cur = con.execute("DELETE FROM shop_pets WHERE id=?", (pet_id,))

        return {
            "ok": bool(cur.rowcount),
            "msg": "Đã xóa thú cưng của shop" if cur.rowcount else "Không tìm thấy thú cưng"
        }

    def admin_save_product(self, product_id, name, price, quantity, category, image):
        if not self.is_admin():
            return {"ok": False, "msg": "Không có quyền quản trị"}
        name = (name or "").strip()
        category = category or "Khác"
        image = image or ""

        try:
            price = int(price)
            quantity = int(quantity)
            if price < 0 or quantity < 0:
                raise ValueError
        except Exception:
            return {"ok": False, "msg": "Giá và tồn kho phải là số không âm"}

        if not name:
            return {"ok": False, "msg": "Nhập tên sản phẩm"}

        with connect() as con:
            if product_id:
                con.execute("""
                    UPDATE products SET name=?, price=?, quantity=?, category=?, image=?
                    WHERE id=?
                """, (name, price, quantity, category, image, product_id))
            else:
                con.execute("""
                    INSERT INTO products(name,price,quantity,category,image)
                    VALUES(?,?,?,?,?)
                """, (name, price, quantity, category, image))
        return {"ok": True, "msg": "Đã lưu sản phẩm"}

    def admin_delete_product(self, product_id):
        if not self.is_admin():
            return {"ok": False, "msg": "Không có quyền quản trị"}
        with connect() as con:
            con.execute("DELETE FROM cart WHERE product_id=?", (product_id,))
            con.execute("DELETE FROM products WHERE id=?", (product_id,))
        return {"ok": True, "msg": "Đã xóa sản phẩm"}

    def add_to_cart(self, product_id, qty=1):
        username = self.user["username"] if self.user else "guest"
        qty = max(1, int(qty or 1))
        username = self.user["username"]

        with connect() as con:
            p = con.execute("SELECT * FROM products WHERE id=?", (product_id,)).fetchone()
            if not p or p["quantity"] <= 0:
                return {"ok": False, "msg": "Sản phẩm đã hết hàng"}

            item = con.execute(
                "SELECT * FROM cart WHERE username=? AND product_id=?",
                (username, product_id)
            ).fetchone()

            current = item["quantity"] if item else 0
            if current + qty > p["quantity"]:
                return {"ok": False, "msg": "Số lượng vượt quá tồn kho"}

            if item:
                con.execute("UPDATE cart SET quantity=quantity+? WHERE id=?", (qty, item["id"]))
            else:
                con.execute(
                    "INSERT INTO cart(username,product_id,quantity) VALUES(?,?,?)",
                    (username, product_id, qty)
                )

        return {"ok": True, "msg": "Đã thêm vào giỏ"}

    def cart(self):
        if not self.user:
            return []
        with connect() as con:
            rows = con.execute("""
                SELECT c.id cart_id, p.id product_id, p.name, p.price, p.quantity stock, c.quantity qty, p.image
                FROM cart c JOIN products p ON p.id=c.product_id
                WHERE c.username=? ORDER BY c.id DESC
            """, (self.user["username"],)).fetchall()

        data = []
        for r in rows:
            item = dict(r)
            item["image_url"] = asset_url(item.get("image"))
            data.append(item)
        return data

    def update_cart(self, cart_id, qty):
        if not self.user:
            return {"ok": False}
        qty = int(qty or 0)
        with connect() as con:
            row = con.execute("""
                SELECT c.id, p.quantity stock
                FROM cart c JOIN products p ON p.id=c.product_id
                WHERE c.id=? AND c.username=?
            """, (cart_id, self.user["username"])).fetchone()
            if not row:
                return {"ok": False}
            if qty <= 0:
                con.execute("DELETE FROM cart WHERE id=?", (cart_id,))
            else:
                con.execute("UPDATE cart SET quantity=? WHERE id=?", (min(qty, row["stock"]), cart_id))
        return {"ok": True}

    def cart_count(self):
        if not self.user:
            return 0

        with connect() as con:
            row = con.execute("""
                SELECT COALESCE(SUM(quantity), 0) n
                FROM cart
                WHERE username=?
            """, (self.user["username"],)).fetchone()

        return row["n"] if row else 0

    def checkout(self, address="", save_address=False):

        if not self.user:
            return {"ok": False, "msg": "Bạn cần đăng nhập"}

        username = self.user["username"]
        address = (address or "").strip()
        if not address:
            return {"ok": False, "msg": "Vui lòng chọn hoặc nhập địa chỉ giao hàng"}
        con = connect()
        try:
            con.execute("BEGIN IMMEDIATE")
            items = con.execute("""
                SELECT c.product_id, p.name, p.price, p.quantity stock, c.quantity qty
                FROM cart c JOIN products p ON p.id=c.product_id
                WHERE c.username=?
            """, (username,)).fetchall()

            if not items:
                raise ValueError("Giỏ hàng đang trống")

            for item in items:
                if item["qty"] > item["stock"]:
                    raise ValueError(f"{item['name']} chỉ còn {item['stock']} món")

            total = sum(item["price"] * item["qty"] for item in items)
            payload = json.dumps([
                {
                    "product_id": i["product_id"],
                    "name": i["name"],
                    "qty": i["qty"],
                    "price": i["price"],
                    "image": i["image"] if "image" in i.keys() else ""
                }
                for i in items
            ], ensure_ascii=False)


            con.execute(
                "INSERT INTO orders(username,items_json,total,address) VALUES(?,?,?,?)",
                (username, payload, total, address)
            )

            if save_address:
                con.execute(
                    "UPDATE users SET address=? WHERE username=?",
                    (address, username)
                )

            for item in items:
                con.execute(
                    "UPDATE products SET quantity=quantity-? WHERE id=? AND quantity>=?",
                    (item["qty"], item["product_id"], item["qty"])
                )
            con.execute("DELETE FROM cart WHERE username=?", (username,))
            con.commit()
            return {"ok": True, "msg": "Đặt hàng thành công"}
        except Exception as e:
            con.rollback()
            return {"ok": False, "msg": str(e)}
        finally:
            con.close()

    def orders(self):
        if not self.user:
            return []
        with connect() as con:
            rows = con.execute(
                "SELECT * FROM orders WHERE username=? ORDER BY id DESC",
                (self.user["username"],)
            ).fetchall()
        return [self._order_dict(r) for r in rows]

    def _order_dict(self, row):
        item = dict(row)

        try:
            order_items = json.loads(item.pop("items_json") or "[]")
        except Exception:
            order_items = []

        with connect() as con:
            for order_item in order_items:
                image = order_item.get("image", "")

                if not image and order_item.get("product_id"):
                    product = con.execute(
                        "SELECT image FROM products WHERE id=?",
                        (order_item.get("product_id"),)
                    ).fetchone()

                    if product:
                        image = product["image"] or ""
                        order_item["image"] = image

                order_item["image_url"] = asset_url(image)

        item["items"] = order_items
        return item

    def cancel_order(self, order_id):
        if not self.user:
            return {"ok": False, "msg": "Bạn cần đăng nhập"}
        return self._cancel_order(order_id, self.user["username"])

    def _cancel_order(self, order_id, username=None):
        con = connect()
        try:
            con.execute("BEGIN IMMEDIATE")
            if username:
                order = con.execute(
                    "SELECT * FROM orders WHERE id=? AND username=? AND status='Đang xử lý'",
                    (order_id, username)
                ).fetchone()
            else:
                order = con.execute(
                    "SELECT * FROM orders WHERE id=? AND status!='Đã huỷ'",
                    (order_id,)
                ).fetchone()

            if not order:
                raise ValueError("Không thể hủy đơn này")

            for item in json.loads(order["items_json"] or "[]"):
                con.execute(
                    "UPDATE products SET quantity=quantity+? WHERE id=?",
                    (item.get("qty", 0), item.get("product_id"))
                )

            con.execute("UPDATE orders SET status='Đã huỷ' WHERE id=?", (order_id,))
            con.commit()
            return {"ok": True, "msg": "Đã hủy đơn và hoàn kho"}
        except Exception as e:
            con.rollback()
            return {"ok": False, "msg": str(e)}
        finally:
            con.close()

    def pets(self):
        if not self.user:
            return []
        with connect() as con:
            rows = con.execute(
                "SELECT * FROM pets WHERE username=? ORDER BY id DESC",
                (self.user["username"],)
            ).fetchall()
        data = []
        for r in rows:
            item = dict(r)
            item["image_url"] = asset_url(item.get("image"))
            data.append(item)
        return data

    def save_pet(self, pet_id, name, species, breed, age, weight, notes, image):
        if not self.user:
            return {"ok": False, "msg": "Bạn cần đăng nhập"}

        try:
            age = int(age)
            weight = float(weight)
            if age < 0 or weight <= 0:
                raise ValueError
        except Exception:
            return {"ok": False, "msg": "Tuổi/cân nặng không hợp lệ"}

        if not (name or "").strip():
            return {"ok": False, "msg": "Nhập tên thú cưng"}

        with connect() as con:
            if pet_id:
                con.execute("""
                    UPDATE pets SET name=?, species=?, breed=?, age=?, weight=?, notes=?, image=?
                    WHERE id=? AND username=?
                """, (name.strip(), species.strip(), breed.strip(), age, weight, notes.strip(), image or "", pet_id, self.user["username"]))
            else:
                con.execute("""
                    INSERT INTO pets(username,name,species,breed,age,weight,notes,image)
                    VALUES(?,?,?,?,?,?,?,?)
                """, (self.user["username"], name.strip(), species.strip(), breed.strip(), age, weight, notes.strip(), image or ""))

        return {"ok": True, "msg": "Đã lưu thú cưng"}

    def delete_pet(self, pet_id):
        if not self.user:
            return {"ok": False, "msg": "Bạn cần đăng nhập"}
        with connect() as con:
            con.execute("DELETE FROM pets WHERE id=? AND username=?", (pet_id, self.user["username"]))
        return {"ok": True, "msg": "Đã xóa thú cưng"}

    def analyze_health(self, pet_name, weight, age, symptoms):
        username = self.user["username"] if self.user else "guest"

        pet_name = (pet_name or "").strip() or "Pet chưa đặt tên"

        try:
            weight = float(weight)
            age = int(age)
            if weight <= 0 or age < 0:
                raise ValueError
        except Exception:
            return {"ok": False, "msg": "Cân nặng/tuổi không hợp lệ"}

        selected = symptoms or []
        suggestions = []
        services = []
        level = "normal"
        level_label = "Ổn định"

        if "Khó thở" in selected:
            level = "danger"
            level_label = "Cần đi khám sớm"
            suggestions.append("Khó thở là dấu hiệu nghiêm trọng, nên đưa pet đi khám càng sớm càng tốt.")

        if "Nôn mửa" in selected or "Tiêu chảy" in selected:
            if level != "danger":
                level = "warning"
                level_label = "Cần theo dõi"
            suggestions.append("Pet có dấu hiệu rối loạn tiêu hóa, cần bổ sung nước và theo dõi trong ngày.")

        if "Bỏ ăn" in selected:
            if level == "normal":
                level = "warning"
                level_label = "Cần theo dõi"
            suggestions.append("Pet bỏ ăn có thể do stress, mệt hoặc vấn đề tiêu hóa. Nên theo dõi bữa ăn tiếp theo.")

        if "Mệt mỏi" in selected or "Ít vận động" in selected:
            if level == "normal":
                level = "warning"
                level_label = "Cần theo dõi"
            suggestions.append("Nên cho pet nghỉ ngơi, uống đủ nước và quan sát hoạt động trong 24 giờ.")

        if "Rụng lông" in selected and "Ngứa da" in selected:
            if level == "normal":
                level = "warning"
                level_label = "Cần theo dõi"
            suggestions.append("Pet có dấu hiệu vấn đề da lông, nên kiểm tra vệ sinh và chăm sóc lông.")
            services.append({"label": "Đặt spa kiểm tra da lông", "page": "spa"})

        if weight < 2:
            suggestions.append("Cân nặng khá thấp, nên chú ý chế độ ăn và dinh dưỡng.")

        if age >= 7:
            suggestions.append("Pet lớn tuổi, nên kiểm tra sức khỏe định kỳ mỗi 6 tháng.")

        if not suggestions:
            suggestions.append("Pet đang ổn định. Tiếp tục duy trì chế độ ăn uống và vận động hiện tại.")

        final = "\n".join(f"- {item}" for item in suggestions)

        with connect() as con:
            con.execute("""
                INSERT INTO health_history(username, pet_name, weight, age, symptoms, result, level, suggestions_json)
                VALUES(?,?,?,?,?,?,?,?)
            """, (
                username,
                pet_name,
                weight,
                age,
                ", ".join(selected) if selected else "Không có",
                final,
                level,
                json.dumps(suggestions, ensure_ascii=False)
            ))

        return {
            "ok": True,
            "msg": "Đã kiểm tra và lưu lịch sử",
            "result": final,
            "level": level,
            "level_label": level_label,
            "suggestions": suggestions,
            "services": services
        }
    def health_history(self):
        username = self.user["username"] if self.user else "guest"

        with connect() as con:
            rows = con.execute("""
                SELECT * FROM health_history
                WHERE username=?
                ORDER BY id DESC
            """, (username,)).fetchall()

        data = []

        for row in rows:
            item = dict(row)
            try:
                item["suggestions"] = json.loads(item.get("suggestions_json") or "[]")
            except Exception:
                item["suggestions"] = []
            data.append(item)

        return data
    def bookings(self):
        if not self.user:
            return []
        with connect() as con:
            rows = con.execute(
                "SELECT * FROM bookings WHERE username=? ORDER BY id DESC",
                (self.user["username"],)
            ).fetchall()
        return [dict(r) for r in rows]

    def cancel_booking(self, booking_id):
        if not self.user:
            return {"ok": False, "msg": "Bạn cần đăng nhập"}
        with connect() as con:
            cur = con.execute("""
                UPDATE bookings SET status='Đã huỷ'
                WHERE id=? AND username=? AND status='Chờ xác nhận'
            """, (booking_id, self.user["username"]))
        return {"ok": bool(cur.rowcount), "msg": "Đã hủy lịch" if cur.rowcount else "Không thể hủy lịch này"}

    def spa_services(self):
        with connect() as con:
            rows = con.execute("""
                SELECT * FROM spa_services
                ORDER BY id DESC
            """).fetchall()
        return [dict(r) for r in rows]

    def hotel_rooms(self):
        with connect() as con:
            rows = con.execute("""
                SELECT *
                FROM hotel_rooms
                ORDER BY id DESC
            """).fetchall()

        data = []
        for row in rows:
            item = dict(row)
            item["image_url"] = asset_url(item.get("image"))
            item["reference_image_url"] = asset_url(item.get("reference_image"))
            data.append(item)

        return data

    def admin_spa_services(self, keyword=""):
        if not self.is_admin():
            return []

        keyword = (keyword or "").strip()

        with connect() as con:
            if keyword:
                rows = con.execute("""
                    SELECT * FROM spa_services
                    WHERE name LIKE ?
                       OR icon LIKE ?
                       OR description LIKE ?
                       OR price_small LIKE ?
                       OR price_medium LIKE ?
                       OR price_large LIKE ?
                    ORDER BY id DESC
                """, tuple([f"%{keyword}%"] * 6)).fetchall()
            else:
                rows = con.execute("""
                    SELECT * FROM spa_services
                    ORDER BY id DESC
                """).fetchall()

        return [dict(r) for r in rows]

    def admin_save_spa_service(self, service_id, name, icon, price_small, price_medium, price_large, description):
        if not self.is_admin():
            return {"ok": False, "msg": "Không có quyền quản trị"}

        name = (name or "").strip()
        icon = (icon or "✨").strip()
        description = (description or "").strip()

        if not name:
            return {"ok": False, "msg": "Vui lòng nhập tên dịch vụ spa"}

        try:
            price_small = int(price_small or 0)
            price_medium = int(price_medium or 0)
            price_large = int(price_large or 0)

            if price_small < 0 or price_medium < 0 or price_large < 0:
                raise ValueError
        except Exception:
            return {"ok": False, "msg": "Giá spa phải là số không âm"}

        with connect() as con:
            if service_id:
                con.execute("""
                    UPDATE spa_services
                    SET name=?, icon=?, price_small=?, price_medium=?, price_large=?, description=?
                    WHERE id=?
                """, (name, icon, price_small, price_medium, price_large, description, service_id))
            else:
                con.execute("""
                    INSERT INTO spa_services(name, icon, price_small, price_medium, price_large, description)
                    VALUES(?,?,?,?,?,?)
                """, (name, icon, price_small, price_medium, price_large, description))

        return {"ok": True, "msg": "Đã lưu dịch vụ spa"}

    def admin_delete_spa_service(self, service_id):
        if not self.is_admin():
            return {"ok": False, "msg": "Không có quyền quản trị"}

        with connect() as con:
            cur = con.execute("DELETE FROM spa_services WHERE id=?", (service_id,))

        return {
            "ok": bool(cur.rowcount),
            "msg": "Đã xóa dịch vụ spa" if cur.rowcount else "Không tìm thấy dịch vụ spa"
        }

    def admin_hotel_rooms(self, keyword=""):
        if not self.is_admin():
            return []

        keyword = (keyword or "").strip()

        with connect() as con:
            if keyword:
                rows = con.execute("""
                    SELECT * FROM hotel_rooms
                    WHERE name LIKE ?
                       OR icon LIKE ?
                       OR description LIKE ?
                       OR price LIKE ?
                    ORDER BY id DESC
                """, tuple([f"%{keyword}%"] * 4)).fetchall()
            else:
                rows = con.execute("""
                    SELECT * FROM hotel_rooms
                    ORDER BY id DESC
                """).fetchall()

        return [dict(r) for r in rows]

    def admin_save_hotel_room(self, room_id, name, icon, price, description):
        if not self.is_admin():
            return {"ok": False, "msg": "Không có quyền quản trị"}

        name = (name or "").strip()
        icon = (icon or "🏨").strip()
        description = (description or "").strip()

        if not name:
            return {"ok": False, "msg": "Vui lòng nhập tên phòng hotel"}

        try:
            price = int(price or 0)

            if price < 0:
                raise ValueError
        except Exception:
            return {"ok": False, "msg": "Giá phòng phải là số không âm"}

        with connect() as con:
            if room_id:
                con.execute("""
                    UPDATE hotel_rooms
                    SET name=?, icon=?, price=?, description=?
                    WHERE id=?
                """, (name, icon, price, description, room_id))
            else:
                con.execute("""
                    INSERT INTO hotel_rooms(name, icon, price, description)
                    VALUES(?,?,?,?)
                """, (name, icon, price, description))

        return {"ok": True, "msg": "Đã lưu phòng hotel"}

    def admin_delete_hotel_room(self, room_id):
        if not self.is_admin():
            return {"ok": False, "msg": "Không có quyền quản trị"}

        with connect() as con:
            cur = con.execute("DELETE FROM hotel_rooms WHERE id=?", (room_id,))

        return {
            "ok": bool(cur.rowcount),
            "msg": "Đã xóa phòng hotel" if cur.rowcount else "Không tìm thấy phòng hotel"
        }

    def admin_orders(self):
        if not self.is_admin():
            return []

        with connect() as con:
            rows = con.execute("""
                SELECT
                    o.*,
                    u.contact AS customer_contact,
                    COALESCE(NULLIF(o.address, ''), u.address, '') AS shipping_address
                FROM orders o
                LEFT JOIN users u ON u.username = o.username
                ORDER BY o.id DESC
            """).fetchall()

        return [self._order_dict(r) for r in rows]

    def admin_delete_order(self, order_id):
        if not self.is_admin():
            return {"ok": False, "msg": "Không có quyền quản trị"}

        with connect() as con:
            cur = con.execute("DELETE FROM orders WHERE id=?", (order_id,))

        if cur.rowcount:
            return {"ok": True, "msg": "Đã xóa đơn hàng"}

        return {"ok": False, "msg": "Không tìm thấy đơn hàng"}

    def admin_update_order_status(self, order_id, status):
        if not self.is_admin():
            return {"ok": False, "msg": "Không có quyền quản trị"}
        if status not in ORDER_STATUS:
            return {"ok": False, "msg": "Trạng thái không hợp lệ"}

        with connect() as con:
            con.execute("UPDATE orders SET status=? WHERE id=?", (status, order_id))

        return {"ok": True, "msg": "Đã cập nhật đơn hàng"}

    # thêm mới user ở Admin
    def admin_save_user(self, user_id, username, password, contact, address, role):
        if not self.is_admin():
            return {"ok": False, "msg": "Không có quyền quản trị"}

        username = (username or "").strip()
        password = password or ""
        contact = (contact or "").strip()
        address = (address or "").strip()
        role = (role or "user").strip()

        if not username:
            return {"ok": False, "msg": "Vui lòng nhập username"}

        if role not in ["user", "admin"]:
            return {"ok": False, "msg": "Quyền không hợp lệ"}

        if contact and not valid_contact(contact):
            return {"ok": False, "msg": "Gmail hoặc SĐT không hợp lệ"}

        with connect() as con:
            try:
                if user_id:
                    old = con.execute(
                        "SELECT id, username, role FROM users WHERE id=?",
                        (user_id,)
                    ).fetchone()

                    if not old:
                        return {"ok": False, "msg": "Không tìm thấy user"}

                    if old["role"] == "admin" and role != "admin":
                        admin_count = con.execute(
                            "SELECT COUNT(*) n FROM users WHERE role='admin'"
                        ).fetchone()["n"]

                        if admin_count <= 1:
                            return {"ok": False, "msg": "Phải còn ít nhất 1 tài khoản admin"}

                    old_username = old["username"]

                    if password:
                        if len(password) < 6:
                            return {"ok": False, "msg": "Mật khẩu phải từ 6 ký tự"}

                        con.execute("""
                            UPDATE users
                            SET username=?, password=?, contact=?, address=?, role=?
                            WHERE id=?
                        """, (
                            username,
                            generate_password_hash(password),
                            contact,
                            address,
                            role,
                            user_id
                        ))
                    else:
                        con.execute("""
                            UPDATE users
                            SET username=?, contact=?, address=?, role=?
                            WHERE id=?
                        """, (
                            username,
                            contact,
                            address,
                            role,
                            user_id
                        ))

                    if old_username != username:
                        con.execute("UPDATE cart SET username=? WHERE username=?", (username, old_username))
                        con.execute("UPDATE orders SET username=? WHERE username=?", (username, old_username))
                        con.execute("UPDATE bookings SET username=? WHERE username=?", (username, old_username))
                        con.execute("UPDATE pets SET username=? WHERE username=?", (username, old_username))
                        con.execute("UPDATE health_history SET username=? WHERE username=?", (username, old_username))

                    if self.user and self.user["username"] == old_username:
                        self.user = {"username": username, "role": role}

                    return {"ok": True, "msg": "Đã cập nhật user"}

                if len(password) < 6:
                    return {"ok": False, "msg": "Mật khẩu phải từ 6 ký tự"}

                con.execute("""
                    INSERT INTO users(username, password, contact, address, role)
                    VALUES(?,?,?,?,?)
                """, (
                    username,
                    generate_password_hash(password),
                    contact,
                    address,
                    role
                ))

                return {"ok": True, "msg": "Đã thêm user"}

            except sqlite3.IntegrityError:
                return {"ok": False, "msg": "Username đã tồn tại"}
    def admin_bookings(self):
        if not self.is_admin():
            return []
        with connect() as con:
            rows = con.execute("SELECT * FROM bookings ORDER BY id DESC").fetchall()
        return [dict(r) for r in rows]

    def admin_update_booking_status(self, booking_id, status):
        if not self.is_admin():
            return {"ok": False, "msg": "Không có quyền quản trị"}
        if status not in BOOKING_STATUS:
            return {"ok": False, "msg": "Trạng thái không hợp lệ"}
        with connect() as con:
            con.execute("UPDATE bookings SET status=? WHERE id=?", (status, booking_id))
        return {"ok": True, "msg": "Đã cập nhật lịch đặt"}

    def admin_users(self):
        if not self.is_admin():
            return []
        with connect() as con:
            rows = con.execute("""
                SELECT id, username, contact, address, role
                FROM users ORDER BY id DESC
            """).fetchall()
        return [dict(r) for r in rows]

    def admin_delete_user(self, user_id):
        if not self.is_admin():
            return {"ok": False, "msg": "Không có quyền quản trị"}

        with connect() as con:
            user = con.execute(
                "SELECT id, username, role FROM users WHERE id=?",
                (user_id,)
            ).fetchone()

            if not user:
                return {"ok": False, "msg": "Không tìm thấy user"}

            if self.user and user["username"] == self.user["username"]:
                return {"ok": False, "msg": "Không thể xóa tài khoản đang đăng nhập"}

            if user["role"] == "admin":
                admin_count = con.execute(
                    "SELECT COUNT(*) n FROM users WHERE role='admin'"
                ).fetchone()["n"]

                if admin_count <= 1:
                    return {"ok": False, "msg": "Không thể xóa admin cuối cùng"}

            username = user["username"]

            con.execute("DELETE FROM cart WHERE username=?", (username,))
            con.execute("DELETE FROM orders WHERE username=?", (username,))
            con.execute("DELETE FROM bookings WHERE username=?", (username,))
            con.execute("DELETE FROM pets WHERE username=?", (username,))
            con.execute("DELETE FROM health_history WHERE username=?", (username,))
            con.execute("DELETE FROM users WHERE id=?", (user_id,))

        return {"ok": True, "msg": "Đã xóa user"}

    def admin_delete_booking(self, booking_id):
        if not self.is_admin():
            return {"ok": False, "msg": "Không có quyền quản trị"}

        with connect() as con:
            cur = con.execute("DELETE FROM bookings WHERE id=?", (booking_id,))

        if cur.rowcount:
            return {"ok": True, "msg": "Đã xóa booking"}

        return {"ok": False, "msg": "Không tìm thấy booking"}


if __name__ == "__main__":
    init_db()
    api = Api()
    webview.create_window(
        "PetCare Studio",
        url=(WEB_DIR / "index.html").resolve().as_uri(),
        js_api=api,
        width=1500,
        height=900,
        min_size=(1040, 720)
        #fullscreen = True

    )

    webview.start(gui="winforms")

