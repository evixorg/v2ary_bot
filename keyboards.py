"""
keyboards.py  –  دکمه‌های شیشه‌ای
NOTE: python-telegram-bot از style= پشتیبانی نمی‌کند؛ حذف شد.
"""
from telegram import InlineKeyboardButton as Btn, InlineKeyboardMarkup as Markup


def _b(text, cb=None, url=None):
    if url:
        return Btn(text, url=url)
    return Btn(text, callback_data=cb)


# ══════════════════════════════════════════════════════════════════
#   USER KEYBOARDS
# ══════════════════════════════════════════════════════════════════

def main_menu_kb(channel_url: str) -> Markup:
    return Markup([
        [_b("🛒 خرید سرویس",    cb="services")],
        [_b("📖 راهنما",         cb="help_page"),
         _b("👤 حساب کاربری",   cb="my_account")],
        [_b("📋 قوانین",         cb="terms_page"),
         _b("📢 کانال ما",       url=channel_url)],
        [_b("🆘 پشتیبانی",      cb="support_menu")],
    ])

def terms_kb() -> Markup:
    return Markup([
        [_b("✅ قبول میکنم", cb="accept_terms"),
         _b("❌ انصراف",     cb="main_menu")],
    ])

def back_main_kb() -> Markup:
    return Markup([[_b("🔙 بازگشت به منو", cb="main_menu")]])

def services_kb(services, stocks: dict) -> Markup:
    rows = []
    for svc in services:
        stock = stocks.get(svc["id"], 0)
        if stock > 0:
            label = f"📦 {svc['name']}  |  {svc['price']:,} تومان  |  موجودی: {stock}"
            rows.append([_b(label, cb=f"buy_{svc['id']}")])
        else:
            rows.append([_b(f"❌ {svc['name']} (ناموجود)", cb="out_of_stock")])
    rows.append([_b("🔙 بازگشت", cb="main_menu")])
    return Markup(rows)

def buy_confirm_kb(order_id: int) -> Markup:
    return Markup([
        [_b("📸 ارسال رسید پرداخت", cb=f"submit_receipt_{order_id}")],
        [_b("❌ انصراف",             cb="cancel_payment")],
    ])

def support_menu_kb(support_username: str) -> Markup:
    uname = support_username.lstrip("@")
    return Markup([
        [_b("💬 ارتباط مستقیم با پشتیبان", url=f"https://t.me/{uname}")],
        [_b("📨 ارسال پیام از طریق ربات",   cb="open_ticket")],
        [_b("🔙 بازگشت",                    cb="main_menu")],
    ])

def cancel_ticket_kb() -> Markup:
    return Markup([
        [_b("🔒 بستن تیکت", cb="close_ticket")],
        [_b("🔙 بازگشت به منو", cb="main_menu")],
    ])

def account_kb() -> Markup:
    return Markup([
        [_b("📋 کانفیگ‌های من", cb="my_configs")],
        [_b("🔙 بازگشت به منو", cb="main_menu")],
    ])


# ══════════════════════════════════════════════════════════════════
#   ADMIN KEYBOARDS
# ══════════════════════════════════════════════════════════════════

def admin_main_kb() -> Markup:
    return Markup([
        [_b("📊 آمار و گزارشات",     cb="statistics"),
         _b("📦 مدیریت سرویس‌ها",  cb="admin_services")],
        [_b("🧾 رسیدها",           cb="pending_payments"),
         _b("📢 ارسال همگانی",      cb="broadcast_menu")],
        [_b("↪️ فوروارد همگانی",   cb="forward_broadcast"),
         _b("🔒 جوین اجباری",       cb="forced_join")],
        [_b("👥 کاربران",           cb="users_list"),
         _b("🔍 جستجو کاربر",       cb="search_user")],
        [_b("📋 اشتراک‌های فعال",   cb="active_subs"),
         _b("🛡 مدیریت ادمین‌ها",    cb="admin_manage")],
        [_b("⚙️ تنظیمات",          cb="admin_settings"),
         _b("🤖 خاموش/روشن ربات",   cb="toggle_bot")],
        [_b("🎫 تیکت‌های پشتیبانی", cb="open_tickets")],
    ])

def admin_back_kb() -> Markup:
    return Markup([[_b("🔙 بازگشت به پنل ادمین", cb="admin_panel")]])

def admin_services_kb(services, stocks: dict) -> Markup:
    rows = []
    for svc in services:
        stock = stocks.get(svc["id"], 0)
        rows.append([
            _b(f"📦 {svc['name']} ({stock} موجود)", cb="noop"),
            _b("⚙️ مدیریت",                         cb=f"manage_svc_{svc['id']}"),
        ])
    rows.append([_b("➕ افزودن سرویس", cb="add_service")])
    rows.append([_b("🔙 بازگشت",      cb="admin_panel")])
    return Markup(rows)

def manage_service_kb(service_id: int) -> Markup:
    return Markup([
        [_b("➕ افزودن کانفیگ",   cb=f"add_config_{service_id}"),
         _b("📋 لیست کانفیگ‌ها", cb=f"list_configs_{service_id}")],
        [_b("🗑 حذف سرویس",       cb=f"del_service_{service_id}")],
        [_b("🔙 بازگشت",          cb="admin_services")],
    ])

def pending_order_kb(order_id: int) -> Markup:
    return Markup([
        [_b("✅ تأیید و ارسال کانفیگ", cb=f"approve_{order_id}"),
         _b("❌ رد کردن",              cb=f"reject_{order_id}")],
    ])

def pending_payments_kb(orders, page: int, total: int, group_id: int) -> Markup:
    """لیست رسیدهای در انتظار با لینک به پیام گروه."""
    rows = []
    for o in orders:
        # ساخت لینک به پیام گروه
        gid_str = str(group_id).replace("-100", "")
        if o.get("group_msg_id"):
            link = f"https://t.me/c/{gid_str}/{o['group_msg_id']}"
            rows.append([_b(
                f"🧾 #{o['id']} – {o['full_name']} | {o['service_name']}",
                url=link
            )])
        else:
            rows.append([_b(
                f"🧾 #{o['id']} – {o['full_name']} | {o['service_name']}",
                cb="noop"
            )])

    # صفحه‌بندی
    PAGE_SIZE = 10
    max_page = max(0, (total - 1) // PAGE_SIZE)
    nav = []
    if page > 0:
        nav.append(_b("◀️ قبلی", cb=f"pending_page_{page-1}"))
    if page < max_page:
        nav.append(_b("▶️ بعدی", cb=f"pending_page_{page+1}"))
    if nav:
        rows.append(nav)
    rows.append([_b("🔙 بازگشت به پنل ادمین", cb="admin_panel")])
    return Markup(rows)

def user_action_kb(user_id: int, is_banned: bool) -> Markup:
    ban_btn = (
        _b("✅ آنبن کاربر", cb=f"unban_{user_id}")
        if is_banned else
        _b("🚫 بن کاربر",   cb=f"ban_{user_id}")
    )
    return Markup([
        [ban_btn],
        [_b("🔙 بازگشت", cb="users_list")],
    ])

def force_join_kb(channels) -> Markup:
    rows = []
    for ch in channels:
        rows.append([
            _b(f"📢 {ch['title'] or ch['channel_id']}", url=ch["channel_url"]),
            _b("❌ حذف", cb=f"del_channel_{ch['id']}"),
        ])
    rows.append([_b("➕ افزودن کانال", cb="add_channel")])
    rows.append([_b("🔙 بازگشت",      cb="admin_panel")])
    return Markup(rows)

def check_join_kb(channels) -> Markup:
    rows = [[_b(f"📢 {ch['title'] or 'کانال'}", url=ch["channel_url"])] for ch in channels]
    rows.append([_b("✅ عضو شدم", cb="main_menu")])
    return Markup(rows)

# ── ارسال همگانی ─────────────────────────────────────────────────

def broadcast_menu_kb() -> Markup:
    return Markup([
        [_b("📤 ارسال همگانی (هوشمند)", cb="bc_auto")],
        [_b("🔙 بازگشت", cb="admin_panel")],
    ])

def broadcast_options_kb(with_pin: bool = False) -> Markup:
    pin_label = "📌 پین شود ✅" if with_pin else "📌 پین شود"
    return Markup([
        [_b(pin_label,              cb="bc_toggle_pin")],
        [_b("➕ افزودن دکمه",       cb="bc_add_button")],
        [_b("✅ ارسال همگانی",       cb="bc_send")],
        [_b("❌ لغو",               cb="admin_panel")],
    ])

# ── فوروارد همگانی ───────────────────────────────────────────────

def forward_options_kb(with_pin: bool = False) -> Markup:
    pin_label = "📌 پین شود ✅" if with_pin else "📌 پین شود"
    return Markup([
        [_b(pin_label,          cb="fwd_toggle_pin")],
        [_b("🔙 بازگشت",        cb="admin_panel")],
    ])

# ── تنظیمات ─────────────────────────────────────────────────────

def admin_settings_kb() -> Markup:
    return Markup([
        [_b("✏️ متن خوش‌آمد",  cb="edit_welcome")],
        [_b("✏️ قوانین",        cb="edit_terms")],
        [_b("✏️ راهنما",        cb="edit_help")],
        [_b("🔗 لینک کانال ما", cb="edit_channel")],
        [_b("🔙 بازگشت",        cb="admin_panel")],
    ])

# ── مدیریت ادمین‌ها ──────────────────────────────────────────────

def admin_manage_kb(admins) -> Markup:
    rows = []
    for a in admins:
        rows.append([
            _b(f"👤 {a['full_name']}", cb="noop"),
            _b("❌ حذف",              cb=f"del_admin_{a['user_id']}"),
        ])
    rows.append([_b("➕ افزودن ادمین", cb="add_admin")])
    rows.append([_b("🔙 بازگشت",      cb="admin_panel")])
    return Markup(rows)

# ── تیکت پشتیبانی ────────────────────────────────────────────────

def ticket_admin_kb(ticket_id: int, user_id: int) -> Markup:
    return Markup([
        [_b("💬 پاسخ به کاربر", cb=f"reply_ticket_{ticket_id}_{user_id}")],
        [_b("🔒 بستن تیکت",    cb=f"close_ticket_{ticket_id}")],
        [_b("🔙 بازگشت",       cb="open_tickets")],
    ])

def open_tickets_kb(tickets) -> Markup:
    rows = []
    for t in tickets:
        rows.append([_b(
            f"🎫 #{t['id']} – {t['full_name']} ({t['msg_count']} پیام)",
            cb=f"view_ticket_{t['id']}"
        )])
    rows.append([_b("🔙 بازگشت", cb="admin_panel")])
    return Markup(rows)

def ticket_detail_kb(ticket_id: int, user_id: int, status: str) -> Markup:
    """کیبورد جزئیات تیکت با امکان پاسخ و بستن."""
    rows = []
    if status == 'open':
        rows.append([_b("💬 پاسخ به کاربر", cb=f"reply_ticket_{ticket_id}_{user_id}")])
        rows.append([_b("🔒 بستن تیکت", cb=f"close_ticket_{ticket_id}")])
    else:
        rows.append([_b("ℹ️ این تیکت بسته شده است", cb="noop")])
    rows.append([_b("🔙 بازگشت به لیست تیکت‌ها", cb="open_tickets")])
    return Markup(rows)

