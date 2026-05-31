"""
database.py  –  پایگاه داده SQLite - نسخه ۴
"""
import sqlite3
import json
import logging
from datetime import datetime, timedelta
from typing import Optional, List

logger = logging.getLogger(__name__)
DB_PATH = "v2ray_bot.db"

def get_conn():
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    conn.execute("PRAGMA journal_mode=WAL")
    return conn

def init_db():
    conn = get_conn()
    c = conn.cursor()

    c.execute("""
        CREATE TABLE IF NOT EXISTS users (
            user_id        INTEGER PRIMARY KEY,
            username       TEXT,
            full_name      TEXT,
            is_banned      INTEGER DEFAULT 0,
            terms_accepted INTEGER DEFAULT 0,
            joined_at      TEXT DEFAULT (datetime('now','localtime'))
        )
    """)

    c.execute("""
        CREATE TABLE IF NOT EXISTS admins (
            user_id   INTEGER PRIMARY KEY,
            username  TEXT,
            full_name TEXT,
            added_at  TEXT DEFAULT (datetime('now','localtime'))
        )
    """)

    c.execute("""
        CREATE TABLE IF NOT EXISTS services (
            id          INTEGER PRIMARY KEY AUTOINCREMENT,
            name        TEXT NOT NULL,
            description TEXT,
            price       INTEGER NOT NULL,
            duration    INTEGER NOT NULL,
            traffic     TEXT,
            is_active   INTEGER DEFAULT 1
        )
    """)

    c.execute("""
        CREATE TABLE IF NOT EXISTS configs (
            id         INTEGER PRIMARY KEY AUTOINCREMENT,
            service_id INTEGER NOT NULL,
            config     TEXT NOT NULL,
            is_sold    INTEGER DEFAULT 0,
            order_id   INTEGER,
            FOREIGN KEY (service_id) REFERENCES services(id)
        )
    """)

    c.execute("""
        CREATE TABLE IF NOT EXISTS orders (
            id            INTEGER PRIMARY KEY AUTOINCREMENT,
            user_id       INTEGER NOT NULL,
            service_id    INTEGER NOT NULL,
            status        TEXT DEFAULT 'pending',
            receipt_file  TEXT,
            receipt_type  TEXT,
            group_msg_id  INTEGER,
            created_at    TEXT DEFAULT (datetime('now','localtime')),
            approved_at   TEXT,
            expires_at    TEXT,
            config_id     INTEGER,
            FOREIGN KEY (user_id)    REFERENCES users(user_id),
            FOREIGN KEY (service_id) REFERENCES services(id)
        )
    """)

    # migration: اضافه کردن ستون group_msg_id اگر وجود نداشته باشد
    try:
        c.execute("ALTER TABLE orders ADD COLUMN group_msg_id INTEGER")
        conn.commit()
    except Exception:
        pass

    c.execute("""
        CREATE TABLE IF NOT EXISTS force_channels (
            id          INTEGER PRIMARY KEY AUTOINCREMENT,
            channel_id  TEXT NOT NULL UNIQUE,
            channel_url TEXT NOT NULL,
            title       TEXT
        )
    """)

    c.execute("""
        CREATE TABLE IF NOT EXISTS settings (
            key   TEXT PRIMARY KEY,
            value TEXT
        )
    """)

    c.execute("""
        CREATE TABLE IF NOT EXISTS support_tickets (
            id         INTEGER PRIMARY KEY AUTOINCREMENT,
            user_id    INTEGER NOT NULL,
            status     TEXT DEFAULT 'open',
            created_at TEXT DEFAULT (datetime('now','localtime'))
        )
    """)
    c.execute("""
        CREATE TABLE IF NOT EXISTS support_messages (
            id         INTEGER PRIMARY KEY AUTOINCREMENT,
            ticket_id  INTEGER NOT NULL,
            sender_id  INTEGER NOT NULL,
            is_admin   INTEGER DEFAULT 0,
            message_id INTEGER,
            text       TEXT,
            created_at TEXT DEFAULT (datetime('now','localtime')),
            FOREIGN KEY (ticket_id) REFERENCES support_tickets(id)
        )
    """)

    defaults = {
        "bot_active":  "1",
        "welcome_msg": "🌐 *به ربات فروش کانفیگ V2Ray خوش آمدید*\n\nاز منوی زیر گزینه مورد نظر را انتخاب کنید:",
        "terms_text":  "📋 *قوانین استفاده از ربات*\n\n۱. پس از خرید، کانفیگ قابل استرداد نیست.\n۲. کانفیگ را با کسی به اشتراک نگذارید.\n۳. مسئولیت استفاده با خود کاربر است.",
        "help_text":   "📖 *راهنمای استفاده*\n\n۱. روی خرید سرویس بزنید.\n۲. سرویس مناسب را انتخاب کنید.\n۳. مبلغ را واریز و رسید ارسال کنید.\n۴. بعد از تأیید ادمین، کانفیگ ارسال میشه.",
    }
    for k, v in defaults.items():
        c.execute("INSERT OR IGNORE INTO settings (key,value) VALUES (?,?)", (k, v))

    conn.commit()
    conn.close()
    logger.info("Database initialized.")

# ─── Settings ────────────────────────────────────────────────────────────────

def get_setting(key: str, default="") -> str:
    try:
        conn = get_conn()
        row = conn.execute("SELECT value FROM settings WHERE key=?", (key,)).fetchone()
        conn.close()
        return row["value"] if row else default
    except Exception as e:
        logger.error(f"get_setting error ({key}): {e}")
        return default

def set_setting(key: str, value: str):
    try:
        conn = get_conn()
        conn.execute("INSERT OR REPLACE INTO settings (key,value) VALUES (?,?)", (key, value))
        conn.commit()
        conn.close()
    except Exception as e:
        logger.error(f"set_setting error ({key}): {e}")

def is_bot_active() -> bool:
    return get_setting("bot_active", "1") == "1"

# ─── Admins ───────────────────────────────────────────────────────────────────

def add_admin(user_id: int, username: str, full_name: str):
    try:
        conn = get_conn()
        conn.execute(
            "INSERT OR REPLACE INTO admins (user_id, username, full_name) VALUES (?,?,?)",
            (user_id, username or "", full_name)
        )
        conn.commit()
        conn.close()
    except Exception as e:
        logger.error(f"add_admin error: {e}")

def remove_admin(user_id: int):
    try:
        conn = get_conn()
        conn.execute("DELETE FROM admins WHERE user_id=?", (user_id,))
        conn.commit()
        conn.close()
    except Exception as e:
        logger.error(f"remove_admin error: {e}")

def get_admins() -> List[sqlite3.Row]:
    try:
        conn = get_conn()
        rows = conn.execute("SELECT * FROM admins").fetchall()
        conn.close()
        return rows
    except Exception as e:
        logger.error(f"get_admins error: {e}")
        return []

def get_admin_ids() -> List[int]:
    return [a["user_id"] for a in get_admins()]

# ─── Users ────────────────────────────────────────────────────────────────────

def upsert_user(user_id: int, username: str, full_name: str):
    try:
        conn = get_conn()
        conn.execute("""
            INSERT INTO users (user_id, username, full_name)
            VALUES (?,?,?)
            ON CONFLICT(user_id) DO UPDATE SET
                username=excluded.username, full_name=excluded.full_name
        """, (user_id, username or "", full_name))
        conn.commit()
        conn.close()
    except Exception as e:
        logger.error(f"upsert_user error: {e}")

def get_user(user_id: int) -> Optional[sqlite3.Row]:
    try:
        conn = get_conn()
        row = conn.execute("SELECT * FROM users WHERE user_id=?", (user_id,)).fetchone()
        conn.close()
        return row
    except Exception as e:
        logger.error(f"get_user error: {e}")
        return None

def is_banned(user_id: int) -> bool:
    u = get_user(user_id)
    return bool(u and u["is_banned"])

def has_accepted_terms(user_id: int) -> bool:
    u = get_user(user_id)
    return bool(u and u["terms_accepted"])

def accept_terms(user_id: int):
    try:
        conn = get_conn()
        conn.execute("UPDATE users SET terms_accepted=1 WHERE user_id=?", (user_id,))
        conn.commit()
        conn.close()
    except Exception as e:
        logger.error(f"accept_terms error: {e}")

def ban_user(user_id: int):
    try:
        conn = get_conn()
        conn.execute("UPDATE users SET is_banned=1 WHERE user_id=?", (user_id,))
        conn.commit()
        conn.close()
    except Exception as e:
        logger.error(f"ban_user error: {e}")

def unban_user(user_id: int):
    try:
        conn = get_conn()
        conn.execute("UPDATE users SET is_banned=0 WHERE user_id=?", (user_id,))
        conn.commit()
        conn.close()
    except Exception as e:
        logger.error(f"unban_user error: {e}")

def get_all_users() -> List[sqlite3.Row]:
    try:
        conn = get_conn()
        rows = conn.execute("SELECT * FROM users ORDER BY joined_at DESC").fetchall()
        conn.close()
        return rows
    except Exception as e:
        logger.error(f"get_all_users error: {e}")
        return []

def search_users(query: str) -> List[sqlite3.Row]:
    try:
        conn = get_conn()
        q = f"%{query}%"
        rows = conn.execute("""
            SELECT * FROM users
            WHERE username LIKE ? OR full_name LIKE ? OR CAST(user_id AS TEXT) LIKE ?
        """, (q, q, q)).fetchall()
        conn.close()
        return rows
    except Exception as e:
        logger.error(f"search_users error: {e}")
        return []

def get_all_user_ids() -> List[int]:
    try:
        conn = get_conn()
        rows = conn.execute("SELECT user_id FROM users").fetchall()
        conn.close()
        return [r["user_id"] for r in rows]
    except Exception as e:
        logger.error(f"get_all_user_ids error: {e}")
        return []

# ─── Services ─────────────────────────────────────────────────────────────────

def add_service(name, description, price, duration, traffic) -> int:
    try:
        conn = get_conn()
        cur = conn.execute(
            "INSERT INTO services (name,description,price,duration,traffic) VALUES (?,?,?,?,?)",
            (name, description, price, duration, traffic)
        )
        conn.commit()
        sid = cur.lastrowid
        conn.close()
        return sid
    except Exception as e:
        logger.error(f"add_service error: {e}")
        return 0

def get_services(active_only=True) -> List[sqlite3.Row]:
    try:
        conn = get_conn()
        if active_only:
            rows = conn.execute("SELECT * FROM services WHERE is_active=1").fetchall()
        else:
            rows = conn.execute("SELECT * FROM services").fetchall()
        conn.close()
        return rows
    except Exception as e:
        logger.error(f"get_services error: {e}")
        return []

def get_service(sid: int) -> Optional[sqlite3.Row]:
    try:
        conn = get_conn()
        row = conn.execute("SELECT * FROM services WHERE id=?", (sid,)).fetchone()
        conn.close()
        return row
    except Exception as e:
        logger.error(f"get_service error: {e}")
        return None

def delete_service(sid: int):
    try:
        conn = get_conn()
        conn.execute("UPDATE services SET is_active=0 WHERE id=?", (sid,))
        conn.commit()
        conn.close()
    except Exception as e:
        logger.error(f"delete_service error: {e}")

def get_service_stock(sid: int) -> int:
    try:
        conn = get_conn()
        row = conn.execute(
            "SELECT COUNT(*) as cnt FROM configs WHERE service_id=? AND is_sold=0", (sid,)
        ).fetchone()
        conn.close()
        return row["cnt"] if row else 0
    except Exception as e:
        logger.error(f"get_service_stock error: {e}")
        return 0

# ─── Configs ──────────────────────────────────────────────────────────────────

def add_config(service_id: int, config: str) -> int:
    try:
        conn = get_conn()
        cur = conn.execute("INSERT INTO configs (service_id,config) VALUES (?,?)", (service_id, config))
        conn.commit()
        cid = cur.lastrowid
        conn.close()
        return cid
    except Exception as e:
        logger.error(f"add_config error: {e}")
        return 0

def get_available_config(service_id: int) -> Optional[sqlite3.Row]:
    try:
        conn = get_conn()
        row = conn.execute(
            "SELECT * FROM configs WHERE service_id=? AND is_sold=0 LIMIT 1", (service_id,)
        ).fetchone()
        conn.close()
        return row
    except Exception as e:
        logger.error(f"get_available_config error: {e}")
        return None

def mark_config_sold(config_id: int, order_id: int):
    try:
        conn = get_conn()
        conn.execute("UPDATE configs SET is_sold=1, order_id=? WHERE id=?", (order_id, config_id))
        conn.commit()
        conn.close()
    except Exception as e:
        logger.error(f"mark_config_sold error: {e}")

def get_configs_by_service(service_id: int) -> List[sqlite3.Row]:
    try:
        conn = get_conn()
        rows = conn.execute("SELECT * FROM configs WHERE service_id=?", (service_id,)).fetchall()
        conn.close()
        return rows
    except Exception as e:
        logger.error(f"get_configs_by_service error: {e}")
        return []

def delete_config(config_id: int):
    try:
        conn = get_conn()
        conn.execute("DELETE FROM configs WHERE id=?", (config_id,))
        conn.commit()
        conn.close()
    except Exception as e:
        logger.error(f"delete_config error: {e}")

# ─── Orders ───────────────────────────────────────────────────────────────────

def create_order(user_id: int, service_id: int) -> int:
    try:
        conn = get_conn()
        cur = conn.execute("INSERT INTO orders (user_id,service_id) VALUES (?,?)", (user_id, service_id))
        conn.commit()
        oid = cur.lastrowid
        conn.close()
        return oid
    except Exception as e:
        logger.error(f"create_order error: {e}")
        return 0

def set_order_receipt(order_id: int, file_id: str, file_type: str):
    try:
        conn = get_conn()
        conn.execute(
            "UPDATE orders SET receipt_file=?, receipt_type=? WHERE id=?",
            (file_id, file_type, order_id)
        )
        conn.commit()
        conn.close()
    except Exception as e:
        logger.error(f"set_order_receipt error: {e}")

def set_order_group_msg(order_id: int, msg_id: int):
    """ذخیره message_id پیام گروه برای لینک‌دهی بعدی."""
    try:
        conn = get_conn()
        conn.execute("UPDATE orders SET group_msg_id=? WHERE id=?", (msg_id, order_id))
        conn.commit()
        conn.close()
    except Exception as e:
        logger.error(f"set_order_group_msg error: {e}")

def get_pending_orders(page: int = 0, page_size: int = 10):
    """رسیدهای در انتظار با صفحه‌بندی."""
    try:
        conn = get_conn()
        offset = page * page_size
        rows = conn.execute("""
            SELECT o.*, u.username, u.full_name, s.name AS service_name, s.price, s.duration
            FROM orders o
            JOIN users u ON o.user_id=u.user_id
            JOIN services s ON o.service_id=s.id
            WHERE o.status='pending' AND o.receipt_file IS NOT NULL
            ORDER BY o.created_at
            LIMIT ? OFFSET ?
        """, (page_size, offset)).fetchall()
        conn.close()
        return rows
    except Exception as e:
        logger.error(f"get_pending_orders error: {e}")
        return []

def count_pending_orders() -> int:
    try:
        conn = get_conn()
        row = conn.execute("""
            SELECT COUNT(*) as cnt FROM orders
            WHERE status='pending' AND receipt_file IS NOT NULL
        """).fetchone()
        conn.close()
        return row["cnt"] if row else 0
    except Exception as e:
        logger.error(f"count_pending_orders error: {e}")
        return 0

def approve_order(order_id: int, config_id: int, duration_days: int):
    try:
        expires = (datetime.now() + timedelta(days=duration_days)).strftime("%Y-%m-%d %H:%M:%S")
        conn = get_conn()
        conn.execute("""
            UPDATE orders SET status='approved', config_id=?,
            approved_at=datetime('now','localtime'), expires_at=? WHERE id=?
        """, (config_id, expires, order_id))
        conn.commit()
        conn.close()
    except Exception as e:
        logger.error(f"approve_order error: {e}")

def reject_order(order_id: int):
    try:
        conn = get_conn()
        conn.execute("UPDATE orders SET status='rejected' WHERE id=?", (order_id,))
        conn.commit()
        conn.close()
    except Exception as e:
        logger.error(f"reject_order error: {e}")

def get_order(order_id: int) -> Optional[sqlite3.Row]:
    try:
        conn = get_conn()
        row = conn.execute("""
            SELECT o.*, s.name AS service_name, s.price, s.duration, s.traffic
            FROM orders o JOIN services s ON o.service_id=s.id
            WHERE o.id=?
        """, (order_id,)).fetchone()
        conn.close()
        return row
    except Exception as e:
        logger.error(f"get_order error: {e}")
        return None

def get_user_orders(user_id: int) -> List[sqlite3.Row]:
    try:
        conn = get_conn()
        rows = conn.execute("""
            SELECT o.*, s.name AS service_name, s.traffic, c.config AS config_text
            FROM orders o
            JOIN services s ON o.service_id=s.id
            LEFT JOIN configs c ON o.config_id=c.id
            WHERE o.user_id=? AND o.status='approved'
            ORDER BY o.approved_at DESC
        """, (user_id,)).fetchall()
        conn.close()
        return rows
    except Exception as e:
        logger.error(f"get_user_orders error: {e}")
        return []

def get_active_subscriptions() -> List[sqlite3.Row]:
    try:
        conn = get_conn()
        rows = conn.execute("""
            SELECT o.*, u.username, u.full_name, s.name AS service_name, s.traffic
            FROM orders o
            JOIN users u ON o.user_id=u.user_id
            JOIN services s ON o.service_id=s.id
            WHERE o.status='approved'
              AND (o.expires_at IS NULL OR o.expires_at > datetime('now','localtime'))
            ORDER BY o.approved_at DESC
        """).fetchall()
        conn.close()
        return rows
    except Exception as e:
        logger.error(f"get_active_subscriptions error: {e}")
        return []

# ─── Force Channels ───────────────────────────────────────────────────────────

def add_force_channel(channel_id: str, channel_url: str, title: str):
    try:
        conn = get_conn()
        conn.execute(
            "INSERT OR IGNORE INTO force_channels (channel_id,channel_url,title) VALUES (?,?,?)",
            (channel_id, channel_url, title)
        )
        conn.commit()
        conn.close()
    except Exception as e:
        logger.error(f"add_force_channel error: {e}")

def get_force_channels() -> List[sqlite3.Row]:
    try:
        conn = get_conn()
        rows = conn.execute("SELECT * FROM force_channels").fetchall()
        conn.close()
        return rows
    except Exception as e:
        logger.error(f"get_force_channels error: {e}")
        return []

def delete_force_channel(fid: int):
    try:
        conn = get_conn()
        conn.execute("DELETE FROM force_channels WHERE id=?", (fid,))
        conn.commit()
        conn.close()
    except Exception as e:
        logger.error(f"delete_force_channel error: {e}")

# ─── Support ──────────────────────────────────────────────────────────────────

def get_or_create_ticket(user_id: int) -> int:
    try:
        conn = get_conn()
        row = conn.execute(
            "SELECT id FROM support_tickets WHERE user_id=? AND status='open'", (user_id,)
        ).fetchone()
        if row:
            tid = row["id"]
        else:
            cur = conn.execute("INSERT INTO support_tickets (user_id) VALUES (?)", (user_id,))
            tid = cur.lastrowid
        conn.commit()
        conn.close()
        return tid
    except Exception as e:
        logger.error(f"get_or_create_ticket error: {e}")
        return 0

def close_ticket(ticket_id: int):
    try:
        conn = get_conn()
        conn.execute("UPDATE support_tickets SET status='closed' WHERE id=?", (ticket_id,))
        conn.commit()
        conn.close()
    except Exception as e:
        logger.error(f"close_ticket error: {e}")

def get_open_ticket(user_id: int) -> Optional[sqlite3.Row]:
    try:
        conn = get_conn()
        row = conn.execute(
            "SELECT * FROM support_tickets WHERE user_id=? AND status='open'", (user_id,)
        ).fetchone()
        conn.close()
        return row
    except Exception as e:
        logger.error(f"get_open_ticket error: {e}")
        return None

def get_ticket(ticket_id: int) -> Optional[sqlite3.Row]:
    try:
        conn = get_conn()
        row = conn.execute("SELECT * FROM support_tickets WHERE id=?", (ticket_id,)).fetchone()
        conn.close()
        return row
    except Exception as e:
        logger.error(f"get_ticket error: {e}")
        return None

def save_support_message(ticket_id: int, sender_id: int, is_admin: bool, text: str, message_id: int = None):
    try:
        conn = get_conn()
        conn.execute("""
            INSERT INTO support_messages (ticket_id,sender_id,is_admin,text,message_id)
            VALUES (?,?,?,?,?)
        """, (ticket_id, sender_id, 1 if is_admin else 0, text, message_id))
        conn.commit()
        conn.close()
    except Exception as e:
        logger.error(f"save_support_message error: {e}")

def get_open_tickets() -> List[sqlite3.Row]:
    try:
        conn = get_conn()
        rows = conn.execute("""
            SELECT t.*, u.username, u.full_name,
                   (SELECT COUNT(*) FROM support_messages WHERE ticket_id=t.id) AS msg_count
            FROM support_tickets t
            JOIN users u ON t.user_id=u.user_id
            WHERE t.status='open'
            ORDER BY t.created_at DESC
        """).fetchall()
        conn.close()
        return rows
    except Exception as e:
        logger.error(f"get_open_tickets error: {e}")
        return []


def get_ticket_messages(ticket_id: int) -> List[sqlite3.Row]:
    """دریافت تمام پیام‌های یک تیکت."""
    try:
        conn = get_conn()
        rows = conn.execute("""
            SELECT * FROM support_messages
            WHERE ticket_id=?
            ORDER BY created_at ASC
        """, (ticket_id,)).fetchall()
        conn.close()
        return rows
    except Exception as e:
        logger.error(f"get_ticket_messages error: {e}")
        return []


# ─── Statistics ───────────────────────────────────────────────────────────────

def get_statistics() -> dict:
    """دریافت آمار کامل ربات."""
    try:
        conn = get_conn()

        # آمار کاربران
        total_users = conn.execute("SELECT COUNT(*) as cnt FROM users").fetchone()["cnt"]
        banned_users = conn.execute("SELECT COUNT(*) as cnt FROM users WHERE is_banned=1").fetchone()["cnt"]
        active_users = total_users - banned_users

        # آمار سرویس‌ها
        total_services = conn.execute("SELECT COUNT(*) as cnt FROM services WHERE is_active=1").fetchone()["cnt"]
        total_configs = conn.execute("SELECT COUNT(*) as cnt FROM configs").fetchone()["cnt"]
        sold_configs = conn.execute("SELECT COUNT(*) as cnt FROM configs WHERE is_sold=1").fetchone()["cnt"]
        available_configs = total_configs - sold_configs

        # آمار سفارشات
        total_orders = conn.execute("SELECT COUNT(*) as cnt FROM orders").fetchone()["cnt"]
        pending_orders = conn.execute("SELECT COUNT(*) as cnt FROM orders WHERE status='pending'").fetchone()["cnt"]
        approved_orders = conn.execute("SELECT COUNT(*) as cnt FROM orders WHERE status='approved'").fetchone()["cnt"]
        rejected_orders = conn.execute("SELECT COUNT(*) as cnt FROM orders WHERE status='rejected'").fetchone()["cnt"]

        # آمار مالی
        total_revenue = conn.execute("""
            SELECT COALESCE(SUM(s.price), 0) as total
            FROM orders o
            JOIN services s ON o.service_id = s.id
            WHERE o.status='approved'
        """).fetchone()["total"]

        pending_revenue = conn.execute("""
            SELECT COALESCE(SUM(s.price), 0) as total
            FROM orders o
            JOIN services s ON o.service_id = s.id
            WHERE o.status='pending'
        """).fetchone()["total"]

        # آمار تیکت‌ها
        total_tickets = conn.execute("SELECT COUNT(*) as cnt FROM support_tickets").fetchone()["cnt"]
        open_tickets = conn.execute("SELECT COUNT(*) as cnt FROM support_tickets WHERE status='open'").fetchone()["cnt"]
        closed_tickets = total_tickets - open_tickets

        # آمار اشتراک‌های فعال
        active_subs = conn.execute("""
            SELECT COUNT(*) as cnt FROM orders
            WHERE status='approved'
              AND (expires_at IS NULL OR expires_at > datetime('now','localtime'))
        """).fetchone()["cnt"]

        # محبوب‌ترین سرویس‌ها
        popular_services = conn.execute("""
            SELECT s.name, COUNT(o.id) as sales
            FROM orders o
            JOIN services s ON o.service_id = s.id
            WHERE o.status='approved'
            GROUP BY s.id
            ORDER BY sales DESC
            LIMIT 5
        """).fetchall()

        conn.close()

        return {
            "users": {
                "total": total_users,
                "active": active_users,
                "banned": banned_users,
            },
            "services": {
                "total": total_services,
                "configs_total": total_configs,
                "configs_sold": sold_configs,
                "configs_available": available_configs,
            },
            "orders": {
                "total": total_orders,
                "pending": pending_orders,
                "approved": approved_orders,
                "rejected": rejected_orders,
            },
            "financial": {
                "total_revenue": total_revenue,
                "pending_revenue": pending_revenue,
            },
            "tickets": {
                "total": total_tickets,
                "open": open_tickets,
                "closed": closed_tickets,
            },
            "subscriptions": {
                "active": active_subs,
            },
            "popular_services": [dict(s) for s in popular_services],
        }
    except Exception as e:
        logger.error(f"get_statistics error: {e}")
        return {}


init_db()
